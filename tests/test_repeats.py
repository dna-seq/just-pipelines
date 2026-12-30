import subprocess
import sys
from pathlib import Path

import polars as pl

from just_pipelines.genomes import REPO

sys.path.insert(0, str(REPO / "modules/scripts"))
import repeats


def kept(*rows: tuple[str, int, str]) -> list[int]:
    table = pl.DataFrame(
        [(contig, start, start + 25, unit) for contig, start, unit in rows],
        schema=["contig", "start", "end", "unit"],
        orient="row",
    )
    return repeats.measurable(table, ["1", "2"])["start"].to_list()


def test_one_name_for_a_unit() -> None:
    assert {repeats.same_unit(u) for u in ("GGAAT", "GAATG", "ATTCC", "TTCCA")} == {"AATGG"}
    assert repeats.same_unit("CAG") == repeats.same_unit("CTG") != repeats.same_unit("CCG")


def test_runs_of_one_base_and_other_contigs_are_left_out() -> None:
    assert kept(
        ("1", 100, "AA"), ("1", 200, "TT"), ("1", 300, "AT"), ("MT", 400, "CA"), ("2", 50, "CAG")
    ) == [
        300,
        50,
    ]


def test_pieces_of_a_satellite_are_left_out() -> None:
    units = ["GGAAT", "GAATG", "TGGAA", "ATTCC"] * 3
    array = [("1", 100_000 + 400 * n, unit) for n, unit in enumerate(units)]
    # Seven of one unit may stand together, another unit between the pieces stays, and so does the same unit far away.
    assert kept(*array[:7]) == [start for _, start, _ in array[:7]]
    assert kept(*array, ("1", 101_000, "CAG"), ("1", 120_000, "GGAAT"), ("2", 100_000, "GGAAT")) == [
        101_000,
        120_000,
        100_000,
    ]
    # Two pieces that begin at one place (never from pytrf) do not double anything.
    assert kept(("1", 5, "CA"), ("1", 5, "CA")) == [5, 5]


def test_the_file_of_pytrf(tmp_path: Path) -> None:
    (tmp_path / "all.bed").write_text(
        "1\t100\t124\tCAG\t3\t8\t24\n1\t300\t330\tAA\t2\t15\t30\nX\t5\t25\tCA\t2\t10\t20\nMT\t5\t25\tCA\t2\t10\t20\n"
    )
    (tmp_path / "nuclear.bed").write_text("1\t0\t1000\nX\t0\t500\n")
    script = REPO / "modules/scripts/repeats.py"
    done = subprocess.run(
        [sys.executable, script, tmp_path / "all.bed", tmp_path / "nuclear.bed"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert done.stdout == "1\t100\t124\tCAG\nX\t5\t25\tCA\n"
    assert done.stderr == "2 of 4 repeats\n"
