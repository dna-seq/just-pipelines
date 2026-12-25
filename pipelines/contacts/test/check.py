"""Compare a run on the simulated samples with the truth. All expected numbers are worked out here from the true
molecules with simple loops, not with the code of the pipeline.

    check.py DATA_DIR RUN_DIR [SAMPLE ...]

RUN_DIR/maps_as_text holds what hictk reads from the maps, see run.sh.
"""

import argparse
import csv
import gzip
import itertools
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

from make_data import BOUNDARY, COPIES, DOMAINS, EXPONENT, LOOP, NUCLEAR, REPEAT, SITE, SIZES, find_sites
from synthetic import DECOY, results_on_decoy

BIN = 10_000
NEAR_REPEAT = 200  # reads that begin this close to a repeat may reach into it
Place = tuple[str, int, str]
Pixels = dict[tuple[str, int, str, int], float]


def table(path: Path) -> list[dict[str, str]]:
    with path.open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def ordered(one: Place, other: Place) -> tuple[Place, Place]:
    """As in a file of contacts: the chromosomes in the order of the reference, then the positions."""
    if (NUCLEAR.index(one[0]), one[1]) > (NUCLEAR.index(other[0]), other[1]):
        return other, one
    return one, other


def in_repeat(place: Place) -> bool:
    return any(place[0] == c and at - NEAR_REPEAT < place[1] < at + REPEAT + NEAR_REPEAT for c, at in COPIES)


class Truth:
    def __init__(self, path: Path, sites: dict[str, list[int]] | None) -> None:
        self.reads: dict[str, tuple[Place, Place]] = {}
        self.molecule: dict[str, str] = {}
        self.kinds: Counter[str] = Counter()
        self.pairs = 0
        different: dict[str, tuple[Place, Place]] = {}
        same_fragment = set()
        with gzip.open(path, "rt") as stream:
            for line in stream:
                read, molecule, kind, c1, p1, s1, c2, p2, s2 = line.rstrip("\n").split("\t")
                self.pairs += 1
                self.kinds[kind] += 1
                if c1 not in NUCLEAR or c2 not in NUCLEAR:
                    continue
                ends = ordered((c1, int(p1), s1), (c2, int(p2), s2))
                self.reads[read], self.molecule[read] = ends, molecule
                if not any(map(in_repeat, ends)):
                    different[molecule] = ends
        if sites:
            for molecule, (one, other) in different.items():
                # a site begins after the first end and is over before the second
                sites_after = near(sites[one[0]], one[1])
                if one[0] == other[0] and not any(s + len(SITE) < other[1] for s in sites_after):
                    same_fragment.add(molecule)
        self.placed = {read: m for read, m in self.molecule.items() if m in different}
        self.same_fragment = len(same_fragment)
        self.different = len(different)
        self.contacts = [ends for molecule, ends in different.items() if molecule not in same_fragment]


def near(sites: list[int], position: int) -> list[int]:
    """The first site after a position; the later ones are further away."""
    low, high = 0, len(sites)
    while low < high:
        half = (low + high) // 2
        low, high = (half + 1, high) if sites[half] < position else (low, half)
    return sites[low : low + 1]


def read_pairs(path: Path) -> tuple[list[str], list[tuple[str, tuple[Place, Place], str]]]:
    header, found = [], []
    with gzip.open(path, "rt") as stream:
        for line in stream:
            if line.startswith("#"):
                header.append(line)
                continue
            read, c1, p1, c2, p2, s1, s2, kind = line.rstrip("\n").split("\t")
            found.append((read, ((c1, int(p1), s1), (c2, int(p2), s2)), kind))
    return header, found


