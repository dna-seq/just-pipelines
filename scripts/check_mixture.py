#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = ["polars>=2.1,<2.2", "typer>=0.20"]
# ///
"""Check `rna` with a mixture of two samples whose parts are known, as in the projects MAQC and SEQC.

Every gene in the mixture C must be a * A + b * B, with the same a and b for all genes. Both are fitted here, because A and
B may hold different shares of mRNA. So this tests that the values are proportional, not that each gene is right.
"""

from math import log2
from pathlib import Path
from typing import Annotated

import polars as pl
import typer


def fitted(table: pl.DataFrame, mixture: str) -> tuple[float, float]:
    """Least squares. A gene weighs less the more there is of it, as its error grows with it."""
    a, b, y = table["A"], table["B"], table[mixture]
    w = 1 / (a + b)
    aa, bb, ab, ay, by = (
        (w * a * a).sum(),
        (w * b * b).sum(),
        (w * a * b).sum(),
        (w * a * y).sum(),
        (w * b * y).sum(),
    )
    whole = aa * bb - ab * ab
    return (ay * bb - by * ab) / whole, (by * aa - ay * ab) / whole


def main(
    results: Annotated[
        Path, typer.Argument(help="folder with gene_tpm.tsv and genes.tsv, samples A, B, C and D")
    ],
    odds: Annotated[float, typer.Option(help="parts A to B in C, divided by the same in D")] = 9,
    least_tpm: Annotated[float, typer.Option(help="TPM that a gene needs in A or B")] = 5,
) -> None:
    genes = pl.read_csv(results / "genes.tsv", separator="\t", schema_overrides={"contig": pl.String})
    genes = genes.filter(pl.col("gene_type") == "protein_coding", pl.col("contig") != "MT")
    table = pl.read_csv(results / "gene_tpm.tsv", separator="\t").join(genes, on="gene_id", how="semi")
    table = table.filter(pl.max_horizontal("A", "B") >= least_tpm)
    typer.echo(f"{len(table):,} protein-coding genes")
    ratios = {}
    for mixture, other in (("C", "D"), ("D", "C")):
        a, b = fitted(table, mixture)
        ratios[mixture] = a / b
        expected = (a * table["A"] + b * table["B"] + 0.1).log(2)
        for sample, name in ((mixture, "the mixture"), (other, f"control, against {other}")):
            gap = ((table[sample] + 0.1).log(2) - expected).abs()
            close = 100 * (gap < log2(1.25)).mean()
            typer.echo(
                f"{mixture}, {name}: {close:.1f} % within a factor of 1.25, median log2 difference {gap.median():.3f}"
            )
    typer.echo(f"odds of A to B in C against D: {ratios['C'] / ratios['D']:.2f}, planned {odds:g}")
    up = pl.col("A") > 4 * pl.col("B")
    changed = table.filter(up | (pl.col("B") > 4 * pl.col("A")))
    falling = (pl.col("A") > pl.col("C")) & (pl.col("C") > pl.col("D")) & (pl.col("D") > pl.col("B"))
    rising = (pl.col("A") < pl.col("C")) & (pl.col("C") < pl.col("D")) & (pl.col("D") < pl.col("B"))
    right = 100 * changed.select(pl.when(up).then(falling).otherwise(rising).mean()).item()
    typer.echo(
        f"{len(changed):,} genes differ more than fourfold between A and B; {right:.1f} % are in the right order"
    )


if __name__ == "__main__":
    typer.run(main)
