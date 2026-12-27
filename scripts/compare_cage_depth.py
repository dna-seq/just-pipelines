"""Compare CAGE mapping yields from saved metadata, without reopening reads.

Pass the directory of ENCODE experiment JSON files and one or more ends run
directories. Each row represents one single-end library.
A missing or ambiguous match is an error, never a zero. The output is TSV.
"""

import argparse
import csv
import json
import re
import sys
from pathlib import Path


def accession(item: str | dict) -> str:
    if isinstance(item, dict):
        return item["accession"]
    return item.strip("/").split("/")[-1]


def positive_count(value: int, name: str) -> int:
    if type(value) is not int or value <= 0:
        raise ValueError(f"invalid {name}: {value!r}")
    return value


def fraction(unique: int, total: int) -> float:
    if type(unique) is not int or not 0 <= unique <= total:
        raise ValueError(f"invalid unique count {unique!r} for {total} reads")
    return unique / total


def compare(sample: str, fastqs: set[str], experiment: dict, log: str, assembly: str) -> dict:
    files = [f for f in experiment["files"] if isinstance(f, dict) and f.get("status") == "released"]
    if experiment.get("assay_term_name") != "CAGE":
        raise ValueError(f"{sample}: expected CAGE metadata")
    reads = [f for f in files if f["accession"] in fastqs and f["file_format"] == "fastq"]
    if (
        not fastqs
        or {f["accession"] for f in reads} != fastqs
        or len(reads) != len(fastqs)
        or any(f.get("run_type") != "single-ended" for f in reads)
    ):
        raise ValueError(f"{sample}: expected released single-ended FASTQs")
    raw = sum(positive_count(f["read_count"], "FASTQ count") for f in reads)
    fastq = ",".join(sorted(fastqs))
    inputs = {
        f["accession"] for f in experiment["files"] if isinstance(f, dict) and f.get("file_format") == "fastq"
    }
    # Match the entire set of FASTQs in the experiment, including all lanes.
    if any(not isinstance(f, dict) for f in experiment["files"]):
        raise ValueError(f"{sample}: incomplete experiment files")
    matches = [
        f
        for f in files
        if f.get("assembly") == assembly
        and f.get("output_type") == "alignments"
        and f["file_format"] == "bam"
        and {accession(x) for x in f.get("derived_from", [])} & inputs == fastqs
    ]
    if len(matches) != 1:
        raise ValueError(f"{sample}: found {len(matches)} released {assembly} alignments for {fastq}")
    bam = matches[0]
    parents = {accession(x) for x in bam["derived_from"]}
    external = {accession(x) for x in experiment.get("contributing_files", [])}
    if parents - fastqs - external:
        raise ValueError(f"{sample}: unresolved alignment inputs")
    key = "Uniquely mapped reads number"
    start = "Number of input reads"
    metrics = [q for q in bam.get("quality_metrics", []) if isinstance(q, dict) and key in q and start in q]
    if len(metrics) != 1:
        raise ValueError(f"{sample}: expected one ENCODE STAR report")
    values = {}
    for line in log.splitlines():
        field, sep, value = line.partition("|")
        if sep and field.strip() in (start, key):
            if field.strip() in values:
                raise ValueError(f"{sample}: repeated STAR field {field.strip()}")
            values[field.strip()] = int(value.strip())
    row = {"sample": sample, "fastq": fastq, "alignment": bam["accession"], "raw": raw}
    for label, report in (("encode", metrics[0]), ("local", values)):
        total = positive_count(report[start], "STAR input")
        if total > raw:
            raise ValueError(f"{sample}: STAR input exceeds FASTQ count")
        row[f"{label}_input"] = total
        row[f"{label}_unique"] = report[key]
        row[f"{label}_per_input"] = fraction(report[key], total)
        row[f"{label}_per_raw"] = fraction(report[key], raw)
    return row


def rows(metadata: Path, runs: list[Path], assembly: str):
    seen = set()
    for run in runs:
        with (run / "results/samples.tsv").open(newline="") as stream:
            for info in csv.DictReader(stream, delimiter="\t"):
                if info["assay"].lower() != "cage":
                    continue
                sample = info["sample"]
                names = info["reads1"].split(",")
                if Path(sample).name != sample or not all(
                    re.fullmatch(r"ENCFF[A-Z0-9]{6}\.fastq\.gz", name) for name in names
                ):
                    raise ValueError(f"{sample}: expected FASTQ accessions and a plain sample name")
                fastqs = {name.split(".")[0] for name in names}
                if len(fastqs) != len(names) or seen & fastqs:
                    raise ValueError(f"{sample}: repeated FASTQ")
                seen.update(fastqs)
                experiment = info["note_experiment"]
                if not re.fullmatch(r"ENCSR[A-Z0-9]{6}", experiment):
                    raise ValueError(f"{sample}: invalid experiment accession")
                data = json.loads((metadata / f"{experiment}.json").read_text())
                if data["accession"] != experiment:
                    raise ValueError(f"{sample}: experiment mismatch")
                log = (run / "qc" / f"{sample}.Log.final.out").read_text()
                yield {"experiment": experiment, **compare(sample, fastqs, data, log, assembly)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path)
    parser.add_argument("runs", type=Path, nargs="+")
    parser.add_argument("--assembly", default="GRCh38")
    args = parser.parse_args()
    try:
        records = list(rows(args.metadata, args.runs, args.assembly))
    except (ValueError, KeyError, OSError) as exc:
        parser.error(str(exc))
    if not records:
        parser.error("no CAGE samples")
    writer = csv.DictWriter(sys.stdout, fieldnames=list(records[0]), delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)


if __name__ == "__main__":
    main()
