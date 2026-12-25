#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = ["typer>=0.20"]
# ///
"""Restore the pairs of a FASTQ file in which an archive merged both mates and gave the reads new names.

The names no longer say which reads belong together, but their order may. Three layouts are tried:

    halves       all first mates, then all second mates in the same order
    interleaved  mate after mate
    blocks       halves again and again, for example one block per lane

Many archives keep /1 or /2 at the end of the name line. Then the blocks are read from there. Without these marks the
length of the blocks is looked for, assuming that all are equally long.

A layout is believed only if a sample of its pairs, aligned to the reference, lies as true mates do: on one chromosome,
facing each other, close together. Without --reference the file is only described. Without --out nothing is written.
See docs/restoring-pairs.md.
"""

import re
import subprocess
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from itertools import accumulate, cycle, islice
from pathlib import Path
from typing import IO, Annotated

import typer

REPO = Path(__file__).resolve().parent.parent
MARKS = (re.compile(rb"/([12])\s*$"), re.compile(rb"^\S+/([12])\s"), re.compile(rb"\s([12]):[YN]:"))
MOST_RUNS = 100_000  # more changes between first and second mates than this are not kept
MIN_MAPQ = 20
FEWEST_PAIRS = 100  # pairs with two sure alignments that a decision needs
SPAN = re.compile(r"(\d+)([MDN=X])")

Record = tuple[bytes, bytes, bytes, bytes]
Run = tuple[int, int]  # mate (0 or 1), number of reads in a row


@dataclass(frozen=True)
class Locus:
    contig: str
    start: int
    end: int
    reverse: bool


@dataclass(frozen=True)
class Layout:
    """Which reads are first and which are second mates. The order within each mate is that of the pairs."""

    name: str
    reads: int
    runs: list[Run] = field(default_factory=list)  # empty if interleaved
    first: int = 0  # mate of the first read, if interleaved

    def sides(self) -> Iterable[Run]:
        return self.runs or cycle([(self.first, 1), (1 - self.first, 1)])

    def pairs(self, ranks: Iterable[int]) -> list[tuple[int, int]]:
        """The places in the file of the first and the second mate of some pairs."""
        if not self.runs:
            return [(2 * k + self.first, 2 * k + 1 - self.first) for k in ranks]
        starts = [0, *accumulate(count for _, count in self.runs)]
        places: list[tuple[list[int], list[int]]] = []
        for mate in (0, 1):
            mine = [(starts[n], count) for n, (side, count) in enumerate(self.runs) if side == mate]
            places.append(([0, *accumulate(count for _, count in mine)], [start for start, _ in mine]))

        def place(mate: int, rank: int) -> int:
            before, begin = places[mate]
            run = bisect_right(before, rank) - 1
            return begin[run] + rank - before[run]

        return [(place(0, k), place(1, k)) for k in ranks]


@dataclass
class Description:
    reads: int
    lengths: set[int]
    runs: list[Run]  # by the marks /1 and /2; empty without marks or if there are too many
    marks: Counter[int]
    alternating: bool  # by the marks: 1, 2, 1, 2 or 2, 1, 2, 1
    first: int


@contextmanager
def lines_of(file: Path) -> Iterator[IO[bytes]]:
    """Lines of a FASTQ file, gzipped or not. A damaged file is an error if it was read to its end."""
    with file.open("rb") as raw:
        zipped = raw.read(2) == b"\x1f\x8b"
    if not zipped:
        with file.open("rb", buffering=1 << 20) as stream:
            yield stream
        return
    with subprocess.Popen(["gzip", "-dc", str(file)], stdout=subprocess.PIPE, bufsize=1 << 20) as process:
        assert process.stdout is not None
        yield process.stdout
        at_end = not process.stdout.read(1)
        if not at_end:
            process.kill()
        elif process.wait():
            raise ValueError(f"{file.name} is damaged or incomplete")


def records_of(lines: IO[bytes]) -> Iterator[Record]:
    return zip(lines, lines, lines, lines, strict=True)


