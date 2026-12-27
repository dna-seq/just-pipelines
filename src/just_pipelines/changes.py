"""New code on an old run folder: which finished steps still have results of the old code.

oxo-flow repeats a finished step if its rule, its image or its inputs change, but it does not look into the scripts that a
rule calls, nor into the files that `init` writes from the genome profile. So `init` compares the new ones with those in the
run folder before it writes anything.

`run` looks for files of finished steps that were cut short, see `repeat_damaged`.
"""

import fcntl
import hashlib
import json
import re
import tomllib
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from fnmatch import fnmatchcase
from glob import escape
from pathlib import Path
from typing import Any, Literal

from just_pipelines.samples import SheetError

OldResults = Literal["stop", "keep", "rerun"]
Tell = Callable[[str], None]
RECORD = "code.json"
KEPT = "kept_results.tsv"
CHECKPOINT = Path(".oxo-flow") / "checkpoint.json"
# A change in one of these makes oxo-flow 0.38.1 repeat the step by itself; tried with small workflows.
REPEATING = ("shell", "input", "expand_inputs", "output", "log", "benchmark", "when", "env_group")
SHOWN = 20  # lines of a list
# Files from the genome profile that rules read without naming them as inputs, and how a command names them.
PROFILE = {"genome.toml": "genome.toml", "mito_mask.bed": "mito_mask.bed", "par.bed": "{config.par_bed}"}
# All that scripts read from genome.toml. Its other parts belong to the reference, or are in the other two files.
READ_FROM_GENOME = ("autosome_pattern", "mito_contig", "x_contig", "y_contig")


@dataclass(frozen=True)
class Code:
    """The rule files and scripts of a run folder and the files from its genome profile, by file name."""

    rule_files: dict[str, bytes]
    scripts: dict[str, bytes]
    profile: dict[str, bytes] = field(default_factory=dict)

    @classmethod
    def read(
        cls,
        rule_files: Iterable[Path],
        script_folders: Iterable[Path],
        profile: dict[str, bytes] | None = None,
    ) -> "Code":
        scripts = {p.name: p.read_bytes() for folder in script_folders for p in sorted(folder.glob("*.*"))}
        return cls({p.name: p.read_bytes() for p in rule_files}, scripts, profile or {})

    @classmethod
    def of_run(cls, run_dir: Path) -> "Code":
        profile = {name: (run_dir / name).read_bytes() for name in PROFILE if (run_dir / name).is_file()}
        return cls.read(sorted((run_dir / "rules").glob("*.oxoflow")), [run_dir / "scripts"], profile)

    @property
    def checksums(self) -> dict[str, str]:
        files = {f"rules/{n}": c for n, c in self.rule_files.items()}
        files |= {f"scripts/{n}": c for n, c in self.scripts.items()}
        files |= {f"profile/{n}": _what_counts(n, c) for n, c in self.profile.items()}
        return {name: hashlib.sha256(content).hexdigest() for name, content in files.items()}

    @property
    def rules(self) -> dict[str, dict[str, Any]]:
        tables = (tomllib.loads(content.decode()) for content in self.rule_files.values())
        return {rule["name"]: rule for table in tables for rule in table.get("rules", [])}

    def _named_in(self, name: str) -> set[str]:
        """Scripts that a script starts, sources or imports."""
        text = self.scripts[name].decode(errors="replace")
        if name.endswith(".py"):
            modules = re.findall(r"^\s*(?:from|import)\s+(\w+)", text, re.MULTILINE)
            return {f"{module}.py" for module in modules} & set(self.scripts)
        return self._mentioned(self._shell_text(name))

    def _shell_text(self, name: str) -> str:
        text = self.scripts[name].decode(errors="replace")
        return re.sub(r"^\s*#.*", "", text, flags=re.MULTILINE)

    def _mentioned(self, text: str) -> set[str]:
        return set(re.findall(r"[\w-]+(?:\.[\w-]+)+", text)) & set(self.scripts)

    def scripts_of(self, rule: dict[str, Any]) -> set[str]:
        """The scripts that the command of a rule names, and all that these use in turn."""
        found: set[str] = set()
        waiting = self._mentioned(rule.get("shell", ""))
        while waiting:
            name = waiting.pop()
            found.add(name)
            waiting |= self._named_in(name) - found
        return found

    def files_of(self, rule: dict[str, Any]) -> set[str]:
        """The scripts of a rule, and the files from the genome profile that its command or its shell scripts name."""
        scripts = self.scripts_of(rule)
        texts = [self._shell_text(name) for name in scripts if name.endswith(".sh")]
        text = "\n".join([rule.get("shell", ""), *texts])
        # A file of the same name in the folder of the reference is another one.
        return scripts | {n for n in self.profile if re.search(rf"(?<![\w./]){re.escape(PROFILE[n])}", text)}


