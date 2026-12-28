"""Count at every base how many RNAs start there, or were crosslinked there, from alignments in the order of the genome.

samtools view FILE | count_ends.py SAMPLE REFERENCE_FA OUTDIR [--cap-g] [--crosslink] [--umi] [--max-clip 3]

Reads SAM lines without a header: only the read that begins at the 5' end of the RNA, so its strand is that of the RNA.
Writes OUTDIR/SAMPLE.{unique,multi}.{plus,minus}.bw.tsv, the lines of a bedGraph, and OUTDIR/SAMPLE.counts.tsv.

The start is the first base of the read, also if the aligner left it out (soft clip) because it differs from the genome.
More than MAX_CLIP such bases mean that nobody knows where the RNA began: the read is not counted. But if all of them but one
are those of the genome, the RNA began there. The aligner leaves out nine bases for one variant of the person among them.

--cap-g  Reverse transcription adds a G opposite the cap. If the first base of the read is a G and the genome has
         another base there, the RNA starts one base later. If the genome has a G there as well, nothing can be seen,
         and the start stays.
--crosslink  Reverse transcription stopped at the base that is bound to the protein, so the read begins one base
         after it. Count that base: the one just before the start, in the direction of the RNA.
--umi    The read name holds a random barcode: its last part after ":" (fasterp), its first part before ":" (the
         eCLIP files of ENCODE), or its last part after "_" (umi_tools). If both reads of a pair had one, fasterp
         writes them as ":ACGTAC_TTGACA", and both together are the barcode. Reads with the same one, the same
         start and the same end of the fragment are copies and count once.
"""

import argparse
import re
import sys
from collections import Counter
from collections.abc import Iterable, Iterator
from pathlib import Path

CIGAR = re.compile(r"(\d+)([MIDNSHP=X])")
# In this order, because fasterp adds its part to names that may have one at the front already, and because the two
# parts from both reads of a pair would otherwise be taken for a name of umi_tools, which has only the second one.
BARCODES = [
    re.compile(pattern) for pattern in (r":([ACGTN]+(?:_[ACGTN]+)?)$", r"_([ACGTN]+)$", r"^([ACGTN]+):")
]
TRACKS = [f"{place}.{strand}" for place in ("unique", "multi") for strand in ("plus", "minus")]
SECONDARY, MATE_REVERSE, REVERSE, PAIRED = 0x100, 0x20, 0x10, 0x1


