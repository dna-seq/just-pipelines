"""Make a tiny genome with genes whose true starts are known to the base, and reads of CAGE, RAMPAGE and PRO-cap.

What makes it hard: sharp and broad promoters, an intron shortly after a start, a start one base before an exon, two
copies of a gene, a G added at the cap of many reads, PCR copies with random barcodes, adapters in short fragments,
ribosomal RNA, starts at random places, sequencing errors, and reads of a decoy.
"""

import argparse
import random
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from synthetic import COMPLEMENT, DECOY, decoy, sequence, write_fasta, write_pairs, write_profile

ERROR, BACKGROUND, CAP_G, RRNA = 0.002, 0.05, 0.6, 0.03
SIZES = {"1": 200_000, "2": 150_000, "X": 80_000, "Y": 30_000, "MT": 16_600}
COPIES = {4: 5_000, 5: 15_000}  # genes, one per strand, and where on contig Y their second copies lie
# As in the CoPRO libraries of ENCODE: a barcode of the sample before read 1, and what a short fragment runs into.
BARCODE = "ATTGGCC"
UMI = 10  # bases of the random barcode; read without errors, because the pipeline does not correct them
ADAPTERS = ("CTGTCTCTTATACACATCTCCGAGCCCACGAGACATCTCGTATGCC", "GATCGTCGGACTGTAGAACTCTGAACGTGTAGATCTCGGTGGTCG")

Block = tuple[int, int]  # 0-based start and end on the forward strand


@dataclass
class Gene:
    name: str
    contig: str
    strand: str
    exons: list[Block]  # in the order of the genome
    starts: dict[int, float] = field(default_factory=dict)  # position of the first base: share of the RNAs
    weight: float = 1.0
    biotype: str = "protein_coding"
    copies: list[int] = field(default_factory=list)  # distance to the copy on contig Y


@dataclass(frozen=True)
class Rna:
    contig: str
    strand: str
    start: int  # its first base
    exons: tuple[Block, ...]  # without the part before the start; () where nothing is spliced
    gene: Gene | None = None


def reverse(text: str) -> str:
    return text.translate(COMPLEMENT)[::-1]


def make_genes(rng: random.Random, genome: dict[str, list[str]]) -> list[Gene]:
    genes = []
    for contig in ("1", "2", "X"):
        position = 3_000
        while position < SIZES[contig] - 12_000:
            number = len(genes)
            strand = "+-"[number % 2]
            sizes = [rng.randint(180, 350), rng.randint(200, 300), rng.randint(500, 800)]
            if number % 5 == 2:
                sizes[0] = 70  # the first intron lies 40 bases after the start
            if strand == "-":
                sizes.reverse()
            exons = []
            for size in sizes:
                exons.append((position, position + size))
                position += size + rng.randint(300, 900)
            gene = Gene(f"G{number:02d}", contig, strand, exons, weight=rng.lognormvariate(0, 0.8))
            step = 1 if strand == "+" else -1
            first = exons[0][0] if strand == "+" else exons[-1][1] - 1
            if number % 5 == 2:
                gene.starts = {first + 30 * step: 1.0}
            elif number % 2:  # sharp: one base has most of the RNAs
                gene.starts = {first: 0.8, first + step: 0.1, first + 4 * step: 0.1}
            else:  # broad
                gene.starts = {first + n * step: rng.random() for n in rng.sample(range(60), 25)}
            if number % 7 == 3:  # one base before the second exon
                gene.starts[exons[1][0] - 1 if strand == "+" else exons[1][1]] = 0.4
            genes.append(gene)
            position += rng.randint(1_500, 3_000)
    for gene in genes:
        for (_, start), (end, _) in zip(gene.exons, gene.exons[1:], strict=False):
            # Splice signals, and AG at the end of the exon as before the next one, as in many real genes.
            for at, text in (
                ((start, "GT"), (end - 2, "AG")) if gene.strand == "+" else ((start, "CT"), (end - 2, "AC"))
            ):
                genome[gene.contig][at : at + 2] = text
            if gene.strand == "+":
                genome[gene.contig][start - 2 : start] = "AG"
            else:
                genome[gene.contig][end : end + 2] = "CT"
    for number, at in COPIES.items():
        gene = genes[number]
        first, last = gene.exons[0][0] - 300, gene.exons[-1][1] + 300
        genome["Y"][at : at + last - first] = genome[gene.contig][first:last]
        gene.copies, gene.weight = [at - first], 6.0
    genes.append(Gene("RRNA1", "2", "+", [(140_000, 141_800)], {140_000: 1.0}, 0, "rRNA"))
    return genes


