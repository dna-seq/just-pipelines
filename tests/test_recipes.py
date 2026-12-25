"""Indexes of a reference know the recipe that built them."""

import hashlib
import subprocess
from pathlib import Path

import pytest
from test_changes import OXO_FLOW, needs_oxo_flow
from test_inputs import _reference, write_bam
from typer.testing import CliRunner

from just_pipelines import rundir
from just_pipelines.changes import Code
from just_pipelines.cli import app
from just_pipelines.genomes import REPO, load_genome
from just_pipelines.pipelines import MODULES_DIR, default_settings, load_pipeline
from just_pipelines.rundir import init_run, outdated_indexes, outdated_warning, rebuild_files

RECIPES = sorted(p.stem for p in (MODULES_DIR / "reference").glob("*.oxoflow") if p.stem != "base")
# The number of each recipe and the checksum of its command and scripts.
BUILT_BY = {
    "bwa_mem3": (1, "e204879ea353"),
    "bwa_mem3_meth": (1, "eb8a30014045"),
    "mito": (1, "013ffe291cc6"),
    "repeats": (1, "ae6be16f4831"),
    "rustar": (1, "d4ca1adf74dd"),
}


def _checksum(name: str) -> str:
    folders = [MODULES_DIR / "scripts", *REPO.glob("pipelines/*/scripts")]
    code = Code.read([MODULES_DIR / "reference" / f"{name}.oxoflow"], folders)
    (rule,) = code.rules.values()
    scripts = sorted(code.scripts_of(rule) - {"step.sh"})  # it only prepares a step
    content = rule["shell"].encode() + b"".join(code.scripts[script] for script in scripts)
    return hashlib.sha256(content).hexdigest()[:12]


@pytest.mark.parametrize("name", RECIPES)
def test_a_changed_recipe_gets_a_new_number(name: str) -> None:
    file = MODULES_DIR / "reference" / f"{name}.oxoflow"
    number = default_settings([file])[f"{name}_recipe"]
    assert f"echo {{config.{name}_recipe}} > " in file.read_text(), "the mark must hold the number"
    assert BUILT_BY[name] == (number, _checksum(name)), (
        f"The recipe of {name} changed. If its files are different now, raise {name}_recipe. Then renew this line."
    )


def _dog(folder: Path, marks: dict[str, str]) -> Path:
    (folder / "index").mkdir(parents=True)
    for name, text in marks.items():
        (folder / f"index/{name}.done").write_text(text)
    return folder


def test_outdated_indexes_are_named_in_one_line(tmp_path: Path) -> None:
    genome, _ = load_genome("dog")
    dna = [load_pipeline("dna")]
    folder = _dog(tmp_path / "dog", {"bwa_mem3": "1\n", "mito": ""})
    assert outdated_indexes(folder, ["bwa_mem3", "mito", "rustar"]) == {
        "mito": "built before recipes had numbers"
    }
    (folder / "index/bwa_mem3.done").write_text("0\n")
    warning = outdated_warning(folder, genome, dna)
    assert warning and "\n" not in warning and "bwa_mem3 (recipe 0, now 1)" in warning
    assert warning.endswith("just-pipelines reference dog dna --rebuild bwa_mem3 --rebuild mito")
    for name in ("bwa_mem3", "mito"):
        (folder / f"index/{name}.done").write_text("1\n")
    assert outdated_warning(folder, genome, dna) is None


def test_a_reference_without_numbers_still_works(tmp_path: Path) -> None:
    genome, file = load_genome("human")
    reference = _reference(tmp_path / "human")
    _dog(reference, {"bwa_mem3": "", "mito": ""})
    sheet = tmp_path / "s.tsv"
    sheet.write_text(f"sample\talignment\nA\t{write_bam(tmp_path / 'a.bam').name}\n")
    told: list[str] = []
    init_run(load_pipeline("dna"), genome, file, sheet, reference, tmp_path / "run", tell=told.append)
    assert len(told) == 1 and "may be outdated: bwa_mem3" in told[0]


def test_rebuild_deletes_only_what_the_recipe_declares(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from just_pipelines import cli

    folder = _reference(tmp_path / "human")
    _dog(folder, {"bwa_mem3": "", "mito": ""})
    (folder / "mito").mkdir()
    for name in ("mito/plain.fa", "mito/mine.txt"):
        (folder / name).touch()
    monkeypatch.setattr(cli, "start", lambda *_: None)

    def reference(*options: str) -> str:
        result = CliRunner().invoke(app, ["reference", "human", "dna", "--dir", str(tmp_path), *options])
        return f"{result.exit_code} {result.output}"

    assert "2" in reference("--rebuild", "rustar")[:1]
    assert "Would delete" in reference("--rebuild", "mito", "--dry-run")
    told = reference()  # not asked: nothing is deleted
    assert "WARNING" in told and "is ready" in told
    assert (folder / "index/mito.done").is_file() and (folder / "mito/plain.fa").is_file()
    assert reference("--rebuild", "mito").startswith("0")
    assert not (folder / "index/mito.done").exists() and not (folder / "mito/plain.fa").exists()
    assert (folder / "mito/mine.txt").is_file() and (folder / "index/bwa_mem3.done").is_file()
    assert "rules/mito.oxoflow" in (folder / "main.oxoflow").read_text()
    assert "rules/bwa_mem3.oxoflow" not in (folder / "main.oxoflow").read_text()


@needs_oxo_flow
def test_the_number_is_written_when_an_index_is_built(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With a recipe that needs no container, once, and again after its number was raised."""
    recipes = tmp_path / "modules" / "reference"
    recipes.mkdir(parents=True)
    (tmp_path / "modules/scripts").mkdir()
    text = (
        '[workflow]\nname = "x"\nversion = "0.1.0"\n[config]\nletters_recipe = 1\n[[rules]]\nname = "letters"\n'
        'input = ["ref.fa"]\noutput = ["letters.txt", "index/letters.done"]\n'
        'shell = "echo {config.letters_recipe} letters > letters.txt && echo {config.letters_recipe} > index/letters.done"\n'
    )
    (recipes / "letters.oxoflow").write_text(text)
    monkeypatch.setattr(rundir, "MODULES_DIR", tmp_path / "modules")
    genome, _ = load_genome("human")
    pipeline = load_pipeline("dna").model_copy(update={"indexes": ["letters"], "containers": {}})
    folder = _reference(tmp_path / "human")

    def build() -> list[str]:
        missing, _ = rundir.init_reference(genome, [pipeline], folder)
        if missing:
            assert OXO_FLOW
            subprocess.run([OXO_FLOW, "run", "main.oxoflow"], cwd=folder, check=True, capture_output=True)
        return missing

    assert build() == ["letters"]
    assert outdated_indexes(folder, ["letters"]) == {}
    (recipes / "letters.oxoflow").write_text(text.replace("letters_recipe = 1", "letters_recipe = 2"))
    assert build() == []
    assert outdated_indexes(folder, ["letters"]) == {"letters": "recipe 1, now 2"}
    for file in rebuild_files(folder, [pipeline], ["letters"]):
        file.unlink()
    assert build() == ["letters"]
    assert (folder / "letters.txt").read_text() == "2 letters\n" and not outdated_indexes(folder, ["letters"])
