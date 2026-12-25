"""Make a tiny genome and reads of Hi-C and Micro-C from a known model of contacts.

Two samples: `hic`, cut with DpnII, on two lanes, and `microc`, without an enzyme. Both see the same cells: contacts
get rarer with distance by a fixed power, one boundary on chromosome 1 is hard to cross, one loop is strong, a fifth
of the contacts join two chromosomes. Traps: junctions inside the reads, molecules shorter than a read, PCR
duplicates on both lanes, pieces that were never ligated, circles, a repeat next to contacts that a paired
alignment would pull to the wrong copy, mitochondria, and the decoy.
"""

import argparse
import gzip
import random
from bisect import bisect_right
from pathlib import Path

from synthetic import COMPLEMENT, DECOY, decoy, sequence, write_fasta, write_pairs, write_profile

SIZES = {"1": 2_000_000, "2": 1_200_000, "X": 300_000, "Y": 100_000, "MT": 16_600}
NUCLEAR = [name for name in SIZES if name != "MT"]
SITE = "GATC"  # DpnII
CONTACTS, READ, ERRORS = 300_000, 100, 0.002
EXPONENT, NEAREST, TRANS = 1.1, 1_000, 0.2
BOUNDARY, DOMAINS, CROSSING = 1_100_000, (400_000, 1_700_000), 0.25
LOOP = (500_000, 900_000, 10_000, 400)  # both anchors on chromosome 1, their width, contacts added
REPEAT = 3_000
COPIES = (("2", 800_000), ("X", 150_000))
TRAPS = 400
ADAPTER = "AGATCGGAAGAGCACACGTCTGAACTCCAGTCA"
End = tuple[str, int, str]  # contig, first base that is read (from 0), strand


def reverse(bases: str) -> str:
    return bases.translate(COMPLEMENT)[::-1]


def find_sites(bases: str) -> list[int]:
    found, at = [], bases.find(SITE)
    while at >= 0:
        found.append(at)
        at = bases.find(SITE, at + 1)
    return found


def power_law(rng: random.Random, longest: int) -> int:
    """A distance whose density falls with the power EXPONENT."""
    a = 1 - EXPONENT
    low, high = NEAREST**a, longest**a
    return int((low + rng.random() * (high - low)) ** (1 / a))


def contact(rng: random.Random) -> tuple[tuple[str, int], tuple[str, int]]:
    """Two places that touch."""
    weights = [SIZES[c] for c in NUCLEAR]
    while True:
        one = rng.choices(NUCLEAR, weights)[0]
        first = rng.randrange(SIZES[one])
        if rng.random() < TRANS:
            other = rng.choices(NUCLEAR, weights)[0]
            if other != one:
                return (one, first), (other, rng.randrange(SIZES[other]))
            continue
        second = first + power_law(rng, SIZES["1"])
        if second >= SIZES[one]:
            continue
        crosses = one == "1" and DOMAINS[0] <= first < BOUNDARY <= second < DOMAINS[1]
        if not crosses or rng.random() < CROSSING:
            return (one, first), (one, second)


