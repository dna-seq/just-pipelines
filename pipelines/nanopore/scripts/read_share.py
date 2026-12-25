"""Decide which share of the reads the caller of small variants gets, from the depth of the sample.

DeepVariant leaves true variants of nanopore reads without a call when the depth is high. The depth is that of the
chromosomes that hold the middle one of all bases, if the chromosomes are sorted by their depth. In a whole genome
this is the depth of a usual autosome. Crowded repeats on small contigs do not change it, and it is also right if the
reads cover only some of the chromosomes.
"""

import argparse
from pathlib import Path


def typical_depth(summary: str, chromosomes: set[str]) -> float:
    """Depth from the summary of mosdepth, for these chromosomes only."""
    rows = [line.split("\t") for line in summary.splitlines()[1:]]
    found = sorted((float(row[3]), int(row[2])) for row in rows if row[0] in chromosomes)
    half = sum(bases for _, bases in found) / 2
    seen = 0
    for depth, bases in found:
        seen += bases
        if seen >= half:
            return depth
    return 0.0


def share_of_reads(depth: float, limit: float) -> float:
    """1 if the depth is within the limit, or if there is none (0)."""
    return round(limit / depth, 4) if 0 < limit < depth else 1.0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("summary", type=Path, help="depth per chromosome (mosdepth)")
    parser.add_argument("chromosomes", type=Path, help="nuclear.bed of the reference")
    parser.add_argument("limit", type=float, help="highest depth for the caller, 0 for no limit")
    parser.add_argument("output", type=Path, help="table with the depth, the limit and the share")
    args = parser.parse_args()
    chromosomes = {line.split("\t")[0] for line in args.chromosomes.read_text().splitlines()}
    depth = typical_depth(args.summary.read_text(), chromosomes)
    share = share_of_reads(depth, args.limit)
    args.output.write_text(f"depth\tlimit\tshare\n{depth:.2f}\t{args.limit:g}\t{share:g}\n")
    limit = f"the limit is {args.limit:g}" if args.limit else "no limit is set"
    print(f"Depth {depth:.1f}, {limit}: small variants are called from {share:.2%} of the reads")


if __name__ == "__main__":
    main()
