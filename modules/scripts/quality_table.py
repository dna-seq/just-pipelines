"""Parts of the table of important numbers that the RNA pipelines share."""

import json
import re
from pathlib import Path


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
            values[name.strip()] = round(float(number[1]) / (100 if number[2] else 1), 6)
    return values


def write_tables(
    name: str, columns: dict[str, str], samples: dict[str, dict], out: Path, multiqc: Path
) -> None:
    """One line per sample, once for people and once with the comment lines that MultiQC reads. No value is NA."""
    rows = [["sample", *columns]]
    for sample, values in samples.items():
        rows.append(
            [sample, *("NA" if values[column] is None else str(values[column]) for column in columns)]
        )
    table = "".join("\t".join(row) + "\n" for row in rows)
    out.write_text(table)
    head = {
        "id": name,
        "section_name": "Libraries",
        "description": "The important numbers of each library. Shares are between 0 and 1.",
        "plot_type": "table",
        "pconfig": {"id": f"{name}_table", "title": "Libraries"},
        "headers": {column: header(text) for column, text in columns.items()},
    }
    # JSON is also YAML, which MultiQC reads from the comment lines.
    multiqc.write_text("".join(f"# {key}: {json.dumps(value)}\n" for key, value in head.items()) + table)
    print(table, end="")
