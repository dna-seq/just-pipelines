"""Notes, decisions and parents of run folders: why a result is trusted, and what was built on it.

Two files of JSON lines in a run folder, which are only appended to: `notes.jsonl` with verdicts and decisions, and
`parents.jsonl` with the files that it took from other runs. See docs/keeping-reasons.md.
"""

import fcntl
import hashlib
import json
import os
import secrets
import textwrap
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from functools import cache, lru_cache
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ValidationError

from just_pipelines.changes import CHECKPOINT, Finished

NOTES, PARENTS = "notes.jsonl", "parents.jsonl"
SMALL = 64 * 1024**2  # the checksum of a larger file is not computed here


class Thing(BaseModel, extra="forbid"):
    """A file or a run at one moment. `run` is "." for the folder that holds the line; a web address has no run."""

    path: str  # as given, but absolute; inside the same run the name in it
    run: str | None = None
    file: str = ""  # name in the run, "." for the whole run
    size: int | None = None
    sha256: str | None = None  # of a run: over the checksums of all its files
    mtime_ns: int | None = None  # only without a checksum
    into: str | None = (
        None  # of a parent: the file of the run that names it. Without it the whole run used it
    )

    def at(self, base: Path) -> Path:
        return (base if self.run == "." else Path(self.run or "/")) / self.file


class Entry(BaseModel, extra="forbid"):
    id: str
    at: str
    by: str


class Note(Entry):
    on: Thing
    say: str
    why: str
    evidence: list[Thing] = []
    basis: Literal["measured", "inferred", "guess"] | None = None
    replaces: list[str] = []
    question: str | None = None
    choices: list[str] = []


class Parents(Entry):
    kind: Literal["init", "link"]  # the last line of init counts, and every line of link
    files: list[Thing]


def _signed(by: str) -> dict[str, str]:
    return {"id": secrets.token_hex(4), "at": datetime.now(UTC).isoformat(timespec="seconds"), "by": by}


def append(file: Path, entry: Entry) -> None:
    """Add one line with one write, under a lock. On NFS, O_APPEND alone can lose a line."""
    line = (entry.model_dump_json(exclude_defaults=True) + "\n").encode()
    with open(os.open(file, os.O_RDWR | os.O_APPEND | os.O_CREAT, 0o664), "r+b", buffering=0) as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        end = os.fstat(stream.fileno()).st_size
        if end and os.pread(stream.fileno(), 1, end - 1) != b"\n":
            raise ValueError(f"{file}: the last line is torn. Nothing was added; repair that line first")
        if stream.write(line) != len(line):
            stream.truncate(end)
            raise ValueError(f"{file}: the line could not be written. Is the disk full?")
        os.fsync(stream.fileno())


def read[E: Entry](file: Path, kind: type[E]) -> list[E]:
    """All lines. One that cannot be understood is an error, because skipping it could hide a verdict."""
    try:
        with file.open("rb") as stream:
            fcntl.flock(stream, fcntl.LOCK_SH)
            lines = stream.read().split(b"\n")
    except FileNotFoundError:
        return []
    if lines.pop():
        raise ValueError(f"{file}, line {len(lines) + 1} is torn: its end is missing")
    entries = []
    for number, line in enumerate(lines, start=1):
        try:
            entries.append(kind.model_validate_json(line))
        except ValidationError as error:
            what = error.errors()[0]
            raise ValueError(f"{file}, line {number} cannot be read: {what['loc']} {what['msg']}") from error
    return entries


class Record:
    """What oxo-flow wrote down about a run folder. Empty for other folders."""

    def __init__(self, run: Path) -> None:
        try:
            done = Finished.read(run)
        except json.JSONDecodeError as error:
            raise ValueError(f"{run / CHECKPOINT} cannot be read: {error}") from error
        table = done.record.get
        self.made = {step: set(done.outputs(step)) for step in done.steps}
        self.used = {
            step: {i["path"] for i in table("input_manifests", {}).get(step, [])} for step in self.made
        }
        self.step = {file: step for step, files in self.made.items() for file in files}
        self.sizes = {o["path"]: o["size"] for files in table("output_manifests", {}).values() for o in files}
        self.sums = {file: s.removeprefix("sha256:") for file, s in table("checksums", {}).items()}
        self.ran = table("rule_runs", {})

    def spread(self, names: set[str], down: bool) -> set[str]:
        """These files with all that was made from them in the run, or with all that they were made from."""
        first, then = (self.used, self.made) if down else (self.made, self.used)
        found, size = set(names), 0
        while len(found) > size:
            size = len(found)
            found |= {file for step in self.made if first[step] & found for file in then[step]}
        return found


record = lru_cache(maxsize=64)(Record)  # a command looks at a run once; it does not see later changes


