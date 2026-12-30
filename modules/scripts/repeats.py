"""Repeats whose length long reads can measure, from those that pytrf finds in a genome.

    repeats.py PYTRF_BED NUCLEAR_BED > repeats.bed

Two kinds are left out:
- Runs of a single base. pytrf calls them AA, CC, GG or TT when its search for single bases is switched off. Long reads do not
  measure their length well.
- Repeats in a crowd: CROWD or more of the same unit within 5,000 bases to either side, itself included. These are pieces of one
  satellite array, in humans mostly of GGAAT near the centromeres. A read fits at many places there, so the length of one piece
  says little, and STRdust can need over a minute for each.
"""

import sys

import polars as pl

CROWD = 8  # the 56 repeats of STRchive that are on our human list have 3 at most, the slow satellite of chromosome 20 has 15 or more
AROUND = 5000


def same_unit(unit: str) -> str:
    """One name for a unit from any first base and from either strand: GGAAT, GAATG and ATTCC are the same."""
    other = unit.translate(str.maketrans("ACGT", "TGCA"))[::-1]
    return min(u[i:] + u[:i] for u in (unit, other) for i in range(len(u)))


def measurable(repeats: pl.DataFrame, contigs: list[str]) -> pl.DataFrame:
    names = {unit: same_unit(unit) for unit in repeats["unit"].unique()}
    table = (
        repeats.with_row_index("row")
        .filter(pl.col("contig").is_in(contigs), ~pl.col("unit").is_in(["AA", "CC", "GG", "TT"]))
        .with_columns(same=pl.col("unit").replace_strict(names, return_dtype=pl.String))
        .sort("start")
    )
    near = table.rolling(
        "start", period=f"{2 * AROUND}i", offset=f"-{AROUND}i", closed="both", group_by=["contig", "same"]
    ).agg(near=pl.len())
    near = near.unique(["contig", "same", "start"])
    kept = table.join(near, on=["contig", "same", "start"]).filter(pl.col("near") < CROWD)
    return kept.sort("row").select("contig", "start", "end", "unit")


def main() -> None:
    found, nuclear = sys.argv[1:]
    table = pl.read_csv(
        found, separator="\t", has_header=False, infer_schema=False
    )  # three more columns follow
    contig, start, end, unit = table.get_columns()[:4]
    repeats = pl.DataFrame(
        {"contig": contig, "start": start.cast(pl.Int64), "end": end.cast(pl.Int64), "unit": unit}
    )
    with open(nuclear) as stream:
        contigs = [line.split()[0] for line in stream]
    kept = measurable(repeats, contigs)
    kept.write_csv(sys.stdout.buffer, separator="\t", include_header=False)
    print(f"{kept.height} of {repeats.height} repeats", file=sys.stderr)


if __name__ == "__main__":
    main()
