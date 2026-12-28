import pytest
from main_chromosomes import main_chromosomes
from synthetic import a_chromosome

from just_pipelines.genomes import known_genomes, load_genome


@pytest.mark.parametrize("name", known_genomes())
def test_unplaced_sequences_and_mitochondria_are_no_chromosomes(name: str) -> None:
    genome = load_genome(name)[0].model_dump()
    others = [genome["mito_contig"], "KI270728.1", "JAAUVH010000259.1", "chrUn_X", "EBV"]
    wanted = [a_chromosome(name), *filter(None, (genome["x_contig"], genome.get("y_contig")))]
    assert main_chromosomes(genome, [*wanted, *others]) == wanted
