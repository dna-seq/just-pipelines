"""Make a tiny genome with a known methylation level at every CpG, and converted reads from it.

What the reads contain, besides the levels:
- cytosines outside CpGs, converted at 99.5 % (TAPS: 0.3 % converted by mistake)
- filled-in fragment ends, which never carry methylation: the bias at the start of read 2
- some molecules that escaped the conversion, PCR duplicates, and both strands of the same fragment
- C>T variants at CpGs on either strand, in one or both copies of the genome
- spike-ins: lambda without methylation, pUC19 with full methylation at CpGs
- RRBS: fragments between MspI sites (C^CGG), of which the last two bases are filled in
"""

import argparse
import random
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path

from synthetic import COMPLEMENT, DECOY, ERROR, decoy, sequence, write_fasta, write_pairs, write_profile

LENGTH = 100
ADAPTERS = (
    "AGATCGGAAGAGCACACGTCTGAACTCCAGTCACACGTACGTATCTCGTATGCCGTCTTCTGCTTG",
    "AGATCGGAAGAGCGTCGTGTAGGGAAAGAGTGTACGTACGTGTAGATCTCGGTGGTCGCCGTATCATT",
)
LEVELS = (0.0, 0.5, 1.0, 0.2, 0.8, 0.0, 1.0, 0.35)
SIZES = {"1": 300_000, "2": 200_000, "X": 40_000, "Y": 40_000, "MT": 16_600, "lambda": 20_000, "pUC19": 2_686}
NUCLEAR = ("1", "2", "X", "Y")

Pair = tuple[str, str, str]


@dataclass(frozen=True)
class Chemistry:
    methylated: float  # how often a methylated cytosine is read as T
    unmethylated: float
    escaped: float = 0.0  # molecules that the conversion did not touch


BISULFITE = Chemistry(0.0, 0.995, escaped=0.01)
TAPS = Chemistry(0.97, 0.003)


@dataclass(frozen=True)
class Copy:
    """One copy of a sequence, with the methylation level of its CpGs."""

    bases: str
    levels: dict[int, float]

    def strand(
        self, rng: random.Random, start: int, end: int, bottom: bool, filled: int, chemistry: Chemistry
    ) -> str:
        """One strand of a fragment after conversion, 5' to 3'. The last `filled` bases are new, unmethylated."""
        target, product = ("G", "A") if bottom else ("C", "T")
        escaped = rng.random() < chemistry.escaped
        out = list(self.bases[start:end])
        for index, base in enumerate(out):
            if base != target or escaped:
                continue
            at = start + index
            cpg = at - 1 if bottom else at
            new = index < filled if bottom else at >= end - filled
            level = self.levels.get(cpg, 0.0) if self.bases[cpg : cpg + 2] == "CG" and not new else 0.0
            methylated = rng.random() < level
            if rng.random() < (chemistry.methylated if methylated else chemistry.unmethylated):
                out[index] = product
        text = "".join(out)
        return text.translate(COMPLEMENT)[::-1] if bottom else text


def read_ends(rng: random.Random, name: str, strand: str) -> Pair:
    ends = []
    for text, adapter in zip((strand, strand.translate(COMPLEMENT)[::-1]), ADAPTERS, strict=True):
        read = list((text + adapter)[:LENGTH])
        for index in range(len(read)):
            if rng.random() < ERROR:
                read[index] = rng.choice("ACGT")
        ends.append("".join(read))
    return name, ends[0], ends[1]


def shotgun(rng: random.Random, name: str, copy: Copy, depth: float, chemistry: Chemistry) -> list[Pair]:
    """Random fragments. From every fifth one both strands are sequenced: these are not duplicates."""
    pairs: list[Pair] = []
    wanted = int(depth * len(copy.bases) / (2 * LENGTH))
    while len(pairs) < wanted:
        size = min(max(50, int(rng.gauss(230, 60))), len(copy.bases) - 4)
        start = rng.randrange(1, len(copy.bases) - size - 1)
        filled = rng.randrange(12)
        for bottom in rng.choice(((True,), (False,), (True,), (False,), (True, False))):
            strand = copy.strand(rng, start, start + size, bottom, filled, chemistry)
            pairs.append(read_ends(rng, read_name(name, len(pairs)), strand))
    return pairs


def digest(rng: random.Random, name: str, copy: Copy, molecules: int) -> list[Pair]:
    """MspI fragments of 40 to 300 bases, each many times."""
    pairs: list[Pair] = []
    sites = [i for i in range(1, len(copy.bases) - 4) if copy.bases[i : i + 4] == "CCGG"]
    for site, following in pairwise(sites):
        start, end = site + 1, following + 3
        if 40 <= end - start <= 300:
            for number in range(2 * molecules):
                strand = copy.strand(rng, start, end, number % 2 == 0, 2, BISULFITE)
                pairs.append(read_ends(rng, read_name(name, len(pairs)), strand))
    return pairs


