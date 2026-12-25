"""Collect conversion, bias, duplicates and coverage of all samples.

methylation_report.py samples.tsv MITO_CONTIG QC_FOLDER SUMMARY

Writes SUMMARY, one line per sample, and two files for MultiQC, which has no module for these tools.
"""

import csv
import json
import sys
from pathlib import Path

COLUMNS = {
    "library": "Library",
    "cpg_methylation": "Methylated reads at CpGs, %. Variants, duplicates and unconverted molecules are left out",
    "conversion": "Cytosines outside CpGs that were read as T, %, unconverted molecules included. Near 100, but near 0 for TAPS",
    "conversion_mitochondria": "The same for the mitochondrial genome, which has next to no methylation",
    "conversion_controls": "The same for each spike-in, %",
    "cpg_methylation_controls": "Methylated reads at the CpGs of each spike-in, %",
    "unconverted_molecules": "Molecules that escaped the conversion, %",
    "duplicates": "Duplicate reads, %. Not marked for RRBS",
    "cpgs_covered": "CpGs of the genome with at least one read, %",
    "cpgs_covered_10x": "CpGs of the genome with at least 10 reads, %",
    "mean_reads_per_cpg": "Mean number of reads at the covered CpGs",
    "variant_positions": "Positions left out because the sample has a variant there",
    "masked_bases": "Bases at the start of read 1 and read 2 (of single reads: start and end) not counted because of bias",
}


def rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def percent(value: str | float | None) -> str:
    return "" if value in (None, "") else f"{100 * float(value):.2f}"


def share(part: str, total: str) -> str:
    return percent(int(part) / int(total)) if int(total) else ""


def summarize(library: str, mito: str, qc: Path, sample: str) -> dict[str, str]:
    scopes = {row["scope"]: row for row in rows(qc / f"{sample}.methylsieve.summary.tsv")}
    genome = scopes.pop("genome")
    mitochondria = scopes.pop(mito, {})
    counts = rows(qc / f"{sample}.cpgs.tsv")[0]
    duplicates = rows(qc / f"{sample}.duplicate-metrics.tsv")
    single = any(int(genome[end] or 0) for end in ("se_mask_5p", "se_mask_3p"))
    ends = ("se_mask_5p", "se_mask_3p") if single else ("r1_mask_5p", "r2_mask_5p")
    return {
        "library": library,
        "cpg_methylation": share(counts["methylated_reads"], counts["reads_on_cpgs"]),
        "conversion": percent(genome["CpH_conv_rate"]),
        "conversion_mitochondria": percent(mitochondria.get("CpH_conv_rate")),
        "conversion_controls": ", ".join(f"{k} {percent(v['CpH_conv_rate'])}" for k, v in scopes.items()),
        "cpg_methylation_controls": ", ".join(
            f"{k} {percent(v['CpG_meth_rate'])}" for k, v in scopes.items()
        ),
        "unconverted_molecules": percent(genome["frac_unconverted"]),
        "duplicates": percent(duplicates[0]["frac_duplicates"]) if duplicates else "",
        "cpgs_covered": share(counts["cpgs_covered"], counts["cpgs_in_genome"]),
        "cpgs_covered_10x": share(counts["cpgs_covered_10x"], counts["cpgs_in_genome"]),
        "mean_reads_per_cpg": f"{int(counts['reads_on_cpgs']) / max(1, int(counts['cpgs_covered'])):.1f}",
        "variant_positions": counts["positions_left_out_as_variants"],
        "masked_bases": ", ".join(genome[end] for end in ends if genome[end]),
    }


def bias(qc: Path, sample: str) -> dict[str, dict[int, float]]:
    """Methylation at CpGs along the read, one curve for each read of the pair."""
    curves: dict[str, dict[int, float]] = {}
    for row in rows(qc / f"{sample}.methylsieve.mbias.tsv"):
        if row["context"] == "CpG" and row["end"] == "5p" and int(row["n_total"]) >= 20:
            curve = curves.setdefault(f"{sample} {row['read']}", {})
            curve[int(row["cycle"])] = round(100 * float(row["frac_methylation"]), 2)
    return curves


def main() -> None:
    sheet, mito, qc, summary = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
    libraries = {row["sample"]: row["library"] for row in rows(sheet)}
    table = {sample: summarize(library, mito, qc, sample) for sample, library in libraries.items()}
    with summary.open("w", newline="") as out:
        writer = csv.DictWriter(out, ["sample", *COLUMNS], delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows({"sample": sample, **row} for sample, row in table.items())
    curves = {name: curve for sample in table for name, curve in bias(qc, sample).items()}
    write_section(
        qc / "methylation_mqc.json",
        "Methylation",
        "Conversion, duplicates and CpG coverage. Point at a column to see what it means.",
        "table",
        table,
        headers={key: {"title": key.replace("_", " "), "description": text} for key, text in COLUMNS.items()},
    )
    if curves:
        write_section(
            qc / "bias_mqc.json",
            "Methylation along the reads",
            "Percent methylated at CpGs by position in the read, before masking. The curve should be flat; "
            "the bases of a slope at the start are masked and not counted.",
            "linegraph",
            curves,
        )


def write_section(path: Path, name: str, description: str, plot: str, data: dict, **more: object) -> None:
    key = path.name.removesuffix("_mqc.json")
    settings = {"id": f"{key}_plot", "title": f"Methylation: {name}"}
    if plot == "linegraph":
        settings |= {"xlab": "Position in the read", "ylab": "% methylated", "ymin": 0, "ymax": 100}
    section = {"id": key, "section_name": name, "description": description, "plot_type": plot}
    path.write_text(json.dumps(section | {"pconfig": settings, "data": data} | more, indent=1))


if __name__ == "__main__":
    main()