def is_run(folder: Path) -> bool:
    return any((folder / mark).is_file() for mark in ("main.oxoflow", PARENTS))


def locate(path: Path) -> tuple[Path, str]:
    """The run folder of a file and its name in it. A file outside of all runs is taken with its folder."""
    real = path.resolve()
    for file in dict.fromkeys((Path(os.path.abspath(path)), real)):  # a link may lead into a run
        for folder in (file, *file.parents):
            if is_run(folder):
                return folder.resolve(), str(file.relative_to(folder))
    return real.parent, real.name


def fingerprint(run: Path, name: str) -> dict[str, Any]:
    """Size and checksum. oxo-flow's own checksum is taken if the file is as its step left it."""
    file, known = run / name, record(run)
    if name == ".":
        sums = json.dumps(known.sums, sort_keys=True).encode()
        return {"sha256": hashlib.sha256(sums).hexdigest()} if known.sums else {}
    if file.is_dir():
        raise ValueError(f"{file} is a folder, but no run folder. Name a file")
    now, end = file.stat(), known.ran.get(known.step.get(name), {}).get("finished_at")
    # The time matters too: "use" changed by hand to "bad" keeps the size.
    untouched = end and now.st_mtime <= datetime.fromisoformat(end).timestamp()
    if untouched and name in known.sums and now.st_size == known.sizes.get(name):
        return {"size": now.st_size, "sha256": known.sums[name]}
    if now.st_size > SMALL:
        return {"size": now.st_size, "mtime_ns": now.st_mtime_ns}
    return {"size": now.st_size, "sha256": hashlib.sha256(file.read_bytes()).hexdigest()}


def thing(path: str | Path, base: Path, into: str | None = None) -> Thing:
    """A file, a run or a web address as it is now, for a line in the run folder `base`."""
    if str(path).startswith(("https://", "http://")):
        return Thing(path=str(path))
    run, name = locate(Path(path))
    if not (run / name).exists():
        raise FileNotFoundError(f"{path} does not exist")
    place = {"path": name, "run": "."} if run == base else {"path": os.path.abspath(path), "run": str(run)}
    return Thing(**place, file=name, into=into, **fingerprint(run, name))


def state(old: Thing, base: Path) -> str:
    """same, changed or gone; or unsure, if there is no checksum to compare and size and time do not settle it."""
    if old.run is None:
        return "not checked"
    if not old.at(base).exists():
        return "gone"
    now = fingerprint(base if old.run == "." else Path(old.run), old.file)
    if old.size != now.get("size"):
        return "changed"
    if old.sha256 and now.get("sha256"):
        return "same" if old.sha256 == now["sha256"] else "changed"
    return "same" if old.mtime_ns and old.mtime_ns == now.get("mtime_ns") else "unsure"


def split(notes: list[Note]) -> tuple[list[Note], list[Note]]:
    """The present notes and the replaced ones."""
    old = {name for note in notes for name in note.replaces}
    return [n for n in notes if n.id not in old], [n for n in notes if n.id in old]


def add_note(path: Path, by: str, evidence: Iterable[str] = (), **fields: Any) -> None:
    run, name = locate(path)
    if not is_run(run):
        raise ValueError(
            f"{path} lies in no run folder. `just-pipelines link FOLDER FILE` makes one of a folder"
        )
    note = Note(
        **_signed(by), on=thing(run / name, run), evidence=[thing(e, run) for e in evidence], **fields
    )
    if (note.question or note.choices) and not (note.question and len(set(note.choices)) > 1):
        raise ValueError("A decision needs --question and at least two --choice")
    if note.question and note.say not in note.choices:
        raise ValueError(f"--say must be one of the choices: {', '.join(note.choices)}")
    same = {n.id for n in read(run / NOTES, Note) if (n.on.file, n.question) == (name, note.question)}
    if unknown := set(note.replaces) - same:
        raise ValueError(f"--replaces: no note {', '.join(unknown)} on {name} with the same question")
    append(run / NOTES, note)


def notes_on(run: Path, names: set[str] | None) -> dict[str, Any]:
    """The notes on these files of a run, or on all, and for each file and question the present answer."""
    present, replaced = split([n for n in read(run / NOTES, Note) if names is None or n.on.file in names])
    notes, groups = [], {}
    for note in present:
        states = {t.path: s for t in (note.on, *note.evidence) if (s := state(t, run)) != "same"}
        outdated = "changed" in states.values() or "gone" in states.values()
        notes.append(note.model_dump(exclude_defaults=True) | {"outdated": outdated, "not_the_same": states})
        groups.setdefault((note.on.file, note.question), []).append((note.say, outdated))
    answers = []
    for (file, question), said in groups.items():
        says = sorted({say for say, _ in said})
        word = "disputed" if len(says) > 1 else "outdated" if all(old for _, old in said) else "present"
        answer = says[0] if word == "present" else None  # nobody shall follow another one by accident
        answers.append({"file": file, "question": question, "state": word, "say": answer, "said": says})
    return {
        "answers": answers,
        "notes": notes,
        "replaced": [n.model_dump(exclude_defaults=True) for n in replaced],
    }


