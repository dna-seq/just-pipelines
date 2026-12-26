"""Find the reads of an ENCODE experiment, and of its controls, for `fetch`.

The portal https://www.encodeproject.org answers with JSON (https://www.encodeproject.org/help/rest-api/). Its schemas,
such as https://www.encodeproject.org/profiles/file.json, say what each field means. One experiment (ENCSR...) becomes:

    a sample   for each biological replicate; its technical replicates are lanes of this sample
    a row      for each FASTQ file, or pair of files, that is released and open to the public
    columns    of the pipeline that takes this assay, as far as ENCODE's metadata decides them

Several controls of a ChIP-seq sample become lanes of one, because ENCODE's pipeline pools them as well: its setting
always_use_pooled_ctl is on by default (github.com/ENCODE-DCC/chip-seq-pipeline2, docs/input.md). For eCLIP ENCODE takes
one input for each replicate.

What the metadata does not decide stays empty and is said in a remark. Downloads and sample sheets are those of ena.py.

The files come from ENCODE itself, also where the public archives have the same reads: the archives replace the names of
the reads, and in paired eCLIP the random barcode is in the name.
"""

import hashlib
import re
import threading
import time
import urllib.error
from collections import defaultdict
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from functools import cache
from json import loads
from pathlib import Path
from typing import Any

from just_pipelines.ena import EnaError, RemoteFile, Run, get
from just_pipelines.pipelines import load_pipeline

PORTAL = "https://www.encodeproject.org"
HOST = "https://encode-public.s3.amazonaws.com/"
ACCESSION = re.compile(r"ENCSR\d{3}[A-Z]{3}")

RNA = ("rna", {})
# This laboratory made 218 of the 224 PRO-cap experiments that ENCODE had in December 2026. Its reads begin with six random
# bases, both of a pair. The metadata does not say so; it was measured in the reads of four of the experiments.
PROCAP_LAB = "Haiyuan Yu, Cornell"
PROCAP_COLUMNS = {
    "umi": "both-6",
    "adapter1": "TGGAATTCTCGGGTGCCAAGG",
    "adapter2": "GATCGTCGGACTGTAGAACTCTGAACG",
}
# CAGE of these two laboratories, all that ENCODE has: a barcode of three bases, CAGCAG where the enzyme EcoP15I binds, and
# after 27 bases of the RNA the second linker (https://pmc.ncbi.nlm.nih.gov/articles/PMC4094367/). The metadata does not say so; it
# was measured in the first reads of all CAGE files that ENCODE had in December 2026.
CAGE_LABS = {"Piero Carninci, RIKEN", "Susan Celniker, LBNL"}
# Five old ones are built in another way. In four the read begins with a barcode of three bases and then the far end of the 27
# bases, against the direction of the RNA, and reaches the start of the RNA only before CTGCTG: of the reads near an annotated
# start 5 to 8 % were on its strand, of four other files 93 to 95 %. In the fifth ENCODE's file has no linkers any more.
CAGE_BACKWARDS = {"ENCSR000CIN", "ENCSR000CIO", "ENCSR000CIP", "ENCSR000CIQ"}
CAGE_CUT = "ENCSR000CIR"
CAGE_COLUMNS = {"trim1": "9", "adapter1": "TCGTATGCCGTCTTCTGCTTG"}
# The older protocol of DNase-seq (doi.org/10.1101/pdb.prot5384) leaves 20 or 21 bases of DNA and then this linker. ENCODE's metadata does
# not say so. Of the 137 files with reads of 36 to 100 bases that these two laboratories had there in December 2026,
# 135 have it in 94 % of their reads or more, one in 84 % and one not at all.
DNASE_LINKER = "TCGTATGCCGTCTTCTGCTTG"
DNASE_LINKER_LABS = {"Gregory Crawford, Duke", "Ross Hardison, PennState"}
DNASE_LINKER_FROM = 22  # bases of a read: shorter ones are DNA only
SHORT = 40  # bases of a read: such old files can hold a linker
# assay_term_name of ENCODE: our pipeline, and the columns that follow from the assay alone
ASSAYS: dict[str, tuple[str, dict[str, str]]] = {
    "ATAC-seq": ("chromatin", {"assay": "atac"}),
    "DNase-seq": ("chromatin", {"assay": "dnase"}),
    "genetic modification followed by DNase-seq": ("chromatin", {"assay": "dnase"}),
    "ChIP-seq": ("chromatin", {"assay": "chip"}),
    "eCLIP": ("ends", {"assay": "eclip"}),
    "PRO-cap": ("ends", {"assay": "procap"}),
    "CAGE": ("ends", {"assay": "cage"}),
    "RAMPAGE": ("ends", {"assay": "rampage"}),
    "RNA-seq": RNA,
    "polyA plus RNA-seq": RNA,
    "polyA minus RNA-seq": RNA,
    "shRNA knockdown followed by RNA-seq": RNA,
    "siRNA knockdown followed by RNA-seq": RNA,
    "CRISPR genome editing followed by RNA-seq": RNA,
    "CRISPRi followed by RNA-seq": RNA,
    "HiC": ("contacts", {}),
    "whole-genome shotgun bisulfite sequencing": ("methylation", {"library": "wgbs"}),
    "RRBS": ("methylation", {"library": "rrbs"}),
}
CONTROL_OF = {"chip": "control", "eclip": "eclip_input"}  # our name for the control of an assay
# The protocol of eCLIP with single reads, seCLIP_SOP_v4.0.pdf: its adapter InvRand3Tr3 puts 10 random bases first.
SECLIP = "027c82b0-601e-4543-9f37-0d60344a0163"
# From this difference in bases on, ENCODE's audit reports peaks "derived from alignments files with inconsistent mapped
# reads lengths" (audit_experiment_mapped_read_length in github.com/ENCODE-DCC/encoded, src/encoded/audit/experiment.py).
OTHER_LENGTH = 7
ENZYMES = ("DpnII", "MboI", "HindIII", "NcoI")

