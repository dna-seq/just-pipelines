"""Make a tiny genome and long reads with everything the pipeline should find, to test it in minutes.

Two autosomes, X, Y and a circular mitochondrial genome. Each autosome has two haplotypes with known
small variants, structural variants, repeat lengths and methylation. The reads are several thousand
bases long, with about 1.5 % errors, most insertions and deletions in runs of one base, as in real
nanopore reads. Mitochondrial reads start anywhere on the circle and up to a third span all of it.

Writes reads.sam (unaligned, with the tags MM, ML and MN), hifi.sam (fewer errors, for the platform
hifi), reads.fastq.gz, the truth, the genome profile and the sample sheet.
"""

import argparse
import gzip
import json
import random
import re
from bisect import bisect_right
from pathlib import Path

from synthetic import COMPLEMENT, DECOY, decoy, sequence, write_fasta, write_profile

SIZES = {"1": 900_000, "2": 600_000, "X": 400_000, "Y": 200_000, "MT": 16_600}
DEPTH, MITO_DEPTH = 36, 1000
MOLECULES = 100  # different mitochondrial molecules, for shares of 1 %
RUN = re.compile(r"A{4,}|C{4,}|G{4,}|T{4,}")


def reverse(text: str) -> str:
    return text.translate(COMPLEMENT)[::-1]


class Molecule:
    """One copy of a chromosome: its sequence, and where each base lies on the reference."""

    def __init__(self, reference: str, events: list[tuple[int, int, str]]) -> None:
        """`events` replace `size` bases from the 0-based position `start` by a text."""
        parts, self.starts, self.shifts = [], [], []
        at = length = 0
        for start, size, text in sorted(events):
            assert start >= at, "events must not overlap"
            self._piece(length, at)
            parts += [reference[at:start], text]
            length += start - at
            self._piece(length, None)
            length += len(text)
            at = start + size
        self._piece(length, at)
        parts.append(reference[at:])
        self.sequence = "".join(parts)

    def _piece(self, start: int, reference_start: int | None) -> None:
        self.starts.append(start)
        self.shifts.append(None if reference_start is None else reference_start - start)

    def on_reference(self, position: int) -> int | None:
        shift = self.shifts[bisect_right(self.starts, position) - 1]
        return None if shift is None else position + shift


def methylation(contig: str, position: int | None, haplotype: int) -> tuple[float, float]:
    """Share of 5mC and 5hmC at a CpG. Blocks of 20 kb: high, low, and different on both haplotypes."""
    if position is None:
        return 0.8, 0.0
    if contig == "MT":
        return 0.0, 0.0
    return [(0.85, 0.0), (0.05, 0.0), ((0.95, 0.0), (0.05, 0.0))[haplotype], (0.5, 0.3)][
        position // 20_000 % 4
    ]


class Sequencer:
    def __init__(self, rng: random.Random, error: float, quality: int) -> None:
        self.rng, self.error = rng, error
        # Qualities are drawn once and reused in pieces: drawing them for each base would take minutes.
        drawn = (min(50, max(3, int(rng.gauss(quality, 6)))) for _ in range(1 << 20))
        self.good = "".join(chr(33 + q) for q in drawn)
        self.bad = [chr(33 + q) for q in range(4, 16)]

    def read(self, text: str) -> tuple[str, str, list[int], list[int]]:
        """Copy a molecule with errors. Also returns how positions of the read map to the molecule."""
        rng, parts, qualities = self.rng, [], []
        starts, shifts = [0], [0]
        # Insertions and deletions gather in runs of one base, the more the longer the run is.
        runs = [m.start() for m in RUN.finditer(text) if rng.random() < (len(m[0]) - 3) / 6]
        at = length = 0

        def copy(end: int) -> None:
            nonlocal at, length
            size = end - at
            parts.append(text[at:end])
            offset = rng.randrange((1 << 20) - size)
            qualities.append(self.good[offset : offset + size])
            length += size
            at = end

        position = 0
        while True:
            position = max(position, at) + 1 + int(rng.expovariate(self.error))
            kind = rng.choices(("mismatch", "insertion", "deletion"), (45, 20, 35))[0]
            if kind != "mismatch" and rng.random() < 0.6 and runs:
                following = bisect_right(runs, position)
                if following < len(runs) and runs[following] < position + 500:
                    position = runs[following]
            if position >= len(text) - 1:
                break
            if position < at:
                continue
            copy(position)
            if kind == "mismatch":
                parts.append(rng.choice([b for b in "ACGT" if b != text[at]]))
                at += 1
            elif kind == "insertion":
                parts.append(text[at] * rng.choice((1, 1, 1, 2)))
            else:
                at += rng.choice((1, 1, 1, 2, 3))
            if kind != "deletion":
                qualities.append("".join(rng.choices(self.bad, k=len(parts[-1]))))
                length += len(parts[-1])
            starts.append(length)
            shifts.append(at - length)
        copy(len(text))
        return "".join(parts), "".join(qualities), starts, shifts


