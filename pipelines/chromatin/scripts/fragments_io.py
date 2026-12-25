"""Read fragments and peaks with polars, and find what overlaps with polars-bio."""

from pathlib import Path

import polars as pl
import polars_bio as pb

REGION = ["contig", "start", "end"]
FRAGMENT = [*REGION, "name", "copies", "strand"]
PEAK = [*REGION, "name", "score", "strand", "signal", "p", "q", "summit"]  # broadPeak has no summit
CUT_ASSAYS = ("atac", "dnase")  # what counts is where the DNA was cut, not what lies between two cuts
NUMBERS = {"start": pl.Int64, "end": pl.Int64, "copies": pl.Int64}

pb.set_progress_bar(False)
pb.set_option("datafusion.execution.target_partitions", str(pl.thread_pool_size()))
# polars-bio counts from 1 unless told otherwise. Tables that do not say how they count are refused.
pb.set_option(pb.POLARS_BIO_COORDINATE_SYSTEM_CHECK, True)


def scan(path: Path, columns: list[str]) -> pl.LazyFrame:
    schema = {name: NUMBERS.get(name, pl.String) for name in columns}
    return pl.scan_csv(
        path, separator="\t", has_header=False, schema=schema, quote_char=None, raise_if_empty=False
    )


def scan_fragments(path: Path) -> pl.LazyFrame:
    """Fragments of one sample as scripts/fragments.sh writes them: contig, start, end, copies, strand."""
    return scan(path, FRAGMENT).drop("name")


def read_peaks(path: Path) -> pl.DataFrame:
    return scan(path, PEAK if path.suffix == ".narrowPeak" else PEAK[:-1]).collect()


def read_counts(path: Path) -> dict[str, int]:
    """The NAME<tab>NUMBER table that fragments.sh writes."""
    return {name: int(value) for name, value in (line.split("\t") for line in path.read_text().splitlines())}


def bed(table: pl.LazyFrame | pl.DataFrame) -> pl.LazyFrame:
    """The same table with the note that it counts like BED: from 0, the end is not included."""
    table = table.lazy()
    table.config_meta.set(coordinate_system_zero_based=True)
    return table


def overlap(left: pl.LazyFrame | pl.DataFrame, right: pl.LazyFrame | pl.DataFrame) -> pl.LazyFrame:
    """Every pair of overlapping regions. The columns of the second table get the ending _right."""
    return pb.overlap(bed(left), bed(right), cols1=REGION, cols2=REGION, suffixes=("", "_right"))


def join(tables: list[pl.DataFrame]) -> pl.DataFrame:
    """Union of regions: whatever overlaps becomes one. Regions that only touch stay apart."""
    regions = pl.concat([table.select(REGION) for table in tables])
    return pb.merge(bed(regions), cols=REGION).select(REGION).sort(REGION).collect()


def dna(fragments: pl.LazyFrame, length: int) -> pl.LazyFrame:
    """The DNA behind the reads: single reads are made as long as the average fragment."""
    strand = pl.col("strand")
    return fragments.with_columns(
        start=pl.when(strand == "-").then((pl.col("end") - length).clip(0)).otherwise("start"),
        end=pl.when(strand == "+").then(pl.col("start") + length).otherwise("end"),
    )


def cuts(fragments: pl.LazyFrame) -> pl.LazyFrame:
    """Where the DNA was cut: both ends of a pair, the first base of a single read."""
    first = fragments.filter(pl.col("strand") != "-").select("contig", "copies", at="start")
    last = fragments.filter(pl.col("strand") != "+").select("contig", "copies", at=pl.col("end") - 1)
    return pl.concat([first, last])


def hits(fragments: pl.LazyFrame, regions: pl.DataFrame, length: int, by_cut: bool) -> pl.LazyFrame:
    """Pairs of a fragment (its number is in the column `fragment`) and a region that it counts for.

    by_cut: at least one end must lie in the region. A long fragment that only spans an open region
    says nothing about it. Otherwise any overlap counts.
    """
    pairs = overlap(dna(fragments.with_row_index("fragment"), length), regions)
    if not by_cut:
        return pairs
    inside = [
        (pl.col("strand") != other) & at.is_between("start_right", "end_right", closed="left")
        for other, at in (("-", pl.col("start")), ("+", pl.col("end") - 1))
    ]
    return pairs.filter(inside[0] | inside[1])
