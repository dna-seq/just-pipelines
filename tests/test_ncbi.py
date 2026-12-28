"""Profiles of RefSeq assemblies, from small reports; nothing is downloaded."""

import json
import re
import tomllib

import pytest

from just_pipelines import ncbi
from just_pipelines.genomes import Genome

ADDRESS = f"{ncbi.FILES}/GCF/000/000/001/GCF_000000001.1_aTest1/GCF_000000001.1_aTest1"
SUMS = "".join(
    f"{n * 32}  ./GCF_000000001.1_aTest1_genomic.{end}.gz\n" for n, end in (("a", "fna"), ("b", "gtf"))
)
HEAD = "# Assembly name:  aTest1\n# Organism name:  Testus animalis (test animal)\n# Sequence-Name\tSequence-Role\n"


def row(
    molecule: str,
    refseq: str,
    genbank: str = "CM1.1",
    place: str = "Chromosome",
    role: str = "assembled-molecule",
) -> str:
    return f"x\t{role}\t{molecule}\t{place}\t{genbank}\t=\t{refseq}\tPrimary Assembly\t16000\tna\n"


SCAFFOLD = row("na", "NW_5.1", place="na", role="unplaced-scaffold")
OWN = row("MT", "NC_9.1", place="Mitochondrion")


def profile(rows: str, stand_in: str | None = None) -> Genome:
    text = ncbi.write_profile("test", ADDRESS, HEAD + rows, SUMS, stand_in)
    return Genome.model_validate(tomllib.loads(text))


def test_chromosomes_and_mitochondrion_of_the_assembly() -> None:
    genome = profile(row("1", "NC_1.1") + row("X", "NC_2.1") + row("Y", "NC_3.1") + SCAFFOLD + OWN)
    assert (genome.scientific_name, genome.assembly) == ("Testus animalis", "aTest1")
    assert (genome.mito_contig, genome.x_contig, genome.y_contig) == ("NC_9.1", "NC_2.1", "NC_3.1")
    names = ["NC_1.1", "NC_1x1", "NC_1.12", "NC_2.1", "NC_3.1", "NW_5.1", "NC_9.1"]
    assert [n for n in names if re.search(genome.autosome_pattern, n)] == ["NC_1.1"]
    assert [s.md5 for s in genome.sources] == ["a" * 32]
    assert [s.md5 for s in genome.annotation] == ["b" * 32]


def test_birds_and_several_x_are_not_taken_for_autosomes() -> None:
    genome = profile("".join(row(c, f"NC_{n}.1") for n, c in enumerate(("1", "Z", "W", "X1", "X2"))) + OWN)
    assert genome.x_contig is None
    assert [n for n in range(5) if re.search(genome.autosome_pattern, f"NC_{n}.1")] == [0]


def test_an_assembly_in_scaffolds() -> None:
    genome = profile(SCAFFOLD + OWN)
    assert re.search(genome.autosome_pattern, "NW_5.1")
    assert not re.search(genome.autosome_pattern, "NC_9.1")


def test_the_mitochondrion_that_refseq_leaves_out_comes_from_genbank() -> None:
    genome = profile(row("1", "NC_1.1") + row("MT", "na", "CM9.1", "Mitochondrion"))
    assert genome.mito_contig == "CM9.1"
    assert genome.sources[1].length == 16000


def test_no_mitochondrion_anywhere_is_said(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ncbi, "get", lambda *_: '{"esearchresult": {"idlist": []}}')
    with pytest.raises(ValueError, match="--mito"):
        profile(row("1", "NC_1.1"))


def test_a_chosen_mitochondrion_wins(monkeypatch: pytest.MonkeyPatch) -> None:
    answer = '{"result": {"uids": ["7"], "7": {"accessionversion": "OR7.1", "slen": 15094, "organism": "Testus sp."}}}'
    monkeypatch.setattr(ncbi, "get", lambda *_: answer)
    genome = profile(row("1", "NC_1.1") + OWN, "OR7")
    assert (genome.mito_contig, genome.sources[1].length) == ("OR7.1", 15094)


def test_wrong_accessions_and_missing_genes_are_refused() -> None:
    with pytest.raises(ValueError, match="not an assembly of RefSeq"):
        ncbi.folder_of("GCA_000000001.1")
    with pytest.raises(ValueError, match="gtf"):
        ncbi.write_profile("test", ADDRESS, HEAD + OWN, SUMS.splitlines()[0])


def test_another_animal_of_the_species(monkeypatch: pytest.MonkeyPatch) -> None:
    def record(name: str, source: str, title: str = "", completeness: str = "complete") -> dict:
        return {
            "accessionversion": name, "sourcedb": source, "title": title, "completeness": completeness,
            "slen": 16500, "organism": "Testus animalis",
        }  # fmt: skip

    records = [
        record("AA1.1", "insd", "UNVERIFIED: Testus"),
        record("AA2.1", "insd", completeness="partial"),
        record("AB3.1", "insd"),
        record("NC_4.1", "refseq"),
    ]
    asked = []

    def answer(address: str, query: dict) -> str:
        asked.append(query)
        if "esearch" in address:
            return json.dumps({"esearchresult": {"idlist": [str(n) for n in range(len(records))]}})
        return json.dumps(
            {"result": {"uids": list("0123")[: len(records)], **{str(n): r for n, r in enumerate(records)}}}
        )

    monkeypatch.setattr(ncbi, "get", answer)
    assert ncbi.find_mito("Testus animalis minor", [], None).accession == "NC_4.1"
    assert '"Testus animalis"[Organism]' in asked[0]["term"]
    records.pop()
    assert ncbi.find_mito("Testus animalis", [], None).accession == "AB3.1"
    records.pop()
    assert ncbi.find_mito("Testus animalis", [], None).accession == "AA2.1"  # better than a relative
