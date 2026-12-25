"""Building blocks to simulate small genomes and reads, shared by the tests of all pipelines."""

import gzip
import json
import random
from dataclasses import dataclass
from pathlib import Path

READ, FRAGMENT, SPREAD, ERROR = 150, 400, 50, 0.002
COMPLEMENT = str.maketrans("ACGT", "TGCA")


@dataclass(frozen=True)
class Variant:
    contig: str
    position: int  # 1-based, as in a VCF
    ref: str
    alt: str
    fraction: float  # share of molecules with the variant


def sequence(rng: random.Random, length: int) -> str:
    return "".join(rng.choices("ACGT", weights=(30, 20, 20, 30), k=length))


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


def write_pairs(prefix: Path, pairs: list[tuple[str, str, str]]) -> None:
    """Write PREFIX_R1.fastq.gz and PREFIX_R2.fastq.gz."""
    for mate in (1, 2):
        with gzip.open(f"{prefix}_R{mate}.fastq.gz", "wt", compresslevel=1) as out:
            out.writelines(f"@{p[0]} {mate}:N:0:ACGT\n{p[mate]}\n+\n{'I' * len(p[mate])}\n" for p in pairs)


def write_profile(folder: Path, annotation: str | None = None) -> None:
    """Write synthetic.toml, the genome profile for genome.fa with the contigs 1, 2, X, Y and MT."""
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
"""
    if annotation is not None:
        text += f"\n[[annotation]]\nurl = {json.dumps(annotation)}\n"
    (folder / "synthetic.toml").write_text(text)
    (folder / "synthetic.par.bed").write_text("X\t0\t1000\nY\t0\t1000\n")
