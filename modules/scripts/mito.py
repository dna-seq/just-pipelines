"""Handle the circular mitochondrial genome.

A linear reference cuts the circle at position 1, so reads across the cut align badly. We align to
two copies: the plain one, and one rotated by half its length. Each position is then called from the
copy where it lies far from the cut:

    plain copy    |--- quarter ---|========= called here =========|--- quarter ---|
    rotated copy  |--- quarter ---|== rest of the circle called ==|--- quarter ---|

This needs no knowledge of the species: only the sequence.
"""

import argparse
import gzip
from pathlib import Path

from fasta import fetch_contig, write_record


def shift_of(length: int) -> int:
    return length // 2


def plain_region(length: int) -> tuple[int, int]:
    """1-based inclusive interval called on the plain copy."""
    quarter = length // 4
    return quarter + 1, length - quarter


def to_original(position: int, length: int) -> int:
    """Convert a 1-based position on the rotated copy to the original."""
    return (position - 1 + shift_of(length)) % length + 1


def to_rotated(position: int, length: int) -> int:
    return (position - 1 - shift_of(length)) % length + 1


def rotated_region(length: int) -> tuple[int, int]:
    """1-based inclusive interval called on the rotated copy, in its own coordinates."""
    start, end = plain_region(length)
    return to_rotated(end + 1, length), to_rotated(start - 1, length)


def prepare(fasta: Path, contig: str, outdir: Path) -> None:
    sequence = fetch_contig(fasta, contig)
    length, shift = len(sequence), shift_of(len(sequence))
    outdir.mkdir(parents=True, exist_ok=True)
    for name, copy, (start, end) in (
        ("plain", sequence, plain_region(length)),
        ("rotated", sequence[shift:] + sequence[:shift], rotated_region(length)),
    ):
        with (outdir / f"{name}.fa").open("w") as stream:
            write_record(stream, contig, copy)
        (outdir / f"{name}.region").write_text(f"{contig}:{start}-{end}\n")


def merge(plain: Path, rotated: Path, output: Path) -> None:
    """Join the calls of both copies in the coordinates of the plain one."""
    header: list[str] = []
    records: dict[tuple[int, str, str], str] = {}
    length = 0
    with gzip.open(plain, "rt") as stream:
        for line in stream:
            if line.startswith("##contig"):
                length = int(line.split("length=")[1].split(",")[0].rstrip(">\n"))
            if line.startswith("#"):
                header.append(line)
    start, end = plain_region(length)
    across_cut = 0
    for path, is_rotated in ((plain, False), (rotated, True)):
        with gzip.open(path, "rt") as stream:
            for line in stream:
                if line.startswith("#"):
                    continue
                fields = line.split("\t")
                position = int(fields[1])
                if is_rotated:
                    position = to_original(position, length)
                if (start <= position <= end) is is_rotated:
                    continue  # belongs to the other copy
                if position + len(fields[3]) - 1 > length:
                    across_cut += 1  # a VCF cannot describe a deletion that runs over the last base
                    continue
                fields[1] = str(position)
                records[position, fields[3], fields[4]] = "\t".join(fields)
    with output.open("w") as out:
        out.writelines(header)
        out.writelines(records[key] for key in sorted(records))
    if across_cut:
        print(f"Left out {across_cut} deletion(s) that run over the last base of the mitochondrial genome")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser(
        "prepare", help="write both copies of the sequence and the region to call on each"
    )
    p.add_argument("fasta", type=Path)
    p.add_argument("contig")
    p.add_argument("outdir", type=Path)
    m = commands.add_parser("merge", help="join the calls of both copies")
    m.add_argument("plain", type=Path)
    m.add_argument("rotated", type=Path)
    m.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args.fasta, args.contig, args.outdir)
    else:
        merge(args.plain, args.rotated, args.output)


if __name__ == "__main__":
    main()
