"""Rules that every pipeline, module and genome profile of this repository must follow."""

import re
import shutil
import subprocess
import tomllib
from collections import Counter
from pathlib import Path

import pytest

from just_pipelines.genomes import REPO, known_genomes, load_genome
from just_pipelines.pipelines import (
    MODULES_DIR,
    PIPELINES_DIR,
    change_settings,
    default_settings,
    known_pipelines,
    load_pipeline,
)
from just_pipelines.rundir import REFERENCE_FILES, init_reference

RULE_FILES = sorted([*PIPELINES_DIR.glob("*/workflow.oxoflow"), *MODULES_DIR.rglob("*.oxoflow")])


@pytest.mark.parametrize("name", known_genomes())
def test_genome_profiles(name: str) -> None:
    genome, file = load_genome(name)
    assert genome.name == name
    if genome.haploid_contigs:
        assert genome.par_bed and (file.parent / genome.par_bed).is_file()
        regions = [line.split("\t") for line in (file.parent / genome.par_bed).read_text().splitlines()]
        assert {name for name, *_ in regions} <= set(genome.haploid_contigs)
        assert all(int(start) < int(end) for _, start, end in regions)
    for source in (*genome.sources, *genome.annotation, *genome.blacklist):
        if "://" in source.url:
            assert source.md5 or source.length, f"{source.url} cannot be checked"
        else:
            assert Path(source.url).is_file()


@pytest.mark.parametrize("name", known_pipelines())
def test_pipelines_are_complete(name: str) -> None:
    pipeline = load_pipeline(name)
    assert pipeline.name == name
    for file in pipeline.rule_files:
        assert file.is_file()
    for index in pipeline.indexes:
        assert (MODULES_DIR / "reference" / f"{index}.oxoflow").is_file()
    for container in pipeline.containers.values():
        if container.build:
            assert (REPO / "containers" / container.build).is_dir(), "its recipe is missing"
    groups = {
        rule.get("env_group")
        for file in pipeline.rule_files
        for rule in tomllib.loads(file.read_text())["rules"]
    }
    assert groups <= set(pipeline.containers), "every rule runs in a container of the manifest"
    assert (pipeline.folder / "README.md").is_file()
    assert (pipeline.folder / "test" / "run.sh").is_file()


def test_script_names_are_unique() -> None:
    folders = [MODULES_DIR / "scripts", *PIPELINES_DIR.glob("*/scripts")]
    names = Counter(p.name for folder in folders for p in folder.glob("*.*"))
    assert [name for name, count in names.items() if count > 1] == []


@pytest.mark.parametrize("file", RULE_FILES, ids=lambda p: f"{p.parent.name}/{p.stem}")
def test_rules_say_what_they_need(file) -> None:
    for rule in tomllib.loads(file.read_text())["rules"]:
        assert rule["description"]
        assert {"threads", "memory", "time_limit"} <= set(rule["resources"]), rule["name"]
        assert re.fullmatch(r"[a-z][a-z0-9_]*", rule["name"])
        # oxo-flow takes "{config.x} == ..." as always true; without braces it works.
        assert "{config." not in rule.get("when", "")


def test_no_conda_anywhere() -> None:
    recipes = [p for p in (REPO / "containers").rglob("*") if p.is_file() and p.suffix != ".sif"]
    for file in [*recipes, *RULE_FILES, *PIPELINES_DIR.glob("*/pipeline.toml")]:
        code = re.sub(r"#.*", "", file.read_text()).lower()
        assert not re.search(r"conda|mamba|pixi|biocontainers", code), file


def test_no_pandas_or_numpy_in_our_code() -> None:
    """Tables and genome intervals are the work of polars and polars-bio."""
    ours = [
        p
        for folder in ("src", "modules", "pipelines", "scripts", "tests")
        for p in (REPO / folder).rglob("*.py")
    ]
    for file in ours:
        assert not re.search(r"^\s*(import|from) (pandas|numpy)\b", file.read_text(), re.MULTILINE), file


def test_reference_can_be_prepared_for_all_pipelines_at_once(tmp_path) -> None:
    genome, _ = load_genome("dog")
    init_reference(genome, [load_pipeline(name) for name in known_pipelines()], tmp_path)
    main = tomllib.loads((tmp_path / "main.oxoflow").read_text())
    assert main["include"][0]["path"] == "rules/base.oxoflow"
    copied = tomllib.loads((tmp_path / "genome.toml").read_text())
    assert copied["sources"][1]["rename"] == {"NC_002008.4": "MT"}


