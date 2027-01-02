"""Building blocks to simulate small genomes and reads, shared by the tests of all pipelines."""

import gzip
import json
import random
from dataclasses import dataclass
from pathlib import Path

READ, FRAGMENT, SPREAD, ERROR = 150, 400, 50, 0.002
COMPLEMENT = str.maketrans("ACGT", "TGCA")


# In the genome only to catch its reads, as the virus EBV is in the human reference. No result may name it.
# It has one intron, from 5000 to 6000, for the RNA test.
DECOY = "EBV"
DECOY_INTRON = (5_000, 6_000)


@dataclass(frozen=True)
class Variant:
    contig: str
    position: int  # 1-based, as in a VCF
    ref: str
    alt: str
    fraction: float  # share of molecules with the variant


def sequence(rng: random.Random, length: int) -> str:
    return "".join(rng.choices("ACGT", weights=(30, 20, 20, 30), k=length))


def decoy() -> str:
    """The same bases in every test, without touching its random numbers."""
    bases = sequence(random.Random(99), 20_000)
    start, end = DECOY_INTRON
    return bases[:start] + "GT" + bases[start + 2 : end - 2] + "AG" + bases[end:]


def apply(reference: str, variants: list[Variant]) -> str:
    for v in sorted(variants, key=lambda v: v.position, reverse=True):
        start = v.position - 1
        assert reference[start : start + len(v.ref)] == v.ref
        reference = reference[:start] + v.alt + reference[start + len(v.ref) :]
    return reference


def snv(rng: random.Random, contig: str, reference: str, position: int, fraction: float) -> Variant:
    ref = reference[position - 1]
    return Variant(contig, position, ref, rng.choice([b for b in "ACGT" if b != ref]), fraction)


def deletion(contig: str, reference: str, position: int, size: int, fraction: float) -> Variant:
    """Move right until the deletion cannot be shifted to the left, so its position is unambiguous."""
    while reference[position - 1] == reference[position + size - 1]:
        position += 1
    return Variant(
        contig, position, reference[position - 1 : position + size], reference[position - 1], fraction
    )


def reads(
    rng: random.Random, molecule: str, circular: bool, depth: float, name: str
) -> list[tuple[str, str, str]]:
    pairs = []
    length = len(molecule)
    text = molecule + molecule[: FRAGMENT + 5 * SPREAD] if circular else molecule
    for number in range(int(depth * length / (2 * READ))):
        size = max(READ, int(rng.gauss(FRAGMENT, SPREAD)))
        start = rng.randrange(length if circular else length - size)
        fragment = text[start : start + size]
        ends = [fragment[:READ], fragment[-READ:].translate(COMPLEMENT)[::-1]]
        for index, end in enumerate(ends):
            if rng.random() < ERROR * READ:
                at = rng.randrange(READ)
                ends[index] = end[:at] + rng.choice("ACGT") + end[at + 1 :]
        if rng.random() < 0.5:
            ends.reverse()
        # Read names as Illumina writes them: machine:run:flowcell:lane:tile:x:y
        pairs.append((f"SIM:1:{name}:1:{1101 + number % 78}:{number % 30000}:{number}", ends[0], ends[1]))
    return pairs


def write_fasta(path: Path, genome: dict[str, str]) -> None:
    with path.open("w") as out:
        for name, seq in genome.items():
            lines = "\n".join(seq[i : i + 60] for i in range(0, len(seq), 60))
            out.write(f">{name} synthetic\n{lines}\n")


def write_pairs(prefix: Path, pairs: list[tuple[str, str, str]], bad_every: int = 0) -> None:
    """Write PREFIX_R1.fastq.gz and PREFIX_R2.fastq.gz; every BAD_EVERYth pair with a low quality after its first 40 %."""

    def quality(number: int, size: int) -> str:
        good = 2 * size // 5 if bad_every and number % bad_every == 0 else size
        return "I" * good + "#" * (size - good)

    for mate in (1, 2):
        with gzip.open(f"{prefix}_R{mate}.fastq.gz", "wt", compresslevel=1) as out:
            out.writelines(
                f"@{p[0]} {mate}:N:0:ACGT\n{p[mate]}\n+\n{quality(n, len(p[mate]))}\n"
                for n, p in enumerate(pairs)
            )


