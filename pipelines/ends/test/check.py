"""Compare the tracks of the synthetic runs with the RNAs that were put in, base by base."""

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

from synthetic import DECOY, results_on_decoy

Track = Counter[tuple[str, int]]  # contig and 0-based base: RNAs that start there
TRACKS = [(place, strand) for place in ("unique", "multi") for strand in ("plus", "minus")]
MOST = 0.02  # of the RNAs may be missing or at another base


def table(path: Path) -> list[dict[str, str]]:
    with path.open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def read_track(path: Path) -> Track:
    """A bigWig file as bedGraph. Neighbours with the same count can be one line."""
    track: Track = Counter()
    for line in path.read_text().splitlines():
        contig, start, end, value = line.split("\t")
        assert float(value).is_integer(), "raw counts are whole numbers"
        if float(value):
            track.update({(contig, at): int(float(value)) for at in range(int(start), int(end))})
    return track


def read_truth(path: Path) -> dict[tuple[str, str], Track]:
    tracks: dict[tuple[str, str], Track] = {names: Counter() for names in TRACKS}
    for row in table(path):
        tracks[row["place"], row["strand"]][row["contig"], int(row["at"])] = int(row["rnas"])
    return tracks


def off(found: Track, true: Track) -> float:
    """Share of the RNAs that are missing or too many at a base. An RNA at a wrong base counts twice."""
    return sum(abs(found[at] - true[at]) for at in found.keys() | true.keys()) / true.total()


def check(sample: str, truth_name: str, run: Path, data: Path) -> list[str]:
    problems = []

    def expect(name: str, good: bool) -> None:
        print(f"  {'ok ' if good else 'BAD'} {name}")
        if not good:
            problems.append(f"{sample}: {name}")

    def between(name: str, value: float, low: float, high: float) -> None:
        expect(f"{name}: {value:.4g} (expected {low:.4g} to {high:.4g})", low <= value <= high)

    print(f"{sample}, made as {truth_name}")
    coverage, folder = run / "results" / "coverage", run / "coverage_test"
    truth = read_truth(data / f"{truth_name}.truth.tsv")
    summary = {
        row[0]: float(row[1])
        for row in csv.reader((data / f"{truth_name}.summary.tsv").open(), delimiter="\t")
    }
    found = {names: read_track(folder / f"{sample}.{'.'.join(names)}.bw.bedGraph") for names in TRACKS}
    for names, true in truth.items():
        name = ".".join(names)
        between(f"{name}: share of {true.total()} RNAs not at their base", off(found[names], true), 0, MOST)
        strong = {at: number for at, number in true.items() if number >= 200}
        worst = max((abs(found[names][at] / number - 1) for at, number in strong.items()), default=0)
        between(f"{name}: largest error of the {len(strong)} bases with 200 RNAs or more", worst, 0, 0.03)
        expect(f"{name}: nothing on the decoy", not any(contig == DECOY for contig, _ in found[names]))

    # The same comparison has to fail when something is wrong.
    swapped = off(found["unique", "minus"], truth["unique", "plus"])
    expect(f"with plus and minus exchanged {swapped:.2f} would be off", swapped > 0.5)
    without = folder / f"{sample}.unique.plus.no_cap_g.tsv"
    if without.is_file():
        for strand in ("plus", "minus"):
            kept = off(read_track(folder / f"{sample}.unique.{strand}.no_cap_g.tsv"), truth["unique", strand])
            expect(f"unique.{strand}: with the extra G left in {kept:.2f} would be off", kept > 0.5)
    elif truth_name in ("cage", "rampage"):
        problems.append(f"{sample}: no tracks with the extra G left in")

    rows = [row for row in table(coverage / "tracks.tsv") if row["sample"] == sample]
    expect(
        "four tracks in the table",
        {row["file"] for row in rows} == {f"{sample}.{a}.{b}.bw" for a, b in TRACKS},
    )
    sizes = {int(row["library_size"]) for row in rows}
    expect("one library size", len(sizes) == 1)
    between("library size, compared with the RNAs", sizes.pop() / summary["rnas"], 1 - MOST, 1)
    names = {row["name"]: row["ucsc"] for row in table(coverage / "ucsc_names.tsv")}
    expect("names of UCSC", names == {"1": "chr1", "2": "chr2", "X": "chrX", "Y": "chrY", "MT": "chrM"})

    row = next(row for row in table(run / "results" / "quality.tsv") if row["sample"] == sample)
    # The starts inside of genes, and all random ones, are not near an annotated start.
    between("share near annotated starts", float(row["near_starts"]), 0.75, 1 - summary["background"])
    between("share on the right strand", float(row["right_strand"]), 0.98, 1)
    between("ribosomal share", float(row["ribosomal"]) - summary["rrna"], -0.005, 0.005)
    copies = 1 - summary["rnas"] / summary["reads"]
    between("copies found by their UMI", float(row["umi_copies"]) - copies, -0.005, 0.005)
    return problems


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("run", type=Path)
    parser.add_argument("samples", nargs="+", help="SAMPLE, or SAMPLE:TRUTH")
    args = parser.parse_args()

    problems = []
    for entry in args.samples:
        sample, _, truth = entry.partition(":")
        problems += check(sample, truth or sample, args.run, args.data)
    decoy_reads = {
        row[0]: int(row[1])
        for row in csv.reader((args.run / "coverage_test/decoy.tsv").open(), delimiter="\t")
    }
    print(f"reads on the decoy: {decoy_reads}")
    if not all(decoy_reads.values()):
        problems.append("no reads on the decoy, so its absence from the results means nothing")
    problems += [f"{name} has results on the decoy" for name in results_on_decoy(args.run / "results")]
    if not (args.run / "results" / "quality_report.html").is_file():
        problems.append("no quality report")
    print("FAILED: " + "; ".join(problems) if problems else "All checks passed")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
