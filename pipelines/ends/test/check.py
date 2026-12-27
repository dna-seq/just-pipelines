"""Compare the tracks of the synthetic runs with the RNAs that were put in, base by base. For eCLIP, with the crosslinked bases."""

import argparse
import csv
import gzip
import sys
from collections import Counter
from pathlib import Path

from synthetic import DECOY, results_on_decoy

Track = Counter[tuple[str, int]]  # contig and 0-based base: RNAs that start there
TRACKS = [(place, strand) for place in ("unique", "multi") for strand in ("plus", "minus")]
MOST = 0.02  # of the RNAs may be missing or at another base
# RNAs with one true place whose short reads fit elsewhere too. They leave `unique` and appear in `multi`, which is much
# smaller, so there the allowance has to grow with the number of RNAs in `unique`, but not without an end.
STRAY, MOST_MULTI = 0.002, 0.05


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


def binding(track: Track, sites: Track) -> float:
    """Share of the counts that lie on the bases where the protein was crosslinked."""
    return sum(track[at] for at in sites) / track.total()


def moved(track: Track, bases: int) -> Track:
    return Counter({(contig, at + bases): number for (contig, at), number in track.items()})


def off(found: Track, true: Track) -> float:
    """Share of the RNAs that are missing or too many at a base. An RNA at a wrong base counts twice."""
    return sum(abs(found[at] - true[at]) for at in found.keys() | true.keys()) / true.total()


