"""Write self-contained run folders: the workflow, its scripts, the samples and all settings.

A run folder can be inspected before anything runs, and still shows later exactly what was run.
oxo-flow only includes rule files from the folder of the main file, so everything is copied there.
"""

import json
import shutil
import subprocess
import tomllib
from collections.abc import Iterable
from pathlib import Path

from just_pipelines.changes import (
    RECORD,
    Code,
    OldResults,
    Tell,
    check_not_running,
    declared_outputs,
    leftovers,
    settle_old_results,
)
from just_pipelines.genomes import REPO, Genome
from just_pipelines.headers import Sequence, parse_sam_header, read_header
from just_pipelines.pipelines import (
    MODULES_DIR,
    Container,
    Pipeline,
    Setting,
    change_settings,
    default_settings,
)
from just_pipelines.reasons import link_inputs
from just_pipelines.routing import Decision, Route, route_alignment
from just_pipelines.samples import FILES, Row, SheetError, read_sheet, waived

REGISTRY = "ghcr.io/dna-seq/just-pipelines-"
ENGINES = ("apptainer", "docker")
REFERENCE_FILES = (
    "ref.fa",
    "ref.fa.fai",
    "ref.dict",
    "contigs.tsv",
    "nuclear.bed",
    "genes.gtf",
    "genome.toml",
)


def environment(container: Container, engine: str, run_dir: Path | None = None) -> str:
    """One container as an oxo-flow environment table. An image built here is used if there is one.

    In a run folder the image gets a link with a lasting name. oxo-flow repeats every finished step whose image has
    another path, also when it is the same image in another copy of this repository.
    """
    image = container.image or f"{REGISTRY}{container.build}:{container.version}"
    if engine == "docker":
        gpus = ', gpus = "all"' if container.gpu else ""
        return f'{{ docker = "{image}"{gpus} }}'
    local = REPO / "containers" / f"{container.build}.sif"
    if container.build and local.is_file():
        if run_dir is None:
            return f'{{ singularity = "{local}" }}'
        link = run_dir / "images" / f"{container.build}-{container.version}.sif"
        link.parent.mkdir(parents=True, exist_ok=True)
        link.unlink(missing_ok=True)
        link.symlink_to(local.resolve())
        return f'{{ singularity = "{link.relative_to(run_dir)}" }}'
    return f'{{ singularity = "docker://{image}" }}'


def _join_containers(pipelines: list[Pipeline]) -> dict[str, Container]:
    joined: dict[str, Container] = {}
    for pipeline in pipelines:
        for name, container in pipeline.containers.items():
            if joined.setdefault(name, container) != container:
                raise ValueError(f"The pipelines use different versions of the container {name}")
    return joined


def _toml(table: dict[str, Setting]) -> list[str]:
    return [f"{key} = {json.dumps(value)}" for key, value in table.items()]


def _main_file(
    title: str,
    files: list[Path],
    settings: dict[str, Setting],
    config: dict[str, Setting],
    containers: dict[str, Container],
    engine: str,
    run_dir: Path,
    tables: dict[str, Setting] | None = None,
) -> str:
    lines = ["# Written by just-pipelines. The steps are in the included files.", "", "[workflow]"]
    lines += _toml({"name": title, "version": "0.1.0", "profile_mode": "override"} | (tables or {}))
    lines += ["", "[config]", *_toml(config)]
    if settings:
        lines += ["", "# Settings of the pipeline; the included files explain them.", *_toml(settings)]
    lines += ["", "[defaults]", 'shell_prelude = "set -euo pipefail"', "", "[env_groups]"]
    lines += [f"{name} = {environment(container, engine, run_dir)}" for name, container in containers.items()]
    for file in files:
        lines += ["", "[[include]]", f'path = "rules/{file.name}"']
    return "\n".join(lines) + "\n"