class Genome:
    """One contig in memory at a time, found with the index of samtools."""

    def __init__(self, path: Path) -> None:
        self.file = path.open("rb")
        lines = (line.split("\t") for line in Path(f"{path}.fai").read_text().splitlines())
        self.index = {name: tuple(map(int, numbers)) for name, *numbers in lines}

    def contig(self, name: str) -> bytes:
        size, start, bases, width = self.index[name]
        self.file.seek(start)
        text = self.file.read(size + (size // bases + 1) * (width - bases))
        return text.replace(b"\n", b"").replace(b"\r", b"")[:size].upper()


def first_base(position: int, cigar: str, reverse: bool) -> tuple[int, int]:
    """0-based place of the first base of the read on the genome, clipped or not, and how many bases are clipped."""
    parts = CIGAR.findall(cigar)
    if not reverse:
        clipped = int(parts[0][0]) if parts[0][1] == "S" else 0
        return position - 1 - clipped, clipped
    clipped = int(parts[-1][0]) if parts[-1][1] == "S" else 0
    covered = sum(int(size) for size, kind in parts if kind in "MDN=X")
    return position - 1 + covered - 1 + clipped, clipped


def fits(bases: str, sequence: bytes, at: int, clipped: int, reverse: bool) -> bool:
    """Whether the clipped bases of a read that begins at `at` are those of the genome, with one exception at most."""
    start = at - clipped + 1 if reverse else at
    read = bases[-clipped:] if reverse else bases[:clipped]
    there = sequence[max(start, 0) : start + clipped]
    if not len(read) == len(there) == clipped:
        return False
    return sum(one != two for one, two in zip(read.encode(), there, strict=True)) <= 1


def other_end(flag: int, position: str, length: str, tags: list[str]) -> int | str:
    """What tells the other end of the fragment: the first base of the mate, clipped or not. The length alone would
    change if the aligner leaves out bases because of an error near an end, and the copy would count again."""
    if not flag & PAIRED:
        return ""
    cigar = next((tag[5:] for tag in tags if tag.startswith("MC:Z:")), "*")
    return length if cigar == "*" else first_base(int(position), cigar, bool(flag & MATE_REVERSE))[0]


def barcode(name: str) -> str:
    """The random barcode in the name of a read."""
    for pattern in BARCODES:
        if found := pattern.search(name):
            return found[1]
    sys.exit(f"there is no random barcode (UMI) in the read name {name}")


def count(
    lines: Iterable[str],
    genome: Genome,
    cap_g: bool,
    umi: bool,
    max_clip: int,
    numbers: Counter[str],
    crosslink: bool = False,
) -> Iterator[tuple[str, dict[str, Counter[int]]]]:
    """The starts of one contig after the other. `numbers` gets the sums, each read once."""
    contig, sequence = "", b""
    tracks: dict[str, Counter[int]] = {}
    seen: set[tuple] = set()
    for line in lines:
        name, flag_text, here, position, _, cigar, _, mate, length, bases, _, *tags = line.rstrip("\n").split(
            "\t"
        )
        if here != contig:
            if contig:
                yield contig, tracks
            contig, sequence, seen = here, genome.contig(here), set()
            tracks = {track: Counter() for track in TRACKS}
        flag = int(flag_text)
        reverse, once = bool(flag & REVERSE), not flag & SECONDARY
        at, clipped = first_base(int(position), cigar, reverse)
        numbers["reads"] += once
        known = clipped <= max_clip or fits(bases, sequence, at, clipped, reverse)
        if crosslink:
            at += 1 if reverse else -1
        if not known or not 0 <= at < len(sequence):
            numbers["unclear"] += once
            continue
        if cap_g and clipped:
            # A first base that fits is never clipped alone, so only clipped reads can have a G too many.
            read, wanted = (bases[-1], b"C") if reverse else (bases[0], b"G")
            if read == wanted.decode() and sequence[at : at + 1] != wanted:
                at += -1 if reverse else 1
                numbers["cap_g"] += once
        if umi:
            key = (at, reverse, other_end(flag, mate, length, tags), barcode(name))
            if key in seen:
                numbers["copies"] += once
                continue
            seen.add(key)
        hits = next(tag for tag in tags if tag.startswith("NH:i:"))
        place = "unique" if hits == "NH:i:1" else "multi"
        numbers["counted"] += once
        numbers[f"counted_{place}"] += once
        tracks[f"{place}.{'minus' if reverse else 'plus'}"][at] += 1
    if contig:
        yield contig, tracks


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("sample")
    parser.add_argument("reference", type=Path)
    parser.add_argument("outdir", type=Path)
    parser.add_argument("--cap-g", action="store_true")
    parser.add_argument("--crosslink", action="store_true")
    parser.add_argument("--umi", action="store_true")
    parser.add_argument("--max-clip", type=int, default=3)
    args = parser.parse_args()

    names = ("reads", "unclear", "cap_g", "copies", "counted", "counted_unique", "counted_multi")
    numbers = Counter(dict.fromkeys(names, 0))
    files = {track: (args.outdir / f"{args.sample}.{track}.bw.tsv").open("w") for track in TRACKS}
    genome = Genome(args.reference)
    found = count(sys.stdin, genome, args.cap_g, args.umi, args.max_clip, numbers, args.crosslink)
    for contig, tracks in found:
        for track, starts in tracks.items():
            files[track].writelines(f"{contig}\t{at}\t{at + 1}\t{starts[at]}\n" for at in sorted(starts))
    for file in files.values():
        file.close()
    lines = [f"{name}\t{number}\n" for name, number in numbers.items()]
    (args.outdir / f"{args.sample}.counts.tsv").write_text("".join(lines))


if __name__ == "__main__":
    main()
