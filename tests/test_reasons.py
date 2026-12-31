"""Notes, decisions and parents of run folders, with small folders that look like finished runs."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest
from test_inputs import ANY, _reference, write_bam
from typer.testing import CliRunner

from just_pipelines import cli, reasons
from just_pipelines.genomes import load_genome
from just_pipelines.reasons import NOTES, PARENTS
from just_pipelines.rundir import init_run


@pytest.fixture(autouse=True)
def fresh(monkeypatch: pytest.MonkeyPatch) -> None:
    reasons.record.cache_clear()
    monkeypatch.delenv("JUST_PIPELINES_BY", raising=False)


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def _run(folder: Path, **samples: str) -> Path:
    """A finished run: for each sample lanes/S.tsv -> aligned/S.bam -> results/S.tsv, and one table of all."""
    made: dict[str, tuple[list[str], str, str]] = {}
    for name, text in samples.items():
        (folder / "lanes").mkdir(parents=True, exist_ok=True)
        (folder / "lanes" / f"{name}.tsv").write_text(name)
        made[f"align_all_{name}"] = ([f"lanes/{name}.tsv"], f"aligned/{name}.bam", f"bam {text}")
        made[f"count_all_{name}"] = ([f"aligned/{name}.bam"], f"results/{name}.tsv", f"counts {text}")
    made["table"] = (
        [f"results/{n}.tsv" for n in samples],
        "results/all.tsv",
        "all " + " ".join(samples.values()),
    )
    record: dict = {"completed_rules": list(made), "checksums": {}, "output_manifests": {}}
    record |= {"input_manifests": {}, "rule_runs": {}}
    (folder / "main.oxoflow").touch()
    for step, (inputs, output, text) in made.items():
        file = folder / output
        file.parent.mkdir(exist_ok=True)
        file.write_text(text)
        os.utime(file, (1_000_000, 1_000_000))
        record["checksums"][output] = f"sha256:{_sha(text)}"
        record["output_manifests"][step] = [{"path": output, "size": len(text)}]
        record["input_manifests"][step] = [{"path": i} for i in inputs]
        end = datetime.fromtimestamp(1_000_100, UTC).isoformat()
        record["rule_runs"][step] = {"command": f"make {output}", "exit_code": 0, "finished_at": end}
    (folder / ".oxo-flow").mkdir()
    (folder / ".oxo-flow/checkpoint.json").write_text(json.dumps(record))
    return folder


def _call(*words: object, code: int = 0) -> str:
    reasons.record.cache_clear()  # every command is a new process
    done = CliRunner().invoke(cli.app, [str(word) for word in words])
    assert done.exit_code == code, done.output
    return done.output


def _note(file: Path, say: str, *more: object, code: int = 0) -> str:
    return _call("note", file, "--say", say, "--why", "because", "--by", "tester", *more, code=code)


def _shown(file: Path) -> dict:
    return json.loads(_call("note", file, "--show", "--json"))


def _affected(file: Path, among: Path) -> dict:
    return json.loads(_call("affected", file, "--among", among, "--json"))


def _runs(found: dict) -> dict[str, bool]:
    return {Path(run["run"]).name: run["directly"] for run in found["runs"]}


@pytest.mark.parametrize("changed", ["results/A.tsv", "results/B.tsv"])
def test_a_changed_file_or_evidence_makes_a_note_outdated(tmp_path: Path, changed: str) -> None:
    run = _run(tmp_path / "run", A="1", B="2")
    _note(run / "results/A.tsv", "use", "--evidence", run / "results/B.tsv", "--basis", "measured")
    answer = {
        "file": "results/A.tsv",
        "about": None,
        "question": None,
        "state": "present",
        "say": "use",
        "said": ["use"],
    }
    assert _shown(run / "results/A.tsv")["answers"] == [answer]
    text = (run / changed).read_text()
    (run / changed).write_text(text[::-1])  # of the same size, so size alone would not tell
    found = _shown(run / "results/A.tsv")
    assert found["answers"] == [answer | {"state": "outdated", "say": None}]
    assert found["notes"][0]["not_the_same"] == {changed: "changed"}
    assert f"now changed: {changed}" in _call("why", run / "results/A.tsv")


def test_another_changed_file_does_not_make_a_note_outdated(tmp_path: Path) -> None:
    run = _run(tmp_path / "run", A="1", B="2")
    _note(run / "results/A.tsv", "use")
    (run / "results/B.tsv").write_text("other")
    assert _shown(run / "results/A.tsv")["answers"][0]["state"] == "present"


def test_different_verdicts_are_disputed_until_one_replaces_the_others(tmp_path: Path) -> None:
    run = _run(tmp_path / "run", A="1")
    file = run / "results/A.tsv"
    _note(file, "use")
    assert "disputed" in _note(file, "do not use")
    found = _shown(file)
    assert found["answers"][0] | {"file": ""} == {
        "file": "",
        "about": None,
        "question": None,
        "state": "disputed",
        "say": None,
        "said": ["do not use", "use"],
    }
    ids = [note["id"] for note in found["notes"]]
    _note(file, "part", "--replaces", ids[0], "--replaces", ids[1])
    found = json.loads(_call("why", file, "--json"))
    assert [note["say"] for note in found["notes"]] == ["part"]
    assert [note["say"] for note in found["replaced"]] == ["use", "do not use"]
    assert "no note 0000" in _note(file, "use", "--replaces", "0000", code=2)


def test_two_experiments_in_one_file_do_not_dispute_each_other(tmp_path: Path) -> None:
    file = _run(tmp_path / "run", A="1") / "results/A.tsv"
    _note(file, "use", "--about", "one")
    assert "disputed" not in _note(file, "do not use", "--about", "two")
    found = _shown(file)
    assert {a["about"]: a["say"] for a in found["answers"]} == {"one": "use", "two": "do not use"}
    other = next(note["id"] for note in found["notes"] if note["about"] == "two")
    assert "about the same" in _note(file, "use", "--about", "one", "--replaces", other, code=2)
    assert "disputed: one" in _note(file, "part", "--about", "one")


def test_a_decision_takes_one_of_its_choices(tmp_path: Path) -> None:
    run = _run(tmp_path / "run", A="1")
    options = ("--question", "Which caller?", "--choice", "pileup", "--choice", "mutserve")
    assert "one of the choices" in _note(run, "other", *options, code=2)
    assert "at least two" in _note(run, "pileup", *options[:4], code=2)
    assert not (run / NOTES).exists()
    _note(run, "pileup", *options)
    _note(run, "use")  # a verdict is no answer to the question, so there is no dispute
    answers = {answer["question"]: answer["say"] for answer in _shown(run)["answers"]}
    assert answers == {"Which caller?": "pileup", None: "use"}


def test_nobody_signs_by_accident(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    file = _run(tmp_path / "run", A="1") / "results/A.tsv"
    words = ("note", file, "--say", "use", "--why", "because")
    assert "Who says so?" in _call(*words, code=2)
    monkeypatch.setattr(cli, "REPO", tmp_path)
    (tmp_path / ".env").write_text("JUST_PIPELINES_BY=somebody\n")
    assert "Who says so?" in _call(*words, code=2), "a file that all users share does not sign"
    monkeypatch.setenv("JUST_PIPELINES_BY", "model 1.0")
    _call(*words)
    assert _shown(file)["notes"][0]["by"] == "model 1.0"


@pytest.mark.parametrize(
    ("line", "message"),
    [
        ('{"id": "1", "at"', "line 2 is torn"),
        ("nonsense\n", "line 2 cannot be read"),
        ('{"id": "1", "at": "-", "by": "x", "mood": "good"}\n', "line 2 cannot be read"),
    ],
)
def test_a_line_that_cannot_be_read_is_an_error(tmp_path: Path, line: str, message: str) -> None:
    run = _run(tmp_path / "run", A="1")
    _note(run / "results/A.tsv", "use")
    with (run / NOTES).open("a") as stream:
        stream.write(line)
    for words, code in ((("note", run, "--show"), 2), (("why", run), 2)):
        output = _call(*words, code=code)
        assert message in output and NOTES in output
    child = _run(tmp_path / "child", B="2")
    _call("link", child, run / "results/A.tsv", "--by", "x")
    output = _call("affected", run, "--among", tmp_path, code=3)  # the others are still found
    assert str(child) in output and "incomplete" in output and message in output
    before = (run / NOTES).read_bytes()
    if not line.endswith("\n"):
        assert "torn" in _note(run / "results/A.tsv", "part", code=2)
        assert (run / NOTES).read_bytes() == before


WRITER = """
import sys
from pathlib import Path
from just_pipelines.reasons import add_note
for i in range(25):
    add_note(Path(sys.argv[1]), sys.argv[2], say="use", why=f"{i} " + "x" * 9000)