Record = dict[str, Any]
Tell = Callable[[str], None]


class NoReadsError(EnaError):
    """ENCODE answered, but has no such experiment, no reads of it for the public, or none that we can use."""


@dataclass(frozen=True)
class Experiment:
    accession: str
    runs: tuple[Run, ...]
    controlled_by: dict[str, set[str]]  # sample: the files that ENCODE names as its control
    controls: tuple[str, ...]  # experiments
    remarks: tuple[str, ...]
    lengths: dict[str, set[int]]  # sample: lengths of its reads
    alignments: dict[str, str]  # BAM file of ENCODE: the sample that it was made from
    called_with: dict[str, set[str]]  # sample: what ENCODE made the peaks of this sample alone from

    @property
    def files(self) -> dict[str, Run]:
        return {file.path.name.partition(".")[0]: run for run in self.runs for file in run.files}


class Turns:
    """Lets questions begin only so often, whoever asks."""

    def __init__(self, a_second: float) -> None:
        self.between, self.next, self.lock = 1 / a_second, 0.0, threading.Lock()

    def wait(self) -> None:
        with self.lock:
            mine = max(time.monotonic(), self.next)
            self.next = mine + self.between
        time.sleep(max(0.0, mine - time.monotonic()))


# ENCODE allows 10 questions a second "from any single user, group, company or lab", and shuts out whoever asks more
# (https://www.encodeproject.org/help/rest-api/). Colleagues may be asking too, so we take less than half.
TURNS = Turns(4)
AT_ONCE = 6  # an answer takes about 1.5 seconds


def _ask(kind: str, accession: str) -> Record:
    TURNS.wait()
    try:
        return loads(get(f"{PORTAL}/{kind}/{accession}/", {"format": "json"}))
    except EnaError as error:
        if isinstance(error.__cause__, urllib.error.HTTPError) and error.__cause__.code in {403, 404}:
            raise NoReadsError(f"ENCODE shows no {accession} to the public") from error
        raise