def _commit(repo: Path = REPO) -> dict[str, str | bool | None]:
    """The commit of this repository, and whether the code was changed since. Without git nothing is known."""

    def git(*command: str) -> str:
        done = subprocess.run(["git", "-C", str(repo), *command], capture_output=True, text=True, check=True)
        return done.stdout.strip()

    try:
        if (
            Path(git("rev-parse", "--show-toplevel")).resolve() != repo.resolve()
        ):  # a copy inside another repository
            return {"commit": None, "changed_since": None}
        changed = git("status", "--porcelain", "--", "modules", "pipelines", "src")
        return {"commit": git("rev-parse", "HEAD"), "changed_since": bool(changed)}
    except (OSError, subprocess.CalledProcessError):
        return {"commit": None, "changed_since": None}


def _copy_code(run_dir: Path, files: list[Path], script_folders: list[Path], genome_file: Path) -> None:
    ours = (run_dir / "main.oxoflow").is_file() or (run_dir / RECORD).is_file()
    foreign = [name for name in ("rules", "scripts", "profiles") if (run_dir / name).exists()]
    if foreign and not ours:  # they would be replaced
        raise ValueError(f"{run_dir} is no run folder, but has {', '.join(foreign)}. Choose a new folder")
    for name in ("rules", "scripts", "profiles"):
        shutil.rmtree(run_dir / name, ignore_errors=True)
        (run_dir / name).mkdir(parents=True)
    for file in files:
        shutil.copy2(file, run_dir / "rules" / file.name)
    for folder in (MODULES_DIR / "scripts", *script_folders):
        for script in folder.glob("*.*"):
            if (run_dir / "scripts" / script.name).exists():
                raise ValueError(f"Two scripts are called {script.name}")
            shutil.copy2(script, run_dir / "scripts")
    for profile in (REPO / "profiles").glob("*.toml"):
        shutil.copy2(profile, run_dir / "profiles")
    shutil.copy2(genome_file, run_dir / "genome.toml")


def _recipe(index: str) -> Path:
    return MODULES_DIR / "reference" / f"{index}.oxoflow"


def outdated_indexes(reference_dir: Path, indexes: Iterable[str]) -> dict[str, str]:
    """Finished indexes that were built by another recipe than the present one, and why. They can still be used."""
    outdated = {}
    for index in sorted(indexes):
        mark = reference_dir / "index" / f"{index}.done"
        if not mark.is_file():
            continue
        built, now = mark.read_text().strip(), str(default_settings([_recipe(index)])[f"{index}_recipe"])
        if built != now:
            outdated[index] = f"recipe {built}, now {now}" if built else "built before recipes had numbers"
    return outdated


def outdated_warning(reference_dir: Path, genome: Genome, pipelines: list[Pipeline]) -> str | None:
    """One line on indexes of these pipelines that a corrected recipe would build in another way."""
    outdated = outdated_indexes(
        reference_dir, {index for pipeline in pipelines for index in pipeline.indexes}
    )
    if not outdated:
        return None
    options = " ".join(f"--rebuild {index}" for index in outdated)
    return (
        f"WARNING: {reference_dir} has indexes that may be outdated: "
        f"{', '.join(f'{index} ({why})' for index, why in outdated.items())}. They are used as they are. To build them "
        f"again: just-pipelines reference {genome.name} {' '.join(p.name for p in pipelines)} {options}"
    )


def rebuild_files(reference_dir: Path, pipelines: list[Pipeline], names: list[str]) -> list[Path]:
    """The files to delete so that these indexes are built again: their marks and declared outputs."""
    known = {index for pipeline in pipelines for index in pipeline.indexes}
    if unknown := sorted(set(names) - known):
        raise ValueError(
            f"--rebuild: {', '.join(unknown)} is no index of these pipelines. Known: {', '.join(sorted(known))}"
        )
    rules = Code.read([_recipe(name) for name in names], []).rules.values()
    files = {reference_dir / output for rule in rules for output in declared_outputs(rule)}
    return sorted(file for file in files if file.is_file())


