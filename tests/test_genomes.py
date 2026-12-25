import tomllib

import pytest
from pydantic import ValidationError

from just_pipelines.genomes import Genome
from just_pipelines.rundir import _genome_toml

MINIMAL = {
    "name": "x",
    "scientific_name": "X",
    "assembly": "x1",
    "mito_contig": "MT",
    "autosome_pattern": "^[0-9]+$",
    "sources": [{"url": "x.fa"}],
}


def test_mito_mask_takes_positions_and_ranges() -> None:
    genome = Genome.model_validate(MINIMAL | {"mito_mask": [7, [3, 5], 4]})
    assert genome.mito_mask_positions == [3, 4, 5, 7]
    assert tomllib.loads(_genome_toml(genome))["mito_mask"] == [7, [3, 5], 4]


@pytest.mark.parametrize("entry", [0, [5, 3], [0, 3], [1, 2, 3]])
def test_wrong_mito_masks_are_refused(entry: object) -> None:
    with pytest.raises(ValidationError):
        Genome.model_validate(MINIMAL | {"mito_mask": [entry]})
