import json
from pathlib import Path

import pytest
from quality_table import raw_reads, write_warnings


def test_raw_reads_are_counted_before_anything_is_left_out(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    Path("lanes").mkdir()
    Path("qc").mkdir()
    Path("lanes/a.tsv").write_text("fastq\ta.1\tx\t-\nfastq\ta.2\ty\t-\n")
    for lane, reads in (("a.1", 90), ("a.2", 50)):
        report = {"read1_before_filtering": {"total_reads": reads}}
        Path(f"qc/{lane}.fastp.json").write_text(json.dumps(report))
    assert raw_reads("a") == 140
    Path("qc/a.1.filter.tsv").write_text("barcode\t-\nreads\t100\ncut\t0\ntoo short\t10\n")
    assert raw_reads("a") == 150


def test_warnings_go_to_the_log_and_the_report(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    out = tmp_path / "warnings.json"
    write_warnings({"a": ["x", "y"], "b": []}, "text", out)
    assert capsys.readouterr().out == "WARNING: a: x\nWARNING: a: y\n"
    data = json.loads(out.read_text())["data"]
    assert data == {"a": {"warnings": "x; y"}, "b": {"warnings": "nothing unusual"}}
    write_warnings({}, "text", out)
    assert not out.exists()
