#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = ["polars>=2.1,<2.2", "polars-bio==0.38.0", "typer>=0.20"]
# ///
"""Compare where our single reads of DNase-seq begin with an alignment of the same reads that others published.

In the table every base and strand at which a read begins counts once. It shows how many of our places the other alignment
has, and how many after moving ours by a few bases towards the end of the read. If our cuts lie at the exact base,
the row 0 is high and the others show what chance and neighbouring cuts give. Names of chromosomes may have `chr` or not.

The last two lines compare how many reads begin at each base and strand, once with all copies on our side and once
without. The other alignment counts as it is, with the copies that it holds.
"""

from pathlib import Path
from typing import Annotated

import polars as pl
import polars_bio as pb
import typer

CHROMOSOMES = [*map(str, range(1, 23)), "X"]

pb.set_progress_bar(False)


def first_bases(reads: pl.LazyFrame) -> pl.DataFrame:
    """Different places from contig, start, end (as in BED) and strand, and how many reads begin there."""
    copies = pl.col("copies") if "copies" in reads.collect_schema() else pl.lit(1, pl.Int64)
    at = pl.when(pl.col("strand") == "+").then("start").otherwise(pl.col("end") - 1)
    contig = pl.col("contig").str.strip_prefix("chr")
    table = reads.select(contig, "strand", at=at.cast(pl.Int64), reads=copies)
    table = table.filter(pl.col("contig").is_in(CHROMOSOMES)).group_by("contig", "strand", "at")
    return table.agg(pl.col("reads").sum()).collect(engine="streaming")


def from_bed(path: Path) -> pl.DataFrame:
    names = ["contig", "start", "end", "name", "copies", "strand"]
    schema = dict.fromkeys(names, pl.String) | {"start": pl.Int64, "end": pl.Int64, "copies": pl.Int64}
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


def cuts_shared(ours: pl.DataFrame, others: pl.DataFrame) -> tuple[float, float, float]:
    """Percent of our cuts and of theirs that the other side has at the same base and strand; correlation of the counts.

    Where one side has 5 and the other 3, they share 3. The correlation is over all places that either side has.
    """
    both = ours.join(others, on=["contig", "strand", "at"], how="full", coalesce=True, suffix="_others")
    both = both.with_columns(pl.col("reads", "reads_others").fill_null(0))
    shared = both.select(pl.min_horizontal("reads", "reads_others").sum()).item()
    r = both.select(pl.corr("reads", "reads_others")).item()
    percent = [round(100 * shared / side["reads"].sum(), 2) for side in (ours, others)]
    return percent[0], percent[1], round(r, 3)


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
    for name, side in (("all copies", a), ("each once", a.with_columns(reads=pl.lit(1, pl.Int64)))):
        of_ours, of_theirs, r = cuts_shared(side, b)
        typer.echo(
            f"our cuts, {name}: {side['reads'].sum():,} against {b['reads'].sum():,}; "
            f"shared {of_ours} % of ours, {of_theirs} % of theirs; correlation {r}"
        )


if __name__ == "__main__":
    typer.run(main)
