import csv
import json
import sys
from pathlib import Path

import count_cpgs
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
        [r | dict(zip(MASKS, (0, 9, "", ""), strict=True)) for r in conversion],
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
