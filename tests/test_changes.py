"""`init` with new code on a run folder that has finished steps, tried with the real oxo-flow and tiny steps."""

import fcntl
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from test_inputs import _reference

from just_pipelines import pipelines
from just_pipelines.changes import (
    KEPT,
    PROFILE,
    READ_FROM_GENOME,
    RECORD,
    Code,
    declared_outputs,
    remove_files,
    repeat_damaged,
)
from just_pipelines.genomes import REPO, load_genome
from just_pipelines.pipelines import MODULES_DIR, Pipeline, known_pipelines, load_pipeline
from just_pipelines.rundir import _commit, init_run
from just_pipelines.samples import SheetError

PINNED = REPO / ".tools" / "bin" / "oxo-flow"
OXO_FLOW = str(PINNED) if PINNED.is_file() else shutil.which("oxo-flow")
needs_oxo_flow = pytest.mark.skipif(OXO_FLOW is None, reason="get it with scripts/get-oxo-flow.sh")

RULES = """
[workflow]
name = "toy"
version = "0.1.0"

[[rules]]
name = "draft"
input = { lanes = "lanes/{sample}.tsv" }
output = { text = "draft/{sample}.txt" }
temporary = true
shell = "bash scripts/draft.sh {sample} {output.text}"

[[rules]]
name = "clean"
input = { text = "draft/{sample}.txt" }
output = { text = "results/{sample}.txt" }
shell = "cat {input.text} > {output.text}"

[[rules]]
name = "other"
input = { lanes = "lanes/{sample}.tsv" }
output = { text = "results/{sample}.other.txt" }
shell = "bash scripts/other.sh > {output.text}"

[[rules]]
name = "pair"
target = true
input = { text = "results/{sample}.txt", other = "results/{sample}.other.txt" }
output = { text = "results/{sample}.pair.txt" }
shell = "cat {input.text} {input.other} > {output.text}"

[[rules]]
name = "report"
target = true
input = []
expand_inputs = [
  { pattern = "results/{sample}.txt", variables = { sample = "config.sample_names" } },
  { pattern = "results/{sample}.other.txt", variables = { sample = "config.sample_names" } },
]
output = ["results/report.txt"]
shell = "cat {input} > {output}"
"""


class Toy:
    """A pipeline of five small steps, and a run folder of it."""

    def __init__(self, folder: Path) -> None:
        self.folder, self.run_dir = folder, folder / "run"
        self.code = folder / "pipelines" / "toy"
        (self.code / "scripts").mkdir(parents=True)
        self.rules(RULES)
        self.script("draft.sh", 'source "$(dirname "$0")/words.sh"\necho "$word $1" > "$2"\n')
        self.script("words.sh", "word=old\n")
        self.script("other.sh", "echo other\n")
        self.reference = _reference(folder / "ref")
        self.sheet("A", "B")
        self.told: list[str] = []

    def rules(self, text: str) -> None:
        (self.code / "workflow.oxoflow").write_text(text)

    def script(self, name: str, text: str) -> None:
        (self.code / "scripts" / name).write_text(text)

    def sheet(self, *samples: str) -> None:
        lines = [f"{name}\t{name}_1.fq\t{name}_2.fq\n" for name in samples]
        for name in samples:
            (self.folder / f"{name}_1.fq").touch()
            (self.folder / f"{name}_2.fq").touch()
        (self.folder / "sheet.tsv").write_text("sample\treads1\treads2\n" + "".join(lines))

    def init(self, old_results="stop", **profile) -> str:
        self.told.clear()
        genome, file = load_genome("human")
        genome = genome.model_copy(update=profile)
        toy = Pipeline(name="toy", title="", inputs={"paired"}, containers={})
        where = (self.folder / "sheet.tsv", self.reference, self.run_dir)
        init_run(toy, genome, file, *where, old_results=old_results, tell=self.told.append)
        return "\n".join(self.told)

    def run(self) -> str:
        """Run it, and return the report."""
        assert OXO_FLOW
        subprocess.run([OXO_FLOW, "run", "main.oxoflow"], cwd=self.run_dir, check=True, capture_output=True)
        return (self.run_dir / "results/report.txt").read_text()


