"""Command line: prepare references and run folders, and start oxo-flow on them."""

import json
import os
import shutil
import subprocess
import tomllib
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Annotated, Any

import typer
from dotenv import load_dotenv

from just_pipelines import ena, encode, ncbi, reasons
from just_pipelines import ui as web
from just_pipelines.changes import check_not_running, remove_files, repeat_damaged
from just_pipelines.genomes import REPO, known_genomes, load_genome
from just_pipelines.pipelines import default_settings, known_pipelines, load_pipeline
from just_pipelines.rundir import ENGINES, init_reference, init_run, outdated_warning, rebuild_files

app = typer.Typer(
    no_args_is_help=True, add_completion=False, help=__doc__, pretty_exceptions_show_locals=False
)


SIGNER = "JUST_PIPELINES_BY"


@app.callback()
def settings() -> None:
    """Cross-species sequencing pipelines: prepare references and run folders, and start oxo-flow on them."""
    signed = os.environ.get(SIGNER)
    load_dotenv(REPO / ".env")  # for example the proxy or APPTAINER_CACHEDIR; what is set already wins
    if signed is None:
        os.environ.pop(SIGNER, None)  # a file that all users of this copy share must not sign for them


ProfileOption = Annotated[str | None, typer.Option(help="Where to run, for example haumea; default: here")]
EngineOption = Annotated[str, typer.Option(help="apptainer, or docker (also for Podman)")]
GENOME_HELP = f"{', '.join(known_genomes())}, or the path of a genome profile (TOML)"


@contextmanager
def explained() -> Iterator[None]:
    """Show mistakes of the user as one message instead of a traceback."""
    try:
        yield
    except (ValueError, FileNotFoundError) as error:
        typer.secho(str(error), fg="red", err=True)
        raise typer.Exit(2) from error


def oxo_flow() -> str:
    """The pinned oxo-flow of this checkout, or else the one on the PATH."""
    pinned = REPO / ".tools" / "bin" / "oxo-flow"
    found = str(pinned) if pinned.is_file() else shutil.which("oxo-flow")
    if found is None:
        raise typer.BadParameter("oxo-flow is missing. Get it with scripts/get-oxo-flow.sh")
    return found


def launch_environment(run_dir: Path, profile: str | None) -> dict[str, str]:
    """oxo-flow mounts only the run folder into Apptainer. The folders of the inputs are added here."""
    config = tomllib.loads((run_dir / "main.oxoflow").read_text())["config"]
    if profile:
        settings = tomllib.loads((run_dir / "profiles" / f"{profile}.toml").read_text())
        config |= settings.get("config", {})
    gone = [folder for folder in config["binds"] if not Path(folder).is_dir()]
    if gone:
        raise typer.BadParameter(f"these input folders are missing on this computer: {', '.join(gone)}")
    binds = [f"{folder}:{folder}:ro" for folder in config["binds"]]
    if Path(config["tmp"]).is_absolute():
        binds.append(config["tmp"])
    cache = REPO / ".cache"
    environment = dict(os.environ)
    already = environment.get("APPTAINER_BIND")
    environment["APPTAINER_BIND"] = ",".join(([already] if already else []) + binds)
    environment.setdefault("APPTAINER_CACHEDIR", str(cache / "apptainer"))
    passed_on = [v for v in ("http_proxy", "https_proxy", "no_proxy") if v in environment]
    samples = run_dir / "samples.tsv"
    if samples.is_file() and "\tsignal\t" in samples.read_text():
        environment["APPTAINER_NV"] = "1"  # basecalling needs the GPU; oxo-flow has no option for it
        passed_on.append("APPTAINER_NV")
    listed = environment.get("OXO_FLOW_ENV_PASSTHROUGH")
    environment["OXO_FLOW_ENV_PASSTHROUGH"] = ",".join(([listed] if listed else []) + passed_on)
    Path(environment["APPTAINER_CACHEDIR"]).mkdir(parents=True, exist_ok=True)
    return environment


