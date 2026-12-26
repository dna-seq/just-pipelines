"""Warn when most reads still begin with the same bases: a linker or a barcode that should have been cut.

start_bases.py COLUMN CUT CAP NUMBERS_TSV < READS

READS are the first reads of a file as FASTQ, before anything was cut. CUT is how many bases the sample sheet cuts from
their start, the random barcode included, COLUMN the column that cuts them, trim1 or trim2, and what it cuts now, as
trim1=0. CAP is yes for an assay whose reads can begin with an extra G from the cap.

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
FEWEST = 3  # fixed places that make a linker
LESS = 0.02  # by which the share of a G of the cap is below that of the linker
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
    if not FEWEST <= len(fixed) < SAME_RNA:
        return "", 0, 0.0
    end = max(fixed)
    # A last G that fewer reads have than all the others is that of the cap. It stays, for count_ends.py takes it off.
    others = min(share for at, share in fixed.items() if at != end)
    if cap and best[end][0] == ord("G") and len(fixed) > FEWEST and fixed[end] < others - LESS:
        del fixed[end]
        end = max(fixed)
    text = "".join(chr(best[at][0]) if at in fixed else "." for at in range(end + 1))
    return text, end + 1, min(fixed.values())


def main() -> None:
    column, _, now = sys.argv[1].partition("=")
    reads = (line.rstrip(b"\n") for line in islice(sys.stdin.buffer, 1, 4 * LOOK_AT, 4))
    text, size, share = left_over(reads, int(sys.argv[2]), sys.argv[3] == "yes")
    if text:
        print(
            f"WARNING: at least {share:.0%} of the reads go on with {text} after the bases that are cut (`.`: the base differs). "
            f"This looks like a linker, not like RNA, and puts the starts {size} bases off or loses the reads. "
            f"Look at the reads. If it is a linker, set the column {column} to {int(now) + size}"
        )
    Path(sys.argv[4]).write_text(f"{column}\t{text or '-'}\t{size}\n")


if __name__ == "__main__":
    main()
