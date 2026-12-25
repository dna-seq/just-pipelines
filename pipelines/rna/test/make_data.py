"""Make a tiny genome with spliced genes, and reads from transcripts with known abundance.

What makes it harder than a clean example, because real data have it too: several isoforms per gene, genes
that overlap on opposite strands, nearly identical copies of genes, isoforms that the annotation does not
know, ribosomal and mitochondrial RNA, reads from unspliced DNA, and duplicates.
"""

import argparse
import random
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from synthetic import (
    COMPLEMENT,
    DECOY,
    DECOY_INTRON,
    decoy,
    sequence,
    write_fasta,
    write_pairs,
    write_profile,
)

READ, SPREAD, ERROR = 100, 40, 0.002
NOTES = {
    "reverse": "heat, 42 °C for 30 min",
    "forward": "",
    "single": "none (it's the control)",
}  # free text in the sheet
SIZES = {"1": 260_000, "2": 200_000, "X": 100_000, "Y": 30_000, "MT": 16_600}
BACKGROUND, DUPLICATES = 0.03, 0.05

Block = tuple[int, int]  # 0-based start and end on the forward strand


@dataclass
class Transcript:
    name: str
    exons: list[Block]
    share: float = 1.0  # of the molecules of its gene
    annotated: bool = True

    def introns(self) -> list[Block]:
        return [(a[1], b[0]) for a, b in zip(self.exons, self.exons[1:], strict=False)]


@dataclass
class Gene:
    name: str
    contig: str
    strand: str
    biotype: str = "protein_coding"
    molecules: float = 0.0
    transcripts: list[Transcript] = field(default_factory=list)


@dataclass(frozen=True)
class Fragment:
    contig: str
    strand: str
    blocks: tuple[Block, ...]  # aligned pieces of the forward strand
    transcript: str  # or "background"


def put(genome: dict[str, list[str]], contig: str, start: int, text: str) -> None:
    genome[contig][start : start + len(text)] = text


def spliced_gene(rng: random.Random, name: str, contig: str, strand: str, start: int) -> Gene:
    """Three to eight exons and up to three isoforms: all exons, one exon skipped, a shorter end."""
    exons, position = [], start
    count = rng.randint(3, 8)
    for number in range(count):
        size = rng.randint(400, 1200) if number == count - 1 else rng.randint(90, 350)
        exons.append((position, position + size))
        position += size + rng.randint(120, 2500)
    gene = Gene(name, contig, strand)
    kinds = [exons]
    if count > 3 and rng.random() < 0.6:
        skipped = rng.randrange(1, count - 1)
        kinds.append(exons[:skipped] + exons[skipped + 1 :])
    if rng.random() < 0.4:
        kinds.append([*exons[:-1], (exons[-1][0], exons[-1][0] + 200)])
    shares = [rng.random() + 0.15 for _ in kinds]
    for number, (blocks, share) in enumerate(zip(kinds, shares, strict=True), start=1):
        gene.transcripts.append(Transcript(f"{name}.{number}", blocks, share / sum(shares)))
    return gene


