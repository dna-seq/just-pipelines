"""The important numbers of each library in one table, for people and for MultiQC.

rna_numbers.py QC_DIR SALMON_DIR GENE_COUNTS OUT_TSV OUT_MULTIQC SAMPLE...
"""

import csv
import json
import re
import sys
from pathlib import Path

import polars as pl
from quality_table import raw_reads, share, star_log, write_tables

STRANDS = {"SF": "forward", "SR": "reverse"}

COLUMNS = {
    "layout": "paired or single reads",
    "strandedness": "unstranded, forward or reverse; found from the reads unless given",
    "forward_share": "share of reads that fit a forward library: near 0 reverse, 0.5 unstranded, near 1 forward",
    "raw_fragments": "read pairs or single reads in the files, before trimming",
    "fragments": "read pairs or single reads after trimming",
    "unique": "share of fragments with one place in the genome",
    "unique_of_raw": "share of the raw fragments with one place in the genome; ENCODE counts in this way",
    "several_places": "share of fragments with 2 to 20 places",
    "assigned": "share of fragments that salmon gave to transcripts",
    "duplicates": "share of fragments that repeat another one; high for strongly expressed genes and single reads",
    "ribosomal": "share of mapped reads in ribosomal RNA genes of the annotation, mitochondrial ones included",
    "mitochondrial": "share of mapped reads on the mitochondrial chromosome",
    "exonic": "share of reads in exons",
    "intronic": "share of reads in introns; high if DNA or unspliced RNA was sequenced",
    "intergenic": "share of reads outside of genes",
    "transcript_integrity": "median TIN, 0 to 100: how evenly transcripts are covered; low for degraded RNA",
    "genes_detected": "genes with at least 10 fragments",
}


def percent(text: str, name: str) -> float | None:
    """`name = 1,234 (56.7%)` in the report of RustQC in the format of Qualimap."""
    found = re.search(rf"^\s*{name}\s*=\s*[\d,]+ \(([\d.]+)%\)", text, re.MULTILINE)
    return round(float(found[1]) / 100, 4) if found else None


def forward_share(text: str) -> float | None:
    """From the report in the format of RSeQC's infer_experiment.py."""
    shares = [float(value) for value in re.findall(r'explained by "[^"]*": ([\d.]+)', text)]
    return share(shares[0], sum(shares)) if len(shares) == 2 else None


def numbers(sample: str, qc: Path, salmon: Path) -> dict:
    star = star_log((qc / f"{sample}.Log.final.out").read_text())
    library = json.loads((salmon / sample / "lib_format_counts.json").read_text())
    kind = library["expected_format"]
    with (qc / f"{sample}.duplicate-metrics.tsv").open() as stream:
        duplicates = next(csv.DictReader(stream, delimiter="\t"))
    lines = (qc / f"{sample}.shares.tsv").read_text().splitlines()
    reads = {name: int(value) for name, value in (line.split("\t") for line in lines)}
    rustqc = qc / "rustqc" / sample
    origin = (rustqc / "qualimap" / "rnaseq_qc_results.txt").read_text()
    strands = (rustqc / "rseqc" / "infer_experiment" / f"{sample}.infer_experiment.txt").read_text()
    integrity = (rustqc / "rseqc" / "tin" / f"{sample}.summary.txt").read_text().splitlines()
    fragments = int(star["Number of input reads"])
    raw = raw_reads(sample)
    return {
        "layout": "paired" if kind.startswith("I") else "single",
        "strandedness": STRANDS.get(kind[-2:], "unstranded"),
        "forward_share": forward_share(strands),
        "raw_fragments": raw,
        "fragments": fragments,
        "unique": star["Uniquely mapped reads %"],
        "unique_of_raw": share(star["Uniquely mapped reads number"], raw),
        "several_places": star["% of reads mapped to multiple loci"],
        "assigned": share(library["num_assigned_fragments"], fragments),
        "duplicates": round(float(duplicates["frac_duplicates"]), 4),
        "ribosomal": share(reads["ribosomal"], reads["mapped"]) if "ribosomal" in reads else None,
        "mitochondrial": share(reads["mitochondrial"], reads["mapped"]),
        **{name: percent(origin, name) for name in ("exonic", "intronic", "intergenic")},
        "transcript_integrity": round(float(integrity[1].split("\t")[2]), 1),
    }


def detected(gene_counts: Path) -> dict[str, int]:
    counts = pl.read_csv(gene_counts, separator="\t", schema_overrides={"gene_id": pl.String})
    return counts.select((pl.exclude("gene_id") >= 10).sum()).row(0, named=True)


def main() -> None:
    qc, salmon, gene_counts, out_tsv, out_multiqc = map(Path, sys.argv[1:6])
    genes = detected(gene_counts)
    samples = {
        sample: numbers(sample, qc, salmon) | {"genes_detected": genes[sample]} for sample in sys.argv[6:]
    }
    write_tables("rna_numbers", COLUMNS, samples, out_tsv, out_multiqc)


if __name__ == "__main__":
    main()
