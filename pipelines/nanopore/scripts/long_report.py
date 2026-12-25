"""Collect the numbers of all samples that MultiQC cannot read itself into one table for its report."""

import argparse
import json
from pathlib import Path

COLUMNS = {
    "yield": ("Yield", "Gigabases in the reads used", " Gb", "{:,.1f}"),
    "n50": ("N50", "Half of the bases are in reads of this length or longer", " kb", "{:,.1f}"),
    "identity": ("Identity", "Median identity of the reads to the reference", "%", "{:,.2f}"),
    "depth": ("Depth", "Median depth of the autosomes", "x", "{:,.1f}"),
    "share": (
        "Reads for small variants",
        "Share of the reads that small variants were called from",
        "%",
        "{:,.1f}",
    ),
    "phased": ("Phased", "Share of the bases that belong to a haplotype", "%", "{:,.1f}"),
    "block": ("Phase block N50", "Length of the phased blocks", " Mb", "{:,.2f}"),
    "x": ("X", "Copies of the X chromosome", "", "{:,.2f}"),
    "y": ("Y", "Copies of the Y chromosome", "", "{:,.2f}"),
    "mito": ("Mitochondria", "Copies of the mitochondrial genome per cell", "", "{:,.0f}"),
    "5mC": ("5mC", "CpG sites with 5-methylcytosine, mean over all reads", "%", "{:,.1f}"),
    "5hmC": ("5hmC", "CpG sites with 5-hydroxymethylcytosine, mean over all reads", "%", "{:,.1f}"),
}


def numbers(folder: Path, sample: str) -> dict[str, float]:
    reads = json.loads((folder / f"{sample}.cramino.json").read_text())
    copies = json.loads((folder / f"{sample}.copies.json").read_text())
    phase = reads.get("phase_stats") or {}
    row = {
        "yield": reads["read_stats"]["yield_gb"],
        "n50": reads["read_stats"]["n50"] / 1e3,
        "identity": reads["identity_stats"]["median_identity"],
        "depth": float((folder / f"{sample}.depth.tsv").read_text().split()[1]),
        "share": 100 * float((folder / f"{sample}.read_share.tsv").read_text().split()[-1]),
        "phased": 100 * phase.get("fraction_phased", 0.0),
        "block": phase.get("n50_phaseblock_length", 0) / 1e6,
        "x": copies["x_copies"],
        "y": copies["y_copies"],
        "mito": copies["mitochondrial_copies_per_cell"],
    }
    for line in (folder / f"{sample}.methylation.tsv").read_text().splitlines()[1:]:
        name, modified, valid = line.split("\t")
        if int(valid):
            row[name] = 100 * int(modified) / int(valid)
    return {key: value for key, value in row.items() if value is not None}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("samples", nargs="+")
    args = parser.parse_args()
    report = {
        "id": "long_reads",
        "section_name": "Long reads",
        "description": "Reads after filtering (cramino), haplotypes (LongPhase), copies per cell (mosdepth) "
        "and modified bases (modkit).",
        "plot_type": "table",
        "pconfig": {"id": "long_reads_table", "title": "Long reads"},
        "headers": {
            key: {"title": title, "description": text, "suffix": unit, "format": form}
            for key, (title, text, unit, form) in COLUMNS.items()
        },
        "data": {sample: numbers(args.folder, sample) for sample in args.samples},
    }
    args.output.write_text(json.dumps(report, indent=1) + "\n")


if __name__ == "__main__":
    main()
