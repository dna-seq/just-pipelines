"""Compare the results of the synthetic runs with the variants that were put in."""

import argparse
import csv
import gzip
import json
import sys
from pathlib import Path
from statistics import median

from synthetic import results_on_decoy, sites_without_call

MITO = "MT"
HAPLOID = {"X", "Y"}
SMALL = 50
SINGLE = "single"  # samples of single reads start with this


def read_vcf(path: Path) -> dict[tuple[str, int, str, str], dict[str, str]]:
    calls = {}
    with gzip.open(path, "rt") as stream:
        for line in stream:
            if line.startswith("#"):
                continue
            contig, position, _, ref, alts, _, keep, _, keys, values = line.rstrip("\n").split("\t")[:10]
            fields = dict(zip(keys.split(":"), values.split(":"), strict=False)) | {"FILTER": keep}
            for alt in alts.split(","):
                calls[contig, int(position), ref, alt] = fields
    return calls


def structural_variants_in_report(results: Path, sample: str) -> str:
    """What the table of the quality report says about the structural variants of a sample."""
    table = results / "results" / "quality_report_data" / "multiqc_structural_variants_table.txt"
    header, *rows = [line.split("\t") for line in table.read_text().splitlines()]
    return next((row[header.index("state")] for row in rows if row[0] == sample), "nothing")


def library_warning_in_report(results: Path, sample: str) -> bool:
    """Whether the quality report has the row that says what is unusual about the library."""
    table = results / "results" / "quality_report_data" / "multiqc_library_warnings_table.txt"
    return any(line.split("\t")[0] == sample for line in table.read_text().splitlines()[1:])


def check(sample: str, results: Path, truth: list[dict[str, str]]) -> list[str]:
    problems = (
        [] if library_warning_in_report(results, sample) else ["no row about the library in the report"]
    )
    calls = read_vcf(results / "results" / f"{sample}.vcf.gz")
    passed = {key: f for key, f in calls.items() if f["FILTER"] in ("PASS", ".")}
    expected = set()
    for row in truth:
        key = (row["contig"], int(row["position"]), row["ref"], row["alt"])
        fraction = float(row["fraction"])
        if len(row["ref"]) > SMALL:
            continue
        expected.add(key)
        low = key[0] == MITO and fraction < 0.05
        if low:  # reported, but marked as not reliable
            expected.discard(key)
            if calls.get(key, {}).get("FILTER") != "low_fraction":
                problems.append(f"{key[0]}:{key[1]} at fraction {fraction} should be marked low_fraction")
            continue
        call = passed.get(key)
        if call is None:
            state = calls[key]["FILTER"] if key in calls else "not called"
            problems.append(f"missed {key[0]}:{key[1]} {key[2]}>{key[3]} at fraction {fraction} ({state})")
            continue
        genotype = call["GT"].replace("|", "/")
        if key[0] == MITO:
            right = {"1"} if fraction > 0.55 else {"0/1"} if fraction < 0.45 else {"1", "0/1"}
            if abs(float(call["AF"]) - fraction) > 0.08:
                problems.append(f"{key[0]}:{key[1]} has fraction {call['AF']}, expected {fraction}")
        elif key[0] in HAPLOID:
            right = {"1"}
        else:
            right = {"1/1"} if fraction == 1.0 else {"0/1", "1/0"}
        if genotype not in right:
            problems.append(
                f"{key[0]}:{key[1]} has genotype {genotype}, expected {' or '.join(sorted(right))}"
            )
    extra = sorted(set(passed) - expected)
    problems += [f"extra call {c}:{p} {r}>{a} {passed[c, p, r, a]}" for c, p, r, a in extra]

    large = [r for r in truth if len(r["ref"]) > SMALL]
    file = results / "results" / f"{sample}.sv.vcf.gz"
    told = structural_variants_in_report(results, sample)
    if sample.startswith(SINGLE):
        large, found = [], {}
        if file.exists() or not told.startswith("not called"):
            problems.append(f"structural variants of single reads: file {file.exists()}, report {told!r}")
    else:
        found = read_vcf(file)
        if told != "called from pairs":
            problems.append(f"the report says of its structural variants: {told!r}")
    for row in large:
        near = [k for k in found if k[0] == row["contig"] and abs(k[1] - int(row["position"])) < 20]
        if not near:
            problems.append(f"missed structural variant {row['contig']}:{row['position']}")
    copies = json.loads((results / "qc" / f"{sample}.copies.json").read_text())
    if copies["sex_chromosomes"] != "XY":
        problems.append(f"sex chromosomes are {copies['sex_chromosomes']}, expected XY")
    for name in ("x_copies", "y_copies"):
        if copies[name] is None or not 0.9 <= copies[name] <= 1.1:
            problems.append(f"{name} is {copies[name]}, expected 1")
    if not 145 < copies["mitochondrial_copies_per_cell"] < 200:  # 2 x 3000 / 35
        problems.append(
            f"mitochondrial copies are {copies['mitochondrial_copies_per_cell']}, expected about 171"
        )
    header, values = (line.split("\t") for line in (results / "qc" / f"{sample}.wgs-metrics.txt").open())
    depth = float(values[header.index("median_coverage")])
    if not 25 < depth < 40:
        problems.append(f"median coverage is {depth}, expected about 33")
    mito_depth = median([int(f["DP"]) for key, f in calls.items() if key[0] == MITO] or [0])
    if mito_depth < 1500:
        problems.append(f"mitochondrial calls rest on {mito_depth} reads, expected about 2500")
    without, shown, kept = sites_without_call(results, sample)
    if without != shown:
        problems.append(f"{without} sites have no call, the report says {shown}")
    if not kept:
        problems.append("the final VCF lacks sites without a call, or their filter is not NoCall")
    print(
        f"{sample}: {len(expected)} small variants expected, {len(passed)} passed, {without} without a call, {len(problems)} problems"
    )
    return [f"{sample}: {p}" for p in problems]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("truth", type=Path)
    parser.add_argument("results", type=Path, help="run folder")
    parser.add_argument("samples", nargs="+")
    args = parser.parse_args()
    with args.truth.open() as stream:
        truth = list(csv.DictReader(stream, delimiter="\t"))
    problems = [p for sample in args.samples for p in check(sample, args.results, truth)]
    problems += [f"{name} has results on the decoy" for name in results_on_decoy(args.results / "results")]
    print("\n".join(problems))
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
