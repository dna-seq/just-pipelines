"""Download public reads and write their sample sheet.

The European Nucleotide Archive (ENA) at EMBL-EBI comes first. It also holds most runs of NCBI (SRR...), DDBJ (DRR...)
and GEO (GSM..., GSE...). For each run the first of these is taken:

    1. FASTQ files at ENA
    2. the BAM file that was handed in to ENA
    3. the SRA file at NCBI, converted to FASTQ

Both archives give the MD5 checksum of every file, so each download is checked. A download that was interrupted
continues where it stopped.
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import polars as pl

from just_pipelines.genomes import REPO
from just_pipelines.pipelines import Container, load_pipeline
from just_pipelines.rundir import environment

API = "https://www.ebi.ac.uk/ena/portal/api"
NCBI_RUNS = "https://trace.ncbi.nlm.nih.gov/Traces/sra-db-be/runinfo"
NCBI_FILES = "https://locate.ncbi.nlm.nih.gov/sdl/2/retrieve"
NCBI_HOST = "https://sra-pub-run-odp.s3.amazonaws.com/"
# Converts SRA files. Only downloaded if a run has to come from NCBI.
SRA_TOOLS = Container(
    image="docker.io/ncbi/sra-tools@sha256:4f048ba6754246e1ed7799a2c8ed469a38427f392e403ca08b93c4255104c9ce",
    version="3.4.1",
)
HOST = "ftp.sra.ebi.ac.uk/"
FIELDS = (
    "run_accession,sample_accession,sample_alias,scientific_name,library_strategy,instrument_platform,base_count,"
    "fastq_ftp,fastq_md5,fastq_bytes,submitted_ftp,submitted_md5,submitted_bytes"
)
ACCESSION = re.compile(r"([EDS]R[RXSP]\d+|SAM(EA|N|D)\d+|PRJ(EB|NA|DB)\d+)")
GEO = re.compile(r"GS[EM]\d+")
KINDS = ("fastq", "submitted")
SOURCES = ("auto", "ebi", "ncbi")
TRIES = 5
BLOCK = 1 << 20
SRA_ROOM = 15  # times the size of the SRA file: an estimate


class EnaError(ValueError):
    """The archives do not have what was asked for, or a download failed."""


@dataclass(frozen=True)
class RemoteFile:
    url: str
    md5: str
    size: int
    path: Path  # below the download folder


@dataclass(frozen=True)
class Run:
    accession: str
    sample_accession: str
    alias: str
    species: str
    strategy: str
    platform: str
    bases: int
    files: tuple[RemoteFile, ...]  # reads 1 and 2, single reads, or one BAM, CRAM or SRA file
    left_out: tuple[str, ...] = ()
    spots: int = 0  # reads or pairs of an SRA file

    @property
    def is_sra(self) -> bool:
        return self.files[0].path.suffix == ".sra"

    @property
    def is_alignment(self) -> bool:
        return self.files[0].path.suffix in {".bam", ".cram"}


def _files(record: dict[str, str], kind: str) -> list[RemoteFile]:
    run = record["run_accession"]
    columns = [record.get(f"{kind}_{what}") or "" for what in ("ftp", "md5", "bytes")]
    if not columns[0]:
        return []
    links, sums, sizes = (column.split(";") for column in columns)
    files = []
    for link, md5, size in zip(links, sums, sizes, strict=True):
        if not link.startswith(HOST):
            raise EnaError(f"{run}: unexpected address {link}")
        name = re.sub(r"[^A-Za-z0-9_.-]", "_", link.rsplit("/", 1)[1])
        url = "https://" + urllib.parse.quote(link)
        files.append(RemoteFile(url, md5, int(size), Path(run) / name))
    return files


def parse_run(record: dict[str, str], kind: str = "fastq") -> Run:
    """Choose the files of one run. Whether reads are paired is seen from the files: the archive's label can be wrong."""
    run = record["run_accession"]
    files = _files(record, kind)
    if kind == "fastq":
        ends = {end: [f for f in files if f.path.name.endswith(f"_{end}.fastq.gz")] for end in (1, 2)}
        if len(ends[1]) == 1 and len(ends[2]) == 1:
            chosen = [ends[1][0], ends[2][0]]  # a third file holds reads that lost their mate
        else:
            chosen = files
            if len(files) > 1:
                raise EnaError(f"{run}: cannot tell what its {len(files)} FASTQ files are")
    else:
        chosen = [f for f in files if f.path.suffix in {".bam", ".cram"}]
        if len(chosen) > 1:
            raise EnaError(f"{run}: {len(chosen)} BAM or CRAM files were submitted, not one")
    if not chosen:
        other = KINDS[1 - KINDS.index(kind)]
        wanted = "FASTQ files" if kind == "fastq" else "submitted BAM or CRAM file"
        raise EnaError(f"{run}: ENA has no {wanted}. Try --files {other}")
    left_out = tuple(f.path.name for f in files if f not in chosen and f.path.suffix not in {".bai", ".crai"})
    return Run(
        accession=run,
        sample_accession=record["sample_accession"],
        alias=record.get("sample_alias") or "",
        species=record.get("scientific_name") or "unknown",
        strategy=record.get("library_strategy") or "",
        platform=record.get("instrument_platform") or "",
        bases=int(record.get("base_count") or 0),
        files=tuple(chosen),
        left_out=left_out,
    )


