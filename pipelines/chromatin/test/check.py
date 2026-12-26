"""Compare a run on the simulated samples with the truth. All expected numbers are worked out here from
the true fragments with simple loops, not with the code of the pipeline.

    check.py DATA_DIR RUN_DIR [SAMPLE ...]
"""

import argparse
import csv
import gzip
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path

from make_data import NOTES, SINGLE_DNASE, SIZES
from synthetic import results_on_decoy

# Where the left and the right ends of fragments pile up at the cut that many share. The transposase copies 9
# bases and both ends are moved to the middle one. DNase I cuts between two bases, and nothing is moved.
HOT_CUT = {"atac": ("X", 50_004, 50_004), "dnase": ("X", 50_000, 49_999)}
BY_CUT = ("atac", "dnase")
# A read of 20 or 21 bases with a wrong one is left out, and the simulation changes 11 % of the reads.
LEAST_FOUND = {"dnase_linker": 0.85}
QUALITY_LIMIT = {"dnase_25": 10, "dnase_linker": 1}  # for reads of this length; 30 for the others
Region = tuple[str, int, int]
Fragment = tuple[str, int, int, str]  # with the strand of a single read, or "." for a pair


def table(path: Path) -> list[dict[str, str]]:
    with path.open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def lines(path: Path) -> list[list[str]]:
    with gzip.open(path, "rt") if path.suffix == ".gz" else path.open() as stream:
        return [line.rstrip("\n").split("\t") for line in stream]


def regions(path: Path) -> list[Region]:
    return [(c[0], int(c[1]), int(c[2])) for c in lines(path)]


def cuts(fragment: Fragment) -> list[int]:
    _, start, end, strand = fragment
    return [at for at, other in ((start, "-"), (end - 1, "+")) if strand != other]


def moved(fragments: list[Fragment], bases: int) -> list[Fragment]:
    """Every end moved inwards, as is right for ATAC-seq only."""
    return [(c, s + bases * (d != "-"), e - bases * (d != "+"), d) for c, s, e, d in fragments]


def near(a: tuple, b: Region, distance: int = 0) -> bool:
    return a[0] == b[0] and a[1] < b[2] + distance and a[2] > b[1] - distance


def depth(regions: list[tuple[str, int, int, int]]) -> dict[str, list[int]]:
    """Sum of the numbers of all regions at every base. What reaches over the end of a contig is cut off."""
    changes = {contig: [0] * (size + 1) for contig, size in SIZES.items()}
    for contig, start, end, number in regions:
        changes[contig][max(start, 0)] += number
        changes[contig][min(end, SIZES[contig])] -= number
    return {contig: list(accumulate(change)) for contig, change in changes.items()}


def difference(one: dict[str, list[int]], other: dict[str, list[int]]) -> int:
    return sum(abs(a - b) for contig in SIZES for a, b in zip(one[contig], other[contig], strict=True))