def read_map(path: Path) -> Pixels:
    with path.open() as stream:
        rows = (line.rstrip("\n").split("\t") for line in stream)
        return {(r[0], int(r[1]) // BIN, r[3], int(r[4]) // BIN): float(r[6]) for r in rows}


def possible_pairs(lengths: list[int], start: int, end: int) -> int:
    return sum(max(0, length - distance) for length in lengths for distance in range(start, end))


def fit(points: list[tuple[float, float]]) -> float:
    xs, ys = [math.log(x) for x, _ in points], [math.log(y) for _, y in points]
    x, y = sum(xs) / len(xs), sum(ys) / len(ys)
    return sum((a - x) * (b - y) for a, b in zip(xs, ys, strict=True)) / sum((a - x) ** 2 for a in xs)


class Check:
    def __init__(self, data: Path, run: Path) -> None:
        self.problems: list[str] = []
        self.data, self.run = data, run
        genome = "".join(
            line if line.startswith(">") else line.strip() for line in (data / "genome.fa").open()
        ).split(">")[1:]
        self.sites = {
            name: find_sites(text.partition(" synthetic\n")[2])
            for text in genome
            for name in [text.split()[0]]
        }
        self.quality = {row["sample"]: row for row in table(run / "results" / "quality.tsv")}

    def expect(self, right: bool, text: str) -> None:
        print(f"  {'ok   ' if right else 'WRONG'} {text}")
        if not right:
            self.problems.append(text)

    def close(self, what: str, found: float, expected: float, allowed: float) -> None:
        self.expect(
            abs(found - expected) <= allowed, f"{what}: {found:.4f}, expected {expected:.4f} +- {allowed}"
        )

    def sample(self, name: str) -> None:
        print(name)
        truth = Truth(self.data / "truth" / f"{name}.tsv.gz", self.sites if name == "hic" else None)
        header, pairs = read_pairs(self.run / "results" / "pairs" / f"{name}.pairs.gz")
        self.pairs(truth, header, pairs)
        self.numbers(name, truth, len(pairs))
        self.map(name, truth, pairs)

    def pairs(self, truth: Truth, header: list[str], pairs: list[tuple]) -> None:
        sizes = [line.split()[1] for line in header if line.startswith("#chromsize:")]
        self.expect(sizes == NUCLEAR, f"the header names the chromosomes {sizes}")
        self.expect(not any(DECOY in line for line in header), "the header does not name the decoy")
        chromosomes = {place[0] for _, ends, _ in pairs for place in ends}
        self.expect(chromosomes == set(NUCLEAR), f"contacts are on {sorted(chromosomes)}")

        wrong = [(ends, truth.reads.get(read)) for read, ends, _ in pairs if ends != truth.reads.get(read)]
        share = len(wrong) / len(pairs)
        self.expect(share < 0.0002, f"contacts at another place than simulated: {share:.4%}")
        contig, at = COPIES[1]
        pulled = sum(
            any(p[0] == contig and at - 1_000 < p[1] < at + REPEAT + 1_000 for p in ends) for ends, _ in wrong
        )
        self.expect(pulled <= 5, f"contacts at the wrong copy of the repeat: {pulled}")

        copies = Counter(truth.molecule.get(read, read) for read, _, _ in pairs)
        twice = sum(number - 1 for number in copies.values())
        self.expect(twice <= len(pairs) * 0.0005, f"molecules that count more than once: {twice}")
        found = Counter(ends for _, ends, _ in pairs)
        missed = sum((Counter(truth.contacts) - found).values()) / len(truth.contacts)
        self.expect(missed < 0.02, f"contacts not found: {missed:.2%} of {len(truth.contacts)}")
        # Pieces at both ends of a read that has the junction in it.
        inside = sum(kind in ("UR", "RU") for _, _, kind in pairs) / len(pairs)
        self.expect(inside > 0.1, f"contacts with a junction inside a read that was resolved: {inside:.1%}")

    def numbers(self, name: str, truth: Truth, contacts: int) -> None:
        found = {
            key: float(value)
            for key, value in self.quality[name].items()
            if key not in ("sample", "enzyme") and value
        }
        self.expect(found["contacts"] == contacts, f"the table counts all {contacts} contacts of the file")
        self.close("read pairs", found["read_pairs"] / truth.pairs, 1, 0.001)
        self.close("mitochondrial", found["mitochondrial"], truth.kinds["mitochondrial"] / truth.pairs, 0.001)
        self.close("placed", found["placed"], len(truth.placed) / truth.pairs, 0.01)
        copies = len(truth.placed) - len(set(truth.placed.values()))
        self.close("duplicates", found["duplicates"], copies / len(truth.placed), 0.003)
        if name == "hic":
            self.close("same fragment", found["same_fragment"], truth.same_fragment / truth.different, 0.003)
        else:
            self.expect("same_fragment" not in found, "no enzyme, so nothing about its pieces")
        cis = [abs(b[1] - a[1]) for a, b in truth.contacts if a[0] == b[0]]
        number = len(truth.contacts)
        self.close("cis", found["cis"], len(cis) / number, 0.005)
        self.close("trans", found["trans"], 1 - len(cis) / number, 0.005)
        self.close("cis_1kb", found["cis_1kb"], sum(d >= 1_000 for d in cis) / number, 0.005)
        self.close("cis_20kb", found["cis_20kb"], sum(d >= 20_000 for d in cis) / number, 0.005)

        borders = [round(10 ** (5 + n / 8)) for n in range(9)]
        lengths = [SIZES[contig] for contig in NUCLEAR]
        points = [
            (math.sqrt(a * b), sum(a <= d < b for d in cis) / possible_pairs(lengths, a, b))
            for a, b in itertools.pairwise(borders)
        ]
        self.close("decay_slope", found["decay_slope"], fit(points), 0.03)
        rows = [row for row in table(self.run / "results" / "decay.tsv") if row["sample"] == name]
        inside = sum(int(row["contacts"]) for row in rows)
        self.expect(
            inside == round(found["cis"] * contacts, -2) or abs(inside / contacts - found["cis"]) < 1e-3,
            f"decay.tsv holds the {inside} contacts within chromosomes",
        )

    def map(self, name: str, truth: Truth, pairs: list[tuple]) -> None:
        folder = self.run / "maps_as_text"
        raw = read_map(folder / f"{name}.raw.tsv")
        self.expect(sum(raw.values()) == len(pairs), f"the map holds all {len(pairs)} contacts")
        if (juicer := folder / f"{name}.hic.tsv").is_file():
            self.expect(raw == read_map(juicer), "the .hic file holds the same map")
        self.expect({key[0] for key in raw} == set(NUCLEAR), "chromosomes of the map")

        expected: Counter[tuple] = Counter(
            (a[0], a[1] // BIN, b[0], b[1] // BIN) for a, b in moved(truth.contacts)
        )
        # The repeats cannot be seen, so their bins are not compared.
        hidden = {
            (c, n) for c, at in COPIES for n in range((at - 1_000) // BIN, (at + REPEAT + 1_000) // BIN + 1)
        }
        bins = [key for key in expected.keys() | raw.keys() if not {key[:2], key[2:]} & hidden]
        differ = sum(abs(expected[key] - raw.get(key, 0)) for key in bins) / sum(
            expected[key] for key in bins
        )
        self.expect(differ < 0.03, f"counts per pair of bins differ from the simulated ones by {differ:.2%}")

        # Contacts per pair of bins by distance on chromosome 2, which has neither domains nor a loop.
        size = SIZES["2"] // BIN
        points = []
        for low, high in ((2, 3), (3, 5), (5, 8), (8, 13), (13, 21), (21, 34), (34, 55), (55, 80)):
            cells = [raw.get(("2", i, "2", i + d), 0) for d in range(low, high) for i in range(size - d)]
            points.append((BIN * math.sqrt(low * (high - 1)), sum(cells) / len(cells)))
        self.close("decay on chromosome 2", fit(points), -EXPONENT, 0.08)

        def between(left: range, right: range) -> float:
            return sum(raw.get(("1", i, "1", j), 0) for i in left for j in right)

        window = 10
        crossing = {
            at: between(range(at - window, at), range(at, at + window))
            for at in range(DOMAINS[0] // BIN + 2 * window, DOMAINS[1] // BIN - 2 * window)
        }
        lowest = min(crossing, key=lambda at: crossing[at])
        typical = sorted(crossing.values())[len(crossing) // 2]
        self.expect(
            abs(lowest - BOUNDARY // BIN) <= 1,
            f"the boundary is at bin {lowest}, simulated at {BOUNDARY // BIN}",
        )
        self.expect(
            crossing[lowest] < 0.5 * typical,
            f"contacts across it: {crossing[lowest] / typical:.2f} of the usual",
        )

        i, j = LOOP[0] // BIN, LOOP[1] // BIN
        around = between(range(i - 3, i + 4), range(j - 3, j + 4)) - raw.get(("1", i, "1", j), 0)
        loop = raw.get(("1", i, "1", j), 0) / (around / 48)
        self.expect(loop > 10, f"the loop has {loop:.0f} times the contacts of the bins around it")

        rows: dict[tuple[str, int], float] = defaultdict(float)
        for (c1, a, c2, b), value in read_map(folder / f"{name}.balanced.tsv").items():
            if math.isfinite(value) and not (c1 == c2 and b - a < 2):
                rows[c1, a] += value
                rows[c2, b] += value
        average = sum(rows.values()) / len(rows)
        spread = max(abs(value / average - 1) for value in rows.values())
        self.expect(
            len(rows) > 320 and spread < 0.05, f"{len(rows)} balanced rows differ by at most {spread:.2%}"
        )


def moved(contacts: list[tuple[Place, Place]]) -> list[tuple[Place, Place]]:
    """The first base of a chromosome has the number 1 in the files and 0 in the bins."""
    return [((a[0], a[1] - 1, a[2]), (b[0], b[1] - 1, b[2])) for a, b in contacts]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("data", type=Path)
    parser.add_argument("run", type=Path)
    parser.add_argument("samples", nargs="*", default=["hic", "microc"])
    args = parser.parse_args()
    check = Check(args.data, args.run)
    for name in args.samples:
        check.sample(name)
    named = results_on_decoy(args.run / "results")
    check.expect(not named, f"results that name the decoy: {named or 'none'}")
    if check.problems:
        print(f"{len(check.problems)} problems")
        sys.exit(1)
    print("all as simulated")


if __name__ == "__main__":
    main()