def start(run_dir: Path, profile: str | None, jobs: int, dry_run: bool, extra: list[str]) -> None:
    command = [oxo_flow(), "dry-run" if dry_run else "run", "main.oxoflow"]
    if profile:
        command += ["--profile", profile]
    if not dry_run:
        command += ["-j", str(jobs), "--provenance", "--cache-dir", str(REPO / ".cache" / "images")]
    result = subprocess.run(
        command + extra, cwd=run_dir, env=launch_environment(run_dir, profile), check=False
    )
    raise typer.Exit(result.returncode)


def _check_engine(engine: str) -> None:
    if engine not in ENGINES:
        raise typer.BadParameter(f"--engine must be one of {', '.join(ENGINES)}")


@app.command("list")
def list_all() -> None:
    """Show the pipelines with their settings, and the genomes."""
    typer.echo("Pipelines")
    for name in known_pipelines():
        pipeline = load_pipeline(name)
        typer.echo(f"  {name:<12} {pipeline.title}")
        typer.echo(f"  {'':<12} input: {', '.join(sorted(pipeline.inputs))}")
        for column, details in pipeline.columns.items():
            typer.echo(f"  {'':<12} column {column}: {details.description}")
        for key, value in default_settings(pipeline.rule_files).items():
            typer.echo(f"  {'':<12} setting {key} = {value}")
    typer.echo("Genomes")
    for name in known_genomes():
        genome, _ = load_genome(name)
        typer.echo(f"  {name:<12} {genome.scientific_name}, {genome.assembly}")


@app.command()
def reference(
    genome: Annotated[str, typer.Argument(help=GENOME_HELP)],
    pipelines: Annotated[list[str], typer.Argument(help="Pipelines whose indexes to build")],
    directory: Annotated[Path, typer.Option("--dir", help="Folder for all references")] = Path("references"),
    profile: ProfileOption = None,
    engine: EngineOption = "apptainer",
    jobs: Annotated[int, typer.Option("-j", help="Steps at the same time")] = 2,
    dry_run: Annotated[bool, typer.Option(help="Only show the plan")] = False,
    files: Annotated[
        Path | None,
        typer.Option(
            help="Folder with files you have already; those with the right name and MD5 are not downloaded"
        ),
    ] = None,
    rebuild: Annotated[
        list[str] | None,
        typer.Option(help="Index to delete and build again, may be repeated. Not while runs are using it"),
    ] = None,
) -> None:
    """Download a genome and build the indexes of some pipelines. More can be added later."""
    _check_engine(engine)
    with explained():
        chosen, _ = load_genome(genome)
        target = directory / chosen.name
        wanted = [load_pipeline(name) for name in pipelines]
        if old := rebuild_files(target, wanted, rebuild or []):
            typer.echo(
                f"{'Would delete' if dry_run else 'Deleting'}:" + "".join(f"\n  {file}" for file in old)
            )
            if dry_run:
                typer.echo("and build them again")
                return
            check_not_running(target)
            remove_files(target, old)
        missing, there = init_reference(chosen, wanted, target, engine, files)
        warning = outdated_warning(target, chosen, wanted)
    names = {"base": "sequences and genes"}
    if there:
        typer.echo(f"There already, not built again: {', '.join(names.get(part, part) for part in there)}")
    if warning:
        typer.echo(warning)
    if not missing:
        typer.echo(f"{target} is ready. To build an index again, add --rebuild NAME")
        return
    start(target, profile, jobs, dry_run, [])


@app.command("profile")
def new_profile(
    accession: Annotated[str, typer.Argument(help="Assembly of RefSeq, such as GCF_011762595.2")],
    name: Annotated[str, typer.Argument(help="Name of the genome, such as dolphin")],
    directory: Annotated[Path, typer.Option("--dir", help="Folder for the profile")] = Path("."),
    mito: Annotated[
        str | None,
        typer.Option(help="Mitochondrial sequence at NCBI to use, for example of a close relative"),
    ] = None,
) -> None:
    """Write the genome profile of another species from its RefSeq assembly. For RNA-seq; nothing large is downloaded."""
    file = directory / f"{name}.toml"
    with explained():
        if file.exists():
            raise ValueError(f"{file} is there already")
        text = ncbi.fetch_profile(accession, name, mito)
        directory.mkdir(parents=True, exist_ok=True)
        file.write_text(text)
        genome, _ = load_genome(str(file))
    typer.echo(f"{file}: {genome.scientific_name}, {genome.assembly}, mitochondrion {genome.mito_contig}")
    typer.echo(f"\nNext: just-pipelines reference {file} rna")


