"""Compare the results of the synthetic runs with the molecules that were put in."""

import argparse
import csv
import math
import sys
from pathlib import Path

from synthetic import results_on_decoy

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
        problems += check(sample, truth, strandedness or LIBRARY[truth][1], args.run / "results", args.data)
    problems += [f"{name} has results on the decoy" for name in results_on_decoy(args.run / "results")]
    if not (args.run / "results" / "quality_report.html").is_file():
        problems.append("no quality report")
    print("FAILED: " + "; ".join(problems) if problems else "All checks passed")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