def pick(rng: random.Random, genes: list[Gene], count: int) -> list[Rna]:
    """Where RNAs start. Those at random places have no introns."""
    choices = [
        (gene, start, share / sum(gene.starts.values()))
        for gene in genes
        for start, share in gene.starts.items()
    ]
    weights = [gene.weight * share for gene, _, share in choices]
    rnas = []
    ribosomal = genes[-1]
    for gene, start, _ in rng.choices(choices, weights, k=round(count * (1 - BACKGROUND - RRNA))):
        if gene.strand == "+":
            exons = tuple((max(a, start), b) for a, b in gene.exons if b > start)
        else:
            exons = tuple((a, min(b, start + 1)) for a, b in gene.exons if a <= start)
        if start < exons[0][0] or start >= exons[-1][1]:  # it starts in the intron, just before this exon
            exons = (
                ((start, exons[0][1]), *exons[1:])
                if gene.strand == "+"
                else (*exons[:-1], (exons[-1][0], start + 1))
            )
        rnas.append(Rna(gene.contig, gene.strand, start, exons, gene))
    rnas += [Rna("2", "+", ribosomal.exons[0][0], tuple(ribosomal.exons), ribosomal)] * round(count * RRNA)
    # Not in or next to a gene with copies, where such a read would have two places.
    copied = [(g.contig, g.exons[0][0] - 800, g.exons[-1][1] + 800) for g in genes if g.copies]
    everything = round(count * (1 - BACKGROUND)) + round(count * BACKGROUND)
    while len(rnas) < everything:
        contig = rng.choice(["1", "2", "X"])
        start = rng.randrange(1_000, SIZES[contig] - 1_000)
        if not any(contig == c and a <= start < b for c, a, b in copied):
            rnas.append(Rna(contig, rng.choice("+-"), start, ()))
    rng.shuffle(rnas)
    return rnas


def bases(genome: dict[str, str], rna: Rna, size: int, spliced: bool) -> str:
    """The first bases of the RNA, from its start."""
    text = genome[rna.contig]
    if spliced and rna.exons:
        text = "".join(text[a:b] for a, b in rna.exons)
        return text[:size] if rna.strand == "+" else reverse(text[-size:])
    if rna.strand == "+":
        return text[rna.start : rna.start + size]
    return reverse(text[rna.start + 1 - size : rna.start + 1])


def errors(rng: random.Random, read: str) -> str:
    return "".join(rng.choice("ACGT") if base != "N" and rng.random() < ERROR else base for base in read)


def anything(rng: random.Random, size: int) -> str:
    return "".join(rng.choices("ACGT", k=size))


def cage(rng: random.Random, genome: dict[str, str], rna: Rna) -> tuple[list[tuple[str, str]], bool]:
    added = rng.random() < CAP_G
    text = ("G" if added else "") + bases(genome, rna, 50, True)
    return [(text[:50], "")], added


def rampage(rng: random.Random, genome: dict[str, str], rna: Rna) -> tuple[list[tuple[str, str]], bool]:
    """Read 1: six bases of the library, then the RNA. Read 2: a random primer of 15 bases, then the other end."""
    added = rng.random() < CAP_G
    text = ("G" if added else "") + bases(genome, rna, rng.randint(180, 400), True)
    return [(anything(rng, 3) + "GGG" + text[:80], anything(rng, 15) + reverse(text)[:70])], added


def procap(rng: random.Random, genome: dict[str, str], rna: Rna) -> tuple[list[tuple[str, str]], bool]:
    """Read 2 starts with the RNA, read 1 with a barcode and the other end. Short fragments run into the adapters."""
    text = bases(genome, rna, rng.randint(35, 110), False)
    return [
        ((BARCODE + reverse(text) + ADAPTERS[0])[:60], (text + reverse(BARCODE) + ADAPTERS[1])[:53])
    ], False


def procap_umi(rng: random.Random, genome: dict[str, str], rna: Rna) -> tuple[list[tuple[str, str]], bool]:
    """Single reads: a random barcode of ten bases, then the RNA. One to four copies of each molecule."""
    read = anything(rng, UMI) + bases(genome, rna, 60, False)
    return [(read, "")] * rng.choice((1, 1, 2, 4)), False


Library = Callable[[random.Random, dict[str, str], Rna], tuple[list[tuple[str, str]], bool]]
LIBRARIES: dict[str, Library] = {"cage": cage, "rampage": rampage, "procap": procap, "procap_umi": procap_umi}


