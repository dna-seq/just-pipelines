import pytest
from main_chromosomes import main_chromosomes

from just_pipelines.genomes import known_genomes, load_genome


@pytest.mark.parametrize("name", known_genomes())
def test_unplaced_sequences_and_mitochondria_are_no_chromosomes(name: str) -> None:
    genome = load_genome(name)[0].model_dump()
    first = "A1" if name == "cat" else "1"
    first = f"chr{first}" if genome["x_contig"].startswith("chr") else first
    others = [genome["mito_contig"], "KI270728.1", "JAAUVH010000259.1", "chrUn_X", "EBV"]
    wanted = [first, *filter(None, (genome["x_contig"], genome.get("y_contig")))]
    assert main_chromosomes(genome, [*wanted, *others]) == wanted