@cache
def _experiment_of(file: str) -> str:
    """The experiment that a file belongs to, or nothing if the public cannot see it."""
    try:
        dataset = _ask("files", file)["dataset"]
    except NoReadsError:
        return ""
    return _accession(dataset)


def _accession(link: str | Record) -> str:
    """ENCODE names an object by its path, such as /files/ENCFF948NNH/, or shows it whole."""
    return (link["@id"] if isinstance(link, dict) else link).strip("/").rpartition("/")[2]


def _some(names: Iterable[str]) -> str:
    names = sorted(names)
    return ", ".join(names[:4]) + (f" and {len(names) - 4} more" if len(names) > 4 else "")


class Remarks:
    """What the user should know, each once, with the samples that it is about."""

    def __init__(self) -> None:
        self.about: dict[str, list[str]] = {}

    def add(self, name: str, text: str) -> None:
        names = self.about.setdefault(text, [])
        if name not in names:
            names.append(name)

    def lines(self) -> tuple[str, ...]:
        return tuple(f"{', '.join(names)}: {text}" for text, names in self.about.items())


def _lanes(experiment: Record, remarks: Remarks) -> list[list[Record]]:
    """The FASTQ files that can be used: single ones, and pairs with read 1 first."""
    name = experiment["accession"]
    fastq = [file for file in experiment["files"] if file["file_format"] == "fastq"]
    released = [file for file in fastq if file["status"] == "released"]
    usable = {
        file["accession"]: file
        for file in released
        if file["output_type"] == "reads" and file.get("cloud_metadata") and not file.get("no_file_available")
    }
    if hidden := sum(bool(file.get("no_file_available")) for file in released):
        remarks.add(name, f"{hidden} of its {len(fastq)} FASTQ files are not open to the public")
    if old := len(fastq) - len(released):
        remarks.add(name, f"left out {old} FASTQ files that are not released (archived or revoked)")
    if other := {f["accession"] for f in released if f["output_type"] != "reads"}:
        remarks.add(name, f"left out {_some(other)}: not the reads themselves, but for example index reads")
    lanes, taken = [], set()
    for accession, file in usable.items():
        if file["run_type"] == "single-ended":
            lanes.append([file])
            taken.add(accession)
        elif file.get("paired_end") == "1":
            mate = usable.get(_accession(file.get("paired_with") or ""))
            if mate and mate.get("paired_end") == "2":
                lanes.append([file, mate])
                taken |= {accession, mate["accession"]}
    if lost := set(usable) - taken:
        remarks.add(name, f"left out {_some(lost)}: reads of pairs without the file of the other read")
    if not lanes:
        reasons = "".join(f"\n  {line}" for line in remarks.lines())
        raise NoReadsError(f"{name}: ENCODE has no released FASTQ files that anybody can download{reasons}")
    return lanes


def _remote(file: Record, experiment: str) -> RemoteFile:
    url = file["cloud_metadata"]["url"]
    if not url.startswith(HOST):
        raise EnaError(f"{file['accession']}: unexpected address {url}")
    path = Path(experiment) / f"{file['accession']}.fastq.gz"
    return RemoteFile(url, file["md5sum"], int(file["file_size"]), path)


def _umi(files: list[Record], libraries: list[Record]) -> str | None:
    """Where the random barcode of eCLIP is. ENCODE moved it to the names of paired reads, but not of single ones."""
    single = {file["run_type"] == "single-ended" for file in files}
    if single == {True}:
        protocols = [{_accession(link) for link in library.get("documents") or []} for library in libraries]
        return "read1-10" if all(SECLIP in links for links in protocols) else None

    def named(file: Record) -> bool:
        if (file.get("read_name_details") or {}).get("barcode_location") == 0:
            return True
        return any("UMI" in cell.get("barcode", "") for cell in file.get("flowcell_details") or [])

    return "name" if single == {False} and all(named(file) for file in files) else None


