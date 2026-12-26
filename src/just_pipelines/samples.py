"""Read the sample sheet.

A tab-separated table with a header. Every row gives one kind of input:

    sample     required; repeat it on several rows for several lanes
    sex        XX, XY or empty (then it is estimated from the reads)
    reads1     FASTQ file: first reads of pairs, or all reads if there are no pairs
    reads2     FASTQ file: second reads of pairs
    alignment  BAM or CRAM file, aligned or not
    signal     folder of raw nanopore signal (POD5)
    reference  FASTA the CRAM was written with; needed only if it is not our reference

A pipeline accepts some of these kinds and may add columns of its own (see its pipeline.toml).
Columns whose name begins with note_ hold anything else worth knowing about a sample, such as note_treatment. No step
uses them; they are written beside the results. Every other unknown column is refused, as it may be a typing mistake.
Relative paths start at the folder of the sheet.
"""

import csv
import gzip
import re
from collections.abc import Mapping
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

from just_pipelines.pipelines import Pipeline, Setting

NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")
VALUE = re.compile(r"^[A-Za-z0-9_.+-]+$")
FILES = ("reads1", "reads2", "alignment", "signal", "reference")
NOTE = re.compile(r"^note_[A-Za-z0-9_]+$")


class SheetError(ValueError):
    """The sample sheet, or a file it names, cannot be used."""


