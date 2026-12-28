"""Compare the results of the synthetic runs with the molecules that were put in."""

import argparse
import csv
import json
import math
import re
import sys
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path

from make_data import NOTES
from synthetic import DECOY, results_on_decoy

LIBRARY = {
    "reverse": ("paired", "reverse"),
    "forward": ("paired", "forward"),
    "single": ("single", "unstranded"),
}


def table(path: Path) -> list[dict[str, str]]:
    with path.open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def matrix(path: Path, sample: str) -> dict[str, float]:
    with path.open() as stream:
        columns = next(stream).rstrip("\n").split("\t")
        rows = (line.rstrip("\n").split("\t") for line in stream)
        return {row[0]: float(row[columns.index(sample)]) for row in rows}


def correlation(pairs: list[tuple[float, float]]) -> float:
    """Pearson's r of log2(x + 1)."""
    x, y = ([math.log2(value + 1) for value in side] for side in zip(*pairs, strict=True))
    mean_x, mean_y = sum(x) / len(x), sum(y) / len(y)
    products = sum((a - mean_x) * (b - mean_y) for a, b in zip(x, y, strict=True))
    return products / math.sqrt(sum((a - mean_x) ** 2 for a in x) * sum((b - mean_y) ** 2 for b in y))


def junctions(path: Path) -> dict[tuple[str, int, int], int]:
    """Uniquely aligned reads per intron, from STAR's SJ.out.tab."""
    with path.open() as stream:
        rows = [line.split("\t") for line in stream]
    return {(row[0], int(row[1]), int(row[2])): int(row[6]) for row in rows}


Depth = dict[str, list[int]]  # reads over every base of a contig


class Changes:
    """Collects blocks; depth() then says how many of them cover each base."""

    def __init__(self, sizes: dict[str, int]) -> None:
        self.changes = {contig: [0] * (size + 1) for contig, size in sizes.items()}

    def add(self, contig: str, start: int, end: int, number: int = 1) -> None:
        self.changes[contig][start] += number
        self.changes[contig][end] -= number

    def depth(self) -> Depth:
        return {contig: list(accumulate(changes)) for contig, changes in self.changes.items()}


def bases(depth: Depth) -> int:
    return sum(map(sum, depth.values()))


def difference(one: Depth, other: Depth) -> int:
    return sum(abs(a - b) for contig in one for a, b in zip(one[contig], other[contig], strict=True))


def tracks_from_reads(
    path: Path, strandedness: str, sizes: dict[str, int]
) -> tuple[dict[str, Depth], int, int]:
    """The tracks as they should be, worked out from the alignments: flag, contig, position, CIGAR, NH.
    Also the number of reads on chromosomes, each once, and of alignments on the decoy."""
    strands = ["both"] if strandedness == "unstranded" else ["plus", "minus"]
    tracks = {f"{place}.{strand}": Changes(sizes) for place in ("unique", "multi") for strand in strands}
    reads = decoy = 0
    with path.open() as stream:
        for line in stream:
            flag_text, contig, position, cigar, hits = line.rstrip("\n").split("\t")
            if contig == DECOY:
                decoy += 1
                continue
            flag, at = int(flag_text), int(position) - 1
            reads += not flag & 0x100
            strand = "both"
            if strandedness != "unstranded":
                # The strand that read 1, or the only read, was read from.
                forward = bool(flag & 16) == bool(flag & 1 and flag & 128)
                strand = "plus" if forward == (strandedness == "forward") else "minus"
            track = tracks[f"{'unique' if hits == '1' else 'multi'}.{strand}"]
            for size, kind in re.findall(r"(\d+)([MIDNSHP=X])", cigar):
                if kind in "M=X":
                    track.add(contig, at, at + int(size))
                if kind in "MDN=X":
                    at += int(size)
    return {name: track.depth() for name, track in tracks.items()}, reads, decoy