def _enzyme(libraries: list[Record]) -> str | None:
    """Our name of the restriction enzyme, nothing for a library without one, None if ENCODE does not decide it."""
    ways = {frozenset(library.get("fragmentation_methods") or []) for library in libraries}
    if len(ways) != 1:
        return None
    way = ways.pop()
    enzymes = {match[1] for text in way if (match := re.fullmatch(r"chemical \((\w+) restriction\)", text))}
    if len(enzymes) == 1 and enzymes <= set(ENZYMES):
        return enzymes.pop()
    nucleases = {"chemical (micrococcal nuclease)", "chemical (DNaseI)"}
    return "" if way and way <= nucleases else None


def _peaks(experiment: Record) -> str | None:
    kinds = set((experiment.get("target") or {}).get("investigated_as") or [])
    if experiment["assay_title"] == "TF ChIP-seq" or "narrow histone mark" in kinds:
        return "narrow"
    return "broad" if "broad histone mark" in kinds else None


def _linker(experiment: Record, files: list[Record], libraries: list[Record], tell: Tell) -> dict[str, str]:
    """What stands behind the DNA in single reads of DNase-seq."""
    lengths = [file.get("read_length") or 0 for file in files]
    if any(file["run_type"] != "single-ended" for file in files) or max(lengths) < DNASE_LINKER_FROM:
        return {}
    if (experiment.get("lab") or {}).get("title") in DNASE_LINKER_LABS:
        tell(
            f"`adapter1` is {DNASE_LINKER}: reads of this laboratory have 20 or 21 bases of DNA and then this linker, "
            "as measured in its files, not by ENCODE's metadata"
        )
        return {"adapter1": DNASE_LINKER}
    # None of the files that we looked at whose library has adapters at ENCODE holds the linker.
    if min(lengths) < SHORT and not all(library.get("adapters") for library in libraries):
        tell(
            f"short reads of DNase-seq can end in a linker, which ENCODE's metadata does not say. If most reads have "
            f"{DNASE_LINKER[:10]} behind 20 or 21 bases, fill in `adapter1` with {DNASE_LINKER}"
        )
    return {}


def _columns(
    experiment: Record, control: bool, group: str, files: list[Record], libraries: list[Record], tell: Tell
) -> tuple[str, dict[str, str]]:
    """The pipeline of a sample and what its columns say. `tell` takes what ENCODE leaves open."""
    assay = experiment["assay_term_name"]
    if assay not in ASSAYS:
        tell(
            f"no pipeline here is made for {experiment['assay_title']}; the sheet has only the usual columns"
        )
        return "", {}
    pipeline, fixed = ASSAYS[assay]
    columns = dict(fixed)
    kind = columns.get("assay", "")
    target = re.sub(r"[^A-Za-z0-9_.+-]+", "-", (experiment.get("target") or {}).get("label", ""))
    if kind == "eclip":
        columns["umi"] = _umi(files, libraries) or ""
        if not columns["umi"]:
            tell(
                "ENCODE's metadata does not say where the random barcode is; look at the reads, fill in `umi`"
            )
    if control and kind in CONTROL_OF:
        return pipeline, columns | {"assay": CONTROL_OF[kind]}
    if kind in CONTROL_OF:
        columns |= {"control": "", "target": target}  # the control is chosen later
        if not target:
            tell("ENCODE names no target of the antibody; `target` is empty")
    if pipeline == "chromatin":
        columns["group"] = group
    if kind == "chip":
        columns["peaks"] = _peaks(experiment) or ""
        if not columns["peaks"]:
            tell("ENCODE does not say if the peaks are narrow or broad; `peaks` is empty, which means narrow")
    if kind == "dnase":
        columns |= _linker(experiment, files, libraries, tell)
    if kind == "procap":
        capped = all("capped RNA enrichment" in (x.get("construction_method") or []) for x in libraries)
        paired = all(file["run_type"] == "paired-ended" for file in files)
        if capped and paired and (experiment.get("lab") or {}).get("title") == PROCAP_LAB:
            columns |= PROCAP_COLUMNS
            tell(
                "`umi` is both-6, as measured in the reads of four experiments of this laboratory, not by ENCODE's metadata"
            )
        else:
            tell(
                "ENCODE's metadata does not say if a barcode (`trim1`, `umi`) is left at the start of the reads"
            )
        if not capped:
            tell("by its metadata not a library of RNA with a cap, so its ends need not be starts")
    if kind == "cage":
        single = all(file["run_type"] == "single-ended" for file in files)
        if experiment["accession"] == CAGE_CUT:
            tell("its linkers are gone from the reads already, so `trim1` and `adapter1` are empty")
        elif single and (experiment.get("lab") or {}).get("title") in CAGE_LABS:
            columns |= CAGE_COLUMNS
            tell(
                "`trim1` is 9 and `adapter1` the linker behind the RNA, as measured in the reads of ENCODE's CAGE files, not by "
                "ENCODE's metadata"
            )
        else:
            tell(
                "ENCODE's metadata does not say if a linker is left on the reads. Look at them: do most begin with the same bases "
                "(`trim1`), and do they run into an adapter (`adapter1`)?"
            )
    if pipeline == "rna":
        strands = {library.get("strand_specificity") for library in libraries}
        strand = strands.pop() if len(strands) == 1 else None
        # Not taken for unstranded on ENCODE's word: the reads of ENCSR701YIC, unstranded by its metadata, are stranded.
        columns["strandedness"] = strand if strand in {"forward", "reverse"} else ""
        if strand == "unstranded":
            tell(
                "unstranded by ENCODE's metadata, which can be wrong; `strandedness` is empty, so the reads decide"
            )
        elif not columns["strandedness"]:
            tell("ENCODE does not say how the strand is kept; `strandedness` is empty, so the reads decide")
    if pipeline == "contacts":
        enzyme = _enzyme(libraries)
        columns["enzyme"] = enzyme or ""
        if enzyme is None:
            tell("ENCODE names no enzyme, or some that `contacts` does not know; `enzyme` is empty")
    return pipeline, columns


