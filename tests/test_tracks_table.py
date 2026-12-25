import polars as pl
import pytest
import tracks_table

from just_pipelines.genomes import known_genomes, load_genome


def test_tracks_get_the_columns_of_the_sample_sheet() -> None:
    head = ["sample", "file", "library_size", "strandedness"]
    parts = [
        pl.DataFrame([("b", "b.bw", "5", "reverse")], schema=head, orient="row"),
        pl.DataFrame([("a", "a.bw", "7", "forward")], schema=head, orient="row"),
    ]
    samples = pl.DataFrame(
        {
            "sample": ["a", "b"],
            "sex": ["XX", None],
            "strandedness": ["auto", "auto"],
            "control": ["-", "a"],
            "note_treatment": ["dexamethasone, 4 h", "-"],
            "reads1": ["a_1.fq", "b_1.fq"],
            "alignment": ["-", "-"],
        }
    )
    found = tracks_table.describe(parts, samples)
    assert found.columns == [*head, "sex", "control", "note_treatment", "control_file"]
    assert found.rows() == [
        ("b", "b.bw", "5", "reverse", "-", "a", "-", "a.bw"),
        ("a", "a.bw", "7", "forward", "XX", "-", "dexamethasone, 4 h", "-"),
    ]


@pytest.mark.parametrize("name", known_genomes())
def test_names_of_ucsc(name: str) -> None:
    genome = load_genome(name)[0].model_dump()
    assert tracks_table.ucsc_name(genome["mito_contig"], genome) == "chrM"
    assert tracks_table.ucsc_name(genome["x_contig"], genome) == "chrX"
    first = "A1" if name == "cat" else "1"
    given = f"chr{first}" if genome["x_contig"].startswith("chr") else first
    assert tracks_table.ucsc_name(given, genome) == f"chr{first}"
    for other in ("KI270728.1", "JAAUVH010000259.1", "chrUn_X"):
        assert tracks_table.ucsc_name(other, genome) == other
