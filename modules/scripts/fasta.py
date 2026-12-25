"""Minimal FASTA reading and writing shared by the workflow scripts (standard library only)."""

from collections.abc import Iterator
from pathlib import Path
from typing import TextIO


def read_fasta(stream: TextIO) -> Iterator[tuple[str, str]]:
    """Yield (name, sequence); the description after the name is dropped."""
    name: str | None = None
    parts: list[str] = []
    for line in stream:
        if line.startswith(">"):
            if name is not None:
                yield name, "".join(parts)
            name, parts = line[1:].split()[0], []
        else:
            parts.append(line.strip())
    if name is not None:
        yield name, "".join(parts)


def write_record(stream: TextIO, name: str, sequence: str, width: int = 60) -> None:
    stream.write(f">{name}\n")
    stream.writelines(sequence[start : start + width] + "\n" for start in range(0, len(sequence), width))


def fetch_contig(fasta: Path, contig: str) -> str:
    """Read one sequence through the .fai index."""
    for line in Path(f"{fasta}.fai").read_text().splitlines():
        name, length, offset, bases, width = line.split("\t")[:5]
        if name == contig:
            n, b, w = int(length), int(bases), int(width)
            with fasta.open("rb") as stream:
                stream.seek(int(offset))
                raw = stream.read(n + (n // b + 1) * (w - b))
            return raw.replace(b"\n", b"").replace(b"\r", b"")[:n].decode().upper()
    raise KeyError(f"{contig} is not in {fasta}")
