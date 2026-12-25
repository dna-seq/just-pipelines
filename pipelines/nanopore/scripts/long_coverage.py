"""Copy numbers from the depth in windows, relative to the median of the autosomes.

Every window gets 2 x depth / autosomal median. A segment is a run of at least five windows whose
copy number, smoothed over five windows and rounded, differs from what is usual on its chromosome.
So it shows gains and losses from about 50 kb on; the structural variants cover the smaller ones.
Windows that are mostly unknown sequence (N) are left out, and so are mitochondria and decoys. There is no correction for GC content:
long reads are made without PCR and depend little on it.
"""

import argparse
import tomllib
from pathlib import Path

import polars as pl
from fasta import read_fasta

SMOOTH = 5  # windows
SHORTEST = 5  # windows of a segment
KNOWN = 0.5  # share of a window that must be known sequence


def known_share(windows: pl.DataFrame, fasta: Path) -> pl.DataFrame:
    """Add the share of each window that is known sequence, not N."""
    parts = {name: part for (name,), part in windows.partition_by("chrom", as_dict=True).items()}
    done = []
    with fasta.open() as stream:
        for name, sequence in read_fasta(stream):
            if name in parts:
                places = parts[name].select("start", "end").iter_rows()
                unknown = [sequence.count("N", s, e) + sequence.count("n", s, e) for s, e in places]
                done.append(parts[name].with_columns(unknown=pl.Series(unknown, dtype=pl.Int64)))
    size = pl.col("end") - pl.col("start")
    return pl.concat(done).select("chrom", "start", "end", "depth", known=1 - pl.col("unknown") / size)


def copy_numbers(windows: pl.DataFrame, autosomes: str) -> tuple[float, pl.DataFrame]:
    """Median depth of the autosomes, and the copy number of every window."""
    windows = windows.filter(pl.col("known") >= KNOWN).with_columns(depth=pl.col("depth") / pl.col("known"))
    typical = windows.filter(pl.col("chrom").str.contains(autosomes))["depth"].median() or 0.0
    copies = 2 * pl.col("depth") / typical if typical else pl.lit(0.0)
    return typical, windows.select("chrom", "start", "end", "depth", copies=copies)


def segments(windows: pl.DataFrame) -> pl.DataFrame:
    """Runs of windows with another copy number than usual on their chromosome."""
    smooth = pl.col("copies").rolling_median(SMOOTH, center=True, min_samples=1)
    levels = windows.with_columns(
        level=smooth.over("chrom").round().cast(pl.Int64),
        usual=pl.col("copies").median().over("chrom").round().cast(pl.Int64),
    )
    return (
        levels.group_by("chrom", pl.struct("chrom", "level").rle_id().alias("run"), maintain_order=True)
        .agg(
            pl.col("start").first(),
            pl.col("end").last(),
            pl.col("level").first().alias("copies"),
            pl.col("copies").mean().alias("mean_copies"),
            pl.col("usual").first().alias("usual_copies"),
            pl.len().alias("windows"),
        )
        .filter(pl.col("windows") >= SHORTEST, pl.col("copies") != pl.col("usual_copies"))
        .drop("run", "windows")
    )


def write_bed(table: pl.DataFrame, path: Path) -> None:
    table.rename({"chrom": "#chrom"}).write_csv(path, separator="\t", float_precision=2)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("regions", type=Path, help="depth per window (mosdepth)")
    parser.add_argument("summary", type=Path, help="depth per chromosome (mosdepth)")
    parser.add_argument("fasta", type=Path)
    parser.add_argument("profile", type=Path)
    parser.add_argument("--chromosomes", type=Path, required=True, help="nuclear.bed of the reference")
    parser.add_argument("--density", type=Path, required=True, help="output: depth of each chromosome")
    parser.add_argument("--median", type=Path, required=True, help="output: median depth of the autosomes")
    parser.add_argument("--windows", type=Path, required=True)
    parser.add_argument("--segments", type=Path, required=True)
    args = parser.parse_args()
    profile = tomllib.loads(args.profile.read_text())

    totals = pl.read_csv(args.summary, separator="\t", schema_overrides={"chrom": pl.String})
    totals = totals.filter(pl.col("chrom") != "total", ~pl.col("chrom").str.ends_with("_region"))
    chromosomes = [line.split("\t")[0] for line in args.chromosomes.read_text().splitlines()]
    windows = pl.read_csv(
        args.regions,
        separator="\t",
        has_header=False,
        schema={"chrom": pl.String, "start": pl.Int64, "end": pl.Int64, "depth": pl.Float64},
    ).filter(pl.col("chrom").is_in(chromosomes))
    typical, windows = copy_numbers(known_share(windows, args.fasta), profile["autosome_pattern"])
    # The median of the windows, so that a few crowded repeats do not count. Mitochondria are smaller than two windows.
    depths = windows.group_by("chrom", maintain_order=True).agg(pl.col("depth").median())
    mito = totals.filter(pl.col("chrom") == profile["mito_contig"])
    depths = pl.concat([depths, mito.select("chrom", depth=pl.col("bases") / pl.col("length"))])
    depths.write_csv(args.density, separator="\t", include_header=False)
    args.median.write_text(f"median_coverage\n{typical:.2f}\n")
    write_bed(windows, args.windows)
    found = segments(windows)
    write_bed(found, args.segments)
    print(f"median depth of the autosomes {typical:.1f}, {len(found)} segments with another copy number")


if __name__ == "__main__":
    main()
