"""Exercise the reporting CLI on synthetic metadata only."""

import csv
import io
import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "scripts" / "compare_cage_depth.py"


@pytest.fixture
def report(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "qc").mkdir()
    (tmp_path / "results/samples.tsv").write_text(
        "sample\tassay\tnote_experiment\treads1\n"
        "one\tcage\tENCSR000AAA\tENCFF000AAA.fastq.gz,ENCFF000BBB.fastq.gz\n"
    )
    (tmp_path / "qc/one.Log.final.out").write_text(
        " Number of input reads | 80\n Uniquely mapped reads number | 60\n"
    )
    reads = [
        {
            "accession": acc,
            "status": "released",
            "file_format": "fastq",
            "run_type": "single-ended",
            "read_count": count,
        }
        for acc, count in [("ENCFF000AAA", 30), ("ENCFF000BBB", 70)]
    ]
    alignment = {
        "accession": "ENCFF000CCC",
        "file_format": "bam",
        "status": "released",
        "assembly": "GRCh38",
        "output_type": "alignments",
        "derived_from": ["/files/ENCFF000BBB/", {"accession": "ENCFF000AAA"}, "/files/index/"],
        "quality_metrics": [
            {"mapped": 100},
            {"Number of input reads": 100, "Uniquely mapped reads number": 40},
        ],
    }
    return {
        "accession": "ENCSR000AAA",
        "assay_term_name": "CAGE",
        "contributing_files": ["/files/index/"],
        "files": [*reads, {**alignment, "assembly": "hg19"}, alignment],
    }


def run(tmp_path, report):
    (tmp_path / "ENCSR000AAA.json").write_text(json.dumps(report))
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(tmp_path), str(tmp_path)],
        check=False,
        capture_output=True,
        text=True,
    )


def test_same_raw_denominator_across_lanes(tmp_path, report):
    result = run(tmp_path, report)
    assert result.returncode == 0, result.stderr
    (row,) = csv.DictReader(io.StringIO(result.stdout), delimiter="\t")
    assert row["raw"] == "100"
    assert row["encode_per_raw"] == "0.4"
    assert row["local_per_input"] == "0.75"
    assert row["local_per_raw"] == "0.6"


@pytest.mark.parametrize(
    "case", ["missing_lane", "ambiguous", "unknown", "bad_total", "missing_qc", "repeat"]
)
def test_does_not_publish_partial_results(tmp_path, report, case):
    bam = report["files"][-1]
    if case == "missing_lane":
        bam["derived_from"].pop(0)
    elif case == "ambiguous":
        report["files"].append({**bam, "accession": "ENCFF000DDD"})
    elif case == "unknown":
        bam["derived_from"].append("/files/extra/")
    elif case == "bad_total":
        bam["quality_metrics"][1]["Number of input reads"] = 101
    elif case == "missing_qc":
        (tmp_path / "qc/one.Log.final.out").write_text("Number of input reads | 80\n")
    else:
        sheet = tmp_path / "results/samples.tsv"
        sheet.write_text(sheet.read_text() + sheet.read_text().splitlines(keepends=True)[1])
    result = run(tmp_path, report)
    assert result.returncode == 2 and "error:" in result.stderr
    assert not result.stdout