def make_genes(rng: random.Random, genome: dict[str, list[str]]) -> list[Gene]:
    genes: list[Gene] = []

    def new(contig: str, start: int, strand: str) -> Gene:
        gene = spliced_gene(rng, f"G{len(genes) + 1:03d}", contig, strand, start)
        genes.append(gene)
        return gene

    for contig in ("1", "2", "X"):
        position = 2_000
        while position < SIZES[contig] - 22_000:
            gene = new(contig, position, rng.choice("+-"))
            end = gene.transcripts[0].exons[-1][1]
            if len(genes) % 9 == 0:  # the next gene overlaps the end of this one on the other strand
                other = new(contig, end - 300, "-" if gene.strand == "+" else "+")
                end = other.transcripts[0].exons[-1][1]
            position = end + rng.randint(500, 3_000)

    for gene in genes:  # every intron starts and ends as real ones do
        for start, end in {i for t in gene.transcripts for i in t.introns()}:
            left, right = ("GT", "AG") if gene.strand == "+" else ("CT", "AC")
            put(genome, gene.contig, start, left)
            put(genome, gene.contig, end - 2, right)

    # Copies of two genes with 3% different bases.
    for number, start in ((3, 2_000), (7, 16_000)):
        original = genes[number]
        first = original.transcripts[0].exons[0][0]
        last = original.transcripts[0].exons[-1][1]
        text = genome[original.contig][first:last]
        copied = [rng.choice("ACGT") if rng.random() < 0.04 else base for base in text]
        introns = {i for t in original.transcripts for i in t.introns()}
        for a, b in introns:  # keep the splice signals
            for at in (a, a + 1, b - 2, b - 1):
                copied[at - first] = text[at - first]
        put(genome, "Y", start, "".join(copied))
        copy = Gene(f"{original.name}P", "Y", original.strand)
        for t in original.transcripts:
            moved = [(a - first + start, b - first + start) for a, b in t.exons]
            copy.transcripts.append(Transcript(f"{copy.name}.{t.name.split('.')[1]}", moved, t.share))
        genes.append(copy)

    for gene in genes:
        gene.molecules = 0.0 if rng.random() < 0.1 else rng.lognormvariate(0, 1.3)
    # Isoforms that the annotation does not know: their junctions have to be found from the reads.
    for gene in [g for g in genes if len(g.transcripts[0].exons) >= 6][:4]:
        exons = gene.transcripts[0].exons
        novel = Transcript(f"{gene.name}.novel", [exons[0], *exons[3:]], 0.25, annotated=False)
        gene.transcripts.append(novel)
        gene.molecules = max(gene.molecules, 1.5)

    single = [
        ("RRNA1", "2", "+", "rRNA", SIZES["2"] - 9_000, 1_800, 0.04),
        ("MT-ND1", "MT", "+", "protein_coding", 3_300, 950, 0.05),
        ("MT-ND6", "MT", "-", "protein_coding", 14_100, 520, 0.02),
        ("MT-RNR1", "MT", "+", "Mt_rRNA", 650, 950, 0.03),
    ]
    spliced = sum(weight(t, g) for g in genes for t in g.transcripts)
    for name, contig, strand, biotype, start, size, share in single:
        gene = Gene(name, contig, strand, biotype)
        gene.transcripts.append(Transcript(f"{name}.1", [(start, start + size)]))
        gene.molecules = share * spliced / 0.86 / max(1, size - 250)
        genes.append(gene)
    return genes


def weight(transcript: Transcript, gene: Gene) -> float:
    """Fragments expected from a transcript: its molecules times the places where a fragment can start."""
    length = sum(b - a for a, b in transcript.exons)
    return gene.molecules * transcript.share * max(1, length - 250)


def project(transcript: Transcript, strand: str, start: int, size: int) -> tuple[Block, ...]:
    """Bases start to start + size of the RNA molecule, as pieces of the forward strand."""
    if strand == "-":
        start = sum(b - a for a, b in transcript.exons) - start - size
    pieces, before = [], 0  # exon bases before the current exon
    for a, b in transcript.exons:
        low, high = max(start, before), min(start + size, before + b - a)
        if low < high:
            pieces.append((a + low - before, a + high - before))
        before += b - a
    return tuple(pieces)


def draw(rng: random.Random, genes: list[Gene], count: int) -> list[Fragment]:
    choices = [(g, t) for g in genes for t in g.transcripts]
    weights = [weight(t, g) for g, t in choices]
    fragments = []
    for gene, transcript in rng.choices(choices, weights, k=round(count * (1 - BACKGROUND))):
        length = sum(b - a for a, b in transcript.exons)
        size = min(length, max(READ, int(rng.gauss(250, SPREAD))))
        blocks = project(transcript, gene.strand, rng.randrange(length - size + 1), size)
        fragments.append(Fragment(gene.contig, gene.strand, blocks, transcript.name))
    nuclear = ["1", "2", "X", "Y"]
    for contig in rng.choices(nuclear, [SIZES[c] for c in nuclear], k=round(count * BACKGROUND)):
        start = rng.randrange(SIZES[contig] - 250)
        fragments.append(Fragment(contig, rng.choice("+-"), ((start, start + 250),), "background"))
    fragments += rng.sample(fragments, round(count * DUPLICATES))
    rng.shuffle(fragments)
    return fragments


