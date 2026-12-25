import subprocess
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "scripts" / "compare_ends.py"


def test_counts_are_compared_base_by_base(tmp_path: Path) -> None:
    (tmp_path / "ours.txt").write_text("1\t10\t12\t3\n1\t20\t21\t9\n1\t30\t31\t1\n")
    (tmp_path / "theirs.txt").write_text(
        "chr1\t10\t11\t-3\nchr1\t11\t12\t-3\nchr1\t20\t21\t-9\nchr1\t40\t41\t-1\n"
    )
    done = subprocess.run(
        [str(SCRIPT), "ours.txt", "theirs.txt"], cwd=tmp_path, check=True, capture_output=True, text=True
    )
    lines = done.stdout.splitlines()
    assert lines[0].split()[1:] == ["16", "ends", "on", "4", "bases"]
    assert lines[2] == "same count on 60.0% of all 5 bases"
    values = [float(line.split()[-1]) for line in lines[3:]]
    assert values[0] > 0.95 and max(values[1:]) < 0.5