class Library:
    """Turns places into pieces of DNA. With an enzyme every piece ends at one of its sites."""

    def __init__(self, rng: random.Random, genome: dict[str, str], cut: bool) -> None:
        self.rng, self.genome, self.cut = rng, genome, cut
        self.sites = {name: find_sites(bases) for name, bases in genome.items()}
        self.taken: set[tuple[str, int, int]] = set()
        self.molecules: list[tuple[str, End, End, str]] = []  # kind, both ends, bases

    def join(self, kind: str, one: tuple[str, int], other: tuple[str, int], strands=(None, None)) -> None:
        """Ligate two pieces, if there is one at both places."""
        pieces = [self.piece(*place, strand) for place, strand in zip((one, other), strands, strict=True)]
        if None not in pieces:
            (first, left), (second, right) = pieces
            self.molecules.append((kind, first, second, left + reverse(right)))

    def piece(self, contig: str, at: int, strand: str | None = None) -> tuple[End, str] | None:
        """A read end near `at` and the bases from there to the junction."""
        rng, bases = self.rng, self.genome[contig]
        strand = strand or rng.choice("+-")
        if not self.cut:
            size = rng.randrange(40, 161)
            start = at if strand == "+" else at - size + 1
            if start < 0 or start + size > len(bases):
                return None
            piece = bases[start : start + size]
            return (contig, at, strand), piece if strand == "+" else reverse(piece)
        number = bisect_right(self.sites[contig], at)
        if number == 0 or number >= len(self.sites[contig]):
            return None
        left, right = self.sites[contig][number - 1], self.sites[contig][number]
        room = right + len(SITE) - left
        if room < 45:
            return None
        size = rng.randrange(40, min(room, 400))
        if strand == "+":
            start = right + len(SITE) - size
            return (contig, start, strand), bases[start : start + size]
        return (contig, left + size - 1, strand), reverse(bases[left : left + size])

    def is_new(self, first: End, second: End) -> bool:
        """Short pieces often begin and end at the same sites. Two of them would look like copies of one."""
        contig, at, to = first[0], first[1], second[1]
        around = {(contig, at + i, to + j) for i in range(-9, 10) for j in range(-9, 10)}
        if (contig, at, to) in self.taken:
            return False
        self.taken |= around
        return True

    def fragment(self, contig: str) -> tuple[int, int] | None:
        """A place in the genome between two neighbouring sites, their bases included."""
        sites = self.sites[contig]
        number = self.rng.randrange(len(sites) - 1)
        left, right = sites[number], sites[number + 1] + len(SITE)
        return (left, right) if right - left >= 150 else None

    def unligated(self, contig: str) -> tuple[End, End, str] | None:
        rng = self.rng
        if self.cut:
            found = self.fragment(contig)
            if found is None:
                return None
            size = min(found[1] - found[0], rng.randrange(150, 500))
            start = rng.randrange(found[0], found[1] - size + 1)
        else:
            size = rng.randrange(130, 180)
            start = rng.randrange(SIZES[contig] - size)
        end = start + size
        return (contig, start, "+"), (contig, end - 1, "-"), self.genome[contig][start:end]

    def circle(self, contig: str) -> tuple[End, End, str] | None:
        """Both ends of one piece ligated to each other."""
        found = self.fragment(contig)
        if found is None or found[1] - found[0] < 300:
            return None
        (left, right), bases = found, self.genome[contig]
        a, b = right - self.rng.randrange(60, 140), left + self.rng.randrange(60, 140)
        return (contig, a, "+"), (contig, b - 1, "-"), bases[a:right] + bases[left:b]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outdir", type=Path)
    parser.add_argument("--seed", type=int, default=5)
    args = parser.parse_args()
    rng, out = random.Random(args.seed), args.outdir
    (out / "truth").mkdir(parents=True, exist_ok=True)

    genome = {name: sequence(rng, size) for name, size in SIZES.items()}
    (origin, start), (copy, at) = COPIES
    repeated = genome[origin][start : start + REPEAT]
    genome[copy] = genome[copy][:at] + repeated + genome[copy][at + REPEAT :]
    write_fasta(out / "genome.fa", genome)
    write_profile(out)
    genome[DECOY] = decoy()

    for name in ("hic", "microc"):
        library = Library(rng, genome, cut=name == "hic")
        molecules, join = library.molecules, library.join
        for _ in range(CONTACTS):
            join("contact", *contact(rng))
        width = LOOP[2]
        for _ in range(LOOP[3]):
            join("contact", *(("1", anchor + rng.randrange(400, width - 400)) for anchor in LOOP[:2]))
        for make, number in ((library.unligated, CONTACTS // 7), (library.circle, CONTACTS // 60)):
            if make == library.circle and name != "hic":
                continue
            for _ in range(number):
                found = make(rng.choices(NUCLEAR, [SIZES[c] for c in NUCLEAR])[0])
                if found and library.is_new(found[0], found[1]):
                    molecules.append(("unligated", *found))
        for _ in range(CONTACTS // 50):
            join("mitochondrial", ("MT", rng.randrange(16_600)), ("MT", rng.randrange(16_600)))
            join("decoy", (DECOY, rng.randrange(20_000)), (DECOY, rng.randrange(20_000)))
        for _ in range(CONTACTS // 300):
            join("mitochondrial", ("MT", rng.randrange(16_600)), ("1", rng.randrange(SIZES["1"])))
            join("decoy", (DECOY, rng.randrange(20_000)), ("2", rng.randrange(SIZES["2"])))
        # One end next to the copy on X, the other in the copy on 2. Aligned as a pair, the second goes to X as well.
        for _ in range(TRAPS):
            near = (copy, at - rng.randrange(120, 250))
            join("trap", near, (origin, start + rng.randrange(170, 300)), ("+", "-"))

        copied = [(i, True) for i in rng.sample(range(len(molecules)), len(molecules) // 7)]
        order = [(i, False) for i in range(len(molecules))] + copied
        rng.shuffle(order)
        pairs = []
        with gzip.open(out / "truth" / f"{name}.tsv.gz", "wt", compresslevel=1) as truth:
            for number, (which, _) in enumerate(order):
                kind, first, second, molecule = molecules[which]
                reads = []
                for strand in (molecule, reverse(molecule)):
                    read = (strand + ADAPTER + "A" * READ)[:READ]
                    if rng.random() < ERRORS * READ:
                        spot = rng.randrange(READ)
                        read = read[:spot] + rng.choice("ACGT") + read[spot + 1 :]
                    reads.append(read)
                if rng.random() < 0.5:  # either end can be read first
                    reads.reverse()
                read_name = f"SIM:1:{name}:1:{1101 + number % 78}:{number % 30000}:{number}"
                pairs.append((read_name, *reads))
                ends = [str(v) for contig, at_, strand in (first, second) for v in (contig, at_ + 1, strand)]
                truth.write("\t".join([read_name, str(which), kind, *ends]) + "\n")
        half = len(pairs) // 2 if name == "hic" else len(pairs)
        write_pairs(out / f"{name}_L1", pairs[:half])
        if half < len(pairs):
            write_pairs(out / f"{name}_L2", pairs[half:])
        print(f"{name}: {len(molecules)} molecules, {len(pairs)} read pairs")

    sheet = ["sample\tenzyme\treads1\treads2"]
    for lane, enzyme in (("hic_L1", "DpnII"), ("hic_L2", "DpnII"), ("microc_L1", "")):
        sheet.append(f"{lane[:-3]}\t{enzyme}\t{lane}_R1.fastq.gz\t{lane}_R2.fastq.gz")
    (out / "first.tsv").write_text("\n".join(sheet) + "\n")


if __name__ == "__main__":
    main()
