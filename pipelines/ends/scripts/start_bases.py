"""Warn when most reads still begin with the same bases: a linker or a barcode that should have been cut.

start_bases.py COLUMN CUT CAP RANDOM NUMBERS_TSV [ADAPTER] < READS

READS are the first reads of a file as FASTQ, before anything was cut. CUT is how many bases the sample sheet cuts from
their start, the random barcode included, COLUMN the column that cuts them, trim1 or trim2, and what it cuts now, as
trim1=0. CAP is yes for an assay whose reads can begin with an extra G from the cap.
RANDOM is how many random bases (UMI) the sheet expects at the very start. If many reads have the same ones, they are not random.
ADAPTER is what the read runs into behind its fragment, or - if that is not known. If it begins within the
random bases, the read has neither a fragment nor all random bases. It is removed later, so it does not count here.

A place in the read counts as fixed if FIXED of the reads have the same base there. RNAs start at many places, so their reads
have at most one such place, the G of the cap. A linker has several, also if the barcode before it differs between reads.
"""

import sys
from collections import Counter
from collections.abc import Iterable
from itertools import islice
from pathlib import Path

LOOK_AT = 200_000  # reads
ENOUGH = 1_000  # reads; fewer do not tell
WINDOW = 25  # bases after those that are cut
FIXED = 0.8  # share of the reads with the same base
FEWEST = 3  # fixed places in a row that make a linker
LESS = 0.02  # by which the share of a G of the cap is below that of the G before it
NOT_RANDOM = 0.25  # share of the reads with the same "random" bases; how it was chosen: README, "The warning"
OF_ADAPTER = 10  # first bases of the adapter that tell a read without a fragment
SAME_RNA = 20  # with so many the reads are pieces of one RNA


def left_over(reads: Iterable[bytes], cut: int, cap: bool) -> tuple[str, int, float]:
    """The bases of the library that are left, `.` where they differ, how many there are, and the lowest share of the reads
    with one of them; or nothing."""
    places = [Counter[int]() for _ in range(WINDOW)]
    number = 0
    for read in reads:
        number += 1
        for place, base in zip(places, read[cut : cut + WINDOW], strict=False):
            place[base] += 1
    if number < ENOUGH:
        return "", 0, 0.0
    best = [(place.most_common(1) or [(0, 0)])[0] for place in places]
    fixed = {at: count / number for at, (_, count) in enumerate(best) if count >= FIXED * number}
    # Lone fixed places are chance, as in a library with few RNAs: a linker has some in a row, and ends with two at least.
    rows = [at for at in fixed if all(at + more in fixed for more in range(FEWEST))]
    if not rows or len(fixed) >= SAME_RNA:
        return "", 0, 0.0
    end = max(at for at in fixed if at - 1 in fixed)
    # A last G after another one that more reads have is that of the cap. It stays, for count_ends.py takes it off.
    if cap and best[end][0] == best[end - 1][0] == ord("G") and fixed[end] < fixed[end - 1] - LESS:
        end -= 1
    fixed = {at: share for at, share in fixed.items() if at <= end}
    text = "".join(chr(best[at][0]) if at in fixed else "." for at in range(end + 1))
    return text, end + 1, min(fixed.values())


def most_frequent(reads: Iterable[bytes], size: int, adapter: str = "-") -> tuple[str, float]:
    """The most frequent first bases and the share of the reads that have them, or nothing if there are too few reads."""
    empty = adapter[:OF_ADAPTER].encode()
    if len(empty) == OF_ADAPTER:  # often one base is before it, so look at each place of the random bases
        reads = (read for read in reads if empty not in read[: size - 1 + OF_ADAPTER])
    seen = Counter(read[:size] for read in reads)
    if not size or seen.total() < ENOUGH:
        return "", 0.0
    bases, number = seen.most_common(1)[0]
    return bases.decode(), number / seen.total()


def main() -> None:
    column, _, now = sys.argv[1].partition("=")
    reads = [line.rstrip(b"\n") for line in islice(sys.stdin.buffer, 1, 4 * LOOK_AT, 4)]
    text, size, share = left_over(reads, int(sys.argv[2]), sys.argv[3] == "yes")
    if text:
        print(
            f"WARNING: at least {share:.0%} of the reads go on with {text} after the bases that are cut (`.`: the base differs). "
            f"This looks like a linker, not like RNA, and puts the starts {size} bases off or loses the reads. "
            f"Look at the reads. If it is a linker, set the column {column} to {int(now) + size}"
        )
    bases, same = most_frequent(reads, int(sys.argv[4]), *sys.argv[6:7])
    if same > NOT_RANDOM:
        print(
            f"WARNING: {same:.0%} of the reads begin with {bases}, where the column umi expects random bases. Different molecules then "
            "look like copies of one and are lost. Look at the reads: this can be a fixed barcode, or two kinds of libraries in one file"
        )
    Path(sys.argv[5]).write_text(f"{column}\t{text or '-'}\t{size}\t{f'{same:.4f}' if bases else 'NA'}\n")


if __name__ == "__main__":
    main()