def _what_counts(name: str, content: bytes) -> bytes:
    """The part of a file from the genome profile that a script can see."""
    if name != "genome.toml":
        return content
    genome = tomllib.loads(content.decode())
    return json.dumps([genome.get(key) for key in READ_FROM_GENOME]).encode()


def declared_outputs(rule: dict[str, Any]) -> list[str]:
    declared = rule.get("output", [])
    return list(declared.values() if isinstance(declared, dict) else declared)


def _pattern(output: str, sample: str = "*") -> str:
    """A declared output for fnmatch and glob; what is not known is a star."""
    return re.sub(r"\{[^{}]*\}", "*", output.replace("{sample}", sample))


def remove_files(folder: Path, files: Iterable[Path]) -> None:
    """Delete files of a folder. If one lies elsewhere, for example behind a link, nothing is deleted."""
    root, chosen = folder.resolve(), list(files)
    for file in chosen:
        if not file.parent.resolve().is_relative_to(root) or file.is_dir():
            raise ValueError(f"{file} is not a file inside {folder}. Nothing was deleted")
    for file in chosen:
        file.unlink(missing_ok=True)


@dataclass
class Finished:
    """The finished steps of a run folder, from oxo-flow's own record."""

    folder: Path
    record: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def read(cls, run_dir: Path) -> "Finished":
        file = run_dir / CHECKPOINT
        record = json.loads(file.read_text()) if file.is_file() else {}
        return cls(run_dir, {key: value for key, value in record.items() if value is not None})

    @property
    def steps(self) -> list[str]:
        return self.record.get("completed_rules", [])

    def outputs(self, step: str) -> list[str]:
        """Files of a step, also those that oxo-flow deleted because no other step needs them any more."""
        listed = [entry["path"] for entry in self.record.get("output_manifests", {}).get(step, [])]
        return listed or self.record.get("tombstones", {}).get(step, [])

    def end(self, step: str) -> str:
        return self.record.get("rule_runs", {}).get(step, {}).get("finished_at") or "-"

    def files_to_remove(self, steps: Iterable[str], rules: dict[str, dict[str, Any]]) -> list[Path]:
        """The outputs of these steps. If they are gone already, those of the steps that read them: only then
        does oxo-flow make them again."""
        readers = self.record.get("input_manifests", {})
        waiting, seen, files = list(steps), set(), set()
        while waiting:
            step = waiting.pop()
            if step in seen or step not in self.steps:
                continue
            seen.add(step)
            outputs = self.outputs(step)
            patterns = [
                _pattern(output) for output in declared_outputs(rules.get(rule_of(step, rules)[0], {}))
            ]
            if not outputs or not all(any(fnmatchcase(o, p) for p in patterns) for o in outputs):
                raise ValueError(
                    f"{self.folder}: cannot tell the files of the step {step}. Use a new run folder"
                )
            there = [self.folder / name for name in outputs if (self.folder / name).is_file()]
            files.update(there)
            if len(there) < len(outputs):
                waiting += [r for r, read in readers.items() if {i["path"] for i in read} & set(outputs)]
        return sorted(files)

    def damaged(self) -> dict[str, list[str]]:
        """Files that no longer have the size that they had when their step finished, by step."""
        found: dict[str, list[str]] = {}
        for step in self.steps:
            for entry in self.record.get("output_manifests", {}).get(step, []):
                file = self.folder / entry["path"]
                if file.is_file() and file.stat().st_size != entry["size"]:
                    found.setdefault(step, []).append(entry["path"])
        return found

    def mark_changed(self, steps: Iterable[str]) -> None:
        """Let oxo-flow take the rules of these steps for changed. If only their files were missing, it would also
        repeat the other steps whose files are read together with theirs, such as hours of DeepVariant."""
        file = self.folder / CHECKPOINT
        record = json.loads(file.read_text())
        for table in ("rule_fingerprints", "rule_fingerprints_no_input"):
            for step in steps:
                if step in (record.get(table) or {}):
                    record[table][step] = "to run again"
        new = file.with_name(file.name + ".new")
        new.write_text(json.dumps(record))
        new.replace(file)