def seen_at(genome: dict[str, str], rna: Rna, added: bool) -> int:
    """Where the start can be seen: a G too many in front of the RNA is invisible if the genome has a G there."""
    step = 1 if rna.strand == "+" else -1
    before = genome[rna.contig][rna.start - step]
    return rna.start - step if added and before == ("G" if rna.strand == "+" else "C") else rna.start


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outdir", type=Path)
    parser.add_argument("--rnas", type=int, default=60_000)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    rng = random.Random(args.seed)
    args.outdir.mkdir(parents=True, exist_ok=True)

    letters = {name: list(sequence(rng, size)) for name, size in SIZES.items()}
    genes = make_genes(rng, letters)
    genome = {name: "".join(text) for name, text in letters.items()}
    write_fasta(args.outdir / "genome.fa", genome)
    genome[DECOY] = decoy()
    write_profile(args.outdir, annotation="genes.gtf")
    with (args.outdir / "genes.gtf").open("w") as out:
        for gene in genes:
            for distance, contig, name in [
                (0, gene.contig, gene.name),
                *((d, "Y", f"{gene.name}C") for d in gene.copies),
            ]:
                notes = f'gene_id "{name}"; gene_name "{name}"; gene_type "{gene.biotype}";'
                blocks = [("gene", gene.exons[0][0], gene.exons[-1][1])]
                blocks += [("transcript", gene.exons[0][0], gene.exons[-1][1])]
                blocks += [("exon", *exon) for exon in gene.exons]
                for kind, start, end in blocks:
                    more = "" if kind == "gene" else f' transcript_id "{name}.1";'
                    row = [
                        contig,
                        "test",
                        kind,
                        start + distance + 1,
                        end + distance,
                        ".",
                        gene.strand,
                        ".",
                        notes + more,
                    ]
                    out.write("\t".join(map(str, row)) + "\n")

    for sample, library in LIBRARIES.items():
        for gene in genes[:-1]:  # other abundances, so that mixed-up samples would be noticed
            gene.weight *= rng.lognormvariate(0, 0.3)
        truth: Counter[tuple[str, str, str, int]] = Counter()
        pairs = []
        rnas = pick(rng, genes, args.rnas)
        made_of_reads = 0
        exact = UMI if sample == "procap_umi" else 0
        for rna in rnas:
            copies, added = library(rng, genome, rna)
            at = seen_at(genome, rna, added)
            distances = rna.gene.copies if rna.gene else []
            place, strand = "multi" if distances else "unique", "plus" if rna.strand == "+" else "minus"
            truth[place, strand, rna.contig, at] += 1
            for distance in distances:
                truth[place, strand, "Y", at + distance] += 1
            for read1, read2 in copies:
                made_of_reads += 1
                pairs.append(
                    (
                        f"SIM:1:ENDS:1:1101:{len(pairs) % 30000}:{len(pairs)}",
                        read1[:exact] + errors(rng, read1[exact:]),
                        errors(rng, read2),
                    )
                )
        for number in range(200):
            copies, _ = library(rng, genome, Rna(DECOY, rng.choice("+-"), 1_000 + 17 * number, ()))
            pairs += [(f"DECOY:{number}:{n}", *pair) for n, pair in enumerate(copies)]
        rng.shuffle(pairs)
        half = len(pairs) // 2 if sample == "cage" else len(pairs)
        for lane, part in enumerate((pairs[:half], pairs[half:]), start=1):
            if part:
                write_pairs(args.outdir / f"{sample}_L{lane}", part)
                if not part[0][2]:
                    (args.outdir / f"{sample}_L{lane}_R2.fastq.gz").unlink()
        with (args.outdir / f"{sample}.truth.tsv").open("w") as out:
            out.write("place\tstrand\tcontig\tat\trnas\n")
            out.writelines(
                "\t".join(map(str, (*key, number))) + "\n" for key, number in sorted(truth.items())
            )
        summary = {
            "rnas": len(rnas),
            "reads": made_of_reads,
            "rrna": sum(rna.gene is genes[-1] for rna in rnas) / len(rnas),
            "background": BACKGROUND,
        }
        (args.outdir / f"{sample}.summary.tsv").write_text("".join(f"{k}\t{v}\n" for k, v in summary.items()))
    rows = [
        "sample\tassay\ttrim1\tumi\treads1\treads2",
        "cage\tcage\t\t\tcage_L1_R1.fastq.gz\t",
        "cage\tcage\t\t\tcage_L2_R1.fastq.gz\t",
        "rampage\trampage\t\t\trampage_L1_R1.fastq.gz\trampage_L1_R2.fastq.gz",
        "procap\tprocap\t7\t\tprocap_L1_R1.fastq.gz\tprocap_L1_R2.fastq.gz",
        "procap_umi\tprocap\t\tread1-10\tprocap_umi_L1_R1.fastq.gz\t",
    ]
    (args.outdir / "samples.tsv").write_text("\n".join(rows) + "\n")
    print(f"{len(genes)} genes, {sum(len(gene.starts) for gene in genes)} places where they start")


if __name__ == "__main__":
    main()