def init_reference(
    genome: Genome,
    pipelines: list[Pipeline],
    run_dir: Path,
    engine: str = "apptainer",
    files_dir: Path | None = None,
) -> tuple[list[str], list[str]]:
    """Prepare the download of a genome and the indexes that the pipelines need. Returns what is missing, and what is there.

    Finished parts are left out of the workflow. oxo-flow would build them again after changes that do not touch
    them, such as another path of the same image, while runs are reading them.
    Files of the profile that lie in `files_dir` are taken from there and not downloaded.
    """
    if files_dir and not files_dir.is_dir():
        raise ValueError(f"{files_dir} is not a folder")
    local = str(files_dir.resolve()) if files_dir else ""
    # oxo-flow would see finished files and keep them, so the genes or sequences would be the old ones.
    if (run_dir / "ref.fa").is_file() and _built_from(run_dir) != _parts(_genome_toml(genome)):
        raise ValueError(_other_version(run_dir, genome))
    indexes = sorted({index for pipeline in pipelines for index in pipeline.indexes})
    ready = {"base": REFERENCE_FILES} | {index: (f"index/{index}.done",) for index in indexes}
    there = [part for part, marks in ready.items() if all((run_dir / mark).is_file() for mark in marks)]
    if "base" not in there:  # new sequences need new indexes
        there = []
    missing = [part for part in ready if part not in there]
    if not missing:
        return missing, there
    files = [_recipe(part) for part in missing]
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "index").mkdir(exist_ok=True)
    resolved = run_dir / "genome.resolved.toml"
    resolved.write_text(_genome_toml(genome))
    _copy_code(run_dir, files, [p.folder / "scripts" for p in pipelines], resolved)
    resolved.unlink()
    config: dict[str, Setting] = {
        "genome": genome.name,
        "assembly": genome.assembly,
        "scientific_name": genome.scientific_name,
        "mito_contig": genome.mito_contig,
        "tmp": "tmp",
        "files": local,
        "binds": sorted(genome.local_folders | ({local} if local else set())),
    }
    main = _main_file(
        f"reference-{genome.name}",
        files,
        default_settings(files),
        config,
        _join_containers(pipelines),
        engine,
        run_dir,
    )
    (run_dir / "main.oxoflow").write_text(main)
    return missing, there


def _genome_toml(genome: Genome) -> str:
    """The profile with absolute paths, so that it works from any folder."""
    data = genome.model_dump(exclude_none=True)
    tables = {key: data.pop(key) for key in ("sources", "annotation", "blacklist")}
    lines = _toml(data)
    for name, entries in tables.items():
        for entry in entries:
            rename = entry.pop("rename", {})
            for optional in ("only", "mask", "decoy"):
                if not entry[optional]:
                    del entry[optional]
            lines += ["", f"[[{name}]]", *_toml(entry)]
            if rename:
                pairs = ", ".join(f"{json.dumps(k)} = {json.dumps(v)}" for k, v in rename.items())
                lines.append(f"rename = {{ {pairs} }}")
    return "\n".join(lines) + "\n"


def _parts(profile: str) -> dict[str, object]:
    """What the files of a reference are made from. Masks, the PAR and the sex chromosomes only matter to the runs."""
    data = tomllib.loads(profile)
    keys = ("assembly", "scientific_name", "mito_contig", "sources", "annotation", "blacklist")
    return {key: data.get(key) or [] for key in keys}


def _built_from(reference_dir: Path) -> dict[str, object]:
    profile = reference_dir / "genome.toml"
    return _parts(profile.read_text()) if profile.is_file() else {}


def _other_version(reference_dir: Path, genome: Genome) -> str:
    return (
        f"{reference_dir} was built from another version of the profile {genome.name} (other sequences, genes or "
        "excluded regions). Move or delete that folder and build it again, or give the new profile another name."
    )


def _load_reference(reference_dir: Path, genome: Genome, pipeline: Pipeline) -> tuple[Sequence, ...]:
    needed = [*REFERENCE_FILES, *(f"index/{index}.done" for index in pipeline.indexes)]
    missing = [name for name in needed if not (reference_dir / name).is_file()]
    if missing:
        raise SheetError(
            f"{reference_dir} is not ready for the pipeline {pipeline.name} (no {', '.join(missing)}). "
            f"Build it first: just-pipelines reference {genome.name} {pipeline.name}"
        )
    if "annotation" in pipeline.needs and not genome.annotation:
        raise SheetError(f"The pipeline {pipeline.name} needs genes: add [[annotation]] to {genome.name}")
    if _built_from(reference_dir) != _parts(_genome_toml(genome)):
        raise SheetError(_other_version(reference_dir, genome))
    return parse_sam_header((reference_dir / "ref.dict").read_text()).sequences


