#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = ["polars>=2.1,<2.2", "typer>=0.20"]
# ///
"""Compare the expression that `rna` measured with quantitative PCR of the same samples.

The PCR table has a column with Ensembl gene ids and one column of cycles (Cq) for each sample. One cycle less means twice
as much RNA. PCR and sequencing are scaled differently, so each comparison is shifted by its median first.
"""

from itertools import combinations
from pathlib import Path
from typing import Annotated

import polars as pl
import typer


def pair(both: pl.DataFrame, one: str, two: str) -> dict[str, str | int | float]:
    """How much more of each gene there is in `two` than in `one`, in log2, measured in both ways."""
    ours = (pl.col(two) / pl.col(one)).log(2)
    pcr = pl.col(f"{one}_cq") - pl.col(f"{two}_cq")
    table = both.select(ours=ours, pcr=pcr).with_columns(
        pl.col("ours") - (pl.col("ours") - pl.col("pcr")).median()
    )
    gap = (pl.col("ours") - pl.col("pcr")).abs()
    large = pl.col("pcr").abs() > 1
    row = table.select(
        genes=pl.len(),
        correlation=pl.corr("ours", "pcr").round(4),
        rank_correlation=pl.corr("ours", "pcr", method="spearman").round(4),
        median_difference=gap.median().round(3),
        percent_within_factor_2=(100 * (gap <= 1).mean()).round(2),
        genes_changed_twofold=large.sum(),
        percent_same_direction=(
            100 * (pl.col("ours").sign() == pl.col("pcr").sign()).filter(large).mean()
        ).round(2),
    )
    return {"samples": f"{two} against {one}", **row.to_dicts()[0]}


def main(
    tpm: Annotated[Path, typer.Argument(help="our results/gene_tpm.tsv")],
    pcr: Annotated[Path, typer.Argument(help="table of the PCR measurements")],
    out: Annotated[Path, typer.Argument(help="table to write")],
    gene_column: Annotated[str, typer.Option(help="column with the Ensembl gene ids")] = "ensembl_gene",
    prefix: Annotated[str, typer.Option(help="what stands before the sample name in the PCR table")] = "",
    least_tpm: Annotated[float, typer.Option(help="TPM that a gene needs in all samples")] = 1,
    most_cycles: Annotated[float, typer.Option(help="cycles that a gene may need in all samples")] = 30,
) -> None:
    ours = pl.read_csv(tpm, separator="\t")
    samples = [name for name in ours.columns if name != "gene_id"]
    cycles = pl.read_csv(
        pcr, separator="\t", null_values=["NA", "Not Available", ""], infer_schema_length=None
    )
    names = {f"{prefix}{sample}": f"{sample}_cq" for sample in samples}
    # Genes that were measured with more than one pair of primers are left out: it is unclear which one is right.
    cycles = cycles.select(pl.col(gene_column).alias("gene_id"), *names).rename(names)
    # No reaction needs 0 cycles. Tables write it when there was no signal at all.
    cycles = cycles.filter(pl.all_horizontal(pl.col(name) > 0 for name in names.values()))
    cycles = cycles.unique("gene_id", keep="none")
    both = cycles.join(ours, on="gene_id")
    seen = pl.all_horizontal(pl.col(f"{sample}_cq") <= most_cycles for sample in samples)
    found = pl.all_horizontal(pl.col(sample) >= least_tpm for sample in samples)
    typer.echo(f"{len(cycles):,} genes with PCR, {len(both):,} of them in our table")
    amplified = both.filter(seen)
    silent = amplified.filter(pl.all_horizontal(pl.col(sample) == 0 for sample in samples))
    typer.echo(
        f"{len(amplified):,} found by PCR in all samples; {len(silent):,} of them have no reads in ours"
    )
    used = amplified.filter(found)
    rows = [pair(used, one, two) for one, two in combinations(samples, 2)]
    pl.DataFrame(rows).write_csv(out, separator="\t")
    for row in rows:
        typer.echo("\n" + "\n".join(f"{key:26} {value}" for key, value in row.items()))
    for sample in samples:
        level = used.select(pl.corr(pl.col(sample).log(2), -pl.col(f"{sample}_cq"), method="spearman")).item()
        typer.echo(f"\nLevels of the genes in {sample}: rank correlation {level:.4f}")


if __name__ == "__main__":
    typer.run(main)