def describe(file: Path) -> Description:
    """Read the whole file once: number of reads, and the mates by the marks /1 and /2."""
    with lines_of(file) as lines:
        some = list(islice(records_of(lines), 1000))
    if not some:
        raise ValueError(f"{file.name} holds no reads")
    if any(r[0][:1] != b"@" or r[2][:1] != b"+" or len(r[1]) != len(r[3]) for r in some):
        raise ValueError(f"{file.name} is not a FASTQ file with four lines per read")
    mark = next((m for m in MARKS if all(m.search(r[0]) for r in some)), None)
    lengths = {len(r[1].rstrip()) for r in some}

    runs: list[Run] = []
    marks: Counter[int] = Counter()
    changes = count = length = 0
    side = first = -1
    with lines_of(file) as lines:
        for number, line in enumerate(lines):
            count = number
            if number % 4 or mark is None:
                continue
            found = mark.search(line)
            if found is None:
                mark = None
                continue
            mate = found[1][0] - 49  # b"1" is 49
            if mate == side:
                length += 1
                continue
            if side < 0:
                first = mate
            else:
                marks[side] += length
                changes += 1
                if changes < MOST_RUNS:
                    runs.append((side, length))
            side, length = mate, 1
    count += 1
    if count % 4:
        raise ValueError(f"{file.name} ends inside a read")
    reads = count // 4
    if mark is None:
        return Description(reads, lengths, [], Counter(), False, 0)
    marks[side] += length
    runs.append((side, length))
    alternating = changes == reads - 1 and reads > 2
    return Description(reads, lengths, runs if changes < MOST_RUNS else [], marks, alternating, first)


