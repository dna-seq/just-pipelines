"""The important numbers of each library in one table, for people and for MultiQC.

rna_numbers.py QC_DIR SALMON_DIR GENE_COUNTS OUT_TSV OUT_MULTIQC SAMPLE...
"""

import csv
import json
import re
import sys
from pathlib import Path

import polars as pl

STRANDS = {"SF": "forward", "SR": "reverse"}

COLUMNS = {
    "layout": "paired or single reads",
    "strandedness": "unstranded, forward or reverse; found from the reads unless given",
    "forward_share": "share of reads that fit a forward library: near 0 reverse, 0.5 unstranded, near 1 forward",
    "fragments": "read pairs or single reads after trimming",
    "unique": "share of fragments with one place in the genome",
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


def header(text: str) -> dict:
    """How MultiQC shows a column; without this it rounds to one decimal."""
    if text.startswith("share"):
        return {"description": text, "format": "{:.3f}", "min": 0, "max": 1}
    return {"description": text, "format": "{:,.0f}"}


def share(part: float, whole: float) -> float | None:
    return round(part / whole, 4) if whole else None


def star_log(text: str) -> dict[str, float]:
    """The lines `name | value` of STAR's Log.final.out, percentages as shares."""
    values = {}
    for line in text.splitlines():
        name, found, value = line.partition("|")
        if found and (number := re.fullmatch(r"\s*([\d.]+)(%?)", value)):
            values[name.strip()] = float(number[1]) / (100 if number[2] else 1)
    return values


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
    return {
        "layout": "paired" if kind.startswith("I") else "single",
        "strandedness": STRANDS.get(kind[-2:], "unstranded"),
        "forward_share": forward_share(strands),
        "fragments": fragments,
        "unique": star["Uniquely mapped reads %"],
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
    rows = [["sample", *COLUMNS]]
    for sample in sys.argv[6:]:
        values = numbers(sample, qc, salmon) | {"genes_detected": genes[sample]}
        rows.append([sample, *("NA" if values[name] is None else str(values[name]) for name in COLUMNS)])
    table = "".join("\t".join(row) + "\n" for row in rows)
    out_tsv.write_text(table)
    head = {
        "id": "rna_numbers",
        "section_name": "Libraries",
        "description": "The important numbers of each library. Shares are between 0 and 1.",
        "plot_type": "table",
        "pconfig": {"id": "rna_numbers_table", "title": "Libraries"},
        "headers": {name: header(text) for name, text in COLUMNS.items()},
    }
    # JSON is also YAML, which MultiQC reads from the comment lines.
    out_multiqc.write_text(
        "".join(f"# {name}: {json.dumps(value)}\n" for name, value in head.items()) + table
    )
    print(table, end="")


if __name__ == "__main__":
    main()
