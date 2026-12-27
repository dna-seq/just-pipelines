"""Bring the quality data of all samples into one table, and into files that MultiQC shows as plots."""

import argparse
import csv
import json
from pathlib import Path

NO_STRAND_CORRELATION = ("atac", "dnase", "starr")  # it is made for reads on both sides of a bound protein
COLUMNS = {
    "assay": "Assay",
    "fragments": "Different fragments or single reads that all later steps use",
    "aligned": "Share of the reads that align, of those left after trimming. Below 0.5 the log of the alignment has a warning",
    "mitochondrial": "Share of the mapped reads that are mitochondrial",
    "duplicates": "Share of the nuclear reads that are duplicates. For STARR-seq these are also several RNA molecules of one plasmid, "
    "so there is no limit for it, nor for the three below",
    "nrf": "Library complexity, NRF: different / all fragments. ENCODE wants 0.9 or more",
    "pbc1": "Library complexity, PBC1: seen once / different. ENCODE wants 0.9 or more",
    "pbc2": "Library complexity, PBC2: seen once / seen twice. ENCODE wants 3 (ATAC) or 10 (ChIP) or more",
    "fragment_length": "Median length of the fragments, or estimate from the strand correlation (single reads; none for DNase-seq)",
    "tss_enrichment": "Signal at gene starts compared with 2 kb away. For ATAC-seq 7 or more is good, below 5 is poor; there is no such limit for DNase-seq",
    "rsc": "Strand correlation, RSC, single reads only. ChIP-seq: 0.8 or more",
    "peaks": "Peaks of this sample alone",
    "frip": "Share of the fragments in peaks of this sample, for DNase-seq of the cuts. ENCODE wants 0.3 or more for ATAC-seq, "
    "0.01 for ChIP-seq, and for DNase-seq 0.4 in its own hotspots (SPOT), which are wider than our peaks",
    "common_peaks": "Peaks common to all samples of this assay and target",
    "frip_common": "Share of the fragments, for DNase-seq of the cuts, in these common peaks",
}


LOWEST_ENRICHMENT = (
    3  # at gene starts, for open chromatin; how it was chosen: README, "Is the library good enough?"
)


def one_row(signal: dict, peaks: dict[str, str]) -> dict:
    strands = signal["strands"]
    # Pairs show their length themselves, and among them a control can have a high value.
    correlated = signal["assay"] not in NO_STRAND_CORRELATION and not signal["paired"]
    length_known = signal["paired"] or signal["assay"] != "dnase"
    row = {
        "assay": signal["assay"],
        "fragments": signal["fragments"],
        "aligned": signal["mapped"] / max(1, signal["reads"]),
        "mitochondrial": signal["mitochondrial"] / max(1, signal["mapped"]),
        "duplicates": signal["nuclear_duplicates"] / max(1, signal["nuclear"]),
        **{name: signal[name] for name in ("nrf", "pbc1", "pbc2")},
        "fragment_length": strands["fragment_length"] if length_known else None,
        "tss_enrichment": signal["tss"]["score"],
        "rsc": strands["rsc"] if correlated else None,
        **{
            name: float(peaks[name]) if name in peaks else None
            for name in COLUMNS
            if name in ("frip", "frip_common")
        },
        **{name: int(peaks[name]) if name in peaks else None for name in ("peaks", "common_peaks")},
    }
    return {name: round(row[name], 4) if isinstance(row[name], float) else row[name] for name in COLUMNS}


def warning(row: dict) -> str | None:
    """Peaks are called in every library, also in one without open chromatin; their number does not show it."""
    score = row["tss_enrichment"]
    if row["assay"] not in ("atac", "dnase") or score is None or score >= LOWEST_ENRICHMENT:
        return None
    return (
        f"almost no enrichment at gene starts ({score:.1f}, all others that we measured have 4.8 or more): most of its "
        f"{row['peaks'] or 0:,} peaks are probably noise. Use only the strongest, or take another library"
    )


def section(name: str, title: str, text: str, kind: str, config: dict, data: dict) -> dict:
    return {
        "id": f"chromatin_{name}",
        "section_name": title,
        "description": text,
        "plot_type": kind,
        "pconfig": {"id": f"chromatin_{name}_plot", "title": f"Chromatin: {title}"} | config,
        "data": data,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary", type=Path, help="results/peak_summary.tsv")
    parser.add_argument("qc", type=Path)
    parser.add_argument("table", type=Path)
    args = parser.parse_args()

    with args.summary.open() as stream:
        peaks = {row["sample"]: row for row in csv.DictReader(stream, delimiter="\t")}
    signals = [json.loads(path.read_text()) for path in sorted(args.qc.glob("*.signal.json"))]
    rows = {signal["sample"]: one_row(signal, peaks.get(signal["sample"], {})) for signal in signals}
    with args.table.open("w", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(["sample", *COLUMNS])
        writer.writerows(
            [name, *("" if value is None else value for value in row.values())] for name, row in rows.items()
        )

    warnings = {name: text for name, row in rows.items() if (text := warning(row))}
    for name, text in warnings.items():
        print(f"WARNING: {name}: {text}")

    table = section("quality", "Quality of the samples", "", "table", {"namespace": "chromatin"}, rows)
    table["headers"] = {
        name: {"title": name.replace("_", " "), "description": text} for name, text in COLUMNS.items()
    }
    sizes = {}
    for signal in signals:
        if signal.get("sizes"):
            histogram = signal["sizes"]["histogram"]
            sizes[signal["sample"]] = {
                size: sum(histogram[size : size + 5]) / 5 / signal["fragments"] for size in range(0, 1000, 5)
            }
    looked_at = section(
        "warnings",
        "Libraries to look at",
        "Samples whose peaks should not be used as they are.",
        "table",
        {"namespace": "chromatin"},
        {name: {"warning": text} for name, text in warnings.items()},
    )
    (args.qc / "chromatin_warnings_mqc.json").unlink(missing_ok=True)  # of an earlier run
    sections = [
        looked_at,
        table,
        section(
            "sizes",
            "Fragment sizes",
            "ATAC-seq shows a maximum below 100 bases (open DNA), and more near 200 and 400 (one and two nucleosomes). "
            "DNase-seq libraries are cut to a range of sizes, which this shows. Single reads do not tell their size.",
            "linegraph",
            {"xlab": "Fragment length", "ylab": "Share of the fragments"},
            sizes,
        ),
        section(
            "tss",
            "Signal around gene starts",
            "Compared with the average 2 kb away, which is 1.",
            "linegraph",
            {"xlab": "Distance from the gene start", "ylab": "Enrichment"},
            {s["sample"]: s["tss"]["profile"] for s in signals if s["tss"]["profile"]},
        ),
        section(
            "strands",
            "Strand correlation",
            "The maximum is at the fragment length; a second one at the read length comes from repeats.",
            "linegraph",
            {"xlab": "Distance between the strands", "ylab": "Correlation"},
            {
                s["sample"]: s["strands"]["profile"]
                for s in signals
                if s["assay"] not in NO_STRAND_CORRELATION and s["strands"]["profile"]
            },
        ),
    ]
    for content in sections:
        if content["data"]:
            (args.qc / f"{content['id']}_mqc.json").write_text(json.dumps(content) + "\n")


if __name__ == "__main__":
    main()
