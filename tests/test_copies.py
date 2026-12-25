import tomllib

import pytest
from copies import summarise

from just_pipelines.genomes import GENOMES_DIR

HUMAN = tomllib.loads((GENOMES_DIR / "human.toml").read_text())
BASES = {"1": 1000, "2": 1000, "X": 1000, "Y": 100, "MT": 10}


@pytest.mark.parametrize(
    ("x", "y", "expected"), [(300, 0, "XX"), (150, 15, "XY"), (300, 15, "unknown"), (225, 0, "unknown")]
)
def test_sex_chromosomes_from_reads(x: int, y: int, expected: str) -> None:
    reads = {"1": 300, "2": 310, "X": x, "Y": y, "MT": 900}
    assert summarise(reads, BASES, HUMAN, "unknown")["sex_chromosomes"] == expected


def test_sample_sheet_wins_and_copies_are_per_cell() -> None:
    reads = {"1": 300, "2": 300, "X": 300, "Y": 0, "MT": 900}
    result = summarise(reads, BASES, HUMAN, "XY")
    assert result["sex_chromosomes"] == "XY"
    assert result["sex_chromosomes_from_reads"] == "XX"
    assert result["mitochondrial_copies_per_cell"] == 600
