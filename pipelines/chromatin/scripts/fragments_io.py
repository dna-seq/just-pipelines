"""Read the fragment files of scripts/fragments.sh, and count them in regions (needs numpy and pandas)."""

from pathlib import Path
from typing import NamedTuple

import numpy as np
import pandas as pd


class Fragments(NamedTuple):
    """Fragments of one contig, sorted by start. `strand` is 0 for pairs, 1 and -1 for single reads."""

    start: np.ndarray
    end: np.ndarray
    copies: np.ndarray
    strand: np.ndarray


def read_table(path: Path, columns: dict[int, str], types: dict[str, str]) -> pd.DataFrame:
    try:
        return pd.read_csv(
            path, sep="\t", header=None, usecols=list(columns), names=list(columns.values()), dtype=types
        )
    except pd.errors.EmptyDataError:
        return pd.DataFrame({name: pd.Series(dtype=types.get(name, "object")) for name in columns.values()})


def read_fragments(path: Path) -> dict[str, Fragments]:
    columns = {0: "contig", 1: "start", 2: "end", 4: "copies", 5: "strand"}
    types = {"contig": "category", "start": "int32", "end": "int32", "copies": "int32", "strand": "category"}
    table = read_table(path, columns, types)
    signs = table["strand"].astype(str).map({"+": 1, "-": -1, ".": 0}).to_numpy(np.int8)
    codes = table["contig"].cat.codes.to_numpy() if len(table) else np.empty(0, np.int8)
    result = {}
    for code, contig in enumerate(table["contig"].cat.categories if len(table) else ()):
        here = codes == code
        parts = [table[name].to_numpy()[here] for name in ("start", "end", "copies")]
        result[str(contig)] = Fragments(*parts, signs[here])
    return result


def read_counts(path: Path) -> dict[str, int]:
    """The NAME<tab>NUMBER table that fragments.sh writes."""
    return {name: int(value) for name, value in (line.split("\t") for line in path.read_text().splitlines())}


def cuts(fragments: Fragments) -> np.ndarray:
    """Positions where the DNA was cut: both ends of a pair, the first base of a single read."""
    first, last = fragments.start, fragments.end - 1
    return np.concatenate([first[fragments.strand >= 0], last[fragments.strand <= 0]])


def extend(fragments: Fragments, length: int) -> tuple[np.ndarray, np.ndarray]:
    """Start and end of the DNA; single reads are made as long as the average fragment."""
    start = np.where(fragments.strand < 0, np.maximum(fragments.end - length, 0), fragments.start)
    end = np.where(fragments.strand > 0, fragments.start + length, fragments.end)
    return start, end


def count(
    fragments: Fragments, starts: np.ndarray, ends: np.ndarray, length: int, by_cut: bool
) -> tuple[np.ndarray, int]:
    """Fragments in each of these sorted regions that do not overlap each other, and in any of them.

    by_cut: a fragment counts if at least one of its ends lies in the region, and then once. A long
    fragment that only spans an open region says nothing about it. Otherwise any overlap counts.
    """
    if not by_cut:
        left, right = extend(fragments, length)
        first, behind = np.searchsorted(ends, left, "right"), np.searchsorted(starts, right, "left")
        hit = behind > first
        size = len(starts) + 1
        change = np.bincount(first[hit], minlength=size) - np.bincount(behind[hit], minlength=size)
        return np.cumsum(change)[:-1], int(hit.sum())
    regions = []
    for position, usable in (
        (fragments.start, fragments.strand >= 0),
        (fragments.end - 1, fragments.strand <= 0),
    ):
        region = np.searchsorted(ends, position, "right")
        inside = usable & (region < len(ends))
        inside[inside] = starts[region[inside]] <= position[inside]
        regions.append(np.where(inside, region, -1))
    left_region, right_region = regions
    right_region = np.where(left_region == right_region, -1, right_region)  # both ends: count it once
    both = np.concatenate([left_region, right_region])
    number = np.bincount(both[both >= 0], minlength=len(starts))
    return number, int(((left_region >= 0) | (right_region >= 0)).sum())