def rule_of(step: str, rules: Iterable[str]) -> tuple[str, str | None]:
    """The rule and the sample of a step: oxo-flow calls them RULE, or RULE_all_SAMPLE for one sample."""
    if step in rules:
        return step, None
    matching = [rule for rule in rules if step.startswith(f"{rule}_all_")]
    if not matching:
        return "", None
    rule = max(matching, key=len)
    return rule, step.removeprefix(f"{rule}_all_")


def _read_kept(finished: Finished) -> dict[str, set[str]]:
    """Steps whose old results were kept before, unless they ran again since."""
    file = finished.folder / KEPT
    lines = file.read_text().splitlines()[1:] if file.is_file() else []
    cells = [line.split("\t") for line in lines]
    return {
        step: set(scripts.split(","))
        for step, end, scripts in cells
        if step in finished.steps and end == finished.end(step)
    }


def _write_kept(finished: Finished, kept: dict[str, set[str]]) -> None:
    run_dir = finished.folder
    lines = [
        f"{step}\t{finished.end(step)}\t{','.join(sorted(names))}\n" for step, names in sorted(kept.items())
    ]
    if lines:
        (run_dir / KEPT).write_text("step\tfinished_at\tscripts_changed_since\n" + "".join(lines))
    else:
        (run_dir / KEPT).unlink(missing_ok=True)


def _list(lines: Iterable[str]) -> str:
    lines = list(lines)
    more = [f"... and {len(lines) - SHOWN} more"] if len(lines) > SHOWN else []
    return "".join(f"\n  {line}" for line in [*lines[:SHOWN], *more])


def _steps_and_scripts(steps: dict[str, set[str]]) -> str:
    return _list(f"{step} ({', '.join(sorted(scripts))})" for step, scripts in sorted(steps.items()))


def check_not_running(run_dir: Path) -> None:
    """oxo-flow holds a lock while it runs. Its scripts must not be replaced then."""
    lock = run_dir / CHECKPOINT.parent / "lock"
    if lock.is_file():
        with lock.open() as stream:
            try:
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as error:
                raise SheetError(
                    f"{run_dir} is running at the moment. Wait until it ends, or stop it"
                ) from error


def repeat_damaged(run_dir: Path, tell: Tell) -> None:
    """Let oxo-flow make the files again that were cut short after their step had finished.

    oxo-flow 0.38.1 on its own compares contents only up to 64 MiB: of a larger file it repeats the steps that read it, and
    they read the damaged file. A step with a damaged smaller file is repeated, but too late in its planning to make a
    temporary file again that the step reads, so the step fails.
    """
    try:
        finished = Finished.read(run_dir)
    except json.JSONDecodeError:  # oxo-flow says what is wrong with its record
        return
    if damaged := finished.damaged():
        check_not_running(run_dir)
        files = (f"{file} ({step})" for step, files in sorted(damaged.items()) for file in files)
        tell(
            f"These files changed their size after their step had finished. The steps run again:{_list(files)}"
        )
        finished.mark_changed(damaged)


