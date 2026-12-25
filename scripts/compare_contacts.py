#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = ["polars>=2.1,<2.2", "typer>=0.20", "hictkpy[pyarrow]==1.4.0"]
# ///
"""Compare our contact map with one that others published for the same sample, .mcool or .hic, chromosome by chromosome.

Contacts get rarer with distance, so any two maps look alike. Therefore each count is first divided by the average of
all pairs of bins of its chromosome that are as far apart. The correlation of these ratios says whether both maps have
the same structure. `other chromosome` is a control: our chromosome against the next one of the other map, bin by bin
from the start. The diagonal is left out, and bins without any contact in one of the maps. Raw counts are compared.
Names of chromosomes may have `chr` or not.
"""

from itertools import pairwise
from pathlib import Path
from typing import Annotated

import polars as pl
import typer

CHROMOSOMES = [*map(str, range(1, 23)), "X"]


def full_table(pixels: pl.DataFrame, bins: int, reach: int) -> pl.DataFrame:
    """Observed divided by expected for every pair of bins i < j at most `reach` apart, those without contacts too."""
    pixels = pixels.filter(pl.col("i") != pl.col("j"))
    ends = pl.concat([pixels["i"], pixels["j"].rename("i")]).unique()
    seen = pl.DataFrame({"i": ends.sort()})
    if bins < 2 or seen.is_empty():
        return pl.DataFrame(schema={"i": pl.Int64, "j": pl.Int64, "count": pl.Int64, "ratio": pl.Float64})
    distance = pl.col("j") - pl.col("i")
    table = (
        seen.join(seen.rename({"i": "j"}), how="cross")
        .filter(distance.is_between(1, reach))
        .join(pixels, on=["i", "j"], how="left")
        .with_columns(pl.col("count").fill_null(0))
    )
    return table.with_columns(ratio=pl.col("count") / pl.col("count").mean().over(distance))


def agreement(ours: pl.DataFrame, theirs: pl.DataFrame) -> dict[str, float]:
    both = ours.join(theirs, on=["i", "j"], suffix="_theirs").drop_nans()
    return both.select(
        pairs_of_bins=pl.len(),
        pearson=pl.corr("ratio", "ratio_theirs"),
        spearman=pl.corr("ratio", "ratio_theirs", method="spearman"),
    ).row(0, named=True)


def read_map(path: Path, resolution: int) -> dict[str, tuple[int, pl.DataFrame]]:
    """Number of bins and contacts of each chromosome with itself."""
    import hictkpy  # only here, so that the tests do not need it

    file = hictkpy.File(str(path), resolution)
    # The whole map at once: maps of 4DN from 2018 have unsorted rows, and asking for one chromosome then silently
    # leaves out most of its contacts.
    pixels = pl.from_arrow(file.fetch(count_type="int32", join=False).to_arrow())
    assert isinstance(pixels, pl.DataFrame)
    found = {}
    for name, length in file.chromosomes().items():
        if (short := name.removeprefix("chr")) in CHROMOSOMES:
            first, bins = file.bins().get_id(name, 0), -(-length // resolution)
            inside = pl.all_horizontal(pl.col("bin1_id", "bin2_id").is_between(first, first + bins - 1))
            i, j = (pl.col(column).cast(pl.Int64) - first for column in ("bin1_id", "bin2_id"))
            found[short] = (
                bins,
                pixels.filter(inside).select(i=i, j=j, count=pl.col("count").cast(pl.Int64)),
            )
    return found


def main(
    ours: Annotated[Path, typer.Argument(help="Our map, results/maps/SAMPLE.mcool")],
    theirs: Annotated[Path, typer.Argument(help="Published map, .mcool or .hic")],
    resolution: Annotated[int, typer.Option(help="Bin size; both maps must have it")] = 1_000_000,
    reach: Annotated[int, typer.Option(help="Largest distance in bases, 0 for all")] = 0,
) -> None:
    maps = [read_map(path, resolution) for path in (ours, theirs)]
    names = [name for name in CHROMOSOMES if all(name in found for found in maps)]
    tables = [
        {
            name: full_table(found[name][1], found[name][0], reach // resolution or found[name][0])
            for name in names
        }
        for found in maps
    ]
    following = dict(pairwise([*names, *names[:1]]))
    rows = []
    for name in names:
        control = agreement(tables[0][name], tables[1][following[name]])
        counts = [table[name]["count"].sum() for table in tables]
        row = {"chromosome": name, "contacts": counts[0], "contacts_theirs": counts[1]}
        rows.append(
            row | agreement(tables[0][name], tables[1][name]) | {"other_chromosome": control["pearson"]}
        )
    result = pl.DataFrame(rows)
    with pl.Config(tbl_rows=-1, tbl_cols=-1, tbl_hide_dataframe_shape=True, tbl_hide_column_data_types=True):
        print(result)
        print(result.select(pl.col("pearson", "spearman", "other_chromosome").median()))


if __name__ == "__main__":
    typer.run(main)
