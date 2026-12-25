"""Quality of one sample from its fragments, before any peak is called. Writes one JSON file.

library complexity   ENCODE's NRF, PBC1 and PBC2
fragment sizes       pairs only
TSS enrichment       how much more signal there is at gene starts than 2 kb away
strand correlation   NSC, RSC and the fragment length, from the distance between the two strands
"""

import argparse
import json
import re
from pathlib import Path

import numpy as np
from fragments_io import Fragments, cuts, extend, read_counts, read_fragments

FLANK = 2000  # bases on each side of a gene start
SMOOTH = 100
LONGEST = 600  # longest distance between the strands that is looked at
ENOUGH = 15_000_000  # reads used for the strand correlation
TYPICAL = 200  # fragment length if the data do not show it


def complexity(copies: np.ndarray) -> dict[str, float | None]:
    """NRF: different / all. PBC1: seen once / different. PBC2: seen once / seen twice."""
    different, once, twice = len(copies), int((copies == 1).sum()), int((copies == 2).sum())
    return {
        "nrf": different / int(copies.sum()) if different else None,
        "pbc1": once / different if different else None,
        "pbc2": once / twice if twice else None,
    }


def fragment_sizes(fragments: dict[str, Fragments]) -> dict:
    sizes = np.concatenate([f.end - f.start for f in fragments.values()] or [np.empty(0, int)])
    if not len(sizes):
        return {}
    histogram = np.bincount(np.minimum(sizes, 1000), minlength=1001)
    share = histogram / len(sizes)
    return {
        "median": int(np.median(sizes)),
        "below_100": float(share[:100].sum()),  # between nucleosomes
        "from_180_to_247": float(share[180:248].sum()),  # around one nucleosome
        "histogram": histogram[:1000].tolist(),
    }


def gene_starts(gtf: Path) -> dict[str, np.ndarray]:
    """First base (from 0) and strand of every gene; of protein-coding genes if the file says which they are."""
    found: dict[bool, dict[str, set[tuple[int, int]]]] = {True: {}, False: {}}
    with gtf.open() as stream:
        for line in stream:
            cells = line.split("\t")
            if len(cells) < 9 or cells[2] != "gene":
                continue
            start = (int(cells[3]) - 1, 1) if cells[6] != "-" else (int(cells[4]) - 1, -1)
            coding = re.search(r'gene_(?:bio)?type "protein_coding"', cells[8]) is not None
            for kind in {coding, False}:
                found[kind].setdefault(cells[0], set()).add(start)
    chosen = found[True] or found[False]
    return {contig: np.array(sorted(starts)) for contig, starts in chosen.items()}


def tss_enrichment(points: dict[str, np.ndarray], starts: dict[str, np.ndarray]) -> dict:
    """Average signal around gene starts, divided by that of the outermost 100 bases on both sides."""
    profile = np.zeros(2 * FLANK + 1)
    for contig, genes in starts.items():
        if contig not in points:
            continue
        here = np.sort(points[contig])
        first = np.searchsorted(here, genes[:, 0] - FLANK, "left")
        number = np.searchsorted(here, genes[:, 0] + FLANK, "right") - first
        which = np.repeat(np.arange(len(genes)), number)
        index = np.arange(number.sum()) - np.repeat(np.cumsum(number) - number, number) + first[which]
        distance = (here[index] - genes[which, 0]) * genes[which, 1]
        profile += np.bincount(distance + FLANK, minlength=len(profile))
    background = (profile[:100].sum() + profile[-100:].sum()) / 200
    if not background:
        return {"score": None, "profile": {}}
    smooth = np.convolve(profile / background, np.ones(SMOOTH) / SMOOTH, "valid")
    middle = np.arange(len(smooth)) - FLANK + SMOOTH // 2
    return {
        "score": float(smooth.max()),
        "profile": {
            int(d): round(float(value), 3) for d, value in zip(middle, smooth, strict=True) if d % 20 == 0
        },
    }


