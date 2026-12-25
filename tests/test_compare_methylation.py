import csv
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "scripts" / "compare_methylation.py"


def test_strands_are_added_and_positions_agree(tmp_path: Path) -> None:
    line = "1\t{0}\t{1}\tm\t{2}\t.\t{0}\t{1}\t255,0,0\t{2}\t50.00\t{3}\t{4}\t0\t0\t0\t0\t0\n"
    (tmp_path / "ours.bed").write_text(line.format(99, 100, 20, 10, 10) + line.format(199, 200, 12, 12, 0))
    report = "chr1\t100\t+\t6\t4\tCG\tCGA\nchr1\t101\t-\t4\t6\tCG\tCGA\n"  # one CpG, 10 of 20
    report += "chr1\t300\t+\t15\t0\tCG\tCGA\nchr1\t400\t+\t0\t0\tCG\tCGA\n"
    (tmp_path / "bismark.txt").write_text(report)
    (tmp_path / "places.bed").write_text("chr1\t99\t100\n")
    command = [str(SCRIPT), "ours.bed", "bismark.txt", "out.tsv", "--places", "places.bed"]
    subprocess.run(command, cwd=tmp_path, check=True)
    with (tmp_path / "out.tsv").open() as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    whole, chosen = rows[0], rows[-1]
    assert (whole["cpgs"], whole["mean_difference"], whole["only_ours"], whole["only_bismark"]) == (
        "1",
        "0.0",
        "1",
        "1",
    )
    assert (chosen["cpgs_at"], chosen["cpgs"], chosen["only_ours"]) == ("places (1)", "1", "0")
