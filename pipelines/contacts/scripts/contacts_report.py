"""Bring the numbers of all samples into one table, tell how contacts get rarer with distance, and write both as
plots for MultiQC.

    contacts_report.py SAMPLES QC_DIR QUALITY_TABLE DECAY_TABLE
"""

import argparse
import csv
import json
import math
from pathlib import Path

SLOPE_FROM, SLOPE_TO = 100_000, 1_000_000
COLUMNS = {
    "enzyme": "Restriction enzyme, as in the sample sheet",
    "read_pairs": "Pairs of reads after trimming",
    "placed": "Share of the read pairs whose two ends both have one sure place on the chromosomes",
    "mitochondrial": "Share of the read pairs with an end in the mitochondria",
    "duplicates": "Share of the placed pairs that are copies of another one",
    "same_fragment": "Share of the different pairs that lie within one piece between two sites of the enzyme: DNA that "
    "was not ligated, or ligated to itself. Only with an enzyme",
    "contacts": "Different pairs that are left. The files of contacts and the maps hold exactly these",
    "cis": "Share of the contacts within one chromosome. Low values mean many random ligations",
    "cis_1kb": "Share of the contacts within one chromosome and 1 kb or more apart",
    "cis_20kb": "Share of the contacts within one chromosome and 20 kb or more apart",
    "trans": "Share of the contacts between two chromosomes",
    "inward_below_1kb": "Share of the contacts that are less than 1 kb apart and whose reads point at each other, as those "
    "of DNA that was never ligated",
    "decay_slope": "Slope of the contact frequency between 100 kb and 1 Mb, both on a logarithmic scale",
}


def possible_pairs(lengths: list[int], start: int, end: int) -> int:
    """How many pairs of bases of one chromosome are at least `start` and less than `end` apart."""
    total = 0
    for length in lengths:
        last = min(end, length) - 1
        if last >= start:
            total += (last - start + 1) * (2 * length - start - last) // 2
    return total


def decay(contacts: dict) -> list[dict]:
    """Contacts by distance, and their frequency: per possible pair of bases and per contact in chromosomes."""
    by_strand, lengths = contacts["dist_freq"], [int(size) for size in contacts["chromsizes"].values()]
    starts = sorted(int(start) for start in by_strand["+-"])
    rows = []
    for start, end in zip(starts, [*starts[1:], max(lengths) + 1], strict=True):
        possible = possible_pairs(lengths, start, end) if start < end else 0
        if not possible:
            break
        counts = {strands: by_strand[strands][str(start)] for strands in ("+-", "-+", "++", "--")}
        number = sum(counts.values())
        rows.append(
            {
                "distance_from": start,
                "distance_to": end,
                "contacts": number,
                "inward": counts["+-"],
                "outward": counts["-+"],
                "same_direction": counts["++"] + counts["--"],
                "possible_pairs": possible,
                "frequency": number / possible / max(1, contacts["cis"]),
            }
        )
    return rows


def middle(row: dict) -> float:
    return math.sqrt(row["distance_from"] * (row["distance_to"] - 1))


def slope(rows: list[dict]) -> float | None:
    """Straight line through the logarithms of distance and frequency."""
    # 1 Mb is a border of the bins, 100 kb as well.
    chosen = [r for r in rows if r["distance_from"] >= SLOPE_FROM and r["distance_to"] <= SLOPE_TO]
    points = [(math.log(middle(row)), math.log(row["frequency"])) for row in chosen if row["contacts"]]
    if len(points) < 4:
        return None
    x_mean, y_mean = (sum(values) / len(points) for values in zip(*points, strict=True))
    return sum((x - x_mean) * (y - y_mean) for x, y in points) / sum((x - x_mean) ** 2 for x, _ in points)


def share(part: float, whole: float) -> float | None:
    return part / whole if whole else None


