"""Quality of one sample from its fragments, before any peak is called. Writes one JSON file.

library complexity   ENCODE's NRF, PBC1 and PBC2
fragment sizes       pairs only
TSS enrichment       how much more signal there is at gene starts than 2 kb away
strand correlation   NSC, RSC and the fragment length, from the distance between the two strands
"""

import argparse
import json
from itertools import pairwise
from pathlib import Path
from statistics import fmean, median

import polars as pl
from fragments_io import CUT_ASSAYS, cuts, dna, overlap, read_counts, scan_fragments

FLANK = 2000  # bases on each side of a gene start
SMOOTH = 100
LONGEST = 600  # longest distance between the strands that is looked at
ENOUGH = 15_000_000  # reads used for the strand correlation, and at most one per 20 bases of the genome
TYPICAL = 200  # fragment length if the data do not show it


def complexity(copies: pl.Series) -> dict[str, float | None]:
    """NRF: different / all. PBC1: seen once / different. PBC2: seen once / seen twice."""
    different, once, twice = len(copies), (copies == 1).sum(), (copies == 2).sum()
    return {
        "nrf": different / copies.sum() if different else None,
        "pbc1": once / different if different else None,
        "pbc2": once / twice if twice else None,
    }


def fragment_sizes(sizes: pl.Series) -> dict:
    if sizes.is_empty():
        return {}
    number = dict(sizes.value_counts().iter_rows())
    return {
        "median": int(sizes.median()),
        "below_100": (sizes < 100).mean(),  # between nucleosomes
        "from_180_to_247": sizes.is_between(180, 247).mean(),  # around one nucleosome
        "histogram": [number.get(size, 0) for size in range(1000)],
    }


def gene_starts(gtf: Path) -> pl.DataFrame:
    """First base (from 0) and direction of every gene; of protein-coding genes if the file says which they are."""
    columns = ["contig", "source", "feature", "start", "end", "score", "strand", "frame", "attributes"]
    options = {"separator": "\t", "has_header": False, "comment_prefix": "#", "quote_char": None}
    genes = (
        pl.scan_csv(gtf, schema=dict.fromkeys(columns, pl.String), raise_if_empty=False, **options)
        .filter(pl.col("feature") == "gene")
        .select(
            "contig",
            at=pl.when(pl.col("strand") == "-").then("end").otherwise("start").cast(pl.Int64) - 1,
            direction=pl.when(pl.col("strand") == "-").then(-1).otherwise(1),
            coding=pl.col("attributes").str.contains('gene_(bio)?type "protein_coding"'),
        )
        .collect()
    )
    return genes.filter(pl.col("coding") | ~pl.col("coding").any()).drop("coding").unique()


def pairs_per_distance(left: pl.LazyFrame, right: pl.LazyFrame, distance: pl.Expr) -> dict[int, int]:
    """Number of overlapping pairs for each value of `distance`."""
    pairs = overlap(left, right).group_by(distance.alias("distance")).len()
    return dict(pairs.collect(engine="streaming").iter_rows())


def tss_enrichment(points: pl.LazyFrame, starts: pl.DataFrame) -> dict:
    """Average signal around gene starts, divided by that of the outermost 100 bases on both sides."""
    around = starts.with_columns(start=(pl.col("at") - FLANK).clip(0), end=pl.col("at") + FLANK + 1)
    found = pairs_per_distance(
        points.with_columns(start="at", end=pl.col("at") + 1),
        around,
        (pl.col("at") - pl.col("at_right")) * pl.col("direction_right"),
    )
    profile = [found.get(distance, 0) for distance in range(-FLANK, FLANK + 1)]
    background = (sum(profile[:100]) + sum(profile[-100:])) / 200
    if not background:
        return {"score": None, "profile": {}}
    smooth = {  # by the middle of the window
        first - FLANK + SMOOTH // 2: sum(profile[first : first + SMOOTH]) / SMOOTH / background
        for first in range(len(profile) - SMOOTH + 1)
    }
    return {
        "score": max(smooth.values()),
        "profile": {distance: round(value, 3) for distance, value in smooth.items() if distance % 20 == 0},
    }