def equal_blocks(reads: int, size: int) -> list[Run]:
    """Blocks of `size` first mates and `size` second mates; what is left at the end is one shorter block."""
    runs = [(mate, size) for _ in range(reads // (2 * size)) for mate in (0, 1)]
    rest = reads % (2 * size) // 2
    return runs + ([(0, rest), (1, rest)] if rest else [])


def candidates(what: Description) -> list[Layout]:
    """The layouts that the number of reads and the marks allow."""
    if len(what.marks) == 2:  # the marks tell the mates, only the order has to be tested
        if what.marks[0] != what.marks[1]:
            return []
        if what.alternating:
            return [Layout("interleaved", what.reads, first=what.first)]
        if not what.runs:
            return []
        return [Layout("halves" if len(what.runs) == 2 else "blocks", what.reads, what.runs)]
    if what.reads % 2:
        return []
    half = what.reads // 2
    return [Layout("halves", what.reads, [(0, half), (1, half)]), Layout("interleaved", what.reads)]


def pick(file: Path, places: Iterable[int]) -> dict[int, bytes]:
    """The bases of the reads at some places of the file."""
    found = {}
    with lines_of(file) as lines:
        records, at = records_of(lines), 0
        for place in sorted(set(places)):
            found[place] = next(islice(records, place - at, None))[1].rstrip()
            at = place + 1
    return found


def in_image(image: Path, *command: str, bind: Path | None = None) -> list[str]:
    return ["apptainer", "exec", *(["--bind", str(bind)] if bind else []), str(image), *command]


def bwa(image: Path, reference: Path, threads: int) -> Callable[[dict[int, bytes]], dict[int, Locus]]:
    """Align with bwa-mem3 from our image. Only sure alignments are returned."""

    def align(reads: dict[int, bytes]) -> dict[int, Locus]:
        text = b"".join(b">%d\n%s\n" % item for item in reads.items())
        tool = ["bwa-mem3", "mem", "-t", str(threads), str(reference), "-"]
        command = in_image(image, *tool, bind=reference.parent)
        done = subprocess.run(command, input=text, capture_output=True, check=False)
        if done.returncode:
            raise ValueError(f"bwa-mem3 failed:\n{done.stderr.decode()[-2000:]}")
        found = {}
        for line in done.stdout.decode().splitlines():
            if line.startswith("@"):
                continue
            name, flags, contig, start, quality, cigar = line.split("\t")[:6]
            if int(flags) & 0x904 or int(quality) < MIN_MAPQ:
                continue
            span = sum(int(size) for size, _ in SPAN.findall(cigar))
            found[int(name)] = Locus(contig, int(start), int(start) + span, bool(int(flags) & 16))
        return found

    return align


def proper(a: Locus, b: Locus, farthest: int) -> bool:
    """On one chromosome, facing each other, close together."""
    if a.contig != b.contig or a.reverse == b.reverse:
        return False
    forward, backward = (b, a) if a.reverse else (a, b)
    return forward.start <= backward.end and backward.end - forward.start <= farthest


def search_lag(loci: dict[int, Locus], anchors: int, farthest: int) -> tuple[int, int, int]:
    """How far behind the first reads do their mates lie? Returns that number of reads, its votes and those of the next best.

    Two reads can lie close together by chance, but then the distances in the file differ. True mates agree.
    """
    bins: dict[tuple[str, int], list[int]] = defaultdict(list)
    for place, locus in loci.items():
        if place < anchors:
            bins[locus.contig, locus.start // farthest].append(place)
    votes: Counter[int] = Counter()
    for place, locus in loci.items():
        here = locus.start // farthest
        for number in (here - 1, here, here + 1):
            for anchor in bins.get((locus.contig, number), []):
                if anchor < place and proper(loci[anchor], locus, farthest):
                    votes[place - anchor] += 1
    best = [*votes.most_common(2), (0, 0), (0, 0)]
    return best[0][0], best[0][1], best[1][1]


def write(file: Path, layout: Layout, out: Path, image: Path, threads: int) -> list[Path]:
    """Write both mates in one pass. Mates get the same name, which the tools need."""
    paths = [Path(f"{out}_{mate}.fastq.gz") for mate in (1, 2)]
    parts = [path.with_name(path.name + ".part") for path in paths]
    zipper = (
        in_image(image, "bgzip", "-c", "-@", str(max(1, threads // 2))) if image.is_file() else ["gzip", "-c"]
    )
    done = [0, 0]
    try:
        with lines_of(file) as lines, parts[0].open("wb") as one, parts[1].open("wb") as two:
            zippers = [subprocess.Popen(zipper, stdin=subprocess.PIPE, stdout=part) for part in (one, two)]
            records, prefix = records_of(lines), b""
            for mate, count in layout.sides():
                pipe, number = zippers[mate].stdin, done[mate]
                assert pipe is not None
                for name, bases, _, qualities in islice(records, count):
                    prefix = prefix or re.sub(rb"[./]\d+$", b"", name.split()[0])
                    number += 1
                    pipe.write(b"%s.%d\n%s+\n%s" % (prefix, number, bases, qualities))
                if number == done[mate]:
                    break  # interleaved: the end of the file
                done[mate] = number
            for process in zippers:
                process.communicate()
        if any(process.returncode for process in zippers):
            raise ValueError("compressing the output failed")
        if done[0] != done[1] or sum(done) != layout.reads:
            raise ValueError(f"wrote {done[0]} first and {done[1]} second mates of {layout.reads} reads")
        for part, path in zip(parts, paths):
            part.rename(path)
    finally:
        for part in parts:
            part.unlink(missing_ok=True)
    return paths


def restore(
    file: Path,
    align: Callable[[dict[int, bytes]], dict[int, Locus]] | None,
    pairs: int = 20_000,
    farthest: int = 1000,
    at_least: float = 0.95,
) -> Layout | None:
    """Describe the file, test the layouts, and return the one that holds."""
    what = describe(file)
    print(
        f"{what.reads:,} reads of {min(what.lengths)} to {max(what.lengths)} bases (seen in the first 1000)"
    )
    if len(what.marks) == 2:
        shown = ", ".join(f"{count:,} x /{mate + 1}" for mate, count in what.runs[:6])
        more = "the marks alternate" if what.alternating else shown + (", ..." if len(what.runs) > 6 else "")
        print(
            f"The names mark {what.marks[0]:,} first and {what.marks[1]:,} second mates: {more or 'no regular order'}"
        )
    else:
        print("The names do not tell first from second mates")
    layouts = candidates(what)
    if not layouts:
        print("Not all reads can have a mate in a regular order")
    if align is None:
        print("Possible layouts: " + (", ".join(layout.name for layout in layouts) or "none"))
        print("Not tested, because no reference was given")
        return None

    def holds(layout: Layout) -> bool:
        whole = layout.reads // 2
        some = min(pairs, whole)
        ranks = sorted({k * whole // some for k in range(some)})
        places = layout.pairs(ranks)
        loci = align(pick(file, (place for pair in places for place in pair)))
        sure = [(loci[a], loci[b]) for a, b in places if a in loci and b in loci]
        good = sum(proper(a, b, farthest) for a, b in sure)
        share = good / len(sure) if sure else 0.0
        print(
            f"{layout.name}: {share:.1%} are proper pairs ({good:,} of {len(sure):,} pairs with two sure alignments; "
            f"{len(places):,} pairs tried)"
        )
        return share >= at_least and len(sure) >= min(FEWEST_PAIRS, whole)

    for layout in layouts:
        if holds(layout):
            return layout

    # Where are the mates of the first reads? About 20 of them are met if the file is sampled often enough.
    anchors = min(20_000, max(1, what.reads // 20))
    step = max(1, anchors // 20)
    loci = align(pick(file, [*range(anchors), *range(anchors, what.reads, step)]))
    lag, votes, next_best = search_lag(loci, anchors, farthest)
    if votes < 5 or votes < 3 * next_best:
        print("The mates of the first reads were not found at one distance in the file")
        return None
    print(
        f"The mates of the first reads lie {lag:,} reads behind them ({votes} pairs agree, next best {next_best})"
    )
    if len(what.marks) == 2 or what.reads % 2:
        return None  # the marks have already told the blocks, or a read is left over
    if what.reads // lag > MOST_RUNS:
        print("Blocks so short are not supported")
        return None
    layout = Layout("blocks", what.reads, equal_blocks(what.reads, lag))
    print(f"Trying blocks of {lag:,} reads")
    return layout if holds(layout) else None


def main(
    file: Annotated[Path, typer.Argument(exists=True, dir_okay=False, help="FASTQ file with both mates")],
    reference: Annotated[
        Path | None, typer.Option(exists=True, help="ref.fa with the index of bwa-mem3 beside it")
    ] = None,
    out: Annotated[Path | None, typer.Option(help="write OUT_1.fastq.gz and OUT_2.fastq.gz")] = None,
    pairs: Annotated[int, typer.Option(min=100, help="pairs to align for each layout")] = 20_000,
    farthest: Annotated[int, typer.Option(help="longest distance over both mates, in bases")] = 1000,
    at_least: Annotated[
        float, typer.Option(min=0.5, max=1, help="share of proper pairs that is needed")
    ] = 0.95,
    threads: Annotated[int, typer.Option(min=1)] = 8,
    image: Annotated[Path, typer.Option(help="our image with bwa-mem3")] = REPO / "containers" / "tools.sif",
) -> None:
    sys.stdout.reconfigure(line_buffering=True)  # it runs for an hour, also in the background
    try:
        if out is not None and reference is None:
            raise ValueError("--out needs --reference: pairs are written only after a test")
        if reference is not None and not image.is_file():
            raise ValueError(f"{image} is missing; containers/README.md tells how to build it")
        for path in (Path(f"{out}_{mate}.fastq.gz") for mate in (1, 2) if out is not None):
            if path.exists():
                raise ValueError(f"{path} exists already")
        align = bwa(image.resolve(), reference.resolve(), threads) if reference else None
        layout = restore(file, align, pairs, farthest, at_least)
        if align is None:
            return
        if layout is None:
            raise ValueError("No layout holds. Nothing was written; use the file as single reads")
        print(f"The layout is: {layout.name}")
        if out is not None:
            print("Written: " + " and ".join(map(str, write(file, layout, out, image.resolve(), threads))))
    except ValueError as error:
        typer.secho(str(error), fg="red", err=True)
        raise typer.Exit(1) from error


if __name__ == "__main__":
    typer.run(main)
