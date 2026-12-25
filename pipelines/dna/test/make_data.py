"""Make a tiny genome with known variants, to test the whole pipeline in minutes.

Two autosomes, X, Y and a circular mitochondrial genome. Reads are drawn from two haplotypes and
from a circle, so reads cross the point where the mitochondrial reference is cut.
"""

import argparse
import random
from pathlib import Path

from synthetic import (
    DECOY,
    Variant,
    apply,
    decoy,
    deletion,
    reads,
    sequence,
    snv,
    write_fasta,
    write_pairs,
    write_profile,
    write_single,
)

MITO_DEPTH = 3000


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outdir", type=Path)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    rng = random.Random(args.seed)
    args.outdir.mkdir(parents=True, exist_ok=True)

    sizes = {"1": 400_000, "2": 300_000, "X": 200_000, "Y": 100_000, "MT": 16_600}
    genome = {name: sequence(rng, size) for name, size in sizes.items()}
    write_fasta(args.outdir / "genome.fa", genome)

    truth: list[Variant] = []
    for name in ("1", "2"):
        for position in range(5_000, sizes[name] - 5_000, 5_000):
            truth.append(snv(rng, name, genome[name], position, rng.choice((0.5, 1.0))))
        truth.append(deletion(name, genome[name], 52_500, 7, 0.5))
        truth.append(deletion(name, genome[name], 102_500, 1_200, 0.5))
    truth += [
        snv(rng, c, genome[c], p, 1.0) for c in ("X", "Y") for p in range(5_000, sizes[c] - 5_000, 10_000)
    ]
    # Mitochondria: next to the cut, at both borders between the two copies, and at low fractions.
    mito = [(3, 1.0), (16_597, 1.0), (75, 0.30), (4_150, 1.0), (4_151, 0.5), (12_450, 1.0), (12_452, 0.2)]
    mito += [(7_000, 0.03), (9_000, 0.10), (14_000, 0.60)]
    truth += [snv(rng, "MT", genome["MT"], p, f) for p, f in mito]
    truth.append(deletion("MT", genome["MT"], 8_300, 9, 0.4))

    pairs: list[tuple[str, str, str]] = []
    for name in ("1", "2"):
        for copy in (0, 1):
            here = [v for v in truth if v.contig == name and (v.fraction == 1.0 or copy == 0)]
            pairs += reads(rng, apply(genome[name], here), False, 17.5, f"{name}{copy}")
    for name in ("X", "Y"):  # one copy each
        pairs += reads(rng, apply(genome[name], [v for v in truth if v.contig == name]), False, 17.5, name)
    molecules = 100
    for number in range(molecules):
        here = [v for v in truth if v.contig == "MT" and number < v.fraction * molecules]
        pairs += reads(rng, apply(genome["MT"], here), True, MITO_DEPTH / molecules, f"M{number}")
    duplicates = [(f"{n}9", a, b) for n, a, b in rng.sample(pairs, len(pairs) // 20)]
    pairs += duplicates
    rng.shuffle(pairs)
    pairs += reads(random.Random(args.seed), decoy(), False, 35, DECOY)

    half = len(pairs) // 2
    write_pairs(args.outdir / "L1", pairs[:half])
    # The second lane has read names as in public archives, which some tools do not accept.
    renamed = [(f"SRR0000001.{number}", a, b) for number, (_, a, b) in enumerate(pairs[half:], start=1)]
    write_pairs(args.outdir / "L2", renamed)

    # The same molecules once more as single reads, as an archive that merged the mates gives them: all first mates, then all
    # second mates, with new names.
    for lane, some in (("S1", pairs[:half]), ("S2", pairs[half:])):
        ends = [mate for index in (1, 2) for mate in (pair[index] for pair in some)]
        write_single(args.outdir / lane, [(f"{lane}000001.{n}", end) for n, end in enumerate(ends, start=1)])

    rows = [f"{v.contig}\t{v.position}\t{v.ref}\t{v.alt}\t{v.fraction}\n" for v in truth]
    (args.outdir / "truth.tsv").write_text("contig\tposition\tref\talt\tfraction\n" + "".join(rows))
    write_profile(args.outdir)
    sheet = "sample\tsex\treads1\treads2\n"
    (args.outdir / "two_lanes.tsv").write_text(
        sheet
        + "twolanes\t\tL1_R1.fastq.gz\tL1_R2.fastq.gz\ntwolanes\t\tL2_R1.fastq.gz\tL2_R2.fastq.gz\n"
        + "single\t\tS1.fastq.gz\t\nsingle\t\tS2.fastq.gz\t\n"
    )
    print(f"{len(pairs)} read pairs, {len(duplicates)} duplicates, {len(truth)} variants")


if __name__ == "__main__":
    main()