def strand_correlation(fragments: pl.DataFrame, genome_size: int, read_length: int) -> dict:
    """Pearson correlation of the first bases on both strands, for every distance between them.

    Of a pair only one end is used, alternately the left and the right one, as if it were a single
    read. Otherwise the two ends of each pair would only show their own distance.
    """
    step = max(1, len(fragments) // min(ENOUGH, max(1, genome_size // 20)))
    number = pl.int_range(pl.len()).over("contig")
    left = pl.when(pl.col("strand") == ".").then(number % 2 == 1).otherwise(pl.col("strand") == "+")
    used = fragments.lazy().with_columns(left=left).filter(number // 2 % step == 0)
    plus = used.filter("left").select("contig", at="start").unique().collect()
    minus = used.filter(~pl.col("left")).select("contig", at=pl.col("end") - 1).unique().collect()
    share = [len(positions) / genome_size for positions in (plus, minus)]
    if not all(share):
        return {"fragment_length": TYPICAL, "nsc": None, "rsc": None, "profile": {}}
    found = pairs_per_distance(
        plus.lazy().with_columns(start="at", end=pl.col("at") + LONGEST + 1),
        minus.lazy().with_columns(start="at", end=pl.col("at") + 1),
        pl.col("at_right") - pl.col("at"),
    )
    spread = (share[0] * (1 - share[0]) * share[1] * (1 - share[1])) ** 0.5
    raw = [(found.get(d, 0) / genome_size - share[0] * share[1]) / spread for d in range(LONGEST + 1)]
    correlation = [fmean(raw[min(max(d + i, 0), LONGEST)] for i in range(-5, 6)) for d in range(LONGEST + 1)]
    # Repeats make a second, false peak at the read length.
    allowed = [d for d in range(50, LONGEST + 1) if abs(d - read_length) > 10]
    best = max(allowed, key=correlation.__getitem__)
    values = [correlation[d] for d in allowed]
    noise = max(abs(b - a) for a, b in pairwise(values))
    if correlation[best] - median(values) < 3 * noise:  # no clear peak, as in most controls
        best = TYPICAL - 1
    top, lowest, at_read_length = correlation[best], min(correlation), correlation[min(read_length, LONGEST)]
    return {
        "fragment_length": best + 1,
        "nsc": top / lowest if lowest > 0 else None,
        "rsc": (top - lowest) / (at_read_length - lowest) if at_read_length > lowest else None,
        "profile": {d: round(correlation[d], 6) for d in range(0, LONGEST + 1, 5)},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("sample")
    parser.add_argument("assay")
    parser.add_argument("fragments", type=Path)
    parser.add_argument("counts", type=Path)
    parser.add_argument("genes", type=Path, help="GTF, may be empty")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    counts = read_counts(args.counts)
    fragments = scan_fragments(args.fragments).collect()
    result: dict = {"sample": args.sample, "assay": args.assay} | counts | complexity(fragments["copies"])
    strands = strand_correlation(fragments, counts["effective_genome_size"], counts["read_length"])
    if counts["paired"]:
        result["sizes"] = fragment_sizes(fragments["end"] - fragments["start"])
        strands["fragment_length"] = result["sizes"].get("median", TYPICAL)
    result["strands"] = strands

    if args.assay in CUT_ASSAYS:
        points = cuts(fragments.lazy())
    else:
        middle = (pl.col("start") + pl.col("end")) // 2
        points = dna(fragments.lazy(), strands["fragment_length"]).select("contig", at=middle)
    result["tss"] = tss_enrichment(points, gene_starts(args.genes))
    args.output.write_text(json.dumps(result) + "\n")
    shown = {key: value for key, value in result.items() if not isinstance(value, dict)}
    print(json.dumps(shown | {"fragment_length": strands["fragment_length"], "tss": result["tss"]["score"]}))


if __name__ == "__main__":
    main()
