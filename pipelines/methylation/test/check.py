"""Compare the methylation levels of the synthetic runs with the levels that were put in."""

import argparse
import csv
import gzip
import hashlib
import json
import sys
from collections import defaultdict
from dataclasses import dataclass
from math import sqrt
from pathlib import Path

from synthetic import results_on_decoy

NUCLEAR = {"1", "2", "X", "Y"}
DEPTH = 10  # reads a CpG needs to be compared with its true level


@dataclass(frozen=True)
class Expected:
    methylated: float  # level that is measured at a fully methylated CpG
    unmethylated: float  # and at one without methylation
    conversion: float  # outside CpGs, in the spike-in, in percent
    covered: float  # least share of the CpGs with DEPTH reads
    duplicates: float | None  # percent


# The conversion counts all molecules, also the 1 % that escaped it: 0.99 * 99.5.
# The library "emseq" has single reads. 5 % are copies, and so many start at the same base of the same strand by
# chance that 11.8 % look like duplicates (without the other end, nothing tells them apart).
EXPECTED = {
    "wgbs": Expected(1.0, 0.005, 98.5, 0.95, 10),
    "emseq": Expected(1.0, 0.005, 98.5, 0.90, 11),
    "taps": Expected(0.97, 0.003, 0.3, 0.90, 5),
    "rrbs": Expected(1.0, 0.005, 98.5, 0.05, None),
}