def parents_of(run: Path) -> list[Thing]:
    lines = read(run / PARENTS, Parents)
    last = [line for line in lines if line.kind == "init"][-1:]
    return [file for line in [*last, *(p for p in lines if p.kind == "link")] for file in line.files]


def link(run: Path, files: Iterable[Path], by: str) -> list[Thing]:
    """Say that a folder, also one of other work, took these files from other runs."""
    if not run.is_dir():
        raise FileNotFoundError(f"{run} is not a folder")
    found = [thing(file, run.resolve()) for file in files]
    if any(t.at(run.resolve()).is_relative_to(run.resolve()) for t in found):
        raise ValueError(f"A file in {run} itself is no parent of it")
    append(run / PARENTS, Parents(**_signed(by), kind="link", files=found))
    return found


def link_inputs(run: Path, inputs: dict[str, set[Path]]) -> None:
    """For `init`: the inputs of each sample that lie in other run folders. Without any, nothing is written."""
    pairs = [(sample, file) for sample, files in inputs.items() for file in sorted(files)]
    others = [(s, f) for s, f in pairs if is_run(owner := locate(f)[0]) and owner != run.resolve()]
    found = [thing(file, run.resolve(), into=f"lanes/{sample}.tsv") for sample, file in others]
    before = [line.files for line in read(run / PARENTS, Parents) if line.kind == "init"]
    if found != (before[-1] if before else []):
        append(run / PARENTS, Parents(**_signed("just-pipelines init"), kind="init", files=found))


def _must_be_known(run: Path, name: str) -> None:
    if not (run / name).exists() and name not in record(run).step:
        raise FileNotFoundError(f"{run / name} does not exist, and oxo-flow has no record of it")


def why(path: Path, seen: set[Path] | None = None) -> dict[str, Any]:
    """How a file was made and what is said about it, and the same for the files of other runs behind it."""
    run, name = locate(path)
    _must_be_known(run, name)
    seen, file, known = set() if seen is None else seen, run / name, record(run)
    if file in seen:
        return {"file": str(file), "see_above": True}
    seen.add(file)
    shown: dict[str, Any] = {"file": str(file), "run": str(run), "exists": file.exists(), "step": None}
    if step := known.step.get(name):
        ran = {key: known.ran.get(step, {}).get(key) for key in ("command", "exit_code", "finished_at")}
        made = Thing(path=name, run=".", file=name, size=known.sizes.get(name), sha256=known.sums.get(name))
        shown["step"] = {
            "name": step,
            **ran,
            "inputs": sorted(known.used[step]),
            "file_since": state(made, run),
        }
    sources = known.spread({name}, down=False)
    shown |= notes_on(run, None if name == "." else sources | {"."}) | {"parents": []}
    for parent in parents_of(run):
        if name == "." or not parent.into or parent.into in sources:  # else another sample used it
            now, place = state(parent, run), parent.at(run)
            behind = {"file": str(place)} if now == "gone" else why(place, seen)
            shown["parents"].append(behind | {"since_taken": now})
    return shown


