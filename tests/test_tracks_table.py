import polars as pl
import pytest
import tracks_table
from synthetic import ACCESSIONS, a_chromosome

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


def test_two_tracks_of_dnase_stand_beside_a_sample_with_a_control() -> None:
    """How reads with several places and copies count comes from the parts, and stays as it is."""
    head = ["sample", "file", "strand", "places", "several_places", "duplicates"]
    places = "left out (mapping quality below 30)"
    once = "each different fragment counts 1"
    rows = {
        "d": [("d", "d.raw.bw", "each copy counts 1"), ("d", "d.raw.once.bw", once)],
        "t": [("t", "t.raw.bw", once)],
        "i": [("i", "i.raw.bw", once)],
    }
    parts = [
        pl.DataFrame([(s, f, "both", "unique", places, d) for s, f, d in part], schema=head, orient="row")
        for part in rows.values()
    ]
    samples = pl.DataFrame({"sample": ["d", "t", "i"], "control": ["-", "i", "-"]})
    found = tracks_table.describe(parts, samples)
    assert found.select("file", "several_places", "duplicates", "control_file").rows() == [
        ("d.raw.bw", places, "each copy counts 1", "-"),
        ("d.raw.once.bw", places, once, "-"),
        ("t.raw.bw", places, once, "i.raw.bw"),
        ("i.raw.bw", places, once, "-"),
    ]


@pytest.mark.parametrize("name", known_genomes())
def test_names_of_ucsc(name: str) -> None:
    genome = load_genome(name)[0].model_dump()
    chromosome = a_chromosome(name)
    named = {genome["mito_contig"]: "chrM", chromosome: f"chr{chromosome.removeprefix('chr')}"}
    if name in ACCESSIONS:  # UCSC keeps these names
        named = {contig: contig for contig in named}
    if genome["x_contig"]:
        named[genome["x_contig"]] = genome["x_contig"] if name in ACCESSIONS else "chrX"
    named |= {other: other for other in ("KI270728.1", "JAAUVH010000259.1", "chrUn_X")}
    assert {contig: tracks_table.ucsc_name(contig, genome) for contig in named} == named