def decide(rows: list[Row], reference: tuple[Sequence, ...], pipeline: Pipeline, realign: bool) -> Decision:
    """Choose the route of one sample and check that its files can be read that way."""
    name = rows[0].sample
    alignments = [row for row in rows if row.alignment is not None]
    if not alignments:
        kinds = " and ".join(sorted({row.kind for row in rows}))
        route = Route.SIGNAL if any(row.signal for row in rows) else Route.FASTQ
        return Decision(route, f"{len(rows)} x {kinds} input")
    decisions: list[Decision] = []
    for row in alignments:
        assert row.alignment is not None
        header = read_header(row.alignment)
        decision = route_alignment(header, reference, realign)
        if decision.route == Route.REUSE and not pipeline.reuse_alignment:
            decision = Decision(Route.REALIGN, f"the pipeline {pipeline.name} always aligns the reads itself")
        if len(rows) > 1:
            decision = Decision(Route.REALIGN, "several inputs are joined, so all reads are aligned again")
        ours = {(s.name, s.md5) for s in reference}
        foreign = [s for s in header.sequences if s.md5 is None or (s.name, s.md5) not in ours]
        if header.file_format == "cram" and foreign and row.reference is None:
            raise SheetError(
                f"{name}: {row.alignment.name} was written with another reference ({decision.reason}). "
                "Name that FASTA file in the `reference` column, otherwise its reads cannot be restored."
            )
        decisions.append(decision)
    return decisions[0]


def _lanes(rows: list[Row], reference_fasta: Path) -> str:
    """The inputs of one sample: kind, lane name, file, and second reads or the reference of a CRAM."""
    lines = []
    for number, row in enumerate(rows, start=1):
        lane = f"{row.sample}.{number}"
        if row.alignment is not None:
            own = row.reference
            if own is None and read_header(row.alignment).file_format == "cram":
                own = reference_fasta
            cells = ["alignment", lane, row.alignment, own or "-"]
        elif row.signal is not None:
            cells = ["signal", lane, row.signal, "-"]
        else:
            cells = ["fastq", lane, row.reads1, row.reads2 or "-"]
        lines.append("\t".join(map(str, cells)) + "\n")
    return "".join(lines)


def _sheet_of_results(samples: dict[str, list[Row]], pipeline: Pipeline) -> str:
    """The sample sheet as a part of the results: one line per sample, with all columns and the names of its files.

    Without folders, because results are passed on. The notes are only here and not in the samples.tsv that
    oxo-flow reads, so that free text cannot get into a command.
    """
    rows = [row for lanes in samples.values() for row in lanes]
    files = [name for name in FILES if any(getattr(row, name) for row in rows)]
    lines = [["sample", "sex", *pipeline.columns, *rows[0].notes, *files]]
    for name, lanes in samples.items():
        first = lanes[0]
        named = [",".join(p.name for row in lanes if (p := getattr(row, kind))) or "-" for kind in files]
        lines.append(
            [name, first.sex, *(first.extra[c] for c in pipeline.columns), *first.notes.values(), *named]
        )
    return "".join("\t".join(line) + "\n" for line in lines)


def _profile_files(genome: Genome, genome_file: Path) -> dict[str, bytes]:
    """What a run folder gets from the genome profile. The masks may be newer than the reference."""
    mask = [f"{genome.mito_contig}\t{p - 1}\t{p}\n" for p in genome.mito_mask_positions]
    files = {"genome.toml": _genome_toml(genome).encode(), "mito_mask.bed": "".join(mask).encode()}
    if genome.haploid_contigs and genome.par_bed:
        files["par.bed"] = (genome_file.parent / genome.par_bed).read_bytes()
    return files


