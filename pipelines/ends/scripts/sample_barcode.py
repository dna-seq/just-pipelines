"""Find the barcode of the sample at the end of single eCLIP reads and cut it off. FASTQ in and out.

sample_barcode.py NUMBERS_TSV < READS > READS

In the single-end protocol the adapter that is joined to the RNA can hold a barcode of the sample. A short fragment then
reads: RNA, two random bases, eight bases of the barcode, and the usual adapter. The maker of the protocol lists eight such
barcodes, all of this form, and one adapter without any, which most size-matched inputs have:
https://github.com/YeoLab/eclip/blob/c0fffc4979a92371dc0667a03e3d957bf7f77600/bin/generate_adaptertrim_fasta.ipynb

The barcode is not looked up in that list but found from the first reads: the same eight bases stand before many of the
adapters. If there are none, all reads go through as they are.
"""

import sys
from collections import Counter
from collections.abc import Iterable, Iterator
from itertools import batched, chain, islice
from pathlib import Path

ADAPTER = b"AGATCGGAAG"  # its first bases; what follows can be broken off, when a second adapter was joined
RANDOM, SIZE = 2, 8  # bases before the barcode, and of the barcode
SHORTEST = 18
LOOK_AT = 200_000  # reads
ENOUGH = 200  # adapters among them
# Share of the adapters with the same eight bases before them. In the first 200,000 reads of all 108 single-end eCLIP files
# of ENCODE it is 38 to 94 % in the 42 with a barcode, at most 11 % in the others.
DOMINANT = 0.2
# With the same two bases before the barcode, which are random, it is a piece of a frequent RNA.
# In the same files one pair of bases has at most 16 % with a barcode, at least 71 % without.
SAME_RNA = 0.5
PIECE = 6  # bases that have to be right for a barcode with errors to be found
WRONG = {18: 2, 12: 1}  # bases of barcode and adapter that may differ, if so many of them are in the read
SURE = 10  # bases of barcode and adapter that are enough anywhere, as what follows can be broken off
FEWEST = 5  # bases of the barcode at the end of a read; fewer are there by chance too often
REST = 3  # bases of the barcode before an adapter that has lost its own first ones

Read = tuple[bytes, ...]


def find_barcode(reads: Iterable[Read]) -> tuple[bytes, int, float]:
    """The barcode or nothing, how many adapters were seen, and the share of the most frequent bases before them."""
    before: Counter[bytes] = Counter()
    for _, bases, _, _ in reads:
        if (at := bases.find(ADAPTER)) >= RANDOM + SIZE:
            before[bases[at - SIZE - RANDOM : at]] += 1
    barcodes: Counter[bytes] = Counter()
    for bases, number in before.items():
        barcodes[bases[RANDOM:]] += number
    if not barcodes:
        return b"", 0, 0.0
    (barcode, number), seen = barcodes.most_common(1)[0], barcodes.total()
    most = max(count for bases, count in before.items() if bases[RANDOM:] == barcode)
    good = seen >= ENOUGH and number > DOMINANT * seen and most <= SAME_RNA * number and b"N" not in barcode
    return barcode if good else b"", seen, number / seen


class Cutter:
    def __init__(self, barcode: bytes) -> None:
        self.whole = barcode + ADAPTER
        self.pieces = [(at, self.whole[at : at + PIECE]) for at in range(0, len(self.whole), PIECE)]
        self.sure = self.whole[:SURE]
        # The longest first.
        self.ends = tuple(self.whole[:size] for size in range(len(self.whole) - 1, FEWEST - 1, -1))
        self.rests = tuple(barcode[at:] for at in range(1, SIZE - REST + 1))

    def with_errors(self, bases: bytes) -> int:
        """Where the first barcode with the adapter behind it begins, or -1. The end of the read can cut it short."""
        found = []
        for offset, piece in self.pieces:
            at = bases.find(piece)
            while at >= 0:
                there = bases[max(at - offset, 0) : at - offset + len(self.whole)]
                allowed = next((wrong for size, wrong in WRONG.items() if len(there) >= size), -1)
                if at >= offset and sum(a != b for a, b in zip(there, self.whole, strict=False)) <= allowed:
                    found.append(at - offset)
                    break
                at = bases.find(piece, at + 1)
        return min(found, default=-1)

    def once(self, bases: bytes) -> int:
        """How many bases of the read come before the first adapter, its random bases and its barcode, or all."""
        ends = []
        if (at := self.with_errors(bases)) >= 0:
            ends.append(at - RANDOM)
        if (at := bases.find(self.sure)) >= 0:
            ends.append(at - RANDOM)
        if (at := bases.find(ADAPTER)) >= 0:
            rest = next((rest for rest in self.rests if bases.endswith(rest, 0, at)), b"")
            ends.append(at - len(rest))
        if not ends and bases.endswith(self.ends):
            ends.append(len(bases) - RANDOM - len(next(end for end in self.ends if bases.endswith(end))))
        return max(min(ends, default=len(bases)), 0)

    def end(self, bases: bytes) -> int:
        """Often a second adapter was joined to the first one after that had lost its end, anywhere. What is then left of
        the first one is at the end of the read once the second one is cut."""
        end = len(bases)
        while (shorter := self.once(bases[:end])) < end:
            end = shorter
        return end


def trimmed(reads: Iterable[Read], barcode: bytes, numbers: Counter[str]) -> Iterator[bytes]:
    cutter = Cutter(barcode)
    for name, bases, plus, quality in reads:
        bases = bases.rstrip(b"\n")
        end = cutter.end(bases)
        numbers["reads"] += 1
        if end < len(bases):
            numbers["cut"] += 1
            if end < SHORTEST:
                numbers["too short"] += 1
                continue
        yield b"%b%b\n%b%b\n" % (name, bases[:end], plus, quality[:end])


def main() -> None:
    reads = batched(sys.stdin.buffer, 4, strict=True)
    first = list(islice(reads, LOOK_AT))
    barcode, seen, share = find_barcode(first)
    numbers: Counter[str] = Counter({"reads": 0, "cut": 0, "too short": 0})
    text = f"the most frequent 8 bases before {seen} adapters have {share:.1%} of them"
    if barcode:
        print(f"barcode of the sample {barcode.decode()}: {text}", file=sys.stderr)
        sys.stdout.buffer.writelines(trimmed(chain(first, reads), barcode, numbers))
        print(
            "barcode cut:", ", ".join(f"{value} {name}" for name, value in numbers.items()), file=sys.stderr
        )
    else:
        print(f"no barcode of the sample found, reads stay as they are: {text}", file=sys.stderr)
        for read in chain(first, reads):
            numbers["reads"] += 1
            sys.stdout.buffer.writelines(read)
    rows = {"barcode": barcode.decode() or "-", **numbers}
    Path(sys.argv[1]).write_text("".join(f"{name}\t{value}\n" for name, value in rows.items()))


if __name__ == "__main__":
    main()
