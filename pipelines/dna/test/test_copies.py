import tomllib

import pytest
from copies import summarise

from just_pipelines.genomes import GENOMES_DIR

HUMAN = tomllib.loads((GENOMES_DIR / "human.toml").read_text())
BASES = {"chr1": 1000, "chr2": 1000, "chrX": 1000, "chrY": 100, "chrM": 10}


@pytest.mark.parametrize(
    ("x", "y", "expected"), [(300, 0, "XX"), (150, 15, "XY"), (300, 15, "unknown"), (225, 0, "unknown")]
)
def test_sex_chromosomes_from_reads(x: int, y: int, expected: str) -> None:
    reads = {"chr1": 300, "chr2": 310, "chrX": x, "chrY": y, "chrM": 900}
    assert summarise(reads, BASES, HUMAN, "unknown")["sex_chromosomes"] == expected


def test_sample_sheet_wins_and_copies_are_per_cell() -> None:
    reads = {"chr1": 300, "chr2": 300, "chrX": 300, "chrY": 0, "chrM": 900}
    result = summarise(reads, BASES, HUMAN, "XY")
    assert result["sex_chromosomes"] == "XY"
    assert result["sex_chromosomes_from_reads"] == "XX"
    assert result["mitochondrial_copies_per_cell"] == 600