def _get(address: str, query: dict[str, str | int]) -> str:
    try:
        with urllib.request.urlopen(f"{address}?{urllib.parse.urlencode(query)}", timeout=120) as answer:
            return answer.read().decode()
    except OSError as error:
        raise EnaError(f"{urllib.parse.urlsplit(address).hostname} does not answer: {error}") from error


def _table(text: str, separator: str) -> list[dict[str, str]]:
    if not text.strip():
        return []
    return pl.read_csv(text.encode(), separator=separator, infer_schema=False).fill_null("").to_dicts()


def _ena_records(accession: str) -> list[dict[str, str]]:
    common: dict[str, str | int] = {"result": "read_run", "fields": FIELDS, "format": "tsv", "limit": 0}
    if GEO.fullmatch(accession):
        # ENA keeps the names of GEO as the names of the submitter.
        column = "experiment_alias" if accession.startswith("GSM") else "study_alias"
        return _table(_get(f"{API}/search", common | {"query": f'{column}="{accession}"'}), "\t")
    return _table(_get(f"{API}/filereport", common | {"accession": accession}), "\t")


def _ncbi_run(record: dict[str, str]) -> Run:
    """The SRA file of one run, from a line of NCBI's table of runs."""
    run = record["Run"]
    bundle = json.loads(_get(NCBI_FILES, {"acc": run}))["result"][0]
    # Files of the type sralite have made-up base qualities, which a variant caller must not see.
    files = [f for f in bundle.get("files", []) if f["type"] == "sra"]
    links = [place["link"] for f in files for place in f["locations"] if place["link"].startswith(NCBI_HOST)]
    if not links:
        raise EnaError(f"{run}: NCBI has no SRA file with base qualities that is free to download")
    file = RemoteFile(links[0], files[0]["md5"], int(files[0]["size"]), Path(run) / f"{run}.sra")
    return Run(
        accession=run,
        sample_accession=record["BioSample"] or record["Sample"],
        alias=record["SampleName"],
        species=record["ScientificName"] or "unknown",
        strategy=record["LibraryStrategy"],
        platform=record["Platform"],
        bases=int(record["bases"] or 0),
        files=(file,),
        spots=int(record["spots"] or 0),
    )


def _ncbi_runs(accession: str) -> list[Run]:
    return [_ncbi_run(record) for record in _table(_get(NCBI_RUNS, {"acc": accession}), ",")]


def _best(record: dict[str, str], source: str) -> Run:
    """FASTQ at ENA, else a BAM file at ENA, else NCBI. A CRAM file is not taken unasked: it needs its reference."""
    try:
        return parse_run(record, "fastq")
    except EnaError as problem:
        reason = problem
    try:
        submitted = parse_run(record, "submitted")
        if submitted.files[0].path.suffix == ".bam":
            return submitted
    except EnaError:
        pass
    if source == "auto" and (runs := _ncbi_runs(record["run_accession"])):
        return runs[0]
    raise reason


