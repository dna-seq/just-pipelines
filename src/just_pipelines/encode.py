"""Find the reads of an ENCODE experiment, and of its controls, for `fetch`.

The portal https://www.encodeproject.org answers with JSON (https://www.encodeproject.org/help/rest-api/). Its schemas,
such as https://www.encodeproject.org/profiles/file.json, say what each field means. One experiment (ENCSR...) becomes:

    a sample   for each biological replicate; its technical replicates are lanes of this sample
    a row      for each FASTQ file, or pair of files, that is released and open to the public
    columns    of the pipeline that takes this assay, as far as ENCODE's metadata decides them

What the metadata does not decide stays empty and is said in a remark. Downloads and sample sheets are those of ena.py.

The files come from ENCODE itself, also where the public archives have the same reads: the archives replace the names of
the reads, and in paired eCLIP the random barcode is in the name.
"""

import re
import urllib.error
from collections import defaultdict
from collections.abc import Callable, Iterable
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
ENZYMES = ("DpnII", "MboI", "HindIII", "NcoI")

Record = dict[str, Any]
Tell = Callable[[str], None]


class NoReadsError(EnaError):
    """ENCODE answered, but has no such experiment or no reads of it for the public."""


@dataclass(frozen=True)
class Experiment:
    accession: str
    runs: tuple[Run, ...]
    controlled_by: dict[str, set[str]]  # sample: the files that ENCODE names as its control
    controls: tuple[str, ...]  # experiments
    remarks: tuple[str, ...]

    @property
    def files(self) -> dict[str, Run]:
        return {file.path.name.partition(".")[0]: run for run in self.runs for file in run.files}


def _ask(kind: str, accession: str) -> Record:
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
    if kind == "procap":
        tell("ENCODE's metadata does not say if a barcode (`trim1`, `umi`) is left at the start of the reads")
        if any("capped RNA enrichment" not in (x.get("construction_method") or []) for x in libraries):
            tell("by its metadata not a library of RNA with a cap, so its ends need not be starts")
    if pipeline == "rna":
        strands = {library.get("strand_specificity") for library in libraries}
        strand = strands.pop() if len(strands) == 1 else None
        columns["strandedness"] = strand if strand in {"forward", "reverse", "unstranded"} else ""
        if not columns["strandedness"]:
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
    runs, controlled_by = [], {}
    for (number, layout), mine in sorted(samples.items()):
        sample = f"{name}_rep{number}{layout}"
        controlled_by[sample] = {
            _accession(c) for lane in mine for f in lane for c in f.get("controlled_by") or []
        }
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
            lengths = "+".join(str(file.get("read_length", "?")) for file in lane)
            runs.append(
                Run(
                    accession=lane[0]["accession"],
                    sample_accession=sample,
                    alias=sample,
                    species=species[0] or "unknown",
                    strategy=f"{experiment['assay_title']} ({kind}, {lengths} bases)",
                    platform=(lane[0].get("platform") or {}).get("term_name", ""),
                    bases=sum((f.get("read_count") or 0) * (f.get("read_length") or 0) for f in lane),
                    files=tuple(_remote(file, name) for file in lane),
                    archive="ENCODE",
                    pipeline=pipeline,
                    columns=columns | _notes(experiment),
                )
            )
    controls = tuple(sorted(_accession(c) for c in experiment.get("possible_controls") or []))
    return Experiment(name, tuple(runs), controlled_by, controls, remarks.lines())


@cache
def _experiment(accession: str, as_control: bool = False) -> Experiment:
    return parse_experiment(_ask("experiments", accession), as_control)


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
    known = {file for control in found.values() for file in control.files}
    load(_experiment_of(file) for file in sorted(set().union(*treated.controlled_by.values()) - known))
    return list(found.values())


def _choose(run: Run, named: set[str], controls: list[Experiment]) -> tuple[Run | None, str]:
    """The one control of a sample, or why there is none."""
    by_file = {file: control for experiment in controls for file, control in experiment.files.items()}
    by_sample = {control.sample_accession: control for control in by_file.values()}
    chosen = {by_file[file].sample_accession for file in named if file in by_file}
    if not chosen and len(by_sample) == 1:
        chosen = set(by_sample)
    empty = "`control` is empty, fill it in"
    if not by_sample:
        return None, f"ENCODE has no reads of a control; {empty} if you have one"
    if not chosen:
        return None, f"ENCODE does not say which of {_some(by_sample)} is its control; {empty}"
    if len(chosen) > 1:
        return (
            None,
            f"ENCODE names {len(chosen)} controls, {_some(chosen)}, and the pipeline takes one; {empty}",
        )
    control = by_sample[chosen.pop()]
    if len(control.files) != len(run.files) or control.species != run.species:
        return None, (
            f"its control {control.sample_accession} differs from it in species or in having pairs, "
            f"so they cannot be compared; {empty}"
        )
    return control, ""


def find_runs(accession: str) -> tuple[list[Run], list[str]]:
    """The runs of an experiment and, for ChIP-seq and eCLIP, of its controls; and what the user should know."""
    treated = _experiment(accession)
    if not any(run.columns.get("assay") in CONTROL_OF for run in treated.runs):
        said = list(treated.remarks)
        if treated.controls:
            said.append(f"{accession}: ENCODE names {_some(treated.controls)} as control; not fetched")
        return list(treated.runs), said
    remarks = Remarks()
    controls = _controls_of(treated, remarks)
    runs, needed, open_question = [], set(), False
    for run in treated.runs:
        control, problem = _choose(run, treated.controlled_by[run.sample_accession], controls)
        if control is None:
            remarks.add(run.sample_accession, problem)
            open_question = True
            runs.append(run)
        else:
            needed.add(control.sample_accession)
            runs.append(replace(run, control=control.sample_accession))
    for experiment in controls:
        # Without a decision, all controls are fetched to choose from.
        runs += [run for run in experiment.runs if open_question or run.sample_accession in needed]
    said = [*treated.remarks, *remarks.lines(), *(line for control in controls for line in control.remarks)]
    return runs, said
