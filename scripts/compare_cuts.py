#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = ["polars>=2.1,<2.2", "polars-bio==0.38.0", "typer>=0.20"]
# ///
"""Compare where our single reads of DNase-seq begin with an alignment of the same reads that others published.

Every base and strand at which a read begins counts once. The table shows how many of our places the other alignment
has, and how many after moving ours by a few bases towards the end of the read. If our cuts lie at the exact base,
the row 0 is high and the others show what chance and neighbouring cuts give. Names of chromosomes may have `chr` or not.
"""

from pathlib import Path
from typing import Annotated

import polars as pl
import polars_bio as pb
import typer

CHROMOSOMES = [*map(str, range(1, 23)), "X"]

pb.set_progress_bar(False)


def first_bases(reads: pl.LazyFrame) -> pl.DataFrame:
    """Different places from contig, start, end (as in BED) and strand."""
    at = pl.when(pl.col("strand") == "+").then("start").otherwise(pl.col("end") - 1)
    table = reads.select(pl.col("contig").str.strip_prefix("chr"), "strand", at=at.cast(pl.Int64))
    return table.filter(pl.col("contig").is_in(CHROMOSOMES)).unique().collect(engine="streaming")


def from_bed(path: Path) -> pl.DataFrame:
    names = ["contig", "start", "end", "name", "copies", "strand"]
    schema = dict.fromkeys(names, pl.String) | {"start": pl.Int64, "end": pl.Int64}
    return first_bases(pl.scan_csv(path, separator="\t", has_header=False, schema=schema))


def from_bam(path: Path, min_mapq: int) -> pl.DataFrame:
    reads = pb.scan_bam(str(path), use_zero_based=True)
    reads = reads.filter((pl.col("flags") & 0x904 == 0) & (pl.col("mapping_quality") >= min_mapq))
    backwards = pl.col("flags") & 0x10 != 0
    strand = pl.when(backwards).then(pl.lit("-")).otherwise(pl.lit("+"))
    return first_bases(reads.select("start", "end", contig="chrom", strand=strand))


def percent_shared(ours: pl.DataFrame, others: pl.DataFrame, bases: int) -> float:
    step = pl.when(pl.col("strand") == "+").then(bases).otherwise(-bases)
    moved = ours.with_columns(at=pl.col("at") + step)
    return round(100 * len(moved.join(others, on=["contig", "strand", "at"], how="semi")) / len(ours), 2)


def main(
    ours: Annotated[Path, typer.Argument(help="fragments/SAMPLE.bed.gz of single reads")],
    others: Annotated[Path, typer.Argument(help="BAM file of the same reads")],
    min_mapq: Annotated[int, typer.Option(help="leave out reads of the BAM file below this")] = 0,
) -> None:
    a, b = from_bed(ours), from_bam(others, min_mapq)
    typer.echo(
        f"our places    {len(a):,}\nother places  {len(b):,}\nmoved by  percent of ours that they have"
    )
    for bases in range(-5, 6):
        typer.echo(f"{bases:8}  {percent_shared(a, b, bases)}")
    typer.echo(f"percent of theirs that we have: {percent_shared(b, a, 0)}")


if __name__ == "__main__":
    typer.run(main)