def _note(text: str | None) -> str:
    """Free text as the sample sheet allows it."""
    return " ".join("".join(c if c.isprintable() else " " for c in text or "").replace('"', "'").split())


def _notes(experiment: Record) -> dict[str, str]:
    return {
        "note_experiment": experiment["accession"],
        "note_assay": _note(experiment["assay_title"]),
        "note_biosample": _note((experiment.get("biosample_ontology") or {}).get("term_name")),
        "note_summary": _note(experiment.get("biosample_summary")),  # with treatments and genetic changes
        "note_target": _note((experiment.get("target") or {}).get("label")),
        "note_lab": _note((experiment.get("lab") or {}).get("title")),
    }


def _replicate(file: Record) -> int:
    return file["replicate"]["biological_replicate_number"]


def _made_by_encode(
    experiment: Record, name: str, samples: list[tuple[int, str]]
) -> tuple[dict[str, str], dict[str, set[str]]]:
    """Of ENCODE's results: which sample each alignment comes from, and what the peaks of each sample were made from."""
    alignments: dict[str, str] = {}
    called_with: dict[str, set[str]] = {f"{name}_rep{number}{layout}": set() for number, layout in samples}
    for file in experiment["files"]:
        replicates = file.get("biological_replicates") or []
        mine = [f"{name}_rep{number}{layout}" for number, layout in samples if [number] == replicates]
        if file["status"] != "released" or len(mine) != 1:
            continue
        if file["file_format"] == "bam":
            alignments[file["accession"]] = mine[0]
        elif file["file_format"] == "bed" and file["output_type"] == "peaks":
            called_with[mine[0]] |= {_accession(link) for link in file.get("derived_from") or []}
    return alignments, called_with