class Row(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sample: str
    sex: str = "unknown"
    reads1: Path | None = None
    reads2: Path | None = None
    alignment: Path | None = None
    signal: Path | None = None
    reference: Path | None = None
    extra: dict[str, str] = Field(default_factory=dict)
    notes: dict[str, str] = Field(default_factory=dict)

    @field_validator("sample")
    @classmethod
    def _plain_name(cls, value: str) -> str:
        if not NAME.match(value):
            raise ValueError(f"sample name {value!r} may hold only letters, digits, '_', '-' and '.'")
        return value

    @field_validator("sex")
    @classmethod
    def _known_sex(cls, value: str) -> str:
        if value not in {"XX", "XY", "unknown"}:
            raise ValueError(f"sex must be XX, XY or empty, not {value!r}")
        return value

    @model_validator(mode="after")
    def _one_kind_of_input(self) -> "Row":
        if self.reads2 is not None and self.reads1 is None:
            raise ValueError("reads2 needs reads1")
        if sum(p is not None for p in (self.reads1, self.alignment, self.signal)) != 1:
            raise ValueError("give one of: reads1 (with or without reads2), alignment, signal")
        if self.reference is not None and self.alignment is None:
            raise ValueError("reference goes with alignment")
        return self

    @property
    def kind(self) -> str:
        if self.reads1 is not None:
            return "single" if self.reads2 is None else "paired"
        return "alignment" if self.alignment is not None else "signal"

    @property
    def files(self) -> list[Path]:
        return [p for name in FILES if (p := getattr(self, name)) is not None]


def _extra_columns(
    cells: dict[str, str], pipeline: Pipeline, settings: Mapping[str, Setting]
) -> dict[str, str]:
    """Take the columns that only this pipeline knows out of `cells`, and check them."""
    extra = {}
    for name, column in pipeline.columns.items():
        value = cells.pop(name, None)
        if value is None:
            if column.required:
                raise SheetError(f"column {name} is needed ({column.description})")
            value = column.default
        elif column.choices and value not in column.choices:
            raise SheetError(f"{name} must be one of {', '.join(column.choices)}, not {value!r}")
        elif not VALUE.match(value):
            raise SheetError(f"{name} may hold only letters, digits and _ . + -, not {value!r}")
        extra[name] = value
    for name, column in pipeline.columns.items():
        for other, values in column.not_with.items():
            if extra[name] != column.default and extra[other] in values:
                raise SheetError(f"{name} {extra[name]!r} does not go with {other} {extra[other]!r}")
        for other, values in column.needed_with.items():
            waivers = [w for w, freed in column.needed_unless.items() if extra[other] in freed]
            needed = extra[other] in values and not any(settings.get(waiver) for waiver in waivers)
            if extra[name] == column.default and needed:
                hint = f". To go on without it: --set {waivers[0]}=true" if waivers else ""
                raise SheetError(
                    f"{other} {extra[other]!r} needs the column {name} ({column.description}){hint}"
                )
    return extra


def _notes(cells: dict[str, str], columns: list[str]) -> dict[str, str]:
    """Take the note_ columns of the sheet out of `cells`. Free text, but it must fit into a plain table."""
    notes = {}
    for name in columns:
        value = cells.pop(name, "-")
        if '"' in value or not value.isprintable():
            raise SheetError(f"{name} may not hold quotation marks or line breaks: {value!r}")
        notes[name] = value
    return notes


def _columns(names: list[str], sheet: str) -> list[str]:
    """Check the header; return its note_ columns."""
    names = [name.strip() for name in names if name]
    twice = sorted({name for name in names if names.count(name) > 1})
    if twice:
        raise SheetError(f"{sheet}: column {', '.join(twice)} is there more than once")
    return [name for name in names if NOTE.match(name)]


def _locate(row: Row, folder: Path) -> None:
    """Make the paths of a row absolute and check that they can be used."""
    for name in FILES:
        value = getattr(row, name)
        if value is None:
            continue
        absolute = (folder / value.expanduser()).resolve()
        if not (absolute.is_dir() if name == "signal" else absolute.is_file()):
            raise SheetError(f"{name} {value} does not exist")
        if re.search(r"[\s,:]", str(absolute)):
            raise SheetError(f"{absolute}: paths with spaces, commas or colons cannot be mounted")
        setattr(row, name, absolute)
    if row.reads1 is not None and row.reads1 == row.reads2:
        raise SheetError("reads1 and reads2 are the same file")


def _holds_pairs(file: Path) -> bool:
    """Do the first two reads of a FASTQ file have the same name, and the third another? Then it holds pairs, mate after mate.

    Some old files of single reads have one name for all reads."""
    with file.open("rb") as stream:
        zipped = stream.read(2) == b"\x1f\x8b"
    with gzip.open(file, "rb") if zipped else file.open("rb") as stream:
        names = [line.split() for line, _ in zip(stream, range(9))][::4]
    if len(names) < 2 or not all(names):
        return False
    first, second, *third = (re.sub(rb"/[12]$", b"", name[0]) for name in names)
    return first == second and third != [first]


def _check_layout(name: str, rows: list[Row]) -> None:
    """Refuse samples that are neither pairs nor single reads. The step that aligns looks into BAM and CRAM files."""
    if {"paired", "single"} <= {row.kind for row in rows}:
        raise SheetError(f"{name} has paired and single reads. Give them as two samples.")
    for row in rows:
        if row.kind == "single" and row.reads1 is not None and _holds_pairs(row.reads1):
            raise SheetError(
                f"{name}: {row.reads1.name} holds pairs, one mate after the other. Split it into two files, "
                "for example with scripts/restore_pairs.py, and give them as reads1 and reads2."
            )


def _may_share(one: Row, other: Row, pipeline: Pipeline) -> bool:
    """Can both rows have the same file? Only as parts of two samples, of a kind that the pipeline names."""
    kinds = pipeline.shared_files.items()
    return (
        bool(kinds)
        and one.sample != other.sample
        and all(row.extra[column] in values for row in (one, other) for column, values in kinds)
    )


def waived(
    samples: Mapping[str, list[Row]], pipeline: Pipeline, settings: Mapping[str, Setting]
) -> list[str]:
    """What a setting let pass: the samples without something that they normally need."""
    lines = []
    for name, column in pipeline.columns.items():
        for waiver, freed in column.needed_unless.items():
            without = [
                sample
                for sample, rows in samples.items()
                if rows[0].extra[name] == column.default
                and any(
                    rows[0].extra[other] in set(v) & set(freed) for other, v in column.needed_with.items()
                )
            ]
            if without and settings.get(waiver):
                lines.append(f"WARNING: without `{name}`, because {waiver} is true: {', '.join(without)}")
    return lines


def read_sheet(
    path: Path, pipeline: Pipeline, settings: Mapping[str, Setting] | None = None
) -> dict[str, list[Row]]:
    """Return the rows of each sample, in the order of the sheet. `settings` are those of the run."""
    samples: dict[str, list[Row]] = {}
    used: dict[Path, list[tuple[int, Row]]] = {}
    with path.open(newline="", encoding="utf-8") as stream:
        lines = [line for line in stream if line.strip() and not line.startswith("#")]
    reader = csv.DictReader(lines, delimiter="\t")
    noted = _columns(list(reader.fieldnames or []), path.name)
    for number, raw in enumerate(reader, start=1):
        cells = {k.strip(): v.strip() for k, v in raw.items() if k and v and v.strip()}
        where = f"{path.name}, sample row {number} ({cells.get('sample', 'no name')})"
        try:
            extra, notes = _extra_columns(cells, pipeline, settings or {}), _notes(cells, noted)
            row = Row.model_validate(cells | {"extra": extra, "notes": notes})
            _locate(row, path.parent)
        except ValidationError as error:
            details = "; ".join(
                f"unknown column {e['loc'][0]}"
                if e["type"] == "extra_forbidden"
                else e["msg"].removeprefix("Value error, ")
                for e in error.errors()
            )
            raise SheetError(f"{where}: {details}") from error
        except SheetError as error:
            raise SheetError(f"{where}: {error}") from error
        if row.kind not in pipeline.inputs:
            raise SheetError(
                f"{where}: the pipeline {pipeline.name} does not read "
                f"{row.kind} input, only {', '.join(sorted(pipeline.inputs))}"
            )
        for file in row.files:
            if file == row.reference:
                continue
            for earlier, other in used.setdefault(file, []):
                if not _may_share(row, other, pipeline):
                    raise SheetError(f"{path.name}: {file} is used in rows {earlier} and {number}")
            used[file].append((number, row))
        samples.setdefault(row.sample, []).append(row)
    if not samples:
        raise SheetError(f"{path.name} names no samples")
    for name, rows in samples.items():
        if pipeline.one_layout:
            _check_layout(name, rows)
        for what, called in (("sex", "sex"), ("extra", "their columns"), ("notes", "their notes")):
            if any(getattr(r, what) != getattr(rows[0], what) for r in rows):
                raise SheetError(f"{name}: its rows differ in {called}")
        for column, details in pipeline.columns.items():
            other = rows[0].extra[column]
            if details.names_sample and other != details.default and (other not in samples or other == name):
                raise SheetError(f"{name}: {column} must name another sample of this sheet, not {other!r}")
            for what, values in details.names_only.items():
                if other != details.default and (found := samples[other][0].extra[what]) not in values:
                    raise SheetError(
                        f"{name}: {column} {other!r} must be a sample with {what} {' or '.join(values)}, "
                        f"not {found!r}"
                    )
    return samples
