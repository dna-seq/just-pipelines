"""Genome profiles: which sequences and genes to use, and what is special about the chromosomes."""

import tomllib
from pathlib import Path
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

REPO = Path(__file__).resolve().parents[2]
GENOMES_DIR = REPO / "genomes"


class Source(BaseModel):
    """One file that becomes part of the reference: a URL, or a path relative to the profile."""

    model_config = ConfigDict(extra="forbid")

    url: str
    md5: str | None = None
    only: list[str] = Field(default_factory=list)  # take only these sequences, by their names in the file
    rename: dict[str, str] = Field(default_factory=dict)
    length: int | None = None
    # Parts to replace by N: name in the reference, start and end as in a BED file.
    mask: list[tuple[str, int, int]] = Field(default_factory=list)
    decoy: bool = (
        False  # only takes reads that belong nowhere else, such as those of a virus; no variants are called
    )


class Genome(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    scientific_name: str
    assembly: str
    mito_contig: str
    x_contig: str | None = None
    y_contig: str | None = None
    autosome_pattern: str
    haploid_contigs: list[str] = Field(default_factory=list)
    par_bed: str | None = None
    mito_mask: list[int | tuple[int, int]] = Field(default_factory=list)  # positions, or [first, last]
    sources: list[Source] = Field(min_length=1)
    annotation: list[Source] = Field(default_factory=list)
    blacklist: list[Source] = Field(default_factory=list)

    @model_validator(mode="after")
    def _check_mask(self) -> Self:
        for entry in self.mito_mask:
            first, last = entry if isinstance(entry, tuple) else (entry, entry)
            if not 1 <= first <= last:
                raise ValueError(f"mito_mask: {entry} is not a position or [first, last], counted from 1")
        return self

    @property
    def mito_mask_positions(self) -> list[int]:
        """Every masked position, counted from 1."""
        ranges = [entry if isinstance(entry, tuple) else (entry, entry) for entry in self.mito_mask]
        return sorted({p for first, last in ranges for p in range(first, last + 1)})

    @property
    def local_folders(self) -> set[str]:
        """Folders of files that are not downloaded; containers must see them."""
        files = [s.url for s in (*self.sources, *self.annotation, *self.blacklist) if "://" not in s.url]
        return {str(Path(f).parent) for f in files}


def known_genomes() -> list[str]:
    return sorted(p.stem for p in GENOMES_DIR.glob("*.toml"))


def load_genome(name_or_path: str) -> tuple[Genome, Path]:
    """Load a profile by name (`human`) or by path to a TOML file. Returns the profile and its file."""
    path = Path(name_or_path) if name_or_path.endswith(".toml") else GENOMES_DIR / f"{name_or_path}.toml"
    if not path.is_file():
        raise FileNotFoundError(f"No genome profile {name_or_path!r}. Known: {', '.join(known_genomes())}")
    path = path.resolve()
    genome = Genome.model_validate(tomllib.loads(path.read_text()))
    for source in (*genome.sources, *genome.annotation, *genome.blacklist):
        if "://" not in source.url:
            source.url = str((path.parent / source.url).resolve())
    return genome, path
