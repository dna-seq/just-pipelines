#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = ["polars>=2.1,<2.2", "typer>=0.20"]
# ///
"""Compare our methylation counts with those that Bismark made from the same reads.

This shows how well two pipelines agree, not which one is right. Bismark's file is the CpG report with both strands
(`*.CpG_report.txt.gz`); its strands are added together here. Names of chromosomes may have `chr` or not.
Unplaced sequences are left out, because references name them in different ways.
"""

from pathlib import Path
from typing import Annotated

import polars as pl
import typer

NAME = pl.col("contig").str.strip_prefix("chr").replace({"M": "MT"})
MAIN = [*map(str, range(1, 23)), "X", "Y"]


def ours(path: Path) -> pl.DataFrame:
    counts = [
        "contig",
        "start",
        "end",
        "code",
        "score",
        "strand",
        "start_2",
        "end_2",
        "color",
        "depth",
        "percent",
    ]
    names = [*counts, "methylated", "unmethylated", "a", "b", "c", "d", "e"]
    table = pl.scan_csv(path, separator="\t", has_header=False, schema=types(names))
    return table.select("contig", "start", "depth", "methylated").collect()


def types(names: list[str]) -> dict[str, type[pl.DataType]]:
    """Every column is named, as polars has changed the names that it gives by itself."""
    whole = {"start", "end", "position", "depth", "methylated", "unmethylated"}
    return {name: pl.Int64 if name in whole else pl.String for name in names}


def bismark(path: Path) -> pl.DataFrame:
    names = ["contig", "position", "strand", "methylated", "unmethylated", "context", "bases"]
    table = pl.scan_csv(path, separator="\t", has_header=False, schema=types(names))
    counted = table.filter(pl.col("methylated") + pl.col("unmethylated") > 0).select(
        contig=NAME,
        # Counted from 1. On the reverse strand it is the position of the G, one base further.
        start=pl.col("position") - 1 - (pl.col("strand") == "-").cast(pl.Int64),
        methylated="methylated",
        depth=pl.col("methylated") + pl.col("unmethylated"),
    )
    return (
        counted.group_by("contig", "start").agg(pl.col("depth").sum(), pl.col("methylated").sum()).collect()
    )


def compare(both: pl.DataFrame, what: str, least: int) -> dict[str, str | int | float]:
    """Levels are in percent. The difference is ours minus Bismark's."""
    here, there = pl.col("depth").fill_null(0), pl.col("depth_other").fill_null(0)
    deep = both.filter(here >= least, there >= least).with_columns(
        a=100 * pl.col("methylated") / pl.col("depth"),
        b=100 * pl.col("methylated_other") / pl.col("depth_other"),
    )
    gap = pl.col("a") - pl.col("b")
    row = deep.select(
        pl.len().alias("cpgs"),
        pl.corr("a", "b").round(4).alias("correlation"),
        pl.col("a").mean().round(2).alias("mean_ours"),
        pl.col("b").mean().round(2).alias("mean_bismark"),
        gap.abs().mean().round(2).alias("mean_difference"),
        (100 * (gap.abs() <= 10).mean()).round(2).alias("percent_within_10_points"),
        (100 * (gap.abs() > 30).mean()).round(3).alias("percent_over_30_points"),
        pl.col("depth").mean().round(2).alias("depth_ours"),
        pl.col("depth_other").mean().round(2).alias("depth_bismark"),
    ).to_dicts()[0]
    only = both.select(
        ours=(here.ge(least) & there.eq(0)).sum(), other=(there.ge(least) & here.eq(0)).sum()
    ).to_dicts()[0]
    return {"cpgs_at": what, **row, "only_ours": only["ours"], "only_bismark": only["other"]}


def main(
    bedmethyl: Annotated[Path, typer.Argument(help="our results/SAMPLE.CpG.bedmethyl.gz")],
    report: Annotated[Path, typer.Argument(help="Bismark's CpG report")],
    out: Annotated[Path, typer.Argument(help="table to write")],
    places: Annotated[
        Path | None, typer.Option(help="also for these CpGs alone: contig and start, a BED file")
    ] = None,
    least: Annotated[int, typer.Option(help="reads that a CpG needs in both")] = 10,
) -> None:
    both = ours(bedmethyl).join(
        bismark(report), on=["contig", "start"], how="full", suffix="_other", coalesce=True
    )
    parts = {
        "autosomes, X and Y": both.filter(pl.col("contig").is_in(MAIN)),
        "mitochondria": both.filter(pl.col("contig") == "MT"),
    }
    if places:
        bed = pl.read_csv(places, separator="\t", has_header=False, schema=types(["contig", "start", "end"]))
        wanted = bed.select(NAME, "start").unique()
        parts[f"{places.stem} ({len(wanted)})"] = both.join(wanted, on=["contig", "start"], how="semi")
    rows = [compare(part, what, least) for what, part in parts.items()]
    table = pl.DataFrame(rows, infer_schema_length=None)
    table.write_csv(out, separator="\t")
    for row in rows:
        typer.echo("\n".join(f"{key:26} {value}" for key, value in row.items()) + "\n")


if __name__ == "__main__":
    typer.run(main)
