#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = ["polars>=2.1,<2.2", "typer>=0.20"]
# ///
"""Compare our peaks with peaks that others published for the same sample, for example ENCODE.

This shows how well two pipelines agree, not which one is right. Two peaks agree if they share a base. The same after
moving one set by 100 kb shows how much agreement chance alone gives. Names of chromosomes may have `chr` or not.
"""

from pathlib import Path
from typing import Annotated

import polars as pl
import typer

CHROMOSOMES = [*map(str, range(1, 23)), "X"]
SHIFT = 100_000


def peaks(path: Path) -> pl.DataFrame:
    """Peaks on the main chromosomes. Those that touch each other become one."""
    table = pl.read_csv(path, separator="\t", has_header=False, infer_schema=False, comment_prefix="#")
    contig, start, end = table.columns[:3]
    table = table.select(contig=contig, start=pl.col(start).cast(pl.Int64), end=pl.col(end).cast(pl.Int64))
    table = table.with_columns(pl.col("contig").str.strip_prefix("chr"))
    table = table.filter(pl.col("contig").is_in(CHROMOSOMES)).sort("contig", "start")
    before = pl.col("end").cum_max().shift(1).over("contig")
    table = table.with_columns(number=(before.is_null() | (pl.col("start") > before)).cum_sum())
    return table.group_by("number").agg(pl.first("contig"), pl.min("start"), pl.max("end")).drop("number")


def percent_met(one: pl.DataFrame, two: pl.DataFrame) -> float:
    """Percent of the peaks in `one` that share a base with a peak in `two`."""
    last_before = one.with_columns(last=pl.col("end") - 1).sort("last").join_asof(
        two.select("contig", other_start="start", other_end="end").sort("other_start"),
        left_on="last", right_on="other_start", by="contig", check_sortedness=False,
    )  # fmt: skip
    return round(100 * (last_before["other_end"] > last_before["start"]).fill_null(value=False).mean(), 1)


def moved(table: pl.DataFrame) -> pl.DataFrame:
    return table.with_columns(pl.col("start", "end") + SHIFT)


def main(
    ours: Annotated[Path, typer.Argument(help="our peaks: BED or narrowPeak")],
    others: Annotated[Path, typer.Argument(help="the published peaks: BED or narrowPeak")],
) -> None:
    a, b = peaks(ours), peaks(others)
    typer.echo(f"our peaks            {len(a):,}\nother peaks          {len(b):,}")
    typer.echo(f"ours that they have  {percent_met(a, b)} %, by chance {percent_met(moved(a), b)} %")
    typer.echo(f"theirs that we have  {percent_met(b, a)} %, by chance {percent_met(moved(b), a)} %")


if __name__ == "__main__":
    typer.run(main)