def init_run(
    pipeline: Pipeline,
    genome: Genome,
    genome_file: Path,
    sheet: Path,
    reference_dir: Path,
    run_dir: Path,
    changes: dict[str, str] | None = None,
    realign: bool = False,
    engine: str = "apptainer",
    old_results: OldResults = "stop",
    tell: Tell = print,
) -> dict[str, Decision]:
    """Create or renew the run folder and return the route chosen for each sample."""
    reference_dir = reference_dir.resolve()
    reference = _load_reference(reference_dir, genome, pipeline)
    files = pipeline.rule_files
    settings = change_settings(default_settings(files), changes or {})
    samples = read_sheet(sheet, pipeline, settings)
    decisions = {name: decide(rows, reference, pipeline, realign) for name, rows in samples.items()}

    if warning := outdated_warning(reference_dir, genome, [pipeline]):
        tell(warning)
    for line in waived(samples, pipeline, settings):
        tell(line)
    script_folders = [pipeline.folder / "scripts"]
    profile = _profile_files(genome, genome_file)
    code = Code.read(files, [MODULES_DIR / "scripts", *script_folders], profile)
    if (run_dir / "main.oxoflow").is_file():
        check_not_running(run_dir)
        old_rules = Code.of_run(run_dir).rules
        settle_old_results(run_dir, code, set(samples), old_results, tell)
        for name, left in leftovers(
            run_dir, [*old_rules.values(), *code.rules.values()], set(samples)
        ).items():
            tell(f"{name} is not in the sheet any more. Its files stay:" + "".join(f"\n  {f}" for f in left))
            tell("The quality report reads all of qc/, so it can still show this sample.")

    run_dir.mkdir(parents=True, exist_ok=True)
    _copy_code(run_dir, files, script_folders, reference_dir / "genome.toml")
    (run_dir / RECORD).write_text(json.dumps(code.checksums, indent=2) + "\n")
    (run_dir / "commit.json").write_text(json.dumps(_commit()) + "\n")
    (run_dir / "lanes").mkdir(exist_ok=True)
    for name, content in profile.items():
        (run_dir / name).write_bytes(content)
    par_bed = "par.bed" if "par.bed" in profile else "-"

    table = ["\t".join(["sample", "route", "sex", *pipeline.columns, "reason"]) + "\n"]
    for name, rows in samples.items():
        (run_dir / "lanes" / f"{name}.tsv").write_text(_lanes(rows, reference_dir / "ref.fa"))
        decision, first = decisions[name], rows[0]
        extra = [first.extra[column] for column in pipeline.columns]
        table.append("\t".join([name, decision.route, first.sex, *extra, decision.reason]) + "\n")
    (run_dir / "samples.tsv").write_text("".join(table))
    (run_dir / "results").mkdir(exist_ok=True)
    (run_dir / "results" / "samples.tsv").write_text(_sheet_of_results(samples, pipeline), encoding="utf-8")
    (run_dir / "groups.tsv").write_text(f"name\tsamples\nall\t{','.join(samples)}\n")

    folders = {str(f if f.is_dir() else f.parent) for rows in samples.values() for r in rows for f in r.files}
    config: dict[str, Setting] = {
        "pipeline": pipeline.name,
        "genome": genome.name,
        "assembly": genome.assembly,
        "mito_contig": genome.mito_contig,
        "reference": str(reference_dir),
        "haploid_contigs": ",".join(genome.haploid_contigs) if par_bed != "-" else "-",
        "par_bed": par_bed,
        "tmp": "tmp",
        "sample_names": list(samples),
        "binds": sorted(folders | {str(reference_dir)}),
    }
    tables: dict[str, Setting] = {"metadata_file": "samples.tsv", "sample_groups_file": "groups.tsv"}
    main = _main_file(run_dir.name, files, settings, config, pipeline.containers, engine, run_dir, tables)
    (run_dir / "main.oxoflow").write_text(main)
    link_inputs(run_dir, {name: {f for row in rows for f in row.files} for name, rows in samples.items()})
    return decisions