def test_finished_parts_of_a_reference_are_not_built_again(tmp_path) -> None:
    """Another path of the same image made oxo-flow download a genome again, in a folder that a run was reading."""
    genome, _ = load_genome("human")
    pipelines = [load_pipeline("dna")]
    missing, there = init_reference(genome, pipelines, tmp_path)
    assert missing[0] == "base" and len(missing) > 1 and not there
    for name in REFERENCE_FILES:
        if name != "genome.toml":
            (tmp_path / name).touch()
    indexes = missing[1:]
    (tmp_path / f"index/{indexes[0]}.done").touch()
    assert init_reference(genome, pipelines, tmp_path) == (indexes[1:], ["base", indexes[0]])
    included = tomllib.loads((tmp_path / "main.oxoflow").read_text())["include"]
    assert [entry["path"] for entry in included] == [f"rules/{name}.oxoflow" for name in indexes[1:]]
    for index in indexes:
        (tmp_path / f"index/{index}.done").touch()
    before = (tmp_path / "main.oxoflow").read_text()
    assert init_reference(genome, pipelines, tmp_path) == ([], ["base", *indexes])
    assert (tmp_path / "main.oxoflow").read_text() == before
    (tmp_path / "ref.fa").unlink()
    assert init_reference(genome, pipelines, tmp_path) == (["base", *indexes], [])


def test_settings_keep_their_type_and_unknown_names_are_refused() -> None:
    defaults = {"caller": "pileup", "fraction": 0.02, "reads": 5, "fast": False, "steps": ["a"]}
    changes = {"fraction": "0.05", "reads": "7", "fast": "true", "steps": "a,b"}
    changed = change_settings(defaults, changes)
    assert changed == {"caller": "pileup", "fraction": 0.05, "reads": 7, "fast": True, "steps": ["a", "b"]}
    with pytest.raises(ValueError, match="no setting 'fractoin'"):
        change_settings(defaults, {"fractoin": "1"})
    with pytest.raises(ValueError, match="expected a value like 5"):
        change_settings(defaults, {"reads": "many"})


def test_dna_settings_are_found() -> None:
    assert default_settings(load_pipeline("dna").rule_files)["mito_caller"] == "pileup"


def test_no_big_files() -> None:
    """Genomes, indexes, reads and images do not belong here, whatever they are called."""
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=True,
    )
    files = [REPO / name for name in listed.stdout.split("\0") if name]
    big = [str(f.relative_to(REPO)) for f in files if f.is_file() and f.stat().st_size > 1_000_000]
    assert not big, "do not commit these files"


def test_images_of_a_run_folder_have_lasting_names(tmp_path, monkeypatch) -> None:
    """oxo-flow repeats finished steps if the path of an image changes, so the path may not depend on the checkout."""
    from just_pipelines import rundir

    genome, _ = load_genome("dog")
    texts = []
    for checkout in ("one", "two"):
        image = tmp_path / checkout / "containers" / "tools.sif"
        image.parent.mkdir(parents=True)
        image.touch()
        monkeypatch.setattr(rundir, "REPO", tmp_path / checkout)
        init_reference(genome, [load_pipeline("dna")], tmp_path / "ref")
        texts.append((tmp_path / "ref" / "main.oxoflow").read_text())
        assert (tmp_path / "ref" / "images" / "tools-0.1.0.sif").resolve() == image
    assert texts[0] == texts[1] and 'singularity = "images/tools-0.1.0.sif"' in texts[0]


def test_helpers_take_the_published_image_if_none_was_built(tmp_path: Path) -> None:
    (tmp_path / "scripts").mkdir()
    shutil.copy(REPO / "scripts" / "image.sh", tmp_path / "scripts")
    for name in ("containers", "pipelines"):
        (tmp_path / name).mkdir()
    shutil.copytree(REPO / "pipelines" / "dna", tmp_path / "pipelines" / "dna")

    def image(name: str) -> str:
        return subprocess.check_output([tmp_path / "scripts" / "image.sh", name], text=True).strip()

    assert re.fullmatch(r"docker://ghcr.io/dna-seq/just-pipelines-tools:[0-9.]+", image("tools"))
    (tmp_path / "containers" / "tools.sif").touch()
    assert image("tools") == str(tmp_path / "containers" / "tools.sif")