def check_tracks(sample: str, truth: str, strandedness: str, run: Path, data: Path) -> list[str]:
    """run.sh has written the bigWig files as bedGraph, and the alignments as text, to coverage_test."""
    problems = []

    def expect(name: str, good: bool) -> None:
        print(f"  {'ok ' if good else 'BAD'} {name}")
        if not good:
            problems.append(f"{sample}: {name}")

    names = table(run / "results" / "coverage" / "ucsc_names.tsv")
    wanted_names = {"1": "chr1", "2": "chr2", "X": "chrX", "Y": "chrY", "MT": "chrM"}
    expect("names of UCSC", {row["name"]: row["ucsc"] for row in names} == wanted_names)
    with (data / "genome.fa").open() as stream:
        sizes: dict[str, int] = defaultdict(int)
        contig = ""
        for line in stream:
            if line.startswith(">"):
                contig = line[1:].split()[0]
            else:
                sizes[contig] += len(line.strip())

    folder = run / "coverage_test"
    wanted, reads, decoy = tracks_from_reads(folder / f"{sample}.reads.tsv", strandedness, sizes)
    expect(f"{decoy} alignments on the decoy, which no track may show", decoy > 0)
    rows = {
        row["file"]: row
        for row in table(run / "results" / "coverage" / "tracks.tsv")
        if row["sample"] == sample
    }
    files = {file.name for file in (run / "results" / "coverage").glob(f"{sample}.*.bw")}
    expect(
        f"tracks {', '.join(sorted(wanted))}",
        files == set(rows) == {f"{sample}.{name}.bw" for name in wanted},
    )
    words = {"unique": "left out", "multi": "each place counts 1; reads with one place are left out"}
    expect(
        "how reads with several places and copies count, in words",
        all(
            row["several_places"] == words[row["places"]] and row["duplicates"] == "each copy counts 1"
            for row in rows.values()
        ),
    )
    expect(f"library size {reads}", {row["library_size"] for row in rows.values()} == {str(reads)})
    counted = dict(
        line.split("\t") for line in (run / "qc" / f"{sample}.shares.tsv").read_text().splitlines()
    )
    expect(
        f"{counted['mapped']} mapped reads in the shares, without the decoy", counted["mapped"] == str(reads)
    )
    expect("strandedness in the table", {row["strandedness"] for row in rows.values()} == {strandedness})
    if run.name == "first":  # the other run has no notes
        note = NOTES[truth] or "-"
        sheet = {row["sample"]: row for row in table(run / "results" / "samples.tsv")}
        expect(
            f"note {note!r} in both tables",
            {r["note_treatment"] for r in [sheet[sample], *rows.values()]} == {note},
        )
    found = {}
    for name, depth in wanted.items():
        track, contigs = Changes(sizes), Counter()
        for line in (folder / f"{sample}.{name}.bw.bedGraph").read_text().splitlines():
            contig, start, end, number = line.split("\t")
            contigs[contig] += 1
            if contig in sizes:
                track.add(contig, int(start), int(end), round(float(number)))
        found[name] = track.depth()
        expect(f"{name}: only chromosomes", set(contigs) <= set(sizes))
        off = difference(found[name], depth)
        expect(f"{name}: {bases(found[name])} aligned bases, {off} differ from the CRAM file", off == 0)
        expect(f"{name}: not empty", bases(found[name]) > 0)
    if truth == "single":
        return problems
    true = {"+": Changes(sizes), "-": Changes(sizes)}
    for row in table(data / f"{truth}.depth.tsv"):
        true[row["strand"]].add(row["contig"], int(row["start"]), int(row["end"]), int(row["reads"]))
    simulated = {"plus": true["+"].depth(), "minus": true["-"].depth()}
    if strandedness == "unstranded":
        plus, minus = simulated["plus"], simulated["minus"]
        simulated = {
            "both": {c: [a + b for a, b in zip(plus[c], minus[c], strict=True)] for c in sizes},
        }
    for strand, depth in simulated.items():
        share = difference(found[f"unique.{strand}"], depth) / bases(depth)
        expect(f"unique.{strand}: {share:.4f} of the simulated bases differ, at most 0.05", share <= 0.05)
    return problems