def sequence_reads(
    rng: random.Random, genome: dict[str, str], fragments: list[Fragment], library: str, archive: bool = False
) -> list[tuple[str, str, str]]:
    """Read both ends. In a reverse library (dUTP) read 1 is the opposite strand of the RNA."""
    pairs = []
    for number, f in enumerate(fragments):
        text = "".join(genome[f.contig][a:b] for a, b in f.blocks)
        ends = [text[:READ], text.translate(COMPLEMENT)[::-1][:READ]]
        rna_first = f.strand == "+"
        flip = {"reverse": rna_first, "forward": not rna_first, "unstranded": rng.random() < 0.5}[library]
        if flip:
            ends.reverse()
        for index, end in enumerate(ends):
            ends[index] = "".join(rng.choice("ACGT") if rng.random() < ERROR else base for base in end)
        name = f"SIM:1:RNA:1:{1101 + number % 78}:{number % 30000}:{number}"
        pairs.append((f"SRR0000001.{number + 1}" if archive else name, *ends))
    return pairs


def write_annotation(path: Path, genes: list[Gene]) -> None:
    with path.open("w") as out:

        def line(gene: Gene, kind: str, block: Block, more: str = "") -> None:
            notes = (
                f'gene_id "{gene.name}"; gene_name "{gene.name.lower()}"; gene_type "{gene.biotype}";{more}'
            )
            row = [gene.contig, "test", kind, block[0] + 1, block[1], ".", gene.strand, ".", notes]
            out.write("\t".join(map(str, row)) + "\n")

        for gene in genes:
            known = [t for t in gene.transcripts if t.annotated]
            line(gene, "gene", (min(t.exons[0][0] for t in known), max(t.exons[-1][1] for t in known)))
            for t in known:
                line(gene, "transcript", (t.exons[0][0], t.exons[-1][1]), f' transcript_id "{t.name}";')
                for block in t.exons if gene.strand == "+" else reversed(t.exons):
                    line(gene, "exon", block, f' transcript_id "{t.name}";')


def read_blocks(fragment: Fragment) -> list[Block]:
    """Pieces of the forward strand that the two reads of a fragment show; twice what both of them show."""
    size = sum(b - a for a, b in fragment.blocks)
    pieces, before = [], 0
    for a, b in fragment.blocks:
        for first, last in ((0, min(READ, size)), (max(0, size - READ), size)):
            low, high = max(first, before), min(last, before + b - a)
            if low < high:
                pieces.append((a + low - before, a + high - before))
        before += b - a
    return pieces


def write_depth(path: Path, fragments: list[Fragment]) -> None:
    """Reads over every base for each strand of the RNA: contig, strand, start, end, reads."""
    change: Counter[tuple[str, str, int]] = Counter()
    for f in fragments:
        for start, end in read_blocks(f):
            change[f.contig, f.strand, start] += 1
            change[f.contig, f.strand, end] -= 1
    with path.open("w") as out:
        out.write("contig\tstrand\tstart\tend\treads\n")
        depth = 0
        places = sorted(change)
        for (contig, strand, at), (_, _, following) in zip(places, [*places[1:], ("", "", 0)], strict=True):
            depth += change[contig, strand, at]
            if depth:
                out.write(f"{contig}\t{strand}\t{at}\t{following}\t{depth}\n")