def check_roles(
    sample: str, role: str, run: Path, data: Path, found: dict, truth_name: str, folder: Path
) -> list[str]:
    """The sample and its input stay apart, in the tracks, in the table of tracks and in the table of ratios."""
    problems = []

    def expect(name: str, good: bool) -> None:
        print(f"  {'ok ' if good else 'BAD'} {name}")
        if not good:
            problems.append(name)

    sites = {strand: Counter() for strand in ("plus", "minus")}
    for row in table(data / "sites.tsv"):
        if row["copies"] == "0":
            sites[row["strand"]][row["contig"], int(row["at"])] = 1
    on = {strand: binding(found["unique", strand], sites[strand]) for strand in sites}
    for strand, value in on.items():
        # 60 % of the molecules are bound and 70 % of those stop at the crosslink. In the input there are none.
        low, high = (0.25, 0.55) if role == "ip" else (0, 0.02)
        expect(
            f"unique.{strand}: {value:.3f} on crosslinked bases (expected {low} to {high})",
            low <= value <= high,
        )
    rows = [row for row in table(run / "results/coverage/tracks.tsv") if row["sample"] == sample]
    expect(f"the table calls it {role}", {row["role"] for row in rows} == {role})
    if role == "input":
        named = {row["input_of"] for row in rows}
        expect(f"the table says which sample it belongs to: {named}", len(named) == 1 and "-" not in named)
        return problems

    control = next(row["control"] for row in rows)
    expect(
        "each track names the track of its input",
        all(
            row["control_file"] == f"{control}.input.{row['places']}.{row['strand']}.bw"
            and row["input_of"] == "-"
            for row in rows
        ),
    )
    for strand, places in sites.items():
        track = read_track(folder / f"{control}.input.unique.{strand}.bw.bedGraph")
        true = read_truth(data / f"{truth_name}.truth.tsv")["unique", strand]
        expect(
            f"unique.{strand}: the input is not the sample: {off(track, true):.2f} is off",
            off(track, true) > 0.5,
        )
        expect(
            f"unique.{strand}: the input taken for binding would be seen: {binding(track, places):.3f} on sites",
            binding(track, places) < 0.02,
        )
    with gzip.open(run / f"results/input_ratio/{sample}.input_ratio.tsv.gz", "rt") as stream:
        ratios = list(csv.DictReader(stream, delimiter="\t"))
    for column, tracks in (("ip_count", f"{sample}.ip"), ("input_count", f"{control}.input")):
        total = sum(read_track(folder / f"{tracks}.unique.{strand}.bw.bedGraph").total() for strand in sites)
        expect(
            f"{column} of the ratio table is the sum of the tracks",
            total == sum(int(r[column]) for r in ratios),
        )
    here = {(r["strand"], r["contig"], int(at)) for r in ratios if float(r["log2_ratio"]) > 1
            for at in range(int(r["start"]), int(r["end"]))}  # fmt: skip
    strong = [(strand, *at) for strand in sites for at in sites[strand] if found["unique", strand][at] >= 100]
    share = sum(site in here for site in strong) / len(strong)
    expect(f"{share:.2f} of {len(strong)} strong sites have a ratio above 2", share >= 0.95)
    return problems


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
    role = {"eclip": "ip", "seclip": "ip", "eclip_input": "input", "seclip_input": "input"}.get(
        truth_name, "-"
    )
    prefix = (
        sample if role == "-" else f"{sample}.{role}"
    )  # nobody can take an input for a signal by its name
    found = {names: read_track(folder / f"{prefix}.{'.'.join(names)}.bw.bedGraph") for names in TRACKS}
    for names, true in truth.items():
        name = ".".join(names)
        most = MOST
        if names[0] == "multi":
            most = min(MOST + STRAY * truth["unique", names[1]].total() / true.total(), MOST_MULTI)
        between(f"{name}: share of {true.total()} RNAs not at their base", off(found[names], true), 0, most)
        strong = {at: number for at, number in true.items() if number >= 200}
        worst = max((abs(found[names][at] / number - 1) for at, number in strong.items()), default=0)
        between(f"{name}: largest error of the {len(strong)} bases with 200 RNAs or more", worst, 0, 0.03)
        expect(f"{name}: nothing on the decoy", not any(contig == DECOY for contig, _ in found[names]))

    # The same comparison has to fail when something is wrong.
    swapped = off(found["unique", "minus"], truth["unique", "plus"])
    expect(f"with plus and minus exchanged {swapped:.2f} would be off", swapped > 0.5)
    if role != "-":
        for names, true in truth.items():
            name = ".".join(names)
            for bases in (-1, 1):
                wrong = off(moved(found[names], bases), true)
                # The background lies everywhere, so a part of it still fits after a move.
                expect(f"{name}: moved by {bases} base {wrong:.2f} would be off", wrong > 0.3)
        for strand in ("plus", "minus"):
            kept = off(read_track(folder / f"{sample}.unique.{strand}.copies.tsv"), truth["unique", strand])
            expect(f"unique.{strand}: with the copies of the PCR left in {kept:.2f} would be off", kept > 0.5)
        problems += [
            f"{sample}: {p}" for p in check_roles(sample, role, run, data, found, truth_name, folder)
        ]
    without = folder / f"{sample}.unique.plus.no_cap_g.tsv"
    if without.is_file():
        for strand in ("plus", "minus"):
            kept = off(read_track(folder / f"{sample}.unique.{strand}.no_cap_g.tsv"), truth["unique", strand])
            expect(f"unique.{strand}: with the extra G left in {kept:.2f} would be off", kept > 0.5)
    elif truth_name in ("cage", "rampage", "cage_linker"):
        problems.append(f"{sample}: no tracks with the extra G left in")

    halves = sorted(folder.glob(f"{sample}.unique.*.half?.tsv"))
    for file in halves:
        strand, half = file.name.split(".")[-3:-1]
        lost = off(read_track(file), truth["unique", strand])
        expect(
            f"unique.{strand}: with the barcode of read {half[-1]} only {lost:.2f} would be off", lost > 0.1
        )
    if truth_name == "procap_both" and len(halves) != 4:
        problems.append(f"{sample}: no tracks with half of the barcode")

    rows = [row for row in table(coverage / "tracks.tsv") if row["sample"] == sample]
    expect(
        "four tracks in the table",
        {row["file"] for row in rows} == {f"{prefix}.{a}.{b}.bw" for a, b in TRACKS},
    )
    words = {"unique": "left out", "multi": "each place counts 1; reads with one place are left out"}
    expect(
        "how reads with several places count, in words",
        all(row["several_places"] == words[row["places"]] for row in rows),
    )
    barcode = {row["duplicates"] for row in rows} == {"copies with the same barcode count 1"}
    expect("what the table says about copies", barcode == (summary["reads"] > summary["rnas"]))
    sizes = {int(row["library_size"]) for row in rows}
    expect("one library size", len(sizes) == 1)
    # A sequencing error can move the other end of a pair: across an intron, or because an adapter that is there twice
    # is not recognized. Such a copy counts again.
    most = 1.002 if summary["reads"] > summary["rnas"] else 1
    between("library size, compared with the RNAs", sizes.pop() / summary["rnas"], 1 - MOST, most)
    names = {row["name"]: row["ucsc"] for row in table(coverage / "ucsc_names.tsv")}
    expect("names of UCSC", names == {"1": "chr1", "2": "chr2", "X": "chrX", "Y": "chrY", "MT": "chrM"})

    row = next(row for row in table(run / "results" / "quality.tsv") if row["sample"] == sample)
    if role == "-":
        # The starts inside of genes, and all random ones, are not near an annotated start.
        between("share near annotated starts", float(row["near_starts"]), 0.75, 1 - summary["background"])
        between("share on the right strand", float(row["right_strand"]), 0.98, 1)
    else:
        between("share on the strand of the gene", float(row["gene_strand"]), 0.99, 1)
    between("ribosomal share", float(row["ribosomal"]) - summary["rrna"], -0.005, 0.005)
    # A single read of 65 bases after the random barcode reaches five or more bases of the barcode in fragments up to 58
    # of 25 to 180 bases; the inputs have no such barcode, and in pairs it is not looked for.
    if truth_name == "seclip":
        between(
            "share with the barcode of the sample",
            float(row["sample_barcode"].replace("NA", "0")),
            0.20,
            0.24,
        )
    else:
        wanted = "0.0" if truth_name == "seclip_input" else "NA"
        expect(f"share with a barcode of the sample is {wanted}", row["sample_barcode"] == wanted)
    expect("no linker is left on the reads", row["linker_left"] == "0")
    lines = 0
    for file in data.glob(f"{truth_name}_L?_R1.fastq.gz"):
        with gzip.open(file) as stream:
            lines += sum(1 for _ in stream)
    expect(f"all {lines // 4} raw reads counted", int(row["raw_reads"]) == lines // 4)
    if "umi" in truth_name or "both" in truth_name or "eclip" in truth_name:
        between("different ends", int(row["different_ends"]) / summary["rnas"], 1 - MOST, 1.002)
    elif truth_name in ("cage", "cage_linker"):
        expect("different ends of single reads are not known", row["different_ends"] == "NA")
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