def one_row(
    enzyme: str, library: dict[str, int], left_out: dict[str, int], contacts: dict, rows: list[dict]
) -> dict:
    total = library["total"] + left_out["mitochondrial"] + left_out["decoy"]
    kept = contacts["total"]
    row = {
        "enzyme": enzyme,
        "read_pairs": total,
        "placed": share(library["total_mapped"], total),
        "mitochondrial": share(left_out["mitochondrial"], total),
        "duplicates": share(library["total_dups"], library["total_mapped"]),
        "same_fragment": None if enzyme == "-" else share(left_out["same_fragment"], library["total_nodups"]),
        "contacts": kept,
        "cis": share(contacts["cis"], kept),
        "cis_1kb": share(contacts["cis_1kb+"], kept),
        "cis_20kb": share(contacts["cis_20kb+"], kept),
        "trans": share(contacts["trans"], kept),
        "inward_below_1kb": share(sum(r["inward"] for r in rows if r["distance_to"] <= 1_000), kept),
        "decay_slope": slope(rows),
    }
    return {name: round(row[name], 4) if isinstance(row[name], float) else row[name] for name in COLUMNS}


def read_numbers(path: Path, needed: tuple[str, ...]) -> dict[str, int]:
    found = dict(line.split("\t")[:2] for line in path.read_text().splitlines() if "\t" in line)
    return {name: int(found[name]) for name in needed}


def write_table(path: Path, columns: list[str], rows: list[list]) -> None:
    with path.open("w", newline="") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(columns)
        writer.writerows([["" if value is None else value for value in row] for row in rows])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("samples", type=Path)
    parser.add_argument("qc", type=Path)
    parser.add_argument("table", type=Path)
    parser.add_argument("decay", type=Path)
    args = parser.parse_args()

    with args.samples.open() as stream:
        enzymes = {row["sample"]: row["enzyme"] for row in csv.DictReader(stream, delimiter="\t")}
    quality, curves = {}, {}
    for name, enzyme in enzymes.items():
        needed = ("total", "total_mapped", "total_dups", "total_nodups")
        library = read_numbers(args.qc / f"{name}.library.txt", needed)
        left_out = read_numbers(args.qc / f"{name}.left_out.tsv", ("mitochondrial", "decoy", "same_fragment"))
        contacts = json.loads((args.qc / f"{name}.contacts.json").read_text())["no_filter"]
        curves[name] = decay(contacts)
        quality[name] = one_row(enzyme, library, left_out, contacts, curves[name])

    write_table(args.table, ["sample", *COLUMNS], [[name, *row.values()] for name, row in quality.items()])
    columns = list(next(iter(curves.values()))[0])
    write_table(
        args.decay,
        ["sample", *columns],
        [[name, *row.values()] for name, rows in curves.items() for row in rows],
    )

    table = {
        "id": "contacts_quality",
        "section_name": "Quality of the samples",
        "plot_type": "table",
        "pconfig": {"id": "contacts_quality_plot", "title": "Contacts: quality", "namespace": "contacts"},
        "headers": {
            name: {"title": name.replace("_", " "), "description": text} for name, text in COLUMNS.items()
        },
        "data": quality,
    }
    curve = {
        "id": "contacts_decay",
        "section_name": "Contacts and distance",
        "description": "How often two bases of one chromosome touch, by their distance. The curve should fall evenly. A "
        "bump below 1 kb is DNA that was not ligated.",
        "plot_type": "linegraph",
        "pconfig": {
            "id": "contacts_decay_plot",
            "title": "Contacts: frequency by distance",
            "xlab": "Distance",
            "ylab": "Frequency",
            "xlog": True,
            "ylog": True,
        },
        "data": {
            name: {
                round(middle(r)): r["frequency"] for r in rows if r["distance_from"] >= 100 and r["contacts"]
            }
            for name, rows in curves.items()
        },
    }
    for content in (table, curve):
        (args.qc / f"{content['id']}_mqc.json").write_text(json.dumps(content) + "\n")


if __name__ == "__main__":
    main()
