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


def test_inputs_are_named_beside_the_same_track_of_their_samples() -> None:
    head = ["sample", "file", "strand", "places", "role"]
    parts = [
        pl.DataFrame(
            [(s, f"{s}.{role}.unique.{strand}.bw", strand, "unique", role) for strand in ("plus", "minus")],
            schema=head,
            orient="row",
        )
        for s, role in (("a", "ip"), ("b", "ip"), ("i", "input"), ("c", "-"))
    ]
    samples = pl.DataFrame({"sample": ["a", "b", "i", "c"], "control": ["i", "i", "-", "-"]})
    found = tracks_table.describe(parts, samples)
    assert found.select("file", "control_file", "input_of").rows() == [
        ("a.ip.unique.plus.bw", "i.input.unique.plus.bw", "-"),
        ("a.ip.unique.minus.bw", "i.input.unique.minus.bw", "-"),
        ("b.ip.unique.plus.bw", "i.input.unique.plus.bw", "-"),
        ("b.ip.unique.minus.bw", "i.input.unique.minus.bw", "-"),
        ("i.input.unique.plus.bw", "-", "a,b"),
        ("i.input.unique.minus.bw", "-", "a,b"),
        ("c.-.unique.plus.bw", "-", "-"),
        ("c.-.unique.minus.bw", "-", "-"),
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