def modification_tags(rng: random.Random, read: str, states: dict[int, str]) -> str:
    """MM, ML and MN as Dorado writes them: a probability of 5hmC and of 5mC for every CpG of the read."""
    skips, likely = [], {"h": [], "m": []}
    seen = 0
    for number, match in enumerate(re.finditer("C", read)):
        state = states.get(match.start())
        if state is None:
            continue
        skips.append(str(number - seen))
        seen = number + 1
        if rng.random() < 0.02:  # a wrong call now and then
            state = rng.choice("mhc")
        sure = rng.uniform(0.86, 0.99)
        for code in "hm":
            p = sure if state == code else (1 - sure) / 2
            likely[code].append(min(255, int(p * 256)))
    if not skips:
        return f"\tMN:i:{len(read)}"
    calls = ",".join(skips)
    values = ",".join(map(str, likely["h"] + likely["m"]))
    return f"\tMM:Z:C+h?,{calls};C+m?,{calls};\tML:B:C,{values}\tMN:i:{len(read)}"


def simulate(
    rng: random.Random,
    sequencer: Sequencer,
    contig: str,
    haplotype: int,
    molecule: Molecule,
    depth: float,
    name: str,
) -> list[str]:
    """Reads of one molecule as unaligned SAM lines."""
    circular = contig == "MT"
    whole = molecule.sequence
    size = len(whole)
    source = whole + whole if circular else whole
    left, number, lines = depth * size, 0, []
    while left > 0:
        length = min(size, max(600, int(rng.gammavariate(2.0, 5_000))))
        if circular and rng.random() < 0.33:
            length = size
        start = rng.randrange(size) if circular else rng.randrange(-length // 2, size - 600)
        begin, end = max(start, 0), start + length if circular else min(start + length, size)
        left -= end - begin
        text = source[begin:end]
        backwards = rng.random() < 0.5
        states: dict[int, str] = {}
        original: dict[int, str] = {}  # methylation of the CpGs of this molecule, by position in `text`
        for match in re.finditer("CG", text):
            place = begin + match.start()
            m, h = methylation(contig, molecule.on_reference(place % size), haplotype)
            draw = rng.random()
            original[match.start()] = "m" if draw < m else "h" if draw < m + h else "c"
        if backwards:
            text = reverse(text)
            original = {len(text) - 2 - p: state for p, state in original.items()}
        read, qualities, starts, shifts = sequencer.read(text)
        for match in re.finditer("CG", read):
            at = match.start()
            states[at] = original.get(at + shifts[bisect_right(starts, at) - 1], "c")
        tags = modification_tags(rng, read, states)
        lines.append(f"{name}-{number}\t4\t*\t0\t0\t*\t*\t0\t0\t{read}\t{qualities}\tRG:Z:run1{tags}\n")
        number += 1
    return lines


def make_variants(
    rng: random.Random, contig: str, reference: str, haploid: bool
) -> tuple[list[dict], list[list[tuple[int, int, str]]], str]:
    """Variants of one chromosome, and the events of its haplotypes. May change the reference (repeats)."""
    size = len(reference)
    variants: list[dict] = []
    events: list[list[tuple[int, int, str]]] = [[], []]

    def add(kind: str, start: int, length: int, text: str, copies: str, **more: object) -> None:
        for haplotype in (0, 1):
            if copies[2 * haplotype] == "1":
                events[haplotype].append((start, length, text))
        variants.append({"contig": contig, "kind": kind, "start": start, "gt": copies, **more})

    def genotype() -> str:
        return "1|1" if haploid or rng.random() < 0.3 else rng.choice(("0|1", "1|0"))

    # Repeats of four bases, longer on one haplotype.
    repeats = [] if haploid else [(size // 3, "AAAG", 12, 25), (2 * size // 3, "CAGG", 15, 9)]
    for start, unit, copies, _ in repeats:
        text = "T" + unit * copies + "T"
        reference = reference[:start] + text + reference[start + len(text) :]
    # Structural variants far from each other: kind, position, size, genotype.
    large = [("DEL", 0.10, 1_200, "0|1"), ("INS", 0.20, 700, "1|0"), ("DEL", 0.45, 6_000, "1|1")]
    large += [("INV", 0.55, 9_000, "1|0"), ("DUP", 0.75, 5_000, "0|1"), ("INS", 0.90, 2_500, "1|1")]
    if haploid:
        large = [("DEL", 0.5, 1_500, "1|1")]
    taken = [(start - 300, start + 300) for start, *_ in repeats]
    for kind, share, length, copies in large:
        start = int(size * share)
        inside = reference[start : start + length]
        if kind == "DEL":
            add(kind, start, length, "", copies, size=length)
        elif kind == "INS":
            add(kind, start, 0, sequence(rng, length), copies, size=length)
        elif kind == "INV":
            add(kind, start, length, reverse(inside), copies, size=length)
        else:
            add(kind, start, 0, inside, copies, size=length)
        taken.append((start - 300, start + (0 if kind == "INS" else length) + 300))
    for start, unit, count, other in repeats:
        change = (other - count) * len(unit)
        if change > 0:
            add("STR", start + 1, 0, unit * (other - count), "0|1", unit=unit, change=change)
        else:
            add("STR", start + 1, -change, "", "1|0", unit=unit, change=change)

    position = 1_500
    while position < size - 2_000:
        if not any(a < position < b for a, b in taken):
            if rng.random() < 0.85:
                ref = reference[position]
                alt = rng.choice([b for b in "ACGT" if b != ref])
                add("small", position, 1, alt, genotype(), position=position + 1, ref=ref, alt=alt)
            elif rng.random() < 0.5:
                length, at = rng.randint(2, 12), position
                while reference[at] == reference[at + length]:  # rightmost, so that its place is clear
                    at += 1
                ref = reference[at : at + length + 1]
                copies = genotype()
                add("small", at + 1, length, "", copies, position=at + 1, ref=ref, alt=ref[0])
            else:
                text, at = sequence(rng, rng.randint(2, 12)), position
                while text[-1] == reference[at]:
                    text = rng.choice("ACGT") + text[:-1]
                alt = reference[at] + text
                add("small", at + 1, 0, text, genotype(), position=at + 1, ref=reference[at], alt=alt)
        position += rng.randint(600, 1_600)
    return variants, events, reference


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("outdir", type=Path)
    parser.add_argument("--seed", type=int, default=11)
    args = parser.parse_args()
    rng = random.Random(args.seed)
    args.outdir.mkdir(parents=True, exist_ok=True)

    genome = {name: sequence(rng, size) for name, size in SIZES.items()}
    truth: list[dict] = []
    copies: list[tuple[str, int, Molecule, float]] = []  # contig, haplotype, molecule, depth
    for name in ("1", "2", "X", "Y"):
        haploid = name in "XY"
        variants, events, genome[name] = make_variants(rng, name, genome[name], haploid)
        truth += variants
        for haplotype in (0,) if haploid else (0, 1):
            copies.append((name, haplotype, Molecule(genome[name], events[haplotype]), DEPTH / 2))

    # Mitochondria: next to the cut, in the middle, and at low shares.
    mito = [(3, 1.0), (16_597, 1.0), (75, 0.30), (4_150, 1.0), (8_301, 0.5), (12_450, 1.0), (14_000, 0.6)]
    mito += [(9_000, 0.10)]
    changes = []
    for position, fraction in mito:
        ref = genome["MT"][position - 1]
        changes.append((position, ref, rng.choice([b for b in "ACGT" if b != ref]), fraction))
    at = 6_000
    while genome["MT"][at - 1] == genome["MT"][at + 8]:
        at += 1
    changes.append((at, genome["MT"][at - 1 : at + 9], genome["MT"][at - 1], 0.4))
    for position, ref, alt, fraction in changes:
        truth.append({"contig": "MT", "kind": "small", "position": position, "ref": ref, "alt": alt})
        truth[-1]["fraction"] = fraction
    for number in range(MOLECULES):
        events = [(p - 1, len(r), a) for p, r, a, f in changes if number < f * MOLECULES]
        copies.append(("MT", 0, Molecule(genome["MT"], events), MITO_DEPTH / MOLECULES))

    copies.append((DECOY, 0, Molecule(decoy(), []), DEPTH))

    header = "@HD\tVN:1.6\tSO:unknown\n@RG\tID:run1\tSM:x\tPL:{}\tDS:basecall_model={}\n"
    ont = Sequencer(rng, 0.015, 32)
    lines = [
        line
        for number, (contig, haplotype, molecule, depth) in enumerate(copies)
        for line in simulate(rng, ont, contig, haplotype, molecule, depth, f"r{number}")
    ]
    lines += [  # reads that the filter must remove: too short, and too bad
        f"bad-{n}\t4\t*\t0\t0\t*\t*\t0\t0\t{sequence(rng, size)}\t{quality * size}\tRG:Z:run1\n"
        for n, (size, quality) in enumerate([(200, "I")] * 50 + [(3_000, "&")] * 50)
    ]
    rng.shuffle(lines)
    with (args.outdir / "reads.sam").open("w") as out:
        out.write(header.format("ONT", "dna_r10.4.1_e8.2_400bps_sup@v5.2.0"))
        out.writelines(lines)
    with gzip.open(args.outdir / "reads.fastq.gz", "wt", compresslevel=1) as out:
        for line in lines:
            fields = line.split("\t")
            out.write(f"@{fields[0]}\n{fields[9]}\n+\n{fields[10]}\n")

    hifi = Sequencer(rng, 0.001, 38)
    with (args.outdir / "hifi.sam").open("w") as out:
        out.write(header.format("PACBIO", "none"))
        for number, (contig, haplotype, molecule, depth) in enumerate(copies):
            out.writelines(simulate(rng, hifi, contig, haplotype, molecule, depth, f"h{number}"))

    write_fasta(args.outdir / "genome.fa", genome)
    write_profile(args.outdir)
    (args.outdir / "truth.json").write_text(json.dumps(truth, indent=0) + "\n")
    print(f"{len(lines)} reads, {len(truth)} variants")


if __name__ == "__main__":
    main()