@app.command()
def fetch(
    accessions: Annotated[
        list[str],
        typer.Argument(
            help="Runs, samples or projects, such as ERR1955491, PRJEB16012 or GSM2692389, or experiments of ENCODE, such as ENCSR637XSC"
        ),
    ],
    directory: Annotated[Path, typer.Option("--dir", help="Folder for the reads")] = Path("data/ena"),
    files: Annotated[
        str, typer.Option(help="fastq, or submitted for the BAM or CRAM file that was handed in")
    ] = "fastq",
    source: Annotated[
        str, typer.Option(help="auto: EBI, and NCBI only for what EBI does not have; or ebi, or ncbi")
    ] = "auto",
    jobs: Annotated[int, typer.Option("-j", min=1, max=8, help="Files at the same time")] = 4,
    connections: Annotated[int, typer.Option(min=1, max=32, help="Connections, shared by these files")] = 16,
    threads: Annotated[int, typer.Option(min=1, help="Threads to convert files of NCBI")] = 4,
    dry_run: Annotated[bool, typer.Option(help="Only show what would be downloaded")] = False,
) -> None:
    """Download public reads from ENA (EMBL-EBI), or else NCBI, or from ENCODE, check them, and write their sample sheet."""
    if files not in ena.KINDS:
        raise typer.BadParameter(f"--files must be one of {', '.join(ena.KINDS)}")
    if source not in ena.SOURCES:
        raise typer.BadParameter(f"--source must be one of {', '.join(ena.SOURCES)}")
    if source == "ncbi" and files == "submitted":
        raise typer.BadParameter("--files submitted works only with EBI")
    if (files, source) != ("fastq", "auto") and any(encode.ACCESSION.fullmatch(name) for name in accessions):
        raise typer.BadParameter("--files and --source are not for experiments of ENCODE")
    remarks: dict[str, None] = {}  # each once, in this order
    with explained():
        found: dict[tuple[str, str], ena.Run] = {}
        experiments = [name for name in accessions if encode.ACCESSION.fullmatch(name)]
        if len(experiments) > 1:
            encode.prepare(experiments, lambda text: typer.echo(text, err=True))
        for name in accessions:
            if encode.ACCESSION.fullmatch(name):
                try:
                    more, said = encode.find_runs(name)
                except encode.NoReadsError as problem:
                    if len(accessions) == 1:
                        raise
                    more, said = [], [f"SKIPPED {problem}"]  # one of thousands must not stop the others
                remarks |= dict.fromkeys(said)
            else:
                more = ena.find_runs(name, files, source)
            found |= {(run.accession, run.sample_accession): run for run in more}
        runs = list(found.values())
        if not runs:
            raise ena.EnaError("\n".join(remarks))
        names = ena.sample_names(runs)
        for run in runs:
            size = sum(file.size for file in run.files) / 1e9
            typer.echo(
                f"{run.accession} ({run.archive}): {names[run.sample_accession]}, {run.species}, {run.strategy}, {run.platform}, "
                f"{run.bases / 1e9:.1f} Gb in {len(run.files)} file(s), {size:.1f} GB"
            )
            if run.left_out:
                typer.echo(f"  left out: {', '.join(run.left_out)}")
        for remark in remarks:
            typer.echo(f"NOTE {remark}")
        everything = ena.files_of(runs)
        needed, size = ena.missing_bytes(everything, directory), sum(file.size for file in everything)
        typer.echo(f"To download: {needed / 1e9:.1f} GB of {size / 1e9:.1f} GB in {len(everything)} files")
        if dry_run:
            return
        sheets = ena.fetch(runs, directory, jobs, typer.echo, threads, connections)
    for sheet in sheets:
        typer.echo(f"Sample sheet: {sheet}")
    if any(run.files[0].path.suffix == ".cram" for run in runs):
        typer.echo(
            "CRAM files need the FASTA they were written with, unless it is ours: add the column `reference`."
        )