def check(sample: str, truth: str, strandedness: str, results: Path, data: Path) -> list[str]:
    problems = []

    def expect(name: str, value: float, low: float, high: float) -> None:
        good = low <= value <= high
        print(f"  {'ok ' if good else 'BAD'} {name}: {value:.4g} (expected {low:.4g} to {high:.4g})")
        if not good:
            problems.append(f"{sample}: {name}")

    print(f"{sample}, made as {truth}")
    transcripts = table(data / f"{truth}.transcripts.tsv")
    genes: dict[str, float] = {}
    for row in transcripts:
        genes[row["gene"]] = genes.get(row["gene"], 0) + float(row["fragments"])

    counts = matrix(results / "gene_counts.tsv", sample)
    pairs = [(true, counts[gene]) for gene, true in genes.items() if true >= 10]
    expect("genes, correlation of counts", correlation(pairs), 0.995, 1)
    worst = max((abs(counts[gene] - true) / true, gene) for gene, true in genes.items() if true >= 200)
    expect(f"genes with 200 fragments or more, largest error ({worst[1]})", worst[0], 0, 0.1)
    expect("share of all fragments counted", sum(counts.values()) / sum(genes.values()), 0.98, 1.02)

    # A molecule that the annotation does not know is counted for its nearest relatives, so these genes are left
    # out. salmon sets some rare isoforms to 0. A correlation of logarithms would mostly show those few, so
    # this counts the fragments that went to a wrong transcript.
    unknown = {row["gene"] for row in transcripts if row["annotated"] == "0"}
    known = [row for row in transcripts if row["gene"] not in unknown]
    for name, column in (("counts", "fragments"), ("TPM", "tpm")):
        found = matrix(results / f"transcript_{name.lower()}.tsv", sample)
        moved = sum(abs(found[row["transcript"]] - float(row[column])) for row in known) / 2
        total = sum(float(row[column]) for row in known)
        expect(f"share of {name} given to a wrong transcript", moved / total, 0, 0.03)

    true_junctions = {
        (row["contig"], int(row["start"]), int(row["end"])): row
        for row in table(data / f"{truth}.junctions.tsv")
    }
    found_junctions = junctions(results / "junctions" / f"{sample}.SJ.out.tab")
    for kind, name in (("1", "annotated"), ("0", "new")):
        wanted = [
            key for key, r in true_junctions.items() if r["annotated"] == kind and int(r["fragments"]) >= 20
        ]
        seen = sum(found_junctions.get(key, 0) > 0 for key in wanted)
        expect(
            f"{name} junctions with 20 fragments or more found, of {len(wanted)}", seen / len(wanted), 0.99, 1
        )
    false = [key for key, reads in found_junctions.items() if reads >= 3 and key not in true_junctions]
    expect("false junctions with 3 reads or more", len(false), 0, 2)

    row = next(row for row in table(results / "quality.tsv") if row["sample"] == sample)
    layout = LIBRARY[truth][0]
    for name, value in (("layout", layout), ("strandedness", strandedness)):
        print(f"  {'ok ' if row[name] == value else 'BAD'} {name}: {row[name]} (expected {value})")
        if row[name] != value:
            problems.append(f"{sample}: {name}")
    shares = {
        line[0]: float(line[1]) for line in csv.reader((data / f"{truth}.shares.tsv").open(), delimiter="\t")
    }
    expect("ribosomal share", float(row["ribosomal"]) - shares["rrna"], -0.005, 0.005)
    expect("mitochondrial share", float(row["mitochondrial"]) - shares["mitochondrial"], -0.005, 0.005)
    if layout == "paired":  # single reads of so few genes start at the same base by chance
        expect("duplicates", float(row["duplicates"]) - shares["duplicates"], -0.005, 0.005)
    expect("exonic share", float(row["exonic"]), 1 - 2 * shares["background"], 1)
    expect("transcript integrity", float(row["transcript_integrity"]), 80, 100)
    return problems


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("run", type=Path)
    parser.add_argument("samples", nargs="+", help="SAMPLE, or SAMPLE:TRUTH, or SAMPLE:TRUTH:STRANDEDNESS")
    args = parser.parse_args()

    problems = []
    for entry in args.samples:
        sample, truth, strandedness, *_ = [*entry.split(":"), "", ""]
        truth = truth or sample
        strandedness = strandedness or LIBRARY[truth][1]
        problems += check(sample, truth, strandedness, args.run / "results", args.data)
        problems += check_tracks(sample, truth, strandedness, args.run, args.data)
    problems += [f"{name} has results on the decoy" for name in results_on_decoy(args.run / "results")]
    report = args.run / "results" / "quality_report_data" / "multiqc_data.json"
    if not report.is_file() or not (args.run / "results" / "quality_report.html").is_file():
        problems.append("no quality report")
    else:
        plotted = json.loads(report.read_text())["report_saved_raw_data"]["qualimap_rnaseq_cov_hist"]
        if missing := {entry.split(":")[0] for entry in args.samples} - set(plotted):
            problems.append(f"the plot of the coverage along the genes lacks {', '.join(sorted(missing))}")
    print("FAILED: " + "; ".join(problems) if problems else "All checks passed")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
