"""Say in the quality report what is unusual about a library and which variants it touches.

library_warnings.py QC OUT SAMPLE...   reads what riker measured, writes a table for MultiQC.
The limits come from 27 libraries, few of them with a truth set (docs/VALIDATION.md). They mark
a library to look at; they do not prove that its calls are wrong.
"""

import json
import sys
from pathlib import Path


def last_row(path: Path) -> dict[str, str]:
    """riker writes one row per sample; its alignment metrics end with the row of all reads."""
    header, *rows = [line.split("\t") for line in path.read_text().splitlines() if line and line[0] != "#"]
    return dict(zip(header, rows[-1], strict=True))


def warnings(coverage: dict[str, str], alignment: dict[str, str], gc: dict[str, str]) -> list[str]:
    found = []
    depth, aligned = float(coverage["mean_coverage"]), float(alignment["frac_aligned"])
    chimeras = float(alignment["frac_chimeras"])
    at, rich = float(gc["at_dropout"]), float(gc["gc_dropout"])
    if depth < 15:
        found.append(f"mean depth only {depth:.1f}: variants on one of two copies may be missed")
    if aligned < 0.9:
        found.append(f"only {aligned:.0%} of the reads align: foreign DNA, or not this species")
    if at >= 5:
        found.append(
            f"few reads where A and T are frequent (at_dropout {at:.1f}): more insertions and deletions may be missed"
        )
    if rich >= 3:
        found.append(
            f"few reads where G and C are frequent (gc_dropout {rich:.1f}): variants there may be missed"
        )
    if chimeras >= 0.02:
        found.append(
            f"{chimeras:.1%} of the reads are joined from two places: "
            "do not trust translocations and small inversions"
        )
    return found


def main() -> None:
    qc, out, samples = Path(sys.argv[1]), Path(sys.argv[2]), list(dict.fromkeys(sys.argv[3:]))
    data = {}
    for sample in samples:
        found = warnings(
            *(
                last_row(qc / f"{sample}.{name}.txt")
                for name in ("wgs-metrics", "alignment-metrics", "gcbias-summary")
            )
        )
        for text in found:
            print(f"WARNING: {sample}: {text}")
        data[sample] = {"warnings": "; ".join(found) or "nothing unusual"}
    content = {
        "id": "library_warnings",
        "section_name": "What is unusual about the library",
        "description": "Signs in the reads that variants are missing or false. The limits come from 27 libraries.",
        "plot_type": "table",
        "pconfig": {"id": "library_warnings_table", "title": "What is unusual about the library"},
        "headers": {"warnings": {"title": "To look at"}},
        "data": data,
    }
    out.write_text(json.dumps(content) + "\n")


if __name__ == "__main__":
    main()