@app.command()
def init(
    pipeline: Annotated[str, typer.Argument(help="Name of the pipeline, see `just-pipelines list`")],
    run_dir: Annotated[
        Path, typer.Argument(help="Folder for this run: a new one, or one made by init, which is renewed")
    ],
    samples: Annotated[Path, typer.Option(help="Sample sheet (tab-separated)", exists=True)],
    genome: Annotated[str, typer.Option(help=GENOME_HELP)],
    directory: Annotated[Path, typer.Option("--references", help="Folder of the references")] = Path(
        "references"
    ),
    settings: Annotated[list[str] | None, typer.Option("--set", help="NAME=VALUE, may be repeated")] = None,
    realign: Annotated[bool, typer.Option(help="Align again even if the alignment could be reused")] = False,
    engine: EngineOption = "apptainer",
    keep_results: Annotated[
        bool, typer.Option("--keep-results", help="Scripts changed: keep the results of the old ones")
    ] = False,
    rerun_changed: Annotated[
        bool,
        typer.Option(
            "--rerun-changed", help="Scripts changed: delete the results of the old ones, to run again"
        ),
    ] = False,
) -> None:
    """Check the inputs and write a run folder. Nothing is computed yet."""
    _check_engine(engine)
    if keep_results and rerun_changed:
        raise typer.BadParameter("--keep-results and --rerun-changed exclude each other")
    pairs = [text.partition("=") for text in settings or []]
    if any(not separator for _, separator, _ in pairs):
        raise typer.BadParameter("--set needs NAME=VALUE")
    changes = {key.strip(): value.strip() for key, _, value in pairs}
    with explained():
        chosen, file = load_genome(genome)
        decisions = init_run(
            load_pipeline(pipeline),
            chosen,
            file,
            samples,
            directory / chosen.name,
            run_dir,
            changes,
            realign,
            engine,
            "keep" if keep_results else "rerun" if rerun_changed else "stop",
            typer.echo,
        )
    for name, decision in decisions.items():
        typer.echo(f"{name}: {decision.route} ({decision.reason})")
    typer.echo(f"\nNext: just-pipelines run {run_dir}")


@app.command(context_settings={"allow_extra_args": True, "ignore_unknown_options": True})
def run(
    context: typer.Context,
    run_dir: Annotated[Path, typer.Argument(help="Folder made by init", exists=True)],
    profile: ProfileOption = None,
    jobs: Annotated[int, typer.Option("-j", help="Steps at the same time")] = 4,
    dry_run: Annotated[bool, typer.Option(help="Only show the plan")] = False,
) -> None:
    """Run, or continue, a run folder. Further options are passed on to oxo-flow."""
    if not dry_run:
        with explained():
            repeat_damaged(run_dir, typer.echo)
    start(run_dir, profile, jobs, dry_run, context.args)


@app.command()
def ui(
    run_dir: Annotated[Path, typer.Argument(help="Folder made by init", exists=True)],
    port: Annotated[int, typer.Option(help="Port of the page on this computer")] = 18080,
    jobs: Annotated[int, typer.Option("-j", help="Steps at the same time")] = 4,
    browser: Annotated[bool, typer.Option(help="Open the page")] = True,
) -> None:
    """Run a run folder and watch it in the browser. Works on a copy; not for shared computers."""
    with explained():
        if not web.SERVER.is_file():
            typer.echo(web.LICENCE)
            typer.confirm("Does your use fit, and should the interface be downloaded now?", abort=True)
            web.install()
        web.show(run_dir.resolve(), launch_environment(run_dir, None), port, jobs, browser)


ByOption = Annotated[
    str | None,
    typer.Option(envvar=SIGNER, help="Who says so: a person, a script, or a model with its version"),
]
AmongOption = Annotated[list[Path] | None, typer.Option(help="Folder with run folders, may be repeated")]
JsonOption = Annotated[bool, typer.Option("--json", help="Everything, for programs")]