def strand_distances(plus: np.ndarray, minus: np.ndarray) -> np.ndarray:
    """For each distance up to LONGEST: number of pairs of a plus and a minus position that far apart."""
    result = np.zeros(LONGEST + 1, np.int64)
    index = np.searchsorted(minus, plus)
    while len(plus):
        inside = index < len(minus)
        plus, index = plus[inside], index[inside]
        distance = minus[index] - plus
        near = distance <= LONGEST
        plus, index = plus[near], index[near] + 1
        result += np.bincount(distance[near], minlength=LONGEST + 1)
    return result


def strand_correlation(fragments: dict[str, Fragments], genome_size: int, read_length: int) -> dict:
    """Pearson correlation of the first bases on both strands, for every distance between them.

    Of a pair only one end is used, alternately the left and the right one, as if it were a single
    read. Otherwise the two ends of each pair would only show their own distance.
    """
    total = sum(len(f.start) for f in fragments.values())
    step = max(1, total // ENOUGH)
    pairs, positions = np.zeros(LONGEST + 1, np.int64), [0, 0]
    for f in fragments.values():
        turn = np.where(f.strand == 0, np.where(np.arange(len(f.start)) % 2, 1, -1), f.strand)
        used = np.arange(len(f.start)) // 2 % step == 0
        plus = np.unique(f.start[used & (turn > 0)])
        minus = np.unique(f.end[used & (turn < 0)] - 1)
        pairs += strand_distances(plus, minus)
        positions[0] += len(plus)
        positions[1] += len(minus)
    share = [n / genome_size for n in positions]
    if not all(share):
        return {"fragment_length": TYPICAL, "nsc": None, "rsc": None, "profile": {}}
    spread = np.sqrt(share[0] * (1 - share[0]) * share[1] * (1 - share[1]))
    correlation = (pairs / genome_size - share[0] * share[1]) / spread
    correlation = np.convolve(np.pad(correlation, 5, "edge"), np.ones(11) / 11, "valid")
    # Repeats make a second, false peak at the read length.
    allowed = np.arange(LONGEST + 1) >= 50
    allowed[max(0, read_length - 10) : read_length + 11] = False
    best = int(np.flatnonzero(allowed)[np.argmax(correlation[allowed])])
    typical, noise = np.median(correlation[allowed]), np.abs(np.diff(correlation[allowed])).max()
    if correlation[best] - typical < 3 * noise:  # no clear peak, as in most controls
        best = TYPICAL - 1
    lowest = float(correlation.min())
    at_read_length = float(correlation[min(read_length, LONGEST)])
    top = float(correlation[best])
    return {
        "fragment_length": best + 1,
        "nsc": top / lowest if lowest > 0 else None,
        "rsc": (top - lowest) / (at_read_length - lowest) if at_read_length > lowest else None,
        "profile": {d: round(float(correlation[d]), 6) for d in range(0, LONGEST + 1, 5)},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("sample")
    parser.add_argument("assay")
    parser.add_argument("fragments", type=Path)
    parser.add_argument("counts", type=Path)
    parser.add_argument("genes", type=Path, help="GTF, may be empty")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    counts = read_counts(args.counts)
    fragments = read_fragments(args.fragments)
    result: dict = {"sample": args.sample, "assay": args.assay} | counts
    result |= complexity(np.concatenate([f.copies for f in fragments.values()] or [np.empty(0, int)]))
    strands = strand_correlation(fragments, counts["effective_genome_size"], counts["read_length"])
    if counts["paired"]:
        result["sizes"] = fragment_sizes(fragments)
        strands["fragment_length"] = result["sizes"].get("median", TYPICAL)
    result["strands"] = strands

    if args.assay == "atac":
        points = {contig: cuts(f) for contig, f in fragments.items()}
    else:
        ends = {contig: extend(f, strands["fragment_length"]) for contig, f in fragments.items()}
        points = {contig: (start + end) // 2 for contig, (start, end) in ends.items()}
    result["tss"] = tss_enrichment(points, gene_starts(args.genes))
    args.output.write_text(json.dumps(result) + "\n")
    shown = {key: value for key, value in result.items() if not isinstance(value, dict)}
    print(json.dumps(shown | {"fragment_length": strands["fragment_length"], "tss": result["tss"]["score"]}))


if __name__ == "__main__":
    main()
