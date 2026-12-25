import tomllib

import pytest
from copies import summarise

from just_pipelines.genomes import GENOMES_DIR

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
