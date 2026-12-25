"""Compare an eCLIP sample with its size-matched input, window by window. A table for people, not a signal track.

input_ratio.py SAMPLE_TSV_GZ INPUT_TSV_GZ WINDOW OUT_TSV_GZ

The first two files are coverage/NAME.tsv.gz from ends_tracks.sh. Only reads with one place in the genome count. Every
window where one of the two has a count gets a line, on each strand:

    log2_ratio = log2( (ip_count + 1) / ip_total / ((input_count + 1) / input_total) )

The totals are the sums of the counts of reads with one place over all chromosomes and both strands.
"""

import sys
from pathlib import Path

import polars as pl

SCHEMA = {"track": pl.String, "contig": pl.String, "at": pl.Int64, "end": pl.Int64, "count": pl.Int64}


def windows(path: Path, size: int, name: str) -> pl.DataFrame:
    """Sums of the counts of reads with one place."""
    strand = pl.col("track").str.extract(r"\.unique\.(plus|minus)\.bw$")
    return (
        pl.scan_csv(path, separator="\t", has_header=False, schema=SCHEMA)
        .with_columns(strand=strand, start=pl.col("at") // size * size)
        .filter(pl.col("strand").is_not_null())
        .group_by("contig", "start", "strand")
        .agg(pl.col("count").sum().alias(name))
        .collect()
    )


def compare(sample: pl.DataFrame, control: pl.DataFrame, size: int) -> pl.DataFrame:
    keys = ["contig", "start", "strand"]
    totals = max(sample["ip_count"].sum(), 1), max(control["input_count"].sum(), 1)
    ratio = (pl.col("ip_count") + 1) / totals[0] / ((pl.col("input_count") + 1) / totals[1])
    return (
        sample.join(control, on=keys, how="full", coalesce=True)
        .with_columns(pl.col("ip_count", "input_count").fill_null(0))
        .select(
            "contig", "start", (pl.col("start") + size).alias("end"), "strand", "ip_count", "input_count",
            log2_ratio=ratio.log(2).round(3),
        )
        .sort(keys)
    )  # fmt: skip


def main() -> None:
    sample, control, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4])
    size = int(sys.argv[3])
    if size < 1:
        sys.exit("ratio_window must be at least 1")
    table = compare(windows(sample, size, "ip_count"), windows(control, size, "input_count"), size)
    table.write_csv(out, separator="\t", compression="gzip")
    print(f"{table.height} windows of {size} bases with a count in {sample.name} or {control.name}")


if __name__ == "__main__":
    main()
