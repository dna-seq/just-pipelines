"""Parts of the quality report that several pipelines share: the table of important numbers, and the warnings."""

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


def lanes_of(sample: str) -> list[str]:
    return [line.split("\t")[1] for line in Path(f"lanes/{sample}.tsv").read_text().splitlines()]


def raw_reads(sample: str) -> int:
    """Read pairs or single reads in the files of a sample, before anything was cut or left out."""
    total = 0
    for lane in lanes_of(sample):
        # sample_barcode.py leaves reads out before fasterp counts them.
        before = Path(f"qc/{lane}.filter.tsv")
        if before.is_file():
            total += int(dict(line.split("\t") for line in before.read_text().splitlines())["reads"])
        else:
            report = json.loads(Path(f"qc/{lane}.fastp.json").read_text())
            total += report["read1_before_filtering"]["total_reads"]
    return total


def write_warnings(found: dict[str, list[str]], description: str, out: Path) -> None:
    """What is unusual about each library that was looked at: in the log, and as a table for MultiQC."""
    for sample, texts in found.items():
        for text in texts:
            print(f"WARNING: {sample}: {text}")
    if not found:
        out.unlink(missing_ok=True)  # of an earlier run
        return
    content = {
        "id": "library_warnings",
        "section_name": "What is unusual about the library",
        "description": description,
        "plot_type": "table",
        "pconfig": {"id": "library_warnings_table", "title": "What is unusual about the library"},
        "headers": {"warnings": {"title": "To look at"}},
        "data": {
            sample: {"warnings": "; ".join(texts) or "nothing unusual"} for sample, texts in found.items()
        },
    }
    out.write_text(json.dumps(content) + "\n")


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
