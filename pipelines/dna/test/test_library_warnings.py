import json
import subprocess
import sys
from pathlib import Path

from library_warnings import warnings

SCRIPT = Path(__file__).parents[1] / "scripts/library_warnings.py"
GOOD = ({"mean_coverage": "27.39"}, {"frac_aligned": "0.99", "frac_chimeras": "0.004"})
GC = {"at_dropout": "1.86", "gc_dropout": "0.002"}


def test_a_good_library_gets_no_warning() -> None:
    assert warnings(*GOOD, GC) == []


def test_each_sign_gives_its_own_warning() -> None:
    assert "A and T" in warnings(*GOOD, GC | {"at_dropout": "8.58"})[0]
    assert "G and C" in warnings(*GOOD, GC | {"gc_dropout": "3.2"})[0]
    bad = warnings({"mean_coverage": "7.88"}, {"frac_aligned": "0.774", "frac_chimeras": "0.037"}, GC)
    assert [text.split(":")[0] for text in bad] == [
        "mean depth only 7.9",
        "only 77% of the reads align",
        "3.7% of the reads are joined from two places",
    ]


def test_table_takes_the_row_of_all_reads(tmp_path: Path) -> None:
    (tmp_path / "a.wgs-metrics.txt").write_text("sample\tmean_coverage\na\t30\n")
    (tmp_path / "a.gcbias-summary.txt").write_text("sample\tat_dropout\tgc_dropout\na\t1\t1\n")
    rows = "a\tread1\t0.99\t0.001\na\tpair\t0.5\t0.001\n"
    (tmp_path / "a.alignment-metrics.txt").write_text(
        "sample\tcategory\tfrac_aligned\tfrac_chimeras\n" + rows
    )
    out = tmp_path / "out.json"
    subprocess.run([sys.executable, SCRIPT, tmp_path, out, "a", "a"], check=True)  # two lanes, one sample
    data = json.loads(out.read_text())["data"]
    assert list(data) == ["a"] and data["a"]["warnings"].startswith("only 50%")