def table(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def check(sample: str, run: Path, truth: list[dict[str, str]], summary: dict[str, str]) -> list[str]:
    problems: list[str] = []

    def expect(what: str, value: float, low: float, high: float) -> None:
        good = low <= value <= high
        print(f"  {'ok  ' if good else 'FAIL'} {what}: {value:.4g} (expected {low:.4g} to {high:.4g})")
        if not good:
            problems.append(f"{sample}: {what} is {value:.4g}")

    expected = EXPECTED[summary["library"]]
    print(f"{sample} ({summary['library']})")
    calls: dict[tuple[str, int], tuple[int, int]] = {}
    with gzip.open(run / "results" / f"{sample}.CpG.bedmethyl.gz", "rt") as stream:
        for line in stream:
            fields = line.rstrip("\n").split("\t")
            assert len(fields) == 18, line
            depth, percent, methylated, unmethylated = (
                int(fields[9]),
                float(fields[10]),
                *map(int, fields[11:13]),
            )
            assert depth == methylated + unmethylated and abs(percent - 100 * methylated / depth) < 0.01, line
            calls[fields[0], int(fields[1])] = (methylated, depth)

    places = {(row["contig"], int(row["position"])): row for row in truth}
    expect("calls that are not a CpG of the reference", len(set(calls) - set(places)), 0, 0)
    expect("calls in spike-ins", sum(contig in ("lambda", "pUC19") for contig, _ in calls), 0, 0)

    about = json.loads((run / "results" / f"{sample}.CpG.json").read_text())
    table_file = run / "results" / about["file"]["name"]
    same = hashlib.sha256(table_file.read_bytes()).hexdigest() == about["file"]["sha256"]
    expect("the description belongs to the table", same, 1, 1)
    expect(
        "CpGs with reads in the description",
        about["positions"]["with_reads"],
        *[sum(c != "MT" for c, _ in calls)] * 2,
    )
    rule = about["reads"]["duplicates"]
    expect(
        "the description says what happened to duplicates",
        (rule == "left out") == (expected.duplicates is not None),
        1,
        1,
    )
    ends = sorted(value for value in about["reads"]["bases_not_counted"].values() if value)
    in_summary = sorted(int(v) for v in summary["masked_bases"].split(", ") if v and int(v))
    expect("masked bases as in the summary", ends == in_summary, 1, 1)

    left_out: dict[tuple[str, int], int] = {}
    with gzip.open(run / "results" / f"{sample}.CpG.left_out.tsv.gz", "rt") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            assert row["reason"] == "variant" and int(row["end"]) == int(row["start"]) + 1, row
            assert int(row["reads"]) == int(row["methylated"]) + int(row["unmethylated"]) > 0, row
            left_out[row["contig"], int(row["start"])] = int(row["reads"])
    expect("CpGs both counted and left out", len(set(left_out) & set(calls)), 0, 0)
    expect("left out, but no CpG of the reference", len(set(left_out) - set(places)), 0, 0)
    expect("left out in spike-ins", sum(contig in ("lambda", "pUC19") for contig, _ in left_out), 0, 0)
    if expected.covered > 0.5:
        true = sum(place in places and places[place]["variant"] != "-" for place in left_out)
        expect("share of the CpGs left out that are variants", true / max(1, len(left_out)), 0.98, 1)
        both = [p for p, row in places.items() if row["variant"] == "both" and p[0] in NUCLEAR]
        expect(
            "share of variants in both copies named as left out",
            sum(p in left_out for p in both) / len(both),
            0.9,
            1,
        )

    levels: dict[float, list[tuple[int, int]]] = defaultdict(list)
    seen = {"-": 0, "one": 0, "both": 0}
    total = dict.fromkeys(seen, 0)
    for place, row in places.items():
        if place[0] not in NUCLEAR:
            continue
        methylated, depth = calls.get(place, (0, 0))
        total[row["variant"]] += 1
        seen[row["variant"]] += depth >= DEPTH
        if row["variant"] == "-" and depth >= DEPTH:
            levels[float(row["level"])].append((methylated, depth))
    expect(f"share of CpGs with {DEPTH} reads", seen["-"] / total["-"], expected.covered, 1)
    if expected.covered > 0.5:
        expect("share of variants in one copy still called", seen["one"] / total["one"], 0, 0.08)
        expect("share of variants in both copies still called", seen["both"] / total["both"], 0, 0.02)
    squares = sampling = count = 0.0
    for level, sites in sorted(levels.items()):
        right = level * expected.methylated + (1 - level) * expected.unmethylated
        estimates = [methylated / depth for methylated, depth in sites]
        mean = sum(estimates) / len(estimates)
        expect(f"mean level of {len(sites)} CpGs at {level:g}", mean, right - 0.012, right + 0.012)
        squares += sum((estimate - right) ** 2 for estimate in estimates)
        sampling += sum(right * (1 - right) / depth for _, depth in sites)
        count += len(sites)
    # The error of a single CpG cannot be smaller than that of drawing so few reads; it should not be much larger.
    print(
        f"       error of a single CpG: {sqrt(squares / count):.3f}, from sampling alone {sqrt(sampling / count):.3f}"
    )
    expect("error of a single CpG over the sampling error", sqrt(squares / sampling), 0, 1.15)

    bigwig = run / "check" / f"{sample}.bedGraph"
    values = [line.split("\t") for line in bigwig.read_text().splitlines()]
    same = sum(
        abs(100 * calls[c, int(s)][0] / calls[c, int(s)][1] - float(v)) < 0.01 for c, s, _, v in values
    )
    expect("bigWig values as in the table", same / len(calls), 1, 1)

    if expected.duplicates is None:
        expect("duplicates marked", float(summary["duplicates"] or 0), 0, 0)
        return problems
    controls = dict(item.split(" ") for item in summary["conversion_controls"].split(", "))
    methylation = dict(item.split(" ") for item in summary["cpg_methylation_controls"].split(", "))
    # Molecules escape as a whole, and the spike-in has only some 4000 of them: three standard errors are 0.47.
    near = 0.5 if expected.conversion > 50 else 0.15
    expect(
        "conversion, lambda",
        float(controls["lambda"]),
        expected.conversion - near,
        expected.conversion + near,
    )
    mitochondria = float(summary["conversion_mitochondria"])
    expect("conversion, mitochondria", mitochondria, expected.conversion - near, expected.conversion + near)
    right = 100 * expected.methylated
    expect("CpG methylation of pUC19", float(methylation["pUC19"]), right - 1.5, right + 1.5)
    if expected.conversion > 50:
        expect("molecules that escaped the conversion", float(summary["unconverted_molecules"]), 0.8, 1.2)
    expect("duplicates", float(summary["duplicates"]), expected.duplicates - 1, expected.duplicates + 3)
    return problems


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("truth", type=Path)
    parser.add_argument("run", type=Path)
    parser.add_argument("samples", nargs="+")
    args = parser.parse_args()
    truth = table(args.truth)
    summary = {row["sample"]: row for row in table(args.run / "results" / "methylation_summary.tsv")}
    problems = [p for sample in args.samples for p in check(sample, args.run, truth, summary[sample])]
    problems += [f"{name} has results on the decoy" for name in results_on_decoy(args.run / "results")]
    if not (args.run / "results" / "quality_report.html").exists():
        problems.append("no quality report")
    if problems:
        sys.exit("\n".join(["Problems:", *problems]))
    print("All as expected.")


if __name__ == "__main__":
    main()
