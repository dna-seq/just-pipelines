"""Cut everything from the reads of a pair that lies outside of the RNA between them. Interleaved FASTQ in and out.

pair_ends.py < PAIRS > PAIRS

In a short fragment each read goes through the whole RNA and on into what was joined to its other end. fasterp, as fastp,
finds this where the two reads overlap, but only if read 2 is not much shorter than read 1. In eCLIP it often is, because
its random barcode was cut off: then read 1 keeps the random barcode at its end, sticks out behind the start of read 2,
and the aligner refuses the pair. Here the first bases of each read are looked for in the other one, which ends there.

Read 1 can also begin with the end of an adapter that was joined twice. It is cut off, as in the pipeline of ENCODE.
With PAIR_LINKERS=eclip in the environment, the linker of the paired eCLIP protocol behind it is cut off as well.
Pairs with fewer than 18 bases left in one of the reads are left out.

Two adapters can be joined with no RNA between them and with only a part of the random bases. The cut of the random bases then
takes the first bases of the adapter, and fasterp does not find the rest. EMPTY_PAIR in the environment has what tells
such pairs: ADAPTER1 RANDOM1 ADAPTER2 RANDOM2, the adapters and how many random bases were cut from each read. A pair is left
out if both reads begin within their adapter.
"""

import os
import re
import sys
from collections.abc import Iterable, Iterator
from itertools import batched

SEED = 12  # bases that have to be the same in both reads; a second try with the next 12 in case of an error
SHORTEST = 18
ADAPTER, NEAR_START = b"CTTCCGATCT", 40
# https://github.com/YeoLab/eclip/blob/c0fffc4979a92371dc0667a03e3d957bf7f77600/example/inputs/yeolabbarcodes_20170101.fasta
# as read 1 reads them; a dot is a random base. ENCODE cut them off once, but many were joined twice.
LINKERS = [
    *(b"AAGCAAT", b"GGCTTGT", b"ACAAGTT", b"TGGTCCT"),  # A01, B06, C01, D8f
    *(b"ATGACC....T", b"TCCTGT....T", b"CAGCTT....T", b"GGATAC....T"),  # A03, G07, A04, F05
    *(b".....CCTATAT", b".....TGCTATT", b".....TATACTT", b".....ATCTTCT"),  # X1A, X1B, X2A, X2B
]
# Before the linker: all of the adapter, as many of its last bases as are left, or nothing.
BEFORE = [b".{0,30}?" + ADAPTER, *(ADAPTER[left:] for left in range(1, len(ADAPTER))), b""]
LINKED = re.compile(b"(?:" + b"|".join(BEFORE) + b")(?:" + b"|".join(LINKERS) + b")")
OF_ADAPTER = 10  # bases of it that have to be there
COMPLEMENT = bytes.maketrans(b"ACGTN", b"TGCAN")


def end_of_insert(read: bytes, mate: bytes) -> int:
    """How many bases of `read` lie before the start of `mate`, or all if the start is not in it."""
    for skip in (0, SEED):
        seed = mate[skip : skip + SEED].translate(COMPLEMENT)[::-1]
        # The last place: in a repeat, rather too little is cut than too much.
        if len(seed) == SEED and (at := read.rfind(seed)) >= 0:
            return at + SEED + skip
    return len(read)


def trim(read1: bytes, read2: bytes, linkers: bool = False) -> tuple[int, int, int]:
    """Where read 1 begins, where it ends, and where read 2 ends."""
    found = read1.find(ADAPTER, 0, NEAR_START)
    start = found + len(ADAPTER) if found >= 0 else 0
    if linkers and (linked := LINKED.match(read1)):
        start = max(start, linked.end())
    end1, end2 = end_of_insert(read1[start:], read2), end_of_insert(read2, read1[start:])
    return start, min(start + end1, len(read1)), min(end2, len(read2))


def rests(adapter: str, random: int) -> tuple[bytes, ...]:
    """How a read can begin if its adapter lost some of its first bases with the random ones."""
    parts = (adapter[lost : lost + OF_ADAPTER].encode() for lost in range(1, random + 1))
    return tuple(part for part in parts if len(part) == OF_ADAPTER)


def trimmed(
    lines: Iterable[bytes],
    numbers: dict[str, int],
    linkers: bool = False,
    empty: tuple[tuple[bytes, ...], tuple[bytes, ...]] = ((), ()),
) -> Iterator[bytes]:
    for pair in batched(lines, 8, strict=True):
        name1, read1, plus1, quality1, name2, read2, plus2, quality2 = (line.rstrip(b"\n") for line in pair)
        start, end1, end2 = trim(read1, read2, linkers)
        numbers["pairs"] += 1
        if read1.startswith(empty[0]) and read2.startswith(empty[1]):
            numbers["without RNA"] += 1
            continue
        if min(end1 - start, end2) < SHORTEST:
            numbers["too short"] += 1
            continue
        numbers["cut"] += start > 0 or end1 < len(read1) or end2 < len(read2)
        yield b"\n".join((name1, read1[start:end1], plus1, quality1[start:end1]))
        yield b"\n".join((b"", name2, read2[:end2], plus2, quality2[:end2], b""))


def main() -> None:
    numbers = {"pairs": 0, "cut": 0, "too short": 0, "without RNA": 0}
    adapter1, random1, adapter2, random2 = os.environ.get("EMPTY_PAIR", "- 0 - 0").split()
    empty = rests(adapter1, int(random1)), rests(adapter2, int(random2))
    sys.stdout.buffer.writelines(
        trimmed(sys.stdin.buffer, numbers, os.environ.get("PAIR_LINKERS") == "eclip", empty)
    )
    print("ends of pairs:", ", ".join(f"{value} {name}" for name, value in numbers.items()), file=sys.stderr)


if __name__ == "__main__":
    main()