def find_runs(accession: str, kind: str = "fastq", source: str = "auto") -> list[Run]:
    """The runs of a run, experiment, sample or project, or of a GEO sample or series."""
    if not (ACCESSION.fullmatch(accession) or GEO.fullmatch(accession)):
        raise EnaError(
            f"{accession!r} is no accession of a run, experiment, sample or project (such as ERR1955491 or GSM2692389)"
        )
    if source == "ncbi":
        runs = _ncbi_runs(accession)
    elif records := _ena_records(accession):
        runs = [parse_run(r, kind) if kind == "submitted" else _best(r, source) for r in records]
    else:
        runs = _ncbi_runs(accession) if source == "auto" and kind == "fastq" else []
    if not runs:
        places = {"auto": "ENA and NCBI know", "ebi": "ENA knows", "ncbi": "NCBI knows"}[source]
        raise EnaError(f"{places} no reads for {accession}")
    return runs


def sample_names(runs: list[Run]) -> dict[str, str]:
    """A readable name for each sample accession: the submitter's, unless two samples share it."""
    aliases = {r.sample_accession: re.sub(r"[^A-Za-z0-9_.-]+", "_", r.alias).strip("_.-") for r in runs}
    seen = Counter(aliases.values())
    return {key: alias if alias and seen[alias] == 1 else key for key, alias in aliases.items()}


def reads_of(run: Run, folder: Path) -> list[Path]:
    """The files of a run for the sample sheet, below the folder."""
    if not run.is_sra:
        return [file.path for file in run.files]
    here = Path(run.accession)
    pair = [here / f"{run.accession}_{end}.fastq.gz" for end in (1, 2)]
    return pair if (folder / pair[0]).is_file() else [here / f"{run.accession}.fastq.gz"]


def write_sheets(runs: list[Run], folder: Path) -> list[Path]:
    """Write a sample sheet for `init`; one per species, because all samples of a run folder share a genome."""
    names = sample_names(runs)
    species = sorted({run.species for run in runs})
    sheets = []
    for one in species:
        suffix = "" if len(species) == 1 else "." + re.sub(r"[^A-Za-z0-9]+", "_", one)
        sheet = folder / f"samples{suffix}.tsv"
        lines = ["sample\tsex\treads1\treads2\talignment\n"]
        for run in (r for r in runs if r.species == one):
            paths = [str(path) for path in reads_of(run, folder)]
            cells = ["", "", *paths] if run.is_alignment else [*paths, "", ""][:3]
            lines.append("\t".join([names[run.sample_accession], "", *cells]) + "\n")
        sheet.write_text("".join(lines))
        sheets.append(sheet)
    return sheets


def _continue(file: RemoteFile, part: Path) -> None:
    """Fetch what is missing of a file and check the whole."""
    digest = hashlib.md5(usedforsecurity=False)
    have = part.stat().st_size if part.is_file() else 0
    if have > file.size:
        part.unlink()
        have = 0
    if have:
        with part.open("rb") as stream:
            while block := stream.read(BLOCK):
                digest.update(block)
    if have < file.size:
        request = urllib.request.Request(file.url, headers={"Range": f"bytes={have}-"} if have else {})
        with urllib.request.urlopen(request, timeout=120) as answer:
            if have and answer.status != 206:  # the server sends the file from its start
                digest = hashlib.md5(usedforsecurity=False)
                have = 0
            with part.open("ab" if have else "wb") as stream:
                while block := answer.read(BLOCK):
                    stream.write(block)
                    digest.update(block)
    size = part.stat().st_size
    if size < file.size:
        raise ConnectionError(f"the connection ended after {size} of {file.size} bytes")
    if digest.hexdigest() != file.md5:
        part.unlink()
        raise ConnectionError("the checksum is wrong")


def download(file: RemoteFile, folder: Path, pause: float = 10) -> bool:
    """Download one file. A file under its final name was checked before; then nothing is done."""
    target = folder / file.path
    if target.is_file() and target.stat().st_size == file.size:
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_name(target.name + ".part")
    for attempt in range(1, TRIES + 1):
        try:
            _continue(file, part)
            break
        except OSError as error:  # URLError, timeouts and lost connections
            if attempt == TRIES:
                raise EnaError(f"{file.path.name}: {error}. Repeat the command to continue") from error
            time.sleep(pause * attempt)
    part.replace(target)
    return True