@pytest.fixture
def toy(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Toy:
    monkeypatch.setattr(pipelines, "PIPELINES_DIR", tmp_path / "pipelines")
    return Toy(tmp_path)


OLD, NEW = "old A\nold B\nother\nother\n", "new A\nnew B\nother\nother\n"


@needs_oxo_flow
@pytest.mark.parametrize("record", [True, False], ids=["with checksums", "folder of an older version"])
def test_results_of_a_changed_script_are_never_kept_silently(toy: Toy, record: bool) -> None:
    assert toy.init() == ""
    assert toy.run() == OLD
    if not record:
        (toy.run_dir / RECORD).unlink()
    assert toy.init() == ""  # nothing changed

    toy.script("words.sh", "word=new\n")
    before = {p: p.read_bytes() for p in toy.run_dir.rglob("*") if p.is_file()}
    with pytest.raises(SheetError, match=r"--rerun-changed(.|\n)*--keep-results") as stopped:
        toy.init()
    message = str(stopped.value)
    assert "draft_all_A (words.sh)" in message and "draft_all_B (words.sh)" in message
    assert "other_all" not in message and "clean_all" not in message
    assert {p: p.read_bytes() for p in toy.run_dir.rglob("*") if p.is_file()} == before

    assert "draft_all_A (words.sh)" in toy.init("keep")
    assert toy.run() == OLD
    kept = (toy.run_dir / KEPT).read_text().splitlines()
    assert [line.split("\t")[::2] for line in kept[1:]] == [
        ["draft_all_A", "words.sh"],
        ["draft_all_B", "words.sh"],
    ]
    assert "Kept from older scripts" in toy.init()  # said again, but decided already

    other = (toy.run_dir / "results/A.other.txt").stat().st_mtime_ns
    assert "results/A.txt" in toy.init(
        "rerun"
    )  # the draft itself is gone, so what was made from it has to go
    assert not (toy.run_dir / "results/A.txt").exists()
    assert not (toy.run_dir / KEPT).exists()
    assert toy.run() == NEW
    assert (toy.run_dir / "results/A.pair.txt").read_text() == "new A\nother\n"
    assert (toy.run_dir / "results/A.other.txt").stat().st_mtime_ns == other, "its script is the same"
    assert toy.init() == ""


@needs_oxo_flow
def test_kept_results_that_were_made_again_are_forgotten(toy: Toy) -> None:
    toy.init()
    toy.run()
    toy.script("other.sh", "echo another\n")
    toy.init("keep")
    (toy.run_dir / "results/A.other.txt").unlink()
    assert toy.run() == "old A\nold B\nanother\nother\n"
    told = toy.init()
    assert "other_all_B" in told and "other_all_A" not in told


@needs_oxo_flow
def test_a_script_changed_by_hand_in_the_run_folder_counts(toy: Toy) -> None:
    toy.init()
    (toy.run_dir / "scripts/other.sh").write_text("echo by hand\n")
    toy.run()
    with pytest.raises(SheetError, match=r"other_all_A \(other.sh\)"):
        toy.init()


@needs_oxo_flow
@pytest.mark.parametrize("record", [True, False], ids=["with checksums", "folder of an older version"])
def test_results_of_an_old_genome_profile_are_never_kept_silently(toy: Toy, record: bool) -> None:
    toy.rules(
        RULES.replace("scripts/other.sh >", "scripts/other.sh {config.par_bed} >").replace(
            "cat {input.text} >", "cat {input.text} mito_mask.bed >"
        )
    )
    toy.init()
    toy.run()
    if not record:
        (toy.run_dir / RECORD).unlink()
    assert toy.init() == ""
    assert toy.init(name="other") == ""  # no script reads this
    with pytest.raises(SheetError, match=r"clean_all_A \(mito_mask.bed\)") as stopped:
        toy.init(mito_mask=[7])
    assert "other_all" not in str(stopped.value) and "draft_all" not in str(stopped.value)
    borders = toy.folder / "new.bed"
    borders.write_text("X\t0\t9\n")
    with pytest.raises(SheetError, match=r"other_all_A \(par.bed\)") as stopped:
        toy.init(par_bed=str(borders))
    assert "clean_all" not in str(stopped.value)
    assert "clean_all_A (mito_mask.bed)" in toy.init("rerun", mito_mask=[7])
    assert "\t6\t7\n" in toy.run()


@needs_oxo_flow
def test_oxo_flow_repeats_steps_with_a_changed_rule(toy: Toy) -> None:
    toy.init()
    toy.run()
    toy.rules(RULES.replace("bash scripts/other.sh", "bash scripts/other.sh | tr a-z A-Z"))
    told = toy.init()
    assert "Rules changed: other" in told and "other_all_A" in told and "draft" not in told
    assert toy.run() == "old A\nold B\nOTHER\nOTHER\n"


@needs_oxo_flow
def test_files_of_a_removed_sample_are_named_and_stay(toy: Toy) -> None:
    toy.init()
    toy.run()
    toy.sheet("A")
    told = toy.init()
    assert "B is not in the sheet any more" in told
    for name in ("lanes/B.tsv", "results/B.txt", "results/B.other.txt"):
        assert name in told and (toy.run_dir / name).is_file()
    assert "results/A" not in told


def test_a_running_folder_is_left_alone(toy: Toy) -> None:
    toy.init()
    (toy.run_dir / ".oxo-flow").mkdir()
    with (toy.run_dir / ".oxo-flow/lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        with pytest.raises(SheetError, match="is running"):
            toy.init()
    toy.init()


def test_other_folders_are_not_overwritten(toy: Toy) -> None:
    (toy.run_dir / "scripts").mkdir(parents=True)
    (toy.run_dir / "scripts/mine.sh").touch()
    with pytest.raises(ValueError, match="is no run folder"):
        toy.init()
    assert (toy.run_dir / "scripts/mine.sh").is_file()


def test_nothing_outside_of_the_folder_is_deleted(tmp_path: Path) -> None:
    elsewhere, run = tmp_path / "elsewhere", tmp_path / "run"
    elsewhere.mkdir()
    run.mkdir()
    (elsewhere / "x").touch()
    (run / "y").touch()
    (run / "results").symlink_to(elsewhere)
    for outside in (run / "results/x", run / "../elsewhere/x"):
        with pytest.raises(ValueError, match="Nothing was deleted"):
            remove_files(run, [run / "y", outside])
    assert (elsewhere / "x").is_file() and (run / "y").is_file()


def test_scripts_are_found_through_other_scripts(tmp_path: Path) -> None:
    texts = {
        "a.sh": '# see b.sh\nsource "$(dirname "$0")/step.sh"\npython3 "$scripts/c.py"\n',
        "b.sh": "",
        "c.py": '"""As b.sh does."""\nimport json\nfrom d import x\n',
        "d.py": "",
        "step.sh": "",
    }
    for name, text in texts.items():
        (tmp_path / name).write_text(text)
    code = Code.read([], [tmp_path])
    assert code.scripts_of({"shell": "bash scripts/a.sh {input}"}) == {"a.sh", "step.sh", "c.py", "d.py"}
    assert code.scripts_of({"shell": "samtools view {input}"}) == set()


@pytest.mark.parametrize("name", known_pipelines())
def test_every_script_of_a_pipeline_belongs_to_a_rule(name: str) -> None:
    """Otherwise a change in it would go unseen."""
    pipeline = load_pipeline(name)
    recipes = [MODULES_DIR / "reference" / f"{index}.oxoflow" for index in pipeline.indexes]
    folders = [MODULES_DIR / "scripts", pipeline.folder / "scripts"]
    used: set[str] = set()
    for code in (Code.read(pipeline.rule_files, folders), Code.read(recipes, folders)):
        used = used.union(*(code.scripts_of(rule) for rule in code.rules.values()))
    assert {p.name for p in (pipeline.folder / "scripts").glob("*.*")} <= used


BIG = 65 * 1024 * 1024  # oxo-flow compares the contents of files up to 64 MiB
TEMPORARY = """
[workflow]
name = "toy"
version = "0.1.0"

[[rules]]
name = "align"
output = ["untagged.txt"]
temporary = true
shell = "echo align >> ran; echo reads > untagged.txt"

[[rules]]
name = "call"
ANCIENT
input = ["untagged.txt"]
output = ["calls.txt"]
shell = "echo call >> ran; cat untagged.txt > calls.txt; truncate -s SIZE calls.txt"

[[rules]]
name = "phase"
ANCIENT
input = ["untagged.txt", "calls.txt"]
output = ["tagged.txt", "phased.txt"]
shell = "echo phase >> ran; cat untagged.txt > tagged.txt; truncate -s SIZE tagged.txt; echo phased > phased.txt"

[[rules]]
name = "stats"
target = true
input = ["tagged.txt"]
output = ["stats.txt"]
shell = "echo stats >> ran; wc -c < tagged.txt > stats.txt"
"""


@needs_oxo_flow
@pytest.mark.parametrize("size", [1000, BIG], ids=["small", "more than 64 MiB"])
def test_a_file_cut_short_is_made_again_at_the_first_repeat(tmp_path: Path, size: int) -> None:
    """Also if its step reads a temporary file, which is gone by then."""
    ancient = 'ancient = ["untagged.txt"]'
    (tmp_path / "main.oxoflow").write_text(TEMPORARY.replace("SIZE", str(size)).replace("ANCIENT", ancient))
    told: list[str] = []

    def run() -> list[str]:
        assert OXO_FLOW
        (tmp_path / "ran").write_text("")
        repeat_damaged(tmp_path, told.append)
        subprocess.run([OXO_FLOW, "run", "main.oxoflow"], cwd=tmp_path, check=True, capture_output=True)
        return sorted((tmp_path / "ran").read_text().split())

    assert run() == ["align", "call", "phase", "stats"]
    assert not (tmp_path / "untagged.txt").exists()
    assert run() == [] and told == []

    with (tmp_path / "tagged.txt").open("r+b") as file:
        file.truncate(size // 2)
    ran = run()
    assert "align" in ran and "phase" in ran and "call" not in ran
    assert "tagged.txt (phase)" in told[0]
    assert (tmp_path / "tagged.txt").stat().st_size == size
    assert int((tmp_path / "stats.txt").read_text()) == size
    assert run() == [] and len(told) == 1


def test_a_damaged_file_of_a_running_folder_is_left_alone(tmp_path: Path) -> None:
    record = {"completed_rules": ["a"], "output_manifests": {"a": [{"path": "a.txt", "size": 2}]}}
    (tmp_path / ".oxo-flow").mkdir()
    (tmp_path / ".oxo-flow/checkpoint.json").write_text(json.dumps(record))
    (tmp_path / "a.txt").write_text("a")
    with (tmp_path / ".oxo-flow/lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        with pytest.raises(SheetError, match="is running"):
            repeat_damaged(tmp_path, print)
    assert json.loads((tmp_path / ".oxo-flow/checkpoint.json").read_text()) == record


@pytest.mark.parametrize("name", known_pipelines())
def test_steps_that_read_a_temporary_file_say_so(name: str) -> None:
    """Without `ancient`, oxo-flow starts finished steps with large results again when the temporary file is gone."""
    pipeline = load_pipeline(name)
    rules = Code.read(pipeline.rule_files, []).rules.values()
    temporary = {file for rule in rules if rule.get("temporary") for file in declared_outputs(rule)}
    for rule in rules:
        read = rule.get("input", [])
        assert temporary & set(read.values() if isinstance(read, dict) else read) <= set(
            rule.get("ancient", [])
        )


def test_the_commit_is_known_only_in_its_own_repository(tmp_path: Path) -> None:
    def git(*command: str) -> None:
        subprocess.run(
            ["git", "-C", str(tmp_path), "-c", "user.name=a", "-c", "user.email=a@b", *command], check=True
        )

    assert _commit(tmp_path) == {"commit": None, "changed_since": None}
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_text("1")
    git("init", "-q")
    git("add", "src")
    git("commit", "-q", "--no-verify", "-m", "x")
    known = _commit(tmp_path)
    assert len(str(known["commit"])) == 40 and known["changed_since"] is False
    (tmp_path / "src" / "a.py").write_text("2")
    assert _commit(tmp_path)["changed_since"] is True
    assert _commit(tmp_path / "src")["commit"] is None


def test_steps_that_read_the_genome_profile_are_known() -> None:
    """A step that is missing here would keep old results without a word."""
    calling = {"small_variants": {"par.bed"}, "final_vcf": {"par.bed"}}
    mask, tracks = {"mito_mask.bed"}, {"tracks": {"genome.toml"}}
    using = {
        "dna": calling | {"copies": {"genome.toml"}, "mito_call": mask, "mito_call_mutect2": mask},
        "nanopore": calling | {"long_coverage": {"genome.toml"}, "long_mito_call": mask},
        "contacts": {"juicer_map": {"genome.toml"}},
        "methylation": {},
        **dict.fromkeys(("chromatin", "ends", "rna"), tracks),
    }
    for name in known_pipelines():
        pipeline = load_pipeline(name)
        folders = [MODULES_DIR / "scripts", pipeline.folder / "scripts"]
        code = Code.read(pipeline.rule_files, folders, dict.fromkeys(PROFILE, b""))
        found = {rule: code.files_of(table) & set(PROFILE) for rule, table in code.rules.items()}
        assert {rule: files for rule, files in found.items() if files} == using[name], name


def test_scripts_read_nothing_else_from_the_genome_profile() -> None:
    scripts = [*(MODULES_DIR / "scripts").glob("*.py"), *(REPO / "pipelines").glob("*/scripts/*.py")]
    readers = {
        "copies.py": "profile",
        "tracks_table.py": "genome",
        "main_chromosomes.py": "genome",
        "long_coverage.py": "profile",
    }
    others = {"fetch_reference.py"}  # builds the reference, not a run
    loading = {p.name for p in scripts if "tomllib.loads" in p.read_text()} - others
    assert loading == set(readers)
    for script in scripts:
        if script.name in readers:
            keys = re.findall(rf'{readers[script.name]}(?:\.get\(|\[)"(\w+)"', script.read_text())
            assert keys and set(keys) <= set(READ_FROM_GENOME), script.name