def affected(path: Path, among: Iterable[Path]) -> dict[str, Any]:
    """All runs that took this file, or something made from it, also through other runs, and the notes on them."""
    start, name = locate(path)
    _must_be_known(start, name)
    roots = [folder.resolve() for folder in among]
    inside = [root / e.name for root in roots for e in os.scandir(root) if e.is_dir(follow_symlinks=False)]
    folders = list(dict.fromkeys([start, *roots, *inside]))
    with ThreadPoolExecutor(16) as pool:  # on a shared file system most of the time is waiting
        parents = {folder: found for folder, found in zip(folders, pool.map(parents_of, folders)) if found}
        notes_in = dict(zip(folders, pool.map(lambda folder: read(folder / NOTES, Note), folders)))
    # The affected files of each run; None stands for all.
    hit: dict[Path, set[str] | None] = {
        start: None if name == "." else record(start).spread({name}, down=True)
    }
    now = fingerprint(start, name).get("sha256", "") if (start / name).exists() else ""

    exists, searched = cache(Path.exists), set(folders)

    @cache
    def inside_of(place: Path) -> list[tuple[Path, str]]:
        return [(f, str(place.relative_to(f))) for f in (place, *place.parents) if f in searched]

    def source(old: Thing, base: Path) -> Path | None:
        """The affected run that this file comes from."""
        place = old.at(base)
        for run, file in inside_of(place) if old.run else ():
            if run in hit and ((files := hit[run]) is None or file in files):
                return run
        # Equal files of unrelated runs are no children: the checksum counts only if the old place is empty.
        for run, files in hit.items() if old.sha256 and not exists(place) else ():
            sums = record(run).sums | ({name: now} if run == start else {})
            if any(s == old.sha256 and (files is None or file in files) for file, s in sums.items()):
                return run
        return None

    runs, grown = {}, True
    while grown:
        grown = False
        for folder in [folder for folder in parents if folder != start]:
            taken = {old.path: (old.into, run) for old in parents[folder] if (run := source(old, folder))}
            if taken:
                into = {i for i, _ in taken.values()}
                files = None if None in into else record(folder).spread(into, down=True)
                grown |= folder not in hit or files != hit[folder]
                hit[folder] = files
                direct = any(run == start for _, run in taken.values())
                runs[folder] = {"run": str(folder), "directly": direct, "took": sorted(taken)}
                runs[folder]["files"] = "all" if files is None else sorted(files)
    notes = [
        {"run": str(folder), "file": note.on.file, "id": note.id, "by": note.by, "say": note.say}
        for folder in folders
        for note in split(notes_in[folder])[0]
        if any(source(t, folder) for t in (note.on, *note.evidence))
    ]
    old = [(folder, t) for folder, things in parents.items() for t in things if not t.at(folder).exists()]
    lost = [{"run": str(folder), "took": t.path} for folder, t in old if not source(t, folder)]
    same_run = "all" if (files := hit[start]) is None else sorted(files - {name})
    found = {"file": str(start / name), "folders": len(folders), "in_the_same_run": same_run}
    return found | {"runs": [runs[f] for f in sorted(runs)], "notes": notes, "lost_parents": lost}


def _some(names: list[str] | str, most: int = 4) -> str:
    if isinstance(names, str):
        return names
    return (", ".join(names[:most]) or "none") + (f" and {len(names) - most} more" * (len(names) > most))


def note_lines(shown: dict[str, Any]) -> list[str]:
    lines = [f"{a['state']}: {a['file']}: {' / '.join(a['said'])}" for a in shown["answers"] if not a["say"]]
    for word, note in [("note", n) for n in shown["notes"]] + [("replaced", n) for n in shown["replaced"]]:
        question = f"{note['question']} " if "question" in note else ""
        lines.append(f"{word} {note['id']} on {note['on']['file']}: {question}{note['say']}. {note['why']}")
        lines.append(f"  by {note['by']}, {note['at']}, {note.get('basis', 'basis not given')}")
        for old in [note["on"], *note.get("evidence", [])]:
            unsure = "" if "sha256" in old or "run" not in old else " (no checksum, only size and time)"
            if unsure or old is not note["on"]:
                lines.append(f"  {'about' if old is note['on'] else 'rests on'} {old['path']}{unsure}")
        lines += [f"  now {how}: {file}" for file, how in note.get("not_the_same", {}).items()]
    return lines


def why_lines(shown: dict[str, Any]) -> list[str]:
    since = f" (since it was taken: {shown['since_taken']})" if "since_taken" in shown else ""
    lines = [shown["file"] + since + ("; see above" if "see_above" in shown else "")]
    if "run" in shown:
        if step := shown["step"]:
            changed = f"; the file since then: {step['file_since']}"
            lines.append(
                f"  made by {step['name']}, exit code {step['exit_code']}, {step['finished_at']}{changed}"
            )
            whole = step["command"] or ""  # the container and the shell come first, which --json shows
            command = whole.partition("set -euo pipefail")[2] or whole
            lines.append(f"  command: {textwrap.shorten(command.strip() or '-', 300)}")
            lines.append(f"  inputs: {_some(step['inputs'])}")
        else:
            lines.append("  oxo-flow has no step that made it")
        behind = [line for parent in shown["parents"] for line in ("from another run:", *why_lines(parent))]
        lines += [f"  {line}" for line in [*note_lines(shown), *behind]]
    return lines


def affected_lines(shown: dict[str, Any]) -> list[str]:
    lines = [
        f"{shown['file']}: {len(shown['runs'])} other runs of {shown['folders']} folders were built on it"
    ]
    lines.append(f"  in the same run: {_some(shown['in_the_same_run'])}")
    for run in shown["runs"]:
        how = "directly" if run["directly"] else "through others"
        lines.append(f"  {run['run']} ({how}): {_some(run['files'])}")
    lines += [f"  note {n['id']} on {n['run']}/{n['file']}: {n['say']}, by {n['by']}" for n in shown["notes"]]
    if lost := shown["lost_parents"]:
        lines.append(f"  not known for {len(lost)} files that runs took and that are gone, see --json")
    return lines