class Truth:
    """The fragments of one sample as they were simulated."""

    def __init__(self, folder: Path, sample: str) -> None:
        rows = lines(folder / f"{sample}.bed.gz")
        self.fragments = [(r[0], int(r[1]), int(r[2]), r[5] if len(r) > 5 else ".") for r in rows]
        self.copies = [int(r[4]) for r in rows] if len(rows[0]) > 5 else None
        self.sequenced = sum(self.copies) if self.copies else len(rows) * 8 / 7
        self.by_cut = sample.startswith(BY_CUT)
        self.dnase = sample.startswith("dnase")
        self.cuts = sum(len(cuts(f)) for f in self.fragments)
        self.places: dict[str, list[Fragment]] = defaultdict(list)
        for fragment in self.fragments:
            self.places[fragment[0]].append(fragment)
        self.starts = {contig: [f[1] for f in found] for contig, found in self.places.items()}

    def around(self, region: Region) -> list[Fragment]:
        """Fragments that may touch the region; none is longer than 600 bases."""
        starts = self.starts.get(region[0], [])
        found = slice(bisect_left(starts, region[1] - 600), bisect_right(starts, region[2]))
        return self.places[region[0]][found]

    def inside(self, region: Region) -> set[Fragment]:
        if not self.by_cut:
            return {f for f in self.around(region) if near(f, region)}
        return {f for f in self.around(region) if any(region[1] <= cut < region[2] for cut in cuts(f))}

    def share_in(self, peaks: list[Region]) -> float:
        if self.dnase:  # of the cuts, not of the fragments
            found = (
                region[1] <= at < region[2] for region in peaks for f in self.around(region) for at in cuts(f)
            )
            return sum(found) / self.cuts
        return len(set().union(*(self.inside(peak) for peak in peaks))) / len(self.fragments)

    def coverage(self, region: Region) -> float:
        """Average depth per million fragments, or of cuts widened to 150 bases per million cuts."""
        depth = 0
        for fragment in self.around((region[0], region[1] - 100, region[2] + 100)):
            spans = [(cut - 75, cut + 75) for cut in cuts(fragment)] if self.by_cut else [fragment[1:3]]
            depth += sum(max(0, min(e, region[2]) - max(s, region[1])) for s, e in spans)
        number = self.cuts if self.by_cut else len(self.fragments)
        return depth / (region[2] - region[1]) / number * 1e6

    def enrichment(self, genes: list[tuple[str, int, int]]) -> float:
        profile: Counter[int] = Counter()
        for contig, at, strand in genes:
            for fragment in self.around((contig, at - 2100, at + 2100)):
                for point in cuts(fragment) if self.by_cut else ((fragment[1] + fragment[2]) // 2,):
                    profile[(point - at) * strand] += 1
        flank = sum(profile[d] + profile[-d] for d in range(1901, 2001)) / 200
        return max(sum(profile[d + i] for i in range(100)) for d in range(-2000, 1901, 5)) / 100 / flank


class Check:
    def __init__(self, data: Path, run: Path) -> None:
        self.problems: list[str] = []
        self.run, self.data = run, data
        self.truth = {
            f.name.removesuffix(".bed.gz"): Truth(f.parent, f.name[:-7]) for f in data.glob("truth/*.gz")
        }
        self.known: dict[str, list[Region]] = defaultdict(list)
        for row in table(data / "truth" / "peaks.tsv"):
            self.known[row["kind"]].append((row["contig"], int(row["start"]), int(row["end"])))
        self.genes = [
            (c[0], int(c[3]) - 1 if c[6] == "+" else int(c[4]) - 1, 1 if c[6] == "+" else -1)
            for c in lines(data / "genes.gtf")
        ]
        self.blacklist = regions(data / "blacklist.bed")
        self.quality = {row["sample"]: row for row in table(run / "results" / "quality.tsv")}
        rows = table(run / "results" / "coverage" / "tracks.tsv")
        self.tracks = {row["sample"]: row for row in rows if row["file"].endswith(".raw.bw")}
        self.smoothed = {row["sample"]: row for row in rows if row["file"].endswith(".raw.smoothed.bw")}
        self.once = {row["sample"]: row for row in rows if row["file"].endswith(".raw.once.bw")}

    def expect(self, right: bool, text: str) -> None:
        if not right:
            self.problems.append(text)

    def close(self, what: str, found: float, expected: float, distance: float) -> None:
        self.expect(abs(found - expected) <= distance, f"{what} is {found:.3f}, expected {expected:.3f}")

    def fragments(self, name: str) -> None:
        found = lines(self.run / "fragments" / f"{name}.bed.gz")
        self.expect(
            not any(near((f[0], int(f[1]), int(f[2])), b) for f in found for b in self.blacklist),
            f"{name}: blacklist",
        )
        truth = self.truth[name].fragments
        if name.startswith("single"):  # a read shows one end of its fragment
            left, right = {(c, s) for c, s, *_ in truth}, {(c, e) for c, _, e, _ in truth}
            good = sum(
                (f[0], int(f[1])) in left if f[5] == "+" else (f[0], int(f[2])) in right for f in found
            )
        elif name in SINGLE_DNASE:  # its cut, at the exact base and on the right strand
            good = len(
                {(f[0], int(f[1]) if f[5] == "+" else int(f[2]) - 1, f[5]) for f in found}
                & {(f[0], f[1], f[3]) for f in truth}
            )
        else:
            good = len({(f[0], int(f[1]), int(f[2]), f[5]) for f in found} & set(truth))
        recall, precision = good / len(truth), good / len(found)
        enough = LEAST_FOUND.get(name, 0.95)
        self.expect(recall > enough and precision > 0.96, f"{name}: fragments {recall=:.3f} {precision=:.3f}")
        with_mitochondria = name.startswith(("atac", "tag", "dnase"))
        row = self.quality[name]
        different = len(truth) / self.truth[name].sequenced
        self.close(
            f"{name}: mitochondrial share",
            float(row["mitochondrial"]),
            0.25 if with_mitochondria else 0,
            0.02,
        )
        self.close(f"{name}: duplicates", float(row["duplicates"]), 1 - different, 0.02)
        self.close(f"{name}: NRF", float(row["nrf"]), different, 0.02)
        # Of single reads that begin at the same base of the same strand only one is kept, so nothing piles up.
        if name.startswith(BY_CUT) and name not in SINGLE_DNASE:
            contig, *expected = HOT_CUT[name.split("_")[0]]
            left = Counter(int(f[1]) for f in found if f[0] == contig)
            right = Counter(int(f[2]) - 1 for f in found if f[0] == contig)
            for ends, wanted in zip((left, right), expected, strict=True):
                at, number = max(ends.items(), key=lambda item: item[1])
                self.expect(at == wanted and number > 30, f"{name}: the cut at {wanted} was found at {at}")
        print(
            f"{name}: {len(found)} fragments, {recall=:.3f}, {precision=:.3f}, enrichment {row['tss_enrichment']}, FRiP {row['frip']}"
        )

    def signal(self, name: str) -> None:
        row, truth = self.quality[name], self.truth[name]
        own = regions(next((self.run / "results" / "peaks").glob(f"{name}.*Peak")))
        self.close(f"{name}: FRiP", float(row["frip"]), truth.share_in(own), 0.02)
        expected = truth.enrichment(self.genes)
        self.close(f"{name}: TSS enrichment", float(row["tss_enrichment"]), expected, 0.12 * expected)
        if truth.dnase:
            self.expect(not row["rsc"], f"{name}: a strand correlation is reported")
            single = name in SINGLE_DNASE
            self.expect((not row["fragment_length"]) == single, f"{name}: length {row['fragment_length']}")
        if name.startswith("single"):
            self.close(f"{name}: fragment length", float(row["fragment_length"]), 260, 20)

    def peaks(self, file: str, wanted: str, allowed: tuple[str, ...] = ()) -> None:
        """Every wanted place has a peak, and every peak lies at a wanted or an allowed place."""
        called = regions(self.run / file)
        places = [place for kind in (wanted, *allowed) for place in self.known[kind]]
        missed = [p for p in self.known[wanted] if not any(near(p, c) for c in called)]
        extra = [c for c in called if not any(near(p, c) for p in places)]
        print(
            f"{file}: {len(called)} peaks, {len(missed)} of {len(self.known[wanted])} missed, {len(extra)} false"
        )
        self.expect(not missed, f"{file}: missed {missed[:5]}")
        self.expect(len(extra) <= 0.03 * len(called), f"{file}: false {extra[:5]}")

    def summits(self, name: str, kind: str, distance: int) -> None:
        rows = lines(self.run / "results" / "peaks" / f"{name}.narrowPeak")
        found = [(r[0], int(r[1]) + int(r[9])) for r in rows]
        for contig, start, end in self.known[kind]:
            away = min((abs(at - (start + end) // 2) for c, at in found if c == contig), default=9**9)
            self.expect(away <= distance, f"{name}: summit is {away} bases from {contig}:{start}")

    def domains(self, name: str) -> None:
        called = regions(self.run / "results" / "peaks" / f"{name}.broadPeak")
        inside = 0
        for domain in self.known["domain"]:
            shared = sum(min(c[2], domain[2]) - max(c[1], domain[1]) for c in called if near(c, domain))
            inside += shared
            self.expect(shared > 0.9 * (domain[2] - domain[1]), f"{name}: {shared} bases of {domain} found")
        total = sum(c[2] - c[1] for c in called)
        print(f"{name}: {len(called)} broad peaks, {inside / total:.1%} of their bases in the domains")
        self.expect(inside > 0.95 * total, f"{name}: {total - inside} bases outside of the domains")

    def counts(self, name: str) -> None:
        rows = table(self.run / "results" / "counts" / f"{name}.tsv")
        samples = [column for column in rows[0] if column in self.truth]
        worst = 0.0
        for row in rows:
            region = (row["contig"], int(row["start"]), int(row["end"]))
            for sample in samples:
                # The reads of the first are widened by an estimated length; the second has fewer, see LEAST_FOUND.
                if sample.startswith("single") or sample in LEAST_FOUND:
                    continue
                expected = len(self.truth[sample].inside(region))
                away = abs(int(row[sample]) - expected)
                worst = max(worst, away / max(expected, 1))
                self.expect(
                    away <= max(4, 0.06 * expected),
                    f"{name} {region} {sample}: {row[sample]}, not {expected}",
                )
        print(f"{name}: counts of {len(rows)} peaks in {', '.join(samples)}, largest difference {worst:.1%}")

    def coverage(self, name: str) -> None:
        """bigWig averages from `bigtools bigwigaverageoverbed`, made by run.sh: name, size, covered, sum, mean"""
        for row in lines(self.run / "coverage_test" / f"{name}.tsv"):
            contig, start, end = row[0].split("_")
            expected = self.truth[name].coverage((contig, int(start), int(end)))
            self.close(
                f"{name}: coverage of {row[0]}", float(row[3]) / float(row[1]), expected, 0.06 * expected + 1
            )

    def raw_tracks(self, name: str) -> None:
        """The track must agree exactly with the fragments of the run, and nearly with those simulated."""
        row = self.tracks[name]
        cut, single = name.startswith(BY_CUT), name.startswith("single")
        found = lines(self.run / "fragments" / f"{name}.bed.gz")
        length = int(row["reads_extended_to"]) if single else 0
        if single:
            self.close(f"{name}: length of the extended reads", length, 260, 20)
            self.expect(
                row["reads_extended_to"] == self.tracks["single"]["reads_extended_to"],
                f"{name}: treatment and control were extended to different lengths",
            )

        def counted(fragments: list[Fragment], copies: list[int] | None = None) -> dict[str, list[int]]:
            spans = []
            for fragment, times in zip(fragments, copies or [1] * len(fragments), strict=True):
                contig, start, end, strand = fragment
                if cut:
                    spans += [(contig, at, at + 1, times) for at in cuts(fragment)]
                elif strand == "+":
                    spans.append((contig, start, start + length, 1))
                elif strand == "-":
                    spans.append((contig, end - length, end, 1))
                else:
                    spans.append((contig, start, end, 1))
            return depth(spans)

        def read(file: str) -> dict[str, list[int]]:
            text = lines(self.run / "coverage_test" / f"{file}.bedGraph")
            strange = {c[0] for c in text} - (set(SIZES) - {"MT"})
            self.expect(not strange, f"{file} on {strange}")
            return depth([(c[0], int(c[1]), int(c[2]), round(float(c[3]))) for c in text if c[0] in SIZES])

        dnase = name.startswith("dnase")
        places = [(f[0], int(f[1]), int(f[2]), f[5]) for f in found]
        copies = [int(f[4]) if dnase else 1 for f in found]  # only DNase-seq counts them, as ENCODE does
        track = read(f"{name}.raw.bw")
        total = sum(map(sum, track.values()))
        off = difference(track, counted(places, copies))
        self.expect(off == 0, f"{name}: raw track differs from the fragments by {off}")
        size = sum(copies) * (2 if cut and name not in SINGLE_DNASE else 1)
        if cut:
            self.expect(total == size, f"{name}: {total} cuts of {len(found)} fragments")
        wanted = {
            "file": f"{name}.raw.bw",
            "counted": "cuts" if cut else "fragments",
            "library_size": str(size),
            "several_places": f"left out (mapping quality below {QUALITY_LIMIT.get(name, 30)})",
        }
        self.expect(wanted.items() <= row.items(), f"{name}: tracks.tsv has {row}, expected {wanted}")
        self.expect(
            (row["duplicates"] == "each copy counts 1") == dnase,
            f"{name}: tracks.tsv says of duplicates: {row['duplicates']}",
        )
        self.expect((name in self.once) == dnase, f"{name}: a track without copies is there or missing")
        self.expect((name in self.smoothed) == cut, f"{name}: a smoothed track is there or missing")
        if cut:
            self.smooth(name, size, read(f"{name}.raw.smoothed.bw"), track, places, copies)
        notes = tuple(row[column] for column in ("note_treatment", "note_age")) if "note_age" in row else None
        expected = tuple(note or "-" for note in NOTES.get(name, ("", "")))
        self.expect(notes in (None, expected), f"{name}: tracks.tsv has the notes {notes}, not {expected}")
        control = row["control"]
        self.expect(
            row["control_file"] == ("-" if control == "-" else f"{control}.raw.bw"),
            f"{name}: control is {control}, its file {row['control_file']}",
        )
        compared = "truth not compared"
        if not single:  # a read shows only one end of its fragment
            simulated = self.truth[name].fragments
            sequenced = self.truth[name].copies
            true = counted(simulated, sequenced if dnase else None)
            share = difference(track, true) / sum(map(sum, true.values()))
            most = 1.2 - LEAST_FOUND[name] if name in LEAST_FOUND else 0.08
            self.expect(share < most, f"{name}: {share:.3f} of the raw track differs from the truth")
            compared = f"{share:.4f} differs from the truth"
            if dnase:  # the same comparison must notice the shift of ATAC-seq, and copies that are missing
                once, true_once = read(f"{name}.raw.once.bw"), counted(simulated)
                self.expect(once == counted(places), f"{name}: the track without copies is not that")
                number = sum(map(sum, once.values()))
                self.expect(self.once[name]["library_size"] == str(number), f"{name}: size without copies")
                for what, one, other in (
                    ("without copies", once, true_once),
                    ("with copies, from the truth without", track, true_once),
                    ("without copies, from the truth with", once, true),
                ):
                    away = difference(one, other) / sum(map(sum, other.values()))
                    good = away < most if what == "without copies" else away > 0.1
                    self.expect(good, f"{name}: {what}: {away:.3f} differs")
                    compared += f", {away:.4f} {what}"
                shifted = difference(track, counted(moved(simulated, 4), sequenced)) / sum(
                    map(sum, true.values())
                )
                self.expect(shifted > 1, f"{name}: the track fits cuts moved by 4 bases ({shifted:.3f})")
                compared += f", {shifted:.4f} from the truth moved by 4 bases"
            if name.startswith(
                "starr"
            ):  # the same comparison must notice copies, and RNA in the place of DNA
                rows = lines(self.data / "truth" / f"{name}.bed.gz")
                copies = [f for f, r in zip(simulated, rows, strict=True) for _ in range(int(r[4]))]
                other = "starr_1" if name == "starr_input" else "starr_input"
                for what, wrong in (("all copies", copies), (other, self.truth[other].fragments)):
                    away = difference(track, counted(wrong)) / sum(map(sum, true.values()))
                    self.expect(away > 0.1, f"{name}: the track also fits {what} ({away:.3f})")
                    compared += f", {away:.4f} from {what}"
        print(f"{name}: raw track of {size} {row['counted']}, sum {total}, {compared}")

    def smooth(
        self,
        name: str,
        size: int,
        found: dict[str, list[int]],
        track: dict[str, list[int]],
        places: list[Fragment],
        copies: list[int],
    ) -> None:
        """Every cut counts 1 on each of the 150 bases around it."""
        row = self.smoothed[name]
        wanted = {"counted": "smoothed cuts", "reads_extended_to": "150", "library_size": str(size)}
        self.expect(wanted.items() <= row.items(), f"{name}: tracks.tsv has {row}, expected {wanted}")

        def spread(before: int, after: int) -> dict[str, list[int]]:
            pairs = zip(places, copies, strict=True)
            return depth([(f[0], at - before, at + after, n) for f, n in pairs for at in cuts(f)])

        # The sum is the number of cuts times 150, without the bases over the ends of the contigs.
        lost = sum(
            n * (max(0, 75 - at) + max(0, at + 75 - SIZES[contig]))
            for contig, values in track.items()
            for at, n in enumerate(values)
            if n and (at < 75 or at + 75 > SIZES[contig])
        )
        total = sum(map(sum, found.values()))
        self.expect(total == 150 * size - lost, f"{name}: smoothed sum {total}, not {150 * size} - {lost}")
        off = difference(found, spread(75, 75))
        self.expect(off == 0, f"{name}: the smoothed track differs from the spread cuts by {off}")
        # The same comparison must notice another window, one that begins at the cut, and cuts that were not spread.
        text = []
        wrong = {"100 bases": spread(50, 50), "a window after the cut": spread(0, 150), "no window": track}
        for what, other in wrong.items():
            away = difference(found, other) / total
            self.expect(away > 0.1, f"{name}: the smoothed track also fits {what} ({away:.3f})")
            text.append(f"{away:.2f} from {what}")
        print(f"{name}: smoothed track, sum {total} = 150 x {size} - {lost}; differs {', '.join(text)}")

    def activity(self, name: str) -> None:
        """RNA over DNA, both per million, from the two raw tracks that tracks.tsv names."""

        def per_million(row: dict[str, str]) -> dict[str, list[float]]:
            text = lines(self.run / "coverage_test" / f"{row['file']}.bedGraph")
            track = depth([(c[0], int(c[1]), int(c[2]), round(float(c[3]))) for c in text])
            return {
                contig: [n / int(row["library_size"]) * 1e6 for n in values]
                for contig, values in track.items()
            }

        treated = self.tracks[name]
        own = next(row for row in self.tracks.values() if row["file"] == treated["control_file"])
        rna, dna = per_million(treated), per_million(own)
        found = {}
        for kind in ("active", "in_input_too"):
            places = [(c, (s + e) // 2) for c, s, e in self.known[kind]]
            sums = [
                (sum(t[c][at - 100 : at + 100]), sum(t[c][at - 100 : at + 100]))
                for t in (rna, dna)
                for c, at in places
            ]
            half = len(places)
            found[kind] = [a[0] / b[0] for a, b in zip(sums[:half], sums[half:], strict=True)]
        low, high = min(found["active"]), max(found["in_input_too"])
        print(
            f"{name}: RNA over DNA is {low:.1f} or more at active places, {high:.2f} or less where the library has more"
        )
        self.expect(low > 3, f"{name}: RNA over DNA is only {low:.1f} at an active place")
        self.expect(high < 1.5, f"{name}: RNA over DNA is {high:.1f} where only the library has more")

    def input_matters(self) -> None:
        """Called without the DNA, peaks appear where only the library has more. So the DNA was used in the run."""
        called = regions(self.run / "coverage_test" / "starr_without_input.narrowPeak")
        found = [p for p in self.known["in_input_too"] if any(near(p, c) for c in called)]
        print(
            f"starr_1 without its input: false peaks at {len(found)} of {len(self.known['in_input_too'])} such places"
        )
        self.expect(
            len(found) == len(self.known["in_input_too"]), "the input of STARR-seq makes no difference"
        )

    def sheet(self) -> None:
        rows = {row["sample"]: row for row in table(self.run / "results" / "samples.tsv")}
        self.expect(set(rows) == set(self.truth), f"results/samples.tsv has {sorted(rows)}")
        for name, row in rows.items():
            wanted = tuple(note or "-" for note in NOTES.get(name, ("", "")))
            self.expect((row["note_treatment"], row["note_age"]) == wanted, f"results/samples.tsv: {row}")
        self.expect(
            rows["atac_1"]["reads1"] == "atac_1_L1_R1.fastq.gz,atac_1_L2_R1.fastq.gz",
            f"results/samples.tsv has the files {rows['atac_1']['reads1']}",
        )

    def names(self) -> None:
        names = {r["name"]: r["ucsc"] for r in table(self.run / "results" / "coverage" / "ucsc_names.tsv")}
        wanted = {"1": "chr1", "2": "chr2", "X": "chrX", "Y": "chrY", "MT": "chrM"}
        self.expect(names == wanted, f"names of UCSC: {names}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("data", type=Path)
    parser.add_argument("run", type=Path)
    parser.add_argument("samples", nargs="*", help="only these, for a run without the others")
    args = parser.parse_args()
    check = Check(args.data, args.run)
    for name in args.samples or check.truth:
        check.fragments(name)
        if "input" not in name:
            check.signal(name)
        check.raw_tracks(name)
    check.names()
    if not args.samples:
        check.peaks("results/peaks/atac_1.narrowPeak", "open", ("one_replicate",))
        check.peaks("results/peaks/atac_2.narrowPeak", "open")
        check.peaks("results/consensus/atac.narrow.cells.narrowPeak", "open")
        check.peaks("results/peaks/dnase_1.narrowPeak", "open", ("one_replicate",))
        for name in ("dnase_2", *SINGLE_DNASE):
            check.peaks(f"results/peaks/{name}.narrowPeak", "open")
        check.peaks("results/consensus/dnase.narrow.cells.narrowPeak", "open")
        for name in ("tf_1", "tf_2", "single", "tag"):
            check.peaks(f"results/peaks/{name}.narrowPeak", "sites")
            check.summits(name, "sites", 60)
        check.peaks("results/consensus/chip.TF.narrow.cells.narrowPeak", "sites")
        check.domains("mark")
        for name in ("starr_1", "starr_2"):
            check.peaks(f"results/peaks/{name}.narrowPeak", "active")
            check.summits(name, "active", 120)
            check.activity(name)
        check.peaks("results/consensus/starr.narrow.cells.narrowPeak", "active")
        check.input_matters()
        check.sheet()
        for name in (
            "starr.narrow",
            "atac.narrow",
            "dnase.narrow",
            "chip.TF.narrow",
            "chip.MARK.broad",
            "cuttag.TF.narrow",
        ):
            check.counts(name)
        for name in ("atac_1", "dnase_1", "dnase_single", "tf_1", "starr_1"):
            check.coverage(name)
    for folder in ("fragments", "results"):
        for name in results_on_decoy(args.run / folder):
            check.expect(False, f"{folder}/{name} has results on the decoy")
    print("\n".join(check.problems) or "everything as expected")
    sys.exit(bool(check.problems))


if __name__ == "__main__":
    main()