"""


def test_parallel_writers_lose_no_note(tmp_path: Path) -> None:
    run = _run(tmp_path / "run", A="1")
    command = [sys.executable, "-c", WRITER, str(run / "results/A.tsv")]
    writers = [subprocess.Popen([*command, f"writer {number}"]) for number in range(8)]
    assert [writer.wait() for writer in writers] == [0] * 8
    notes = reasons.read(run / NOTES, reasons.Note)
    assert len({note.id for note in notes}) == len({(n.by, n.why) for n in notes}) == 200


def test_affected_follows_runs_and_leaves_out_unrelated_ones(tmp_path: Path) -> None:
    first = _run(tmp_path / "first", A="1", B="2")
    second, third, unrelated, twin = (
        _run(tmp_path / name, S=name) for name in ("second", "third", "unrelated", "twin")
    )
    _call("link", second, first / "results/A.tsv", "--by", "tester")
    _call("link", third, second / "results/S.tsv", "--by", "tester")
    _call("link", unrelated, first / "results/B.tsv", "--by", "tester")
    same = _run(tmp_path / "same", A="1")  # has equal files, but nothing was taken from the first run
    _call("link", twin, same / "results/A.tsv", "--by", "tester")
    _note(third / "results/S.tsv", "use")
    _note(unrelated / "results/S.tsv", "use")
    _note(unrelated / "results/all.tsv", "part", "--evidence", first / "aligned/A.bam")

    (first / "aligned/A.bam").write_text("changed on purpose")
    found = _affected(first / "aligned/A.bam", tmp_path)
    assert _runs(found) == {"second": True, "third": False}
    assert found["in_the_same_run"] == ["results/A.tsv", "results/all.tsv"]
    notes = {(Path(note["run"]).name, note["file"]) for note in found["notes"]}
    assert notes == {("third", "results/S.tsv"), ("unrelated", "results/all.tsv")}
    assert _runs(_affected(first, tmp_path)) == {"second": True, "third": False, "unrelated": True}
    assert _runs(_affected(third, tmp_path)) == {}


def test_only_the_sample_that_took_a_file_is_affected(tmp_path: Path) -> None:
    first, second = _run(tmp_path / "first", A="1"), _run(tmp_path / "second", X="8", Y="9")
    reasons.link_inputs(second, {"X": {first / "aligned/A.bam"}, "Y": {tmp_path / "raw.fq"}})
    (run,) = _affected(first / "aligned/A.bam", tmp_path)["runs"]
    assert run["files"] == ["aligned/X.bam", "lanes/X.tsv", "results/X.tsv", "results/all.tsv"]
    parents = [json.loads(_call("why", second / f"results/{n}.tsv", "--json"))["parents"] for n in "XY"]
    assert [len(found) for found in parents] == [1, 0]
    assert parents[0][0]["step"]["name"] == "align_all_A"


def test_a_verdict_on_the_whole_run_rests_on_each_of_its_files(tmp_path: Path) -> None:
    run, other = _run(tmp_path / "run", A="1"), _run(tmp_path / "other", A="2")
    _note(run, "use", "--about", "one")
    _note(other, "use")
    found = _affected(run / "results/A.tsv", tmp_path)["notes"]
    assert [(note["run"], note["about"]) for note in found] == [(str(run), "one")]


def test_what_only_waits_and_what_follows_a_decision(tmp_path: Path) -> None:
    """A plan was dropped before it made any file: the queued work and the job that waits for it must be found."""
    base = _run(tmp_path / "base", A="1")
    _note(base, "longer", "--question", "How long?", "--choice", "longer", "--choice", "stop")
    plan = _shown(base)["notes"][0]["id"]
    for name in ("queued", "waiting", "child", "heads"):
        _run(tmp_path / name, **{name: name})
    _call("link", tmp_path / "queued", base, "--by", "x", "--because", plan)
    _call("link", tmp_path / "waiting", tmp_path / "queued", "--by", "x", "--how", "waits")
    _call("link", tmp_path / "child", tmp_path / "waiting/results/waiting.tsv", "--by", "x")
    _call("link", tmp_path / "heads", base / "results/A.tsv", "--by", "x")

    found = json.loads(_call("affected", base, "--note", plan, "--among", tmp_path, "--json"))
    assert {Path(r["run"]).name: (r["how"], r["files"]) for r in found["runs"]} == {
        "queued": (["used"], "all"),
        "waiting": (["waits"], []),
    }
    assert set(_runs(_affected(base / "results/A.tsv", tmp_path))) == {"heads"}
    assert _call("verdicts", "--among", tmp_path).split("\t")[:3] == ["longer", "", "How long?"]
    assert not _call("verdicts", "--among", tmp_path, "--about", "someone").strip()
    assert "no note 0000" in _call("link", tmp_path / "child", base, "--by", "x", "--because", "0000", code=2)
    _call("link", tmp_path / "child", base, "--by", "x", "--how", "perhaps", code=2)
    assert "no note 0000" in _call("affected", base, "--note", "0000", "--among", tmp_path, code=2)


def test_a_moved_run_is_found_by_its_checksums(tmp_path: Path) -> None:
    first, second = _run(tmp_path / "first", A="1"), _run(tmp_path / "second", S="8")
    lost = _run(tmp_path / "lost", Q="5")
    _call("link", second, first / "results/A.tsv", lost / "results/Q.tsv", "--by", "tester")
    first.rename(tmp_path / "moved")
    shutil.rmtree(lost)
    found = _affected(tmp_path / "moved/results/A.tsv", tmp_path)
    assert _runs(found) == {"second": True}
    assert [Path(entry["took"]).parts[-3] for entry in found["lost_parents"]] == ["lost"]


def test_why_shows_the_step_and_stops_at_a_circle(tmp_path: Path) -> None:
    first, second = _run(tmp_path / "first", A="1"), _run(tmp_path / "second", S="8")
    _call("link", second, first / "results/A.tsv", "--by", "tester")
    _call("link", first, second / "results/S.tsv", "--by", "tester")
    found = json.loads(_call("why", second / "results/S.tsv", "--json"))
    step = found["step"]
    assert (step["name"], step["exit_code"], step["file_since"]) == ("count_all_S", 0, "same")
    assert step["inputs"] == ["aligned/S.bam"]
    assert found["parents"][0]["parents"][0]["see_above"]
    assert "see above" in _call("why", second / "results/S.tsv")
    assert _runs(_affected(first, tmp_path)) == {"second": True}
    (second / "results/S.tsv").write_text("by hand")
    assert "the file since then: changed" in _call("why", second / "results/S.tsv")


def test_large_files_are_not_read(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    run = _run(tmp_path / "run", A="1")
    large = run / "results/large.bin"
    large.write_text("0123456789")
    monkeypatch.setattr(reasons, "SMALL", 5)
    _note(large, "use")
    on = _shown(large)["notes"][0]["on"]
    assert "sha256" not in on and on["size"] == 10 and on["mtime_ns"]
    assert "no checksum" in _call("note", large, "--show")
    _note(run / "results/A.tsv", "use")  # oxo-flow has its checksum
    assert _shown(run / "results/A.tsv")["notes"][0]["on"]["sha256"] == _sha("counts 1")
    os.utime(large)
    assert _shown(large)["notes"][0]["not_the_same"] == {"results/large.bin": "unsure"}


def test_links_are_checked(tmp_path: Path) -> None:
    run, work = _run(tmp_path / "run", A="1"), tmp_path / "model"
    work.mkdir()
    (work / "weights.bin").write_text("w")
    assert "lies in no run folder" in _note(work / "weights.bin", "use", code=2)
    _call("link", work, run / "results/A.tsv", "--by", "tester")
    _note(work / "weights.bin", "use", "--evidence", "https://example.org/paper")
    assert _shown(work / "weights.bin")["answers"][0]["say"] == "use"
    assert "no parent" in _call("link", run, run / "results/A.tsv", "--by", "tester", code=2)
    assert "does not exist" in _call("link", run, tmp_path / "none", "--by", "tester", code=2)
    assert _runs(_affected(run, tmp_path)) == {"model": True}


def test_init_names_the_runs_that_its_inputs_come_from(tmp_path: Path) -> None:
    genome, file = load_genome("human")
    old, new, sheet = _run(tmp_path / "old", A="1"), tmp_path / "new", tmp_path / "s.tsv"
    write_bam(old / "aligned/A.bam")
    write_bam(tmp_path / "raw.bam")
    pipeline, reference = ANY.model_copy(update={"name": "dna"}), _reference(tmp_path / "ref")

    def init(text: str) -> None:
        sheet.write_text(f"sample\talignment\n{text}")
        init_run(pipeline, genome, file, sheet, reference, new)

    init("R\traw.bam\n")
    assert not (new / PARENTS).exists()
    for _ in range(2):  # the second time nothing is new
        init("S\told/aligned/A.bam\nR\traw.bam\n")
    (parent,) = reasons.parents_of(new)
    assert (parent.run, parent.file, parent.into) == (str(old), "aligned/A.bam", "lanes/S.tsv")
    assert parent.sha256 == hashlib.sha256((old / "aligned/A.bam").read_bytes()).hexdigest()
    assert len((new / PARENTS).read_text().splitlines()) == 1
    init("R\traw.bam\n")
    assert reasons.parents_of(new) == []