def read_name(name: str, number: int) -> str:
    return f"SIM:1:{name}:1:{1101 + number % 78}:{number % 30000}:{number}"


def with_duplicates(rng: random.Random, pairs: list[Pair], fraction: float) -> list[Pair]:
    copies = rng.sample(pairs, int(len(pairs) * fraction / (1 - fraction)))
    pairs = pairs + [(f"{name}9", one, two) for name, one, two in copies]
    rng.shuffle(pairs)
    return pairs


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outdir", type=Path)
    parser.add_argument("--seed", type=int, default=11)
    args = parser.parse_args()
    rng = random.Random(args.seed)
    args.outdir.mkdir(parents=True, exist_ok=True)

    genome = {name: sequence(rng, size) for name, size in SIZES.items()}
    write_fasta(args.outdir / "genome.fa", genome)
    write_profile(args.outdir)

    copies: dict[str, list[Copy]] = {}
    truth = ["contig\tposition\tlevel\tvariant\n"]
    for contig, bases in genome.items():
        sites = [i for i in range(len(bases) - 1) if bases[i : i + 2] == "CG"]
        levels, one, two = {}, list(bases), list(bases)
        for number, site in enumerate(sites):
            if contig in NUCLEAR:
                levels[site] = LEVELS[number // 50 % len(LEVELS)]
            else:
                levels[site] = 1.0 if contig == "pUC19" else 0.0
            variant = "-"
            if contig in NUCLEAR and number % 40 == 20:
                offset, base = rng.choice(((0, "T"), (1, "A")))
                variant = rng.choice(("one", "both"))
                one[site + offset] = base
                if variant == "both":
                    two[site + offset] = base
            truth.append(f"{contig}\t{site}\t{levels[site]}\t{variant}\n")
        copies[contig] = [Copy("".join(one), levels), Copy("".join(two), levels)]
    (args.outdir / "truth.tsv").write_text("".join(truth))

    def library(depth: float, chemistry: Chemistry) -> list[Pair]:
        pairs = []
        for contig, both in copies.items():
            factor = {"MT": 3, "pUC19": 5}.get(contig, 1)
            for index, copy in enumerate(both):
                pairs += shotgun(rng, f"{contig}{index}", copy, factor * depth / 2, chemistry)
        virus = decoy()
        levels = {i: 1.0 for i in range(len(virus) - 1) if virus[i : i + 2] == "CG"}
        pairs += shotgun(rng, DECOY, Copy(virus, levels), depth, chemistry)
        return pairs

    rows = ["sample\tlibrary\treads1\treads2\n"]
    pairs = with_duplicates(rng, library(36, BISULFITE), 0.10)
    half = len(pairs) // 2
    write_pairs(args.outdir / "wgbs_L1", pairs[:half])
    # The second lane has read names as in public archives, which some tools do not accept.
    renamed = [(f"SRR0000001.{number}", a, b) for number, (_, a, b) in enumerate(pairs[half:], start=1)]
    write_pairs(args.outdir / "wgbs_L2", renamed)
    rows += [f"wgbs\t\twgbs_L{lane}_R1.fastq.gz\twgbs_L{lane}_R2.fastq.gz\n" for lane in (1, 2)]

    write_pairs(args.outdir / "single", with_duplicates(rng, library(50, BISULFITE), 0.05))
    rows.append("single\temseq\tsingle_R1.fastq.gz\t\n")

    write_pairs(args.outdir / "taps", with_duplicates(rng, library(30, TAPS), 0.05))
    rows.append("taps\ttaps\ttaps_R1.fastq.gz\ttaps_R2.fastq.gz\n")

    for sample in ("rrbs", "rrbs_single"):
        fragments = [
            pair
            for contig in NUCLEAR
            for index, copy in enumerate(copies[contig])
            for pair in digest(rng, f"{contig}{index}", copy, 12)
        ]
        rng.shuffle(fragments)
        write_pairs(args.outdir / sample, fragments)
    rows.append("rrbs\trrbs\trrbs_R1.fastq.gz\trrbs_R2.fastq.gz\n")
    rows.append("rrbs_single\trrbs\trrbs_single_R1.fastq.gz\t\n")
    (args.outdir / "samples.tsv").write_text("".join(rows))


if __name__ == "__main__":
    main()