def parse_experiment(experiment: Record, as_control: bool = False) -> Experiment:
    """The runs of one experiment, from the answer of the portal."""
    name, remarks = experiment["accession"], Remarks()
    if "Experiment" not in experiment["@type"]:
        raise NoReadsError(f"{name} is no experiment, but a {experiment['@type'][0]}")
    if experiment["status"] != "released":
        remarks.add(name, f"this experiment is {experiment['status']}")
    lanes = _lanes(experiment, remarks)
    libraries = {_accession(r["library"]): r["library"] for r in experiment["replicates"] if r.get("library")}
    control = as_control or bool(experiment.get("control_type"))
    mixed = len({len(lane) for lane in lanes}) > 1
    if mixed:
        remarks.add(name, "has pairs and single reads, which cannot be one sample or one group")
    samples: dict[tuple[int, str], list[list[Record]]] = defaultdict(list)
    for lane in lanes:
        layout = ("_paired" if len(lane) == 2 else "_single") if mixed else ""
        samples[_replicate(lane[0]), layout].append(lane)
    runs, controlled_by, lengths = [], {}, {}
    for (number, layout), mine in sorted(samples.items()):
        sample = f"{name}_rep{number}{layout}"
        controlled_by[sample] = {
            _accession(c) for lane in mine for f in lane for c in f.get("controlled_by") or []
        }
        lengths[sample] = {f["read_length"] for lane in mine for f in lane if f.get("read_length")}
        if len({lane[0]["replicate"]["technical_replicate_number"] for lane in mine}) > 1:
            remarks.add(sample, "its technical replicates are lanes of one sample")
        files = [file for lane in mine for file in lane]
        made = [
            libraries.get(key, {}) for key in sorted({_accession(f["replicate"]["library"]) for f in files})
        ]
        pipeline, columns = _columns(
            experiment,
            control,
            name + layout,
            files,
            made,
            lambda text, about=sample: remarks.add(about, text),
        )
        kind = "paired" if len(mine[0]) == 2 else "single"
        if pipeline and kind not in load_pipeline(pipeline).inputs:
            remarks.add(sample, f"the pipeline {pipeline} does not take {kind} reads")
        species = [
            ((x.get("biosample") or {}).get("donor") or {}).get("organism", {}).get("scientific_name")
            for x in made
        ]
        for lane in sorted(mine, key=lambda lane: lane[0]["accession"]):
            bases = "+".join(str(file.get("read_length", "?")) for file in lane)
            runs.append(
                Run(
                    accession=lane[0]["accession"],
                    sample_accession=sample,
                    alias=sample,
                    species=species[0] or "unknown",
                    strategy=f"{experiment['assay_title']} ({kind}, {bases} bases)",
                    platform=(lane[0].get("platform") or {}).get("term_name", ""),
                    bases=sum((f.get("read_count") or 0) * (f.get("read_length") or 0) for f in lane),
                    files=tuple(_remote(file, name) for file in lane),
                    archive="ENCODE",
                    pipeline=pipeline,
                    columns=columns | _notes(experiment),
                )
            )
    controls = tuple(sorted(_accession(c) for c in experiment.get("possible_controls") or []))
    alignments, called_with = _made_by_encode(experiment, name, list(samples))
    return Experiment(
        name, tuple(runs), controlled_by, controls, remarks.lines(), lengths, alignments, called_with
    )


@cache
def _answer(accession: str, as_control: bool) -> Experiment | NoReadsError:
    """Also what cannot be used is remembered: many experiments can name the same control."""
    try:
        return parse_experiment(_ask("experiments", accession), as_control)
    except NoReadsError as error:
        return error
    except (KeyError, TypeError, IndexError) as error:  # one odd record must not stop a long list
        return NoReadsError(f"{accession}: ENCODE's entry is not as expected ({error!r})")


def _experiment(accession: str, as_control: bool) -> Experiment:
    answer = _answer(accession, as_control)
    if isinstance(answer, NoReadsError):
        raise answer
    return answer


