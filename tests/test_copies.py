import json
import os
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
from copies import summarise

from just_pipelines.genomes import GENOMES_DIR, REPO

HUMAN = tomllib.loads((GENOMES_DIR / "human.toml").read_text())


@pytest.mark.parametrize(
    ("x", "y", "expected"), [(30, 0, "XX"), (15, 15, "XY"), (30, 15, "unknown"), (22.5, 0, "unknown")]
)
def test_sex_chromosomes_from_reads(x: float, y: float, expected: str) -> None:
    density = {"1": 30.0, "2": 31.0, "X": x, "Y": y, "MT": 9000.0}
    assert summarise(density, HUMAN, "unknown")["sex_chromosomes"] == expected


def test_sample_sheet_wins_and_copies_are_per_cell() -> None:
    density = {"1": 30.0, "2": 30.0, "X": 30.0, "Y": 0.0, "MT": 9000.0}
    result = summarise(density, HUMAN, "XY")
    assert result["sex_chromosomes"] == "XY"
    assert result["sex_chromosomes_from_reads"] == "XX"
    assert result["mitochondrial_copies_per_cell"] == 600


def _copies_from_reads(folder: Path, reads: dict[str, float], sex: str = "unknown") -> dict:
    """Run read_density.sh and copies.py on reads that are evenly spread, so many on 1 kb of each chromosome."""
    sizes = {"1": 100_000, "2": 100_000, "X": 100_000, "Y": 60_000, "MT": 16_000, "gap": 0}
    (folder / "contigs.tsv").write_text("".join(f"{name}\t{max(n, 9)}\t{n}\n" for name, n in sizes.items()))
    lines = [
        f"r\t0\t{name}\t{int(number * 1000 / per_kb) + 1}\n"
        for name, per_kb in reads.items()
        for number in range(int(sizes[name] / 1000 * per_kb))
    ]
    (folder / "reads.sam").write_text("".join(lines))
    # Stands in for samtools, which exists only in the container.
    tool = folder / "samtools"
    tool.write_text(
        f'#!/bin/sh\n[ "$1" = idxstats ] && printf "1\\t100000\\t9\\t0\\n" || cat {folder}/reads.sam\n'
    )
    tool.chmod(0o755)
    script = REPO / "pipelines/dna/scripts/read_density.sh"
    subprocess.run(
        ["bash", script, "x.cram", folder, "MT", "1", folder / "density.tsv", folder / "idxstats.tsv"],
        env=os.environ | {"PATH": f"{folder}:{os.environ['PATH']}"},
        check=True,
    )
    command = [REPO / "modules/scripts/copies.py", folder / "density.tsv", GENOMES_DIR / "human.toml", sex]
    subprocess.run([sys.executable, *command, folder / "copies.json"], check=True)
    return json.loads((folder / "copies.json").read_text())


def test_a_chromosome_without_reads_has_no_copies(tmp_path: Path) -> None:
    found = _copies_from_reads(tmp_path, {"1": 20, "2": 20, "X": 20, "MT": 1000})
    assert (found["x_copies"], found["y_copies"]) == (2, 0)
    assert found["sex_chromosomes"] == "XX"
    assert found["mitochondrial_copies_per_cell"] == 100
    assert "gap" not in (tmp_path / "density.tsv").read_text()


def test_reads_of_one_chromosome_say_nothing_about_the_sex(tmp_path: Path) -> None:
    found = _copies_from_reads(tmp_path, {"2": 20})
    assert (found["x_copies"], found["y_copies"]) == (0, 0)
    assert found["sex_chromosomes"] == "unknown"


def test_no_reads_at_all(tmp_path: Path) -> None:
    found = _copies_from_reads(tmp_path, {})
    assert found["x_copies"] is None and found["sex_chromosomes"] == "unknown"
