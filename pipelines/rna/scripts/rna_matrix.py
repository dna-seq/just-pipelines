"""One table of counts and one of TPM over all samples, for genes and for transcripts, from salmon's quant.sf.

    rna_matrix.py TRANSCRIPTS_TSV GENES_TSV SALMON_DIR OUTDIR SAMPLE...

Counts are rounded to whole numbers, because DESeq2, edgeR and others expect them.

TPM is salmon's for pairs. Single reads do not show how long the fragments are, and salmon assumes 250 bases: a transcript
shorter than that gets an effective length of a few bases, and a TPM that is many times too high. So for single reads TPM is
calculated here from salmon's reads, with an effective length of at least half the transcript.
"""

import json
import sys
from pathlib import Path

import polars as pl


def has_pairs(folder: Path) -> bool:
    """Whether salmon saw pairs, whose types begin with I, O or M: inward, outward, matching."""
    return json.loads((folder / "lib_format_counts.json").read_text())["expected_format"][0] in "IOM"


def tpm_of_single_reads(quant: pl.DataFrame) -> pl.DataFrame:
    length = pl.max_horizontal(pl.col("EffectiveLength"), pl.col("Length") / 2)
    rate = pl.col("NumReads") / length
    return quant.with_columns(TPM=(1e6 * rate / rate.sum()).fill_nan(0.0))


def collect(transcripts: pl.DataFrame, salmon: Path, samples: list[str], column: str) -> pl.DataFrame:
    """One column of quant.sf from each sample, next to the transcripts and their genes."""
    table = transcripts
    for sample in samples:
        quant = pl.read_csv(
            salmon / sample / "quant.sf",
            separator="\t",
            schema_overrides={
                "Name": pl.String,
                "Length": pl.Float64,
                "EffectiveLength": pl.Float64,
                "TPM": pl.Float64,
                "NumReads": pl.Float64,
            },
        )
        if column == "TPM" and not has_pairs(salmon / sample):
            quant = tpm_of_single_reads(quant)
        quant = quant.select("Name", column)
        unknown = quant.join(transcripts, left_on="Name", right_on="transcript_id", how="anti")
        if not unknown.is_empty():
            raise ValueError(f"{sample}: {unknown.height} transcripts are not in the annotation")
        quant = quant.rename({"Name": "transcript_id", column: sample})
        table = table.join(quant, on="transcript_id", how="left", maintain_order="left")
    return table.with_columns(pl.col(samples).fill_null(0.0))


def per_gene(table: pl.DataFrame, genes: pl.DataFrame, samples: list[str]) -> pl.DataFrame:
    sums = table.group_by("gene_id").agg(pl.col(samples).sum())
    joined = genes.select("gene_id").join(sums, on="gene_id", how="left", maintain_order="left")
    return joined.with_columns(pl.col(samples).fill_null(0.0))


def main() -> None:
    transcripts_tsv, genes_tsv, salmon, outdir = map(Path, sys.argv[1:5])
    samples = sys.argv[5:]
    transcripts, genes = (
        pl.read_csv(path, separator="\t", infer_schema=False, quote_char=None)
        for path in (transcripts_tsv, genes_tsv)
    )
    whole = pl.col(samples).round().cast(pl.Int64)
    for unit, column, form in (("counts", "NumReads", whole), ("tpm", "TPM", pl.col(samples))):
        table = collect(transcripts, salmon, samples, column)
        for kind, values in (
            ("transcript", table.drop("gene_id")),
            ("gene", per_gene(table, genes, samples)),
        ):
            values.with_columns(form).write_csv(
                outdir / f"{kind}_{unit}.tsv", separator="\t", float_precision=3, quote_style="never"
            )
    print(f"{genes.height} genes and {transcripts.height} transcripts in {len(samples)} samples")


if __name__ == "__main__":
    main()
