"""Read the text header of a BAM or CRAM file without any external tool."""

import bz2
import gzip
import lzma
import struct
import zlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import BinaryIO


@dataclass(frozen=True)
class Sequence:
    name: str
    length: int
    md5: str | None


@dataclass(frozen=True)
class AlignmentHeader:
    """The parts of a SAM header that decide how a file is processed."""

    sequences: tuple[Sequence, ...]
    sort_order: str
    samples: frozenset[str]
    has_read_groups: bool
    file_format: str = field(default="bam")


def parse_sam_header(text: str, file_format: str = "sam") -> AlignmentHeader:
    sequences: list[Sequence] = []
    samples: set[str] = set()
    sort_order = "unknown"
    has_read_groups = False
    for line in text.splitlines():
        kind, *fields = line.rstrip("\0").split("\t")
        tags = dict(f.split(":", 1) for f in fields if ":" in f)
        if kind == "@HD":
            sort_order = tags.get("SO", "unknown")
        elif kind == "@SQ":
            md5 = tags.get("M5")
            sequences.append(Sequence(tags["SN"], int(tags["LN"]), md5.lower() if md5 else None))
        elif kind == "@RG":
            has_read_groups = True
            if "SM" in tags:
                samples.add(tags["SM"])
    return AlignmentHeader(tuple(sequences), sort_order, frozenset(samples), has_read_groups, file_format)


def _exactly(stream: BinaryIO, size: int) -> bytes:
    data = stream.read(size)
    if len(data) != size:
        raise ValueError("The file ends inside its header")
    return data


def _itf8(stream: BinaryIO) -> int:
    """CRAM's variable-length 32-bit integer."""
    first = _exactly(stream, 1)[0]
    if first < 0x80:
        return first
    if first < 0xC0:
        return (first & 0x3F) << 8 | _exactly(stream, 1)[0]
    if first < 0xE0:
        return (first & 0x1F) << 16 | int.from_bytes(_exactly(stream, 2))
    if first < 0xF0:
        return (first & 0x0F) << 24 | int.from_bytes(_exactly(stream, 3))
    rest = _exactly(stream, 4)
    return (first & 0x0F) << 28 | rest[0] << 20 | rest[1] << 12 | rest[2] << 4 | rest[3] & 0x0F


def _skip_ltf8(stream: BinaryIO) -> None:
    """Skip CRAM's variable-length 64-bit integer. Leading one bits give the number of extra bytes."""
    first = _exactly(stream, 1)[0]
    extra = 0
    while extra < 8 and first & (0x80 >> extra):
        extra += 1
    _exactly(stream, extra)


def _read_bam_text(path: Path) -> str:
    with gzip.open(path, "rb") as stream:
        if stream.read(4) != b"BAM\1":
            raise ValueError(f"{path} is not a BAM file")
        (size,) = struct.unpack("<i", _exactly(stream, 4))
        return _exactly(stream, size).decode()


def _read_cram_text(path: Path) -> str:
    with path.open("rb") as stream:
        magic = _exactly(stream, 26)
        if magic[4] != 3:
            raise ValueError(f"{path} is CRAM version {magic[4]}.{magic[5]}; only CRAM 3 is supported")
        _exactly(stream, 4)  # container length
        for _ in range(4):  # reference, start, span, number of records
            _itf8(stream)
        _skip_ltf8(stream)  # record counter
        _skip_ltf8(stream)  # number of bases
        _itf8(stream)  # number of blocks
        for _ in range(_itf8(stream)):  # landmarks
            _itf8(stream)
        _exactly(stream, 4)  # checksum
        method = _exactly(stream, 1)[0]
        _exactly(stream, 1)  # content type
        _itf8(stream)  # content id
        compressed_size = _itf8(stream)
        _itf8(stream)  # uncompressed size
        data = _exactly(stream, compressed_size)
    unpack = {0: bytes, 1: lambda d: zlib.decompress(d, 47), 2: bz2.decompress, 3: lzma.decompress}
    if method not in unpack:
        raise ValueError(f"{path}: the CRAM header uses compression method {method}, which is not supported")
    block = unpack[method](data)
    (size,) = struct.unpack("<i", block[:4])
    return block[4 : 4 + size].decode()


def read_header(path: Path) -> AlignmentHeader:
    with path.open("rb") as stream:
        magic = stream.read(4)
    if magic == b"CRAM":
        return parse_sam_header(_read_cram_text(path), "cram")
    if magic[:2] == b"\x1f\x8b":
        return parse_sam_header(_read_bam_text(path), "bam")
    raise ValueError(f"{path} is neither BAM nor CRAM")
