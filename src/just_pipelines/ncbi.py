"""Write the genome profile of a RefSeq assembly, such as GCF_011762595.2, from what NCBI publishes beside its files."""

import json
import re
from typing import NamedTuple

from just_pipelines.ena import get

FILES = "https://ftp.ncbi.nlm.nih.gov/genomes/all"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
ACCESSION = re.compile(r"GCF_(\d{3})(\d{3})(\d{3})\.\d+")
SEX = re.compile(r"[XYZW]\d*")


class Sequence(NamedTuple):
    placed: bool  # a whole chromosome, not a scaffold
    chromosome: str
    mitochondrial: bool
    genbank: str
    refseq: str
    length: int


class Mito(NamedTuple):
    accession: str
    length: int
    why: str  # empty if the files of the assembly hold it


def folder_of(accession: str) -> str:
    """The address of all files of an assembly, up to the part that tells them apart."""
    found = ACCESSION.fullmatch(accession)
    if not found:
        raise ValueError(f"{accession} is not an assembly of RefSeq, such as GCF_011762595.2")
    parent = f"{FILES}/GCF/{'/'.join(found.groups())}/"
    names = re.findall(rf'href="({re.escape(accession)}_[^/"]+)/"', get(parent, {}))
    if not names:
        raise ValueError(f"NCBI has no files of {accession} in {parent}")
    return f"{parent}{names[0]}/{names[0]}"


def parse_report(text: str) -> tuple[dict[str, str], list[Sequence]]:
    """The heading lines and the sequences of an assembly report."""
    heading: dict[str, str] = {}
    sequences = []
    for line in text.splitlines():
        if line.startswith("#"):
            key, _, value = line.lstrip("# ").partition(":")
            heading.setdefault(key.strip(), value.strip())
        elif line.strip():
            cells = line.split("\t")
            sequences.append(
                Sequence(
                    cells[1] == "assembled-molecule",
                    cells[2],
                    cells[3] == "Mitochondrion",
                    cells[4],
                    cells[6],
                    int(cells[8]),
                )
            )
    return heading, sequences


def _records(accessions: list[str]) -> list[dict]:
    """What NCBI's nucleotide database says about some sequences."""
    query = {"db": "nuccore", "id": ",".join(accessions), "retmode": "json"}
    answer = json.loads(get(f"{EUTILS}/esummary.fcgi", query)).get("result", {})
    if not answer.get("uids"):
        raise ValueError(f"NCBI has no sequence {', '.join(accessions)}")
    return [answer[uid] for uid in answer["uids"]]


def _published(species: str) -> dict | None:
    """The best mitochondrial sequence of this species: complete, of RefSeq, long. RefSeq withdraws some, GenBank keeps them."""
    question = f'"{species}"[Organism] AND mitochondrion[filter] AND 14000:100000[SLEN]'
    query = {"db": "nuccore", "term": question, "retmode": "json", "retmax": 100}
    found = json.loads(get(f"{EUTILS}/esearch.fcgi", query))["esearchresult"]["idlist"]
    records = [r for r in _records(found) if "UNVERIFIED" not in r["title"]] if found else []
    order = lambda r: (r.get("completeness") != "complete", r.get("sourcedb") != "refseq", -int(r["slen"]))
    return min(records, key=order, default=None)


def find_mito(species: str, sequences: list[Sequence], stand_in: str | None) -> Mito:
    """The mitochondrial sequence: of the assembly, of the same animal at GenBank, or of the species."""
    if stand_in:
        record = _records([stand_in])[0]
        return Mito(
            record["accessionversion"], int(record["slen"]), f"Chosen by hand. It is of {record['organism']}."
        )
    own = [s for s in sequences if s.mitochondrial]
    for sequence in own:
        if sequence.refseq != "na":
            return Mito(sequence.refseq, sequence.length, "")
    for sequence in own:
        if sequence.genbank != "na":
            why = "RefSeq leaves out the mitochondrial sequence of this animal. RefSeq has no genes for it."
            return Mito(sequence.genbank, sequence.length, why)
    record = _published(" ".join(species.split()[:2]))  # without the subspecies
    if not record:
        raise ValueError(
            f"The assembly has no mitochondrial sequence, and NCBI has none of {species}. Reads of mitochondria would be placed "
            "on their copies in the chromosomes. Give the sequence of a close relative with --mito ACCESSION."
        )
    why = f"The assembly has no mitochondrial sequence. This one is of {record['organism']}, another animal. It has no genes here."
    if record.get("completeness") != "complete":
        why += " A small part of it is missing."
    return Mito(record["accessionversion"], int(record["slen"]), why)


def write_profile(name: str, address: str, report: str, checksums: str, stand_in: str | None = None) -> str:
    """The text of the profile."""
    heading, sequences = parse_report(report)
    base = address.rsplit("/", 1)[1]
    md5 = {file.removeprefix("./"): value for value, file in map(str.split, checksums.splitlines())}
    fasta, genes = f"{base}_genomic.fna.gz", f"{base}_genomic.gtf.gz"
    if missing := [file for file in (fasta, genes) if file not in md5]:
        raise ValueError(f"NCBI has no {' and no '.join(missing)}")
    species = heading["Organism name"].partition(" (")[0]
    mito = find_mito(species, sequences, stand_in)
    placed = [s for s in sequences if s.placed and not s.mitochondrial and s.refseq != "na"]
    sex = {s.chromosome: s.refseq for s in placed if SEX.fullmatch(s.chromosome)}
    autosomes = [s.refseq for s in placed if s.chromosome not in sex]
    pattern = f"^({'|'.join(map(re.escape, autosomes))})$" if autosomes else "^N[TW]_"
    lines = [
        f"name = {json.dumps(name)}",
        f"scientific_name = {json.dumps(species)}",
        f"assembly = {json.dumps(heading['Assembly name'])}",
        f'mito_contig = "{mito.accession}"',
    ]
    lines += [f'{letter.lower()}_contig = "{sex[letter]}"' for letter in "XY" if letter in sex]
    if sex:
        lines.append(f"# Sex chromosomes: {', '.join(f'{k} {v}' for k, v in sex.items())}")
    elif not autosomes:
        lines.append("# The assembly is in scaffolds, so sex chromosomes are not told apart.")
    lines += [
        f"autosome_pattern = '{pattern}'",
        "",
        "# Written by `just-pipelines profile`, for RNA-seq. The parts that sexes have once are not described, so do not call variants with it.",
        "[[sources]]",
        f'url = "{address}_genomic.fna.gz"',
        f'md5 = "{md5[fasta]}"',
    ]
    if mito.why or stand_in:
        url = f"{EUTILS}/efetch.fcgi?db=nuccore&id={mito.accession}&rettype=fasta&retmode=text"
        lines += ["", f"# {mito.why}", "[[sources]]", f'url = "{url}"', f"length = {mito.length}"]
    lines += ["", "[[annotation]]", f'url = "{address}_genomic.gtf.gz"', f'md5 = "{md5[genes]}"']
    return "\n".join(lines) + "\n"


def fetch_profile(accession: str, name: str, stand_in: str | None = None) -> str:
    address = folder_of(accession)
    folder = address.rsplit("/", 1)[0]
    return write_profile(
        name,
        address,
        get(f"{address}_assembly_report.txt", {}),
        get(f"{folder}/md5checksums.txt", {}),
        stand_in,
    )