def write_truth(
    folder: Path, sample: str, genes: list[Gene], fragments: list[Fragment], paired: bool
) -> None:
    """Fragments and TPM per transcript, reads per junction, and shares of the whole library."""
    counts = Counter(f.transcript for f in fragments)
    molecules = sum(g.molecules for g in genes)
    with (folder / f"{sample}.transcripts.tsv").open("w") as out:
        out.write("transcript\tgene\tannotated\tfragments\ttpm\n")
        for g in genes:
            for t in g.transcripts:
                tpm = 1e6 * g.molecules * t.share / molecules
                out.write(f"{t.name}\t{g.name}\t{int(t.annotated)}\t{counts[t.name]}\t{tpm:.4f}\n")
    known = {(g.contig, *i) for g in genes for t in g.transcripts if t.annotated for i in t.introns()}
    crossing: Counter[tuple[str, int, int]] = Counter()
    for f in fragments:
        done, size = 0, sum(b - a for a, b in f.blocks)
        for left, right in zip(f.blocks, f.blocks[1:], strict=False):
            done += left[1] - left[0]
            # at least 10 bases on both sides of the junction in one read
            if 10 <= done <= READ - 10 or (paired and READ - 10 >= size - done >= 10):
                crossing[f.contig, left[1], right[0]] += 1
    with (folder / f"{sample}.junctions.tsv").open("w") as out:
        out.write("contig\tstart\tend\tannotated\tfragments\n")
        for (contig, start, end), number in sorted(crossing.items()):
            out.write(f"{contig}\t{start + 1}\t{end}\t{int((contig, start, end) in known)}\t{number}\n")
    biotype = {t.name: g.biotype for g in genes for t in g.transcripts}
    ends: Callable[[Fragment], tuple] = lambda f: (f.contig, f.strand, f.blocks[0][0], f.blocks[-1][1])
    total = len(fragments)
    shares = {
        "fragments": total,
        "rrna": sum("rRNA" in biotype.get(f.transcript, "") for f in fragments) / total,
        "mitochondrial": sum(f.contig == "MT" for f in fragments) / total,
        "background": counts["background"] / total,
        "duplicates": 1 - len({ends(f) for f in fragments}) / total,
    }
    (folder / f"{sample}.shares.tsv").write_text("".join(f"{k}\t{v}\n" for k, v in shares.items()))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outdir", type=Path)
    parser.add_argument("--fragments", type=int, default=200_000)
    parser.add_argument("--seed", type=int, default=11)
    args = parser.parse_args()
    rng = random.Random(args.seed)
    args.outdir.mkdir(parents=True, exist_ok=True)

    bases = {name: list(sequence(rng, size)) for name, size in SIZES.items()}
    genes = make_genes(rng, bases)
    genome = {name: "".join(letters) for name, letters in bases.items()}
    write_fasta(args.outdir / "genome.fa", genome)
    genome[DECOY] = decoy()
    write_annotation(args.outdir / "genes.gtf", genes)
    write_profile(args.outdir, annotation="genes.gtf")

    rows = ["sample\treads1\treads2\tnote_treatment\n"]
    for sample, library, count in (
        ("reverse", "reverse", args.fragments),
        ("forward", "forward", args.fragments // 2),
        ("single", "unstranded", args.fragments),
    ):
        # Other samples have other abundances, so that mixed-up columns would be noticed.
        if sample != "reverse":
            for gene in genes:
                gene.molecules *= rng.lognormvariate(0, 0.5) if gene.contig != "MT" else 1
        fragments = draw(rng, genes, count)
        write_truth(args.outdir, sample, genes, fragments, sample != "single")
        if sample != "single":  # which end a single read shows is left to chance
            write_depth(args.outdir / f"{sample}.depth.tsv", fragments)
        left, right = DECOY_INTRON
        fragments += [
            Fragment(DECOY, "+", ((left - n, left), (right, right + 250 - n)), "decoy") for n in range(30, 70)
        ]
        half = len(fragments) // 2 if sample == "reverse" else len(fragments)
        for lane, part in enumerate((fragments[:half], fragments[half:]), start=1):
            if not part:
                continue
            # The second lane has read names as in public archives.
            reads = sequence_reads(rng, genome, part, library, archive=lane == 2)
            prefix = f"{sample}_L{lane}"
            write_pairs(args.outdir / prefix, reads)
            second = f"{prefix}_R2.fastq.gz"
            if sample == "single":
                (args.outdir / second).unlink()
                second = ""
            rows.append(f"{sample}\t{prefix}_R1.fastq.gz\t{second}\t{NOTES[sample]}\n")
    (args.outdir / "samples.tsv").write_text("".join(rows))
    known = sum(t.annotated for g in genes for t in g.transcripts)
    print(f"{len(genes)} genes, {known} annotated transcripts")


if __name__ == "__main__":
    main()
