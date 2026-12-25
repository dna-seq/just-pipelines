#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = ["polars>=2.1,<2.2", "typer>=0.20"]
# ///
"""Compare counts of 5' ends on every base with those that others published for the same reads, for example ENCODE.

Both files are bedGraph text of one strand and one chromosome, from `bigtools bigwigtobedgraph --chrom NAME`. Names of
chromosomes may have `chr` or not; negative values, as in many minus tracks, count as positive ones.

Prints Pearson's correlation over all bases where one of the two has a count, and the same after moving our
counts by a few bases: only the comparison without a move may be high, or the starts are at the wrong base.
"""

from pathlib import Path
from typing import Annotated

import polars as pl
import typer


def counts(path: Path) -> pl.DataFrame:
    """One line per base with a count."""
    names = {"contig": pl.String, "start": pl.Int64, "end": pl.Int64, "count": pl.Float64}
    table = pl.read_csv(path, separator="\t", has_header=False, schema=names).filter(pl.col("count") != 0)
    return (
        table.with_columns(at=pl.int_ranges("start", "end"))
        .explode("at")
        .select(pl.col("contig").str.strip_prefix("chr"), "at", pl.col("count").abs())
    )


def joined(ours: pl.DataFrame, theirs: pl.DataFrame, move: int = 0) -> pl.DataFrame:
    moved = ours.with_columns(pl.col("at") + move)
    return moved.join(theirs, on=["contig", "at"], how="full", coalesce=True, suffix="_theirs").fill_null(0)


def main(
    ours: Annotated[Path, typer.Argument(help="Our counts")],
    theirs: Annotated[Path, typer.Argument(help="The counts to compare with")],
) -> None:
    one, two = counts(ours), counts(theirs)
    print(f"ours    {one['count'].sum():.0f} ends on {one.height} bases")
    print(f"theirs  {two['count'].sum():.0f} ends on {two.height} bases")
    both = joined(one, two)
    print(f"same count on {(both['count'] == both['count_theirs']).mean():.1%} of all {both.height} bases")
    for move in (0, -1, 1, -2, 2):
        value = joined(one, two, move).select(pl.corr("count", "count_theirs")).item()
        print(f"correlation, ours moved by {move:2d}: {value:.4f}")


if __name__ == "__main__":
    typer.run(main)