def prepare(accessions: Iterable[str], tell: Tell) -> None:
    """Ask for many experiments and their controls at the same time; `find_runs` then finds the answers here."""

    def ask_all(kind: Callable[..., Any], questions: Iterable[tuple], what: str) -> list[Any]:
        todo, found = list(dict.fromkeys(questions)), []
        for number, answer in enumerate(pool.map(lambda question: kind(*question), todo), start=1):
            found.append(answer)
            if number % 50 == 0 or number == len(todo):
                tell(f"ENCODE: {number} of {len(todo)} {what}")
        return found

    pool = ThreadPoolExecutor(AT_ONCE)
    try:
        treated = [
            answer
            for answer in ask_all(_answer, ((name, False) for name in accessions), "experiments")
            if isinstance(answer, Experiment)
            and any(run.columns.get("assay") in CONTROL_OF for run in answer.runs)
        ]
        names = ((name, True) for one in treated for name in one.controls if name != one.accession)
        controls = [c for c in ask_all(_answer, names, "controls") if isinstance(c, Experiment)]
        known = {file for one in (*treated, *controls) for file in one.files}
        named = {file for one in treated for files in one.controlled_by.values() for file in files}
        ask_all(_experiment_of, ((file,) for file in sorted(named - known)), "other files of controls")
    finally:
        pool.shutdown(cancel_futures=True)


def _controls_of(treated: Experiment, remarks: Remarks) -> list[Experiment]:
    """The experiments that ENCODE names as controls, for the experiment or for one of its files."""
    found: dict[str, Experiment] = {}

    def load(names: Iterable[str]) -> None:
        for name in sorted(set(names) - {"", treated.accession} - set(found)):
            try:
                found[name] = _experiment(name, True)
            except NoReadsError as error:
                remarks.add(treated.accession, f"its control cannot be used. {error}")

    load(treated.controls)
    known = {file for one in (treated, *found.values()) for file in one.files}
    load(_experiment_of(file) for file in sorted(set().union(*treated.controlled_by.values()) - known))
    return list(found.values())


def _joined(lanes: list[Run], name: str) -> list[Run]:
    """The lanes of several controls as one sample. What their notes say apart stands side by side."""
    columns = {
        key: ", ".join(dict.fromkeys(text for run in lanes if (text := run.columns.get(key))))
        for key in dict.fromkeys(key for run in lanes for key in run.columns)
    }
    return [replace(run, sample_accession=name, alias=name, columns=columns) for run in lanes]


def _pool_name(samples: Iterable[str]) -> str:
    """The same name for the same controls, whichever experiment asks for them."""
    parts = sorted(samples)
    experiments = {part.partition("_")[0] for part in parts}
    if len(experiments) == 1:
        return "_".join([*experiments, *(part.partition("_")[2] for part in parts)])
    return f"pool{len(parts)}_{hashlib.sha256(' '.join(parts).encode()).hexdigest()[:8]}"


