"""Pipelines: each is a folder under pipelines/ with a manifest, rules and scripts.

pipelines/NAME/pipeline.toml       what it reads and needs (this module)
pipelines/NAME/workflow.oxoflow    its rules; [config] holds its settings with their defaults
pipelines/NAME/scripts/            scripts of its steps
pipelines/NAME/test/               test data, expected results, run.sh
"""

import tomllib
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from just_pipelines.genomes import REPO

PIPELINES_DIR = REPO / "pipelines"
MODULES_DIR = REPO / "modules"

Setting = str | int | float | bool | list[str]


class Container(BaseModel):
    """Either an image of ours (`build` names its folder under containers/) or a pinned official one."""

    model_config = ConfigDict(extra="forbid")

    build: str | None = None
    image: str | None = None
    version: str
    gpu: bool = False  # its steps get the GPUs of the computer

    @model_validator(mode="after")
    def _one_origin(self) -> "Container":
        if (self.build is None) == (self.image is None):
            raise ValueError("a container needs either build or image")
        if self.image is not None and "@sha256:" not in self.image:
            raise ValueError(f"{self.image} must be pinned by digest (NAME@sha256:...)")
        return self


class Column(BaseModel):
    """A column of the sample sheet that only this pipeline knows. Rules read it as {meta.NAME}."""

    model_config = ConfigDict(extra="forbid")

    description: str
    required: bool = False
    choices: list[str] = Field(default_factory=list)
    default: str = "-"
    names_sample: bool = False  # the value must be another sample of the same sheet, for example a control
    # Columns of the sample that is named, and the values it must have there
    names_only: dict[str, list[str]] = Field(default_factory=dict)
    # Other columns, and the values there with which this one must stay empty or at its default
    not_with: dict[str, list[str]] = Field(default_factory=dict)
    # Other columns, and the values there with which this one must be filled
    needed_with: dict[str, list[str]] = Field(default_factory=dict)
    # Yes-or-no settings, and the values in `needed_with` with which each of them allows it to be empty all the same
    needed_unless: dict[str, list[str]] = Field(default_factory=dict)


class Pipeline(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    title: str
    inputs: set[Literal["paired", "single", "alignment", "signal"]] = Field(min_length=1)
    one_layout: bool = False  # a sample must have only pairs or only single reads
    reuse_alignment: bool = False
    # Columns, and the values there with which samples may have a file in common: a control can be in several pools
    shared_files: dict[str, list[str]] = Field(default_factory=dict)
    needs: set[Literal["annotation"]] = Field(default_factory=set)
    indexes: list[str] = Field(default_factory=list)
    modules: list[str] = Field(default_factory=list)
    containers: dict[str, Container]
    columns: dict[str, Column] = Field(default_factory=dict)

    @property
    def folder(self) -> Path:
        return PIPELINES_DIR / self.name

    @property
    def rule_files(self) -> list[Path]:
        shared = [MODULES_DIR / f"{module}.oxoflow" for module in self.modules]
        return [*shared, self.folder / "workflow.oxoflow"]


def known_pipelines() -> list[str]:
    return sorted(p.parent.name for p in PIPELINES_DIR.glob("*/pipeline.toml"))


def load_pipeline(name: str) -> Pipeline:
    path = PIPELINES_DIR / name / "pipeline.toml"
    if not path.is_file():
        raise FileNotFoundError(f"No pipeline {name!r}. Known: {', '.join(known_pipelines())}")
    return Pipeline.model_validate(tomllib.loads(path.read_text()))


def default_settings(files: list[Path]) -> dict[str, Setting]:
    """The [config] tables of the rule files: every setting a user may change."""
    settings: dict[str, Setting] = {}
    for file in files:
        for key, value in tomllib.loads(file.read_text()).get("config", {}).items():
            if key in settings:
                raise ValueError(f"{file.name}: setting {key} is already defined by another module")
            settings[key] = value
    return settings


def change_settings(defaults: dict[str, Setting], changes: dict[str, str]) -> dict[str, Setting]:
    """Apply NAME=VALUE changes, keeping the type of each default."""
    settings = dict(defaults)
    for key, text in changes.items():
        if key not in defaults:
            raise ValueError(f"no setting {key!r}. Known: {', '.join(sorted(defaults)) or 'none'}")
        default = defaults[key]
        try:
            if isinstance(default, bool):
                settings[key] = {"true": True, "false": False}[text.lower()]
            elif isinstance(default, list):
                settings[key] = [part for part in text.split(",") if part]
            else:
                settings[key] = type(default)(text)
        except (KeyError, ValueError) as error:
            raise ValueError(f"{key}={text}: expected a value like {default!r}") from error
    return settings