def _signed(by: str | None) -> str:
    if not by or not by.strip():
        raise ValueError(f"Who says so? Give --by NAME or set {SIGNER}. The name is not guessed")
    return by.strip()


def _show(found: Any, lines: list[str], as_json: bool) -> None:
    typer.echo(json.dumps(found, indent=2, ensure_ascii=False) if as_json else "\n".join(lines))


@app.command()
def note(
    file: Annotated[Path, typer.Argument(help="File of a run folder, or the run folder")],
    say: Annotated[str | None, typer.Option(help="use, with care, part, do not use, or other words")] = None,
    why: Annotated[str | None, typer.Option(help="The reason, in a sentence")] = None,
    by: ByOption = None,
    evidence: Annotated[list[str] | None, typer.Option(help="File or web address, may be repeated")] = None,
    basis: Annotated[str | None, typer.Option(help="measured, inferred or guess")] = None,
    replaces: Annotated[list[str] | None, typer.Option(help="Older note, may be repeated")] = None,
    about: Annotated[str | None, typer.Option(help="One sample or experiment of several in the file")] = None,
    question: Annotated[str | None, typer.Option(help="Makes it a decision")] = None,
    choice: Annotated[list[str] | None, typer.Option(help="Possible answer, may be repeated")] = None,
    show: Annotated[bool, typer.Option("--show", help="Only show the notes on this file")] = False,
    as_json: JsonOption = False,
) -> None:
    """Say what a result is worth and why, or keep a decision. Notes are only added, never changed."""
    with explained():
        if show and (say or why or evidence or basis or replaces or about or question or choice):
            raise ValueError("--show only shows notes. Leave out the other options to see them")
        if not show:
            if not say or not why:
                raise ValueError("A note needs --say and --why")
            options = {
                "about": about,
                "basis": basis,
                "replaces": replaces or [],
                "question": question,
                "choices": choice or [],
            }
            reasons.add_note(file, _signed(by), evidence or [], say=say, why=why, **options)
        run, name = reasons.locate(file)
        found = reasons.notes_on(run, {name})
        _show(found, reasons.note_lines(found) or [f"No notes on {file}"], as_json)


@app.command()
def why(file: Path, as_json: JsonOption = False) -> None:
    """Show how a file was made, the notes on it, and the same for the files of other runs behind it."""
    with explained():
        found = reasons.why(file)
        _show(found, reasons.why_lines(found), as_json)


@app.command()
def verdicts(
    among: AmongOption = None,
    about: Annotated[str | None, typer.Option(help="Only this sample or experiment")] = None,
    as_json: JsonOption = False,
) -> None:
    """List the present verdicts and decisions in all run folders."""
    with explained():
        found = reasons.verdicts(among or [Path()], about)
        rows = [
            (a["say"] or a["state"], a["about"] or "", a["question"] or "", a["run"], a["file"])
            for a in found
        ]
        _show(found, ["\t".join(row) for row in rows], as_json)


@app.command()
def affected(
    file: Path,
    among: AmongOption = None,
    note: Annotated[str | None, typer.Option(help="Only what was done because of this decision")] = None,
    as_json: JsonOption = False,
) -> None:
    """Find all runs that were built on a file, a run or a decision, and the notes that rest on it."""
    with explained():
        if not among:
            raise ValueError("Name the folder with the run folders to look through: --among FOLDER")
        found = reasons.affected(file, among, note)
        _show(found, reasons.affected_lines(found), as_json)
        if found["unreadable"]:
            raise typer.Exit(3)  # the list may be too short


@app.command()
def link(
    run_dir: Path,
    files: list[Path],
    by: ByOption = None,
    how: Annotated[str, typer.Option(help="used, evidence, or waits: only comes after it")] = "used",
    because: Annotated[str | None, typer.Option(help="The decision in that run that led to this one")] = None,
) -> None:
    """Say that a folder, also one of other work, was built on files of other runs."""
    with explained():
        for parent in reasons.link(run_dir, files, _signed(by), how, because):
            checked = "" if parent.sha256 else " (no checksum, only size and time)"
            typer.echo(f"{run_dir} was built on {parent.path}{checked}")


if __name__ == "__main__":
    app()