def settle_old_results(run_dir: Path, new: Code, samples: set[str], choice: OldResults, tell: Tell) -> None:
    """Compare the code of an existing run folder with the new one. Stops if finished steps would keep results of
    old scripts, unless it was said what to do with them."""
    old, finished = Code.of_run(run_dir), Finished.read(run_dir)
    record = json.loads((run_dir / RECORD).read_text()) if (run_dir / RECORD).is_file() else {}
    before, after = old.checksums, new.checksums
    # What init wrote, and what is there now: somebody may have changed the copy and run it.
    changed = {
        n for n in {*before, *record} if {before.get(n), record.get(n, before.get(n))} != {after.get(n)}
    }
    files = {name.partition("/")[2] for name in changed if name.startswith(("scripts/", "profile/"))}
    old_rules, new_rules = old.rules, new.rules
    other_rules = {
        name
        for name in old_rules.keys() & new_rules.keys()
        if any(old_rules[name].get(key) != new_rules[name].get(key) for key in REPEATING)
    }

    kept = _read_kept(finished)
    fresh: dict[str, set[str]] = {}
    repeated = []
    for step in finished.steps:
        rule, sample = rule_of(step, old_rules)
        if rule not in new_rules or (sample is not None and sample not in samples):
            kept.pop(step, None)
        elif rule in other_rules:
            kept.pop(step, None)
            repeated.append(step)
        elif used := old.files_of(old_rules[rule]) & files:
            fresh[step] = used
    stale = {step: kept.get(step, set()) | fresh.get(step, set()) for step in {*kept, *fresh}}

    if repeated:
        tell(
            f"Rules changed: {', '.join(sorted(other_rules))}. oxo-flow runs their steps again:{_list(repeated)}"
        )
    if choice == "rerun" and stale:
        old_files = finished.files_to_remove(stale, old_rules)
        tell(
            f"Steps with results of old scripts or an old genome profile, to run again:{_steps_and_scripts(stale)}"
        )
        tell("Deleting:" + "".join(f"\n  {file}" for file in old_files))
        remove_files(run_dir, old_files)
        finished.mark_changed(list(stale))
        stale = {}
    elif choice == "stop" and fresh:
        named = {name for names in fresh.values() for name in names}
        raise SheetError(
            f"{run_dir} has finished steps, and these scripts or files from the genome profile changed since: {', '.join(sorted(named))}\n"
            f"The steps below used them. They would not run again and keep their old results:"
            f"{_steps_and_scripts(fresh)}\n"
            "Nothing was changed yet. Repeat the command with one of these options:\n"
            "  --rerun-changed  delete the results of these steps, so that they and all that needs them run again\n"
            f"  --keep-results   keep the old results; {KEPT} in the run folder lists them"
        )
    elif stale:
        tell(
            f"Kept from older scripts or an older genome profile, see {run_dir / KEPT}:{_steps_and_scripts(stale)}"
        )
    _write_kept(finished, stale)


def leftovers(run_dir: Path, rules: Iterable[dict[str, Any]], samples: set[str]) -> dict[str, list[Path]]:
    """Files of samples that are no longer in the sheet."""
    per_sample = {output for rule in rules for output in declared_outputs(rule) if "{sample}" in output}
    gone = sorted({lane.stem for lane in (run_dir / "lanes").glob("*.tsv")} - samples)
    files = {
        name: {file for output in per_sample for file in run_dir.glob(_pattern(output, escape(name)))}
        for name in gone
    }
    return {name: [run_dir / "lanes" / f"{name}.tsv", *sorted(found)] for name, found in files.items()}