class Controls:
    """The control samples that ENCODE names for one experiment, and which of them each sample gets."""

    def __init__(self, treated: Experiment, experiments: list[Experiment]) -> None:
        self.treated, self.lanes, self.lengths = treated, defaultdict(list), dict(treated.lengths)
        self.sample_of: dict[str, str] = {}  # FASTQ files and alignments
        for experiment in experiments:
            for run in experiment.runs:
                self.lanes[run.sample_accession].append(run)
            self.sample_of |= {file: run.sample_accession for file, run in experiment.files.items()}
            self.sample_of |= experiment.alignments
            self.lengths |= experiment.lengths

    def named(self, run: Run) -> frozenset[str]:
        """The control samples of a sample: those of its files, or else all of the experiment."""
        sample = run.sample_accession
        named = {self.sample_of[f] for f in self.treated.controlled_by[sample] if f in self.sample_of}
        named = named or set(self.lanes)
        if run.columns["assay"] == "eclip" and len(named) > 1:
            # ENCODE does not pool inputs of eCLIP. Its own peaks tell which one it took for this replicate.
            called = {self.sample_of[f] for f in self.treated.called_with[sample] if f in self.sample_of}
            if len(called & named) == 1:
                named = called & named
        return frozenset(named)

    def problem(self, run: Run, chosen: frozenset[str]) -> str:
        """Why these controls cannot be the control of this sample, or nothing."""
        if not chosen:
            return "ENCODE has no reads of a control; `control` is empty, fill it in if you have one"
        lanes = [lane for sample in chosen for lane in self.lanes[sample]]
        empty = "`control` is empty, fill it in"
        which = f"its control {_some(chosen)} differs"
        if len(chosen) > 1:
            which = f"ENCODE names {len(chosen)} controls, {_some(chosen)}, and some differ"
        if any(len(lane.files) != len(run.files) or lane.species != run.species for lane in lanes):
            return f"{which} from it in species or in having pairs, so they cannot be compared; {empty}"
        if len(chosen) == 1:
            return ""
        if run.columns["assay"] == "eclip":
            return (
                f"ENCODE names {len(chosen)} controls, {_some(chosen)}, and neither its metadata nor its peaks say "
                f"which one belongs to this replicate; {empty}"
            )
        lengths = set().union(*(self.lengths[sample] for sample in (run.sample_accession, *chosen)))
        if lengths and max(lengths) - min(lengths) >= OTHER_LENGTH:
            return (
                f"{which} in the length of the reads ({min(lengths)} to {max(lengths)} bases), "
                f"so they are not pooled; {empty}"
            )
        if len({lane.platform.partition(" ")[0] for lane in (run, *lanes)}) > 1:
            return f"{which} in the maker of the sequencing machine, so they are not pooled; {empty}"
        return ""

    def choose(self, runs: Iterable[Run], remarks: Remarks) -> dict[str, frozenset[str]]:
        """The controls of each sample; none if they cannot be used."""
        samples = {run.sample_accession: run for run in runs}
        named = {sample: self.named(run) for sample, run in samples.items()}
        chosen = {}
        for sample, run in samples.items():
            mine = named[sample]
            if lost := self.treated.controlled_by[sample] - set(self.sample_of):
                text = f"ENCODE also names {_some(lost)} as its control, which cannot be used"
                remarks.add(sample, f"{text}: not open to the public, or reads of this experiment itself")
            # Replicates that have a part of their controls in common get all of them, as at ENCODE. Otherwise a
            # control would count twice where the replicates are joined.
            while (more := mine.union(*(other for other in named.values() if other & mine))) != mine:
                mine = more
            if mine != named[sample] and self.problem(run, mine):
                mine = named[sample]
            if problem := self.problem(run, mine):
                remarks.add(sample, problem)
                mine = frozenset()
            elif len(mine) > 1:
                text = f"ENCODE names {len(mine)} controls, {_some(mine)}. They are lanes of one control sample, "
                remarks.add(sample, f"{text}{_pool_name(mine)}, because ENCODE's pipeline pools them too")
            chosen[sample] = mine
        return chosen


def find_runs(accession: str) -> tuple[list[Run], list[str]]:
    """The runs of an experiment and, for ChIP-seq and eCLIP, of its controls; and what the user should know."""
    if accession in CAGE_BACKWARDS:
        raise NoReadsError(
            f"{accession}: its reads run against the RNA and do not begin at its start, unlike in the other CAGE of ENCODE, so "
            "`ends` would count wrong bases on the wrong strand"
        )
    treated = _experiment(accession, False)
    if not any(run.columns.get("assay") in CONTROL_OF for run in treated.runs):
        said = list(treated.remarks)
        if treated.controls:
            said.append(f"{accession}: ENCODE names {_some(treated.controls)} as control; not fetched")
        return list(treated.runs), said
    remarks = Remarks()
    experiments = _controls_of(treated, remarks)
    controls = Controls(treated, experiments)
    chosen = controls.choose(treated.runs, remarks)
    names = {
        some: next(iter(some)) if len(some) == 1 else _pool_name(some) for some in chosen.values() if some
    }
    runs = [replace(run, control=names.get(chosen[run.sample_accession], "")) for run in treated.runs]
    for some, name in names.items():
        lanes = [run for sample in sorted(some) for run in controls.lanes[sample]]
        runs += _joined(lanes, name) if len(some) > 1 else lanes
    if not all(chosen.values()):  # all controls are fetched to choose from
        runs += [run for name, lanes in controls.lanes.items() if name not in names.values() for run in lanes]
    said = [
        *treated.remarks,
        *remarks.lines(),
        *(line for experiment in experiments for line in experiment.remarks),
    ]
    return runs, said
