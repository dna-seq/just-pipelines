import csv
import json
import sys
from pathlib import Path

import count_cpgs
import describe_calls
import methylation_report

CONVERSION = ["sample", "scope", "CpH_conv_rate", "CpG_meth_rate", "frac_unconverted"]
MASKS = ["r1_mask_5p", "r2_mask_5p", "se_mask_5p", "se_mask_3p"]


def write(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="") as out:
        writer = csv.DictWriter(out, list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def test_report_of_pairs_and_of_single_rrbs_reads(tmp_path, monkeypatch) -> None:
    qc = tmp_path / "qc"
    qc.mkdir()
    write(tmp_path / "samples.tsv", [{"sample": "a", "library": "wgbs"}, {"sample": "b", "library": "rrbs"}])
    scopes = {"genome": (0.985, 0.7, 0.01), "MT": (0.995, 0.005, 0), "lambda": (0.996, 0.004, 0)}
    conversion = [dict(zip(CONVERSION, ("a", scope, *v), strict=True)) for scope, v in scopes.items()]
    write(
        qc / "a.methylsieve.summary.tsv",
        [r | dict(zip(MASKS, (0, 9, 0, 0), strict=True)) for r in conversion],
    )
    write(qc / "b.methylsieve.summary.tsv", [conversion[0] | dict.fromkeys(MASKS, "")])
    counts = {
        "cpgs_in_genome": 200, "cpgs_covered": 100, "cpgs_covered_10x": 50, "reads_on_cpgs": 1000,
        "methylated_reads": 700, "positions_left_out_as_variants": 3,
    }  # fmt: skip
    for sample in ("a", "b"):
        write(qc / f"{sample}.cpgs.tsv", [counts])
    write(qc / "a.duplicate-metrics.tsv", [{"frac_duplicates": 0.1}])
    curve = {"read": "R1", "end": "5p", "context": "CpG", "cycle": 1, "n_total": 100, "frac_methylation": 0.6}
    write(
        qc / "a.methylsieve.mbias.tsv",
        [curve, curve | {"context": "CpA"}, curve | {"cycle": 2, "n_total": 3}],
    )

    arguments = ["", str(tmp_path / "samples.tsv"), "MT", str(qc), str(tmp_path / "summary.tsv")]
    monkeypatch.setattr(sys, "argv", arguments)
    methylation_report.main()

    pairs, rrbs = methylation_report.rows(tmp_path / "summary.tsv")
    assert (pairs["cpg_methylation"], pairs["conversion"], pairs["conversion_mitochondria"]) == (
        "70.00", "98.50", "99.50",
    )  # fmt: skip
    assert (pairs["conversion_controls"], pairs["masked_bases"]) == ("lambda 99.60", "0, 9")
    assert (pairs["duplicates"], pairs["cpgs_covered"], pairs["mean_reads_per_cpg"]) == (
        "10.00",
        "50.00",
        "10.0",
    )
    assert (rrbs["duplicates"], rrbs["masked_bases"], rrbs["conversion_controls"]) == ("", "", "")
    assert json.loads((qc / "bias_mqc.json").read_text())["data"] == {"a R1": {"1": 60.0}}


def test_cpgs_are_counted_across_line_breaks(tmp_path, monkeypatch, capsys) -> None:
    (tmp_path / "ref.fa").write_text(">1 text\nACGTC\nGcgA\n>2\nCCC\nTGG\n")
    monkeypatch.setattr(sys, "argv", ["", str(tmp_path / "ref.fa")])
    count_cpgs.main()
    assert capsys.readouterr().out == "1\t3\n2\t0\n"


def test_description_of_the_calls(tmp_path) -> None:
    write(
        tmp_path / "a.cpgs.tsv",
        [{"cpgs_in_genome": 9, "cpgs_covered": 5, "positions_left_out_as_variants": 2}],
    )
    ends = dict(zip(MASKS, (0, 3, "", ""), strict=True))
    write(tmp_path / "a.methylsieve.summary.tsv", [{"scope": "MT"} | ends, {"scope": "genome"} | ends])
    (tmp_path / "sources.json").write_text('{"assembly": "A1", "sources": []}')
    (tmp_path / "ref.dict").write_text(
        "@HD\tVN:1.0\n@SQ\tSN:1\tLN:50\tM5:abc\tUR:ref.fa\n@SQ\tSN:lambda\tLN:7\tM5:d\n"
    )
    calls = tmp_path / "a.CpG.bedmethyl.gz"
    calls.write_bytes(b"x")
    qc = tmp_path / "qc"
    qc.mkdir()
    for name in ("a.cpgs.tsv", "a.methylsieve.summary.tsv"):
        (tmp_path / name).rename(qc / name)
    common = ("g", tmp_path, "0.25", "true", "lambda,pUC19", calls, qc)
    about = describe_calls.describe("a", "emseq", *common)
    assert about["reference"]["sequences"]["1"] == {"length": 50, "md5": "abc"}
    assert about["positions"]["sequences_left_out"] == ["lambda"]
    assert about["reads"]["bases_not_counted"]["start_of_read_2"] == 3
    assert about["reads"]["bases_not_counted"]["start_of_single_reads"] is None
    assert about["made_by"]["commit"] is None and about["made_by"]["sha256_of_code"] is None
    assert (about["reads"]["duplicates"], about["variants"]["left_out"]) == ("left out", 2)
    assert "cannot be told apart" in describe_calls.describe("a", "rrbs", *common)["reads"]["duplicates"]


def test_the_description_names_the_limits_that_the_calls_use() -> None:
    script = Path(describe_calls.__file__).with_name("methylation_calls.sh").read_text()
    assert f"--minOppositeDepth {describe_calls.MIN_OPPOSITE_DEPTH} " in script
    commands = [line for line in script.splitlines() if line.startswith("MethylDackel")]
    assert commands and not any(
        f" {option} " in line for line in commands for option in ("-q", "-p", "--keepDupes")
    )
