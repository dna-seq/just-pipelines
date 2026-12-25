"""Names and types of all genes, the gene of each transcript, and the places of ribosomal RNA, from a GTF file.

rna_genes.py GENES_GTF GENES_TSV TRANSCRIPTS_TSV RRNA_BED
"""

import sys
from pathlib import Path

import polars as pl

COLUMNS = ["contig", "source", "feature", "start", "end", "score", "strand", "frame", "notes"]
# GENCODE says gene_type, Ensembl and RefSeq say gene_biotype. RefSeq names a gene in "gene".
NAMES = ("gene_name", "gene")
TYPES = ("gene_type", "gene_biotype")
RIBOSOMAL = ("rRNA", "Mt_rRNA")


def note(*keys: str) -> pl.Expr:
    """The first of these keys that the last column has."""
    return pl.coalesce(pl.col("notes").str.extract(rf'(?:^|\s){key} "([^"]+)"') for key in keys)


def read_annotation(path: Path) -> tuple[pl.DataFrame, pl.DataFrame]:
    """Genes with name, type and borders, and transcripts with their gene, in the order of the file."""
    rows = (
        pl.scan_csv(
            path, separator="\t", comment_prefix="#", has_header=False, quote_char=None, new_columns=COLUMNS,
            schema_overrides={"contig": pl.String, "score": pl.String, "frame": pl.String},
        )
        .filter(pl.col("feature").is_in(["gene", "exon"]))
        .select(
            "contig", "feature", "start", "end", "strand",
            note("gene_id").alias("gene_id"), note("transcript_id").alias("transcript_id"),
            note(*NAMES).alias("gene_name"), note(*TYPES).alias("gene_type"),
        )
        .filter(pl.col("gene_id").is_not_null())
    )  # fmt: skip
    # A gene of both sex chromosomes can have two places; the first one is given.
    here = pl.col("contig") == pl.col("contig").first()
    genes = rows.group_by("gene_id", maintain_order=True).agg(
        pl.col("gene_name").drop_nulls().first(),
        pl.col("gene_type").drop_nulls().first().fill_null("unknown"),
        pl.col("contig").first(),
        pl.col("start").filter(here).min(),
        pl.col("end").filter(here).max(),
        pl.col("strand").first(),
    )
    transcripts = (
        rows.filter(pl.col("feature") == "exon", pl.col("transcript_id").is_not_null())
        .select("transcript_id", "gene_id")
        .unique("transcript_id", keep="first", maintain_order=True)
    )
    genes, transcripts = pl.collect_all([genes, transcripts], engine="streaming")
    return genes.with_columns(pl.col("gene_name").fill_null(pl.col("gene_id"))), transcripts


def main() -> None:
    annotation, genes_out, transcripts_out, rrna_out = map(Path, sys.argv[1:5])
    genes, transcripts = read_annotation(annotation)
    if transcripts.is_empty():
        sys.exit(f"{annotation} has no exons with gene_id and transcript_id")
    ribosomal = genes.filter(pl.col("gene_type").is_in(RIBOSOMAL))
    genes.write_csv(genes_out, separator="\t")
    transcripts.write_csv(transcripts_out, separator="\t")
    ribosomal.select("contig", pl.col("start") - 1, "end").write_csv(
        rrna_out, separator="\t", include_header=False
    )
    print(
        f"{genes.height} genes, {transcripts.height} transcripts, {ribosomal.height} genes of ribosomal RNA"
    )


if __name__ == "__main__":
    main()