def _tool(container: Container, folder: Path, command: list[str]) -> str:
    """Run a command in a container and return what it reports."""
    image = environment(container, "apptainer").split('"')[1]
    cache = os.environ | {
        "APPTAINER_CACHEDIR": os.environ.get("APPTAINER_CACHEDIR", str(REPO / ".cache" / "apptainer"))
    }
    Path(cache["APPTAINER_CACHEDIR"]).mkdir(parents=True, exist_ok=True)
    try:
        done = subprocess.run(
            ["apptainer", "exec", "--bind", str(folder), "--pwd", str(folder), image, *command],
            env=cache,
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError as error:
        raise EnaError("Apptainer is needed to convert files of NCBI") from error
    if done.returncode:
        raise EnaError(f"{command[0]} failed: {done.stderr.strip()[-500:]}")
    return done.stdout + done.stderr


def convert(run: Run, folder: Path, threads: int) -> bool:
    """Turn a checked SRA file into compressed FASTQ files, and delete it."""
    here = (folder / run.accession).resolve()
    if (here / "converted").is_file():
        return False
    work = here / "work"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir()
    report = _tool(
        SRA_TOOLS,
        here,
        [
            "fasterq-dump",
            "--split-3",
            "--threads",
            str(threads),
            "--temp",
            "work",
            "--outdir",
            "work",
            f"./{run.accession}.sra",
        ],
    )
    counted = re.search(r"spots read\s*:\s*([\d,]+)", report)
    if run.spots and (counted is None or int(counted[1].replace(",", "")) != run.spots):
        raise EnaError(f"{run.accession}: not all of its {run.spots} reads were converted")
    tools = load_pipeline("dna").containers["tools"]
    fastq = sorted(work.glob("*.fastq"))
    if len(fastq) == 3:  # the third file holds reads that lost their mate
        fastq = [file for file in fastq if file.stem.endswith(("_1", "_2"))]
    for file in fastq:
        _tool(tools, here, ["bgzip", "--threads", str(threads), f"work/{file.name}"])
        (work / f"{file.name}.gz").replace(here / f"{file.name}.gz")
    shutil.rmtree(work)
    (here / "converted").touch()
    (folder / run.files[0].path).unlink()
    return True


def _finished(run: Run, folder: Path) -> bool:
    return run.is_sra and (folder / run.accession / "converted").is_file()


def missing_bytes(files: list[RemoteFile], folder: Path) -> int:
    total = 0
    for file in files:
        target = folder / file.path
        part = target.with_name(target.name + ".part")
        there = next((p.stat().st_size for p in (target, part) if p.is_file()), 0)
        total += max(file.size - there, 0)
    return total


def fetch(
    runs: list[Run], folder: Path, jobs: int, tell: Callable[[str], None], threads: int = 4
) -> list[Path]:
    """Download the files of all runs, then write the sample sheets."""
    folder.mkdir(parents=True, exist_ok=True)
    todo = [run for run in runs if not _finished(run, folder)]
    files = [file for run in todo for file in run.files]
    needed, free = missing_bytes(files, folder), shutil.disk_usage(folder).free
    # Converting needs room for plain FASTQ files next to the SRA file, one run at a time.
    needed += max((SRA_ROOM * run.files[0].size for run in todo if run.is_sra), default=0)
    if needed > free:
        raise EnaError(f"{needed / 1e9:.1f} GB are needed in {folder}, only {free / 1e9:.1f} GB are free")

    def one(file: RemoteFile) -> str | None:
        try:
            new = download(file, folder)
        except EnaError as error:
            return str(error)
        tell(f"{file.path.name}: {'downloaded, checksum right' if new else 'there already'}")
        return None

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        failed = [message for message in pool.map(one, files) if message]
    if failed:
        raise EnaError("\n".join(failed))
    for run in todo:
        if run.is_sra:
            tell(f"{run.accession}: converting to FASTQ")
            convert(run, folder, threads)
    return write_sheets(runs, folder)
