import subprocess
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "scripts" / "compare_peaks.py"


def test_overlap_in_both_directions(tmp_path: Path) -> None:
    # 100-200 only touches 200-300, which is no shared base. The decoy does not count.
    (tmp_path / "ours.bed").write_text("1\t100\t200\n1\t500\t600\nX\t50\t60\n2\t10\t20\nEBV\t1\t9\n")
    more = "\t.\t0\t.\t5.1\t-1\t3.2\t50\n"  # narrowPeak
    (tmp_path / "theirs.bed").write_text(
        "#chr\tstart\tend\n"
        + more.join(["chr1\t200\t300", "chr1\t599\t700", "chr1\t650\t800", "chrX\t10\t900", ""])
    )
    done = subprocess.run(
        [str(SCRIPT), "ours.bed", "theirs.bed"], cwd=tmp_path, check=True, capture_output=True, text=True
    )
    lines = [line.split() for line in done.stdout.splitlines()]
    assert [lines[0][-1], lines[1][-1]] == ["4", "3"]
    assert "ours that they have  50.0 %, by chance 0.0 %" in done.stdout
    assert "theirs that we have  66.7 %, by chance 0.0 %" in done.stdout