def write_single(prefix: Path, reads: list[tuple[str, str]]) -> None:
    """Write names and bases to PREFIX.fastq.gz."""
    with gzip.open(f"{prefix}.fastq.gz", "wt", compresslevel=1) as out:
        out.writelines(f"@{name}\n{bases}\n+\n{'I' * len(bases)}\n" for name, bases in reads)


def write_profile(folder: Path, annotation: str | None = None) -> None:
    """Write synthetic.toml, the genome profile for genome.fa with the contigs 1, 2, X, Y and MT, and the decoy."""
    text = """name = "synthetic"
scientific_name = "Simulata exempli"
assembly = "synthetic_1.0"
mito_contig = "MT"
x_contig = "X"
y_contig = "Y"
autosome_pattern = '^[0-9]+$'
haploid_contigs = ["X", "Y"]
par_bed = "synthetic.par.bed"
mito_mask = [5000]

[[sources]]
url = "genome.fa"

[[sources]]
url = "decoy.fa"
decoy = true
"""
    if annotation is not None:
        text += f"\n[[annotation]]\nurl = {json.dumps(annotation)}\n"
    write_fasta(folder / "decoy.fa", {DECOY: decoy()})
    (folder / "synthetic.toml").write_text(text)
    (folder / "synthetic.par.bed").write_text("X\t0\t1000\nY\t0\t1000\n")


def undecided(vcf: Path) -> set[tuple[str, ...]]:
    """Place, alleles and filter of the lines without a genotype: ./. or, with one copy, a single dot."""
    with gzip.open(vcf, "rt") as stream:
        lines = [line.rstrip("\n").split("\t") for line in stream if not line.startswith("#")]
    return {(f[0], f[1], f[3], f[4], f[6]) for f in lines if set(f[9].split(":")[0]) <= set("./|")}


def sites_without_call(run: Path, sample: str) -> tuple[int, int, bool]:
    """Nuclear sites that DeepVariant could not decide, as the report counts them, and if the final VCF has all of them."""
    called = undecided(run / "deepvariant" / f"{sample}.vcf.gz")
    final = undecided(run / "results" / f"{sample}.vcf.gz")
    kept = final == called and all(site[-1] == "NoCall" for site in final)
    table = run / "results" / "quality_report_data" / "multiqc_general_stats.txt"
    header, *rows = [line.split("\t") for line in table.read_text().splitlines()]
    column = next(n for n, name in enumerate(header) if name.endswith("-no_call"))
    shown = next(row[column] for row in rows if row[0] == sample)
    return len(called), int(float(shown)), kept


def results_on_decoy(folder: Path) -> list[str]:
    """Tables below `folder` with a line for the decoy. Its reads are in the data, so an empty list means something."""
    found = []
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        if path.suffix in (".bw", ".cram", ".crai", ".tbi", ".csi", ".html", ".json"):
            continue
        with gzip.open(path, "rb") if path.suffix == ".gz" else path.open("rb") as stream:
            if any(line.startswith(f"{DECOY}\t".encode()) for line in stream):
                found.append(str(path.relative_to(folder)))
    return found


# One chromosome (or scaffold, where there are no chromosomes) of each genome whose sequences have accessions for names.
ACCESSIONS = {
    "beluga": "NW_022097992.1",
    "guppy": "NC_088830.1",
    "lizard": "NC_142582.1",
    "quail": "NC_140663.1",
    "shrew": "NC_073302.1",
    "silkworm": "NC_085108.1",
    "tungara-frog": "NC_092411.1",
    "whale-shark": "NW_018027331.1",
}


def a_chromosome(genome: str) -> str:
    if genome in ACCESSIONS:
        return ACCESSIONS[genome]
    if genome == "cat":
        return "A1"
    return "chr1" if genome in ("mouse", "human-t2t", "dog-canfam4") else "1"
