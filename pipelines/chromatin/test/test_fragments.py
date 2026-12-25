import gzip
import random
from pathlib import Path

import consensus
import numpy as np
import pandas as pd
import pytest
import signal_quality
from fragments_io import Fragments, count, cuts, read_fragments


def pairs(rows: list[tuple[int, int]]) -> Fragments:
    start, end = (np.array(column) for column in zip(*rows, strict=True))
    return Fragments(start, end, np.ones(len(rows), int), np.zeros(len(rows), int))


def test_fragments_are_read_per_contig(tmp_path: Path) -> None:
    file = tmp_path / "a.bed.gz"
    file.write_bytes(gzip.compress(b"1\t5\t9\t.\t2\t.\n1\t7\t12\t.\t1\t+\nX\t0\t4\t.\t1\t-\n"))
    found = read_fragments(file)
    assert found["1"].start.tolist() == [5, 7]
    assert found["1"].copies.tolist() == [2, 1]
    assert (found["1"].strand.tolist(), found["X"].strand.tolist()) == ([0, 1], [-1])
    assert sorted(cuts(found["1"]).tolist()) == [5, 7, 8]  # both ends of the pair, the first base of the read
    file.write_bytes(gzip.compress(b""))
    assert read_fragments(file) == {}


@pytest.mark.parametrize("by_cut", [False, True])
def test_counting_agrees_with_a_simple_loop(by_cut: bool) -> None:
    rng = random.Random(1)
    rows = sorted((s, s + rng.randrange(1, 60)) for s in (rng.randrange(1000) for _ in range(300)))
    regions = [(100, 130), (130, 131), (400, 500), (505, 520), (990, 2000)]

    def hit(fragment: tuple[int, int], region: tuple[int, int]) -> bool:
        if by_cut:
            return any(region[0] <= cut < region[1] for cut in (fragment[0], fragment[1] - 1))
        return fragment[0] < region[1] and fragment[1] > region[0]

    starts, ends = (np.array(column) for column in zip(*regions, strict=True))
    numbers, inside = count(pairs(rows), starts, ends, 0, by_cut)
    assert numbers.tolist() == [sum(hit(f, r) for f in rows) for r in regions]
    assert inside == sum(any(hit(f, r) for r in regions) for f in rows)


def test_single_reads_are_made_as_long_as_the_fragments() -> None:
    reads = Fragments(np.array([100, 100]), np.array([150, 150]), np.ones(2, int), np.array([1, -1]))
    ahead, behind = (np.array([190]), np.array([200])), (np.array([20]), np.array([51]))
    assert count(reads, *ahead, 200, False)[0].tolist() == [1]
    assert count(reads, *behind, 100, False)[0].tolist() == [1]


def test_complexity_of_a_library() -> None:
    assert signal_quality.complexity(np.array([1, 1, 1, 2, 5])) == {"nrf": 0.5, "pbc1": 0.6, "pbc2": 3}
    assert signal_quality.complexity(np.array([], int))["nrf"] is None


def test_distance_between_strands_is_the_fragment_length() -> None:
    rng = np.random.default_rng(1)
    sites = np.repeat(rng.integers(1_000, 990_000, 100), 100)
    start = sites - rng.integers(0, 180, len(sites))
    left = rng.random(len(sites)) < 0.5
    reads = Fragments(
        np.where(left, start, start + 130),
        np.where(left, start + 50, start + 180),
        np.ones(len(sites), int),
        np.where(left, 1, -1),
    )
    found = signal_quality.strand_correlation({"1": reads}, 1_000_000, 50)
    assert abs(found["fragment_length"] - 180) <= 10


def test_signal_at_gene_starts(tmp_path: Path) -> None:
    gtf = tmp_path / "g.gtf"
    gtf.write_text(
        '1\tx\tgene\t5001\t9000\t.\t+\t.\tgene_id "a"; gene_biotype "protein_coding";\n'
        '1\tx\tgene\t12001\t20001\t.\t-\t.\tgene_id "b"; gene_type "protein_coding";\n'
        '1\tx\tgene\t70001\t80001\t.\t-\t.\tgene_id "c"; gene_biotype "lncRNA";\n'
    )
    starts = signal_quality.gene_starts(gtf)
    assert starts["1"].tolist() == [[5000, 1], [20000, -1]]
    even = np.arange(0, 30_000, 10)
    extra = np.concatenate([np.arange(s, s + 100) for s in (5_000, 19_901)])  # downstream of both
    found = signal_quality.tss_enrichment({"1": np.concatenate([even, extra])}, starts)
    assert found["score"] == pytest.approx(11, rel=0.05)
    assert found["profile"][-1000] == pytest.approx(1)
    assert signal_quality.tss_enrichment({}, starts)["score"] is None


def test_replicates_must_support_a_peak() -> None:
    columns = ["contig", "start", "end"]
    pooled = pd.DataFrame([("1", 100, 200), ("1", 500, 600), ("2", 100, 200), ("3", 0, 9)], columns=columns)
    own = pd.DataFrame([("1", 160, 400), ("1", 540, 560), ("2", 140, 900)], columns=columns)
    assert consensus.supported(pooled, own).tolist() == [False, True, True, False]


def test_overlapping_peaks_are_joined() -> None:
    columns = ["contig", "start", "end"]
    one = pd.DataFrame([("1", 100, 500), ("1", 500, 600), ("2", 0, 9)], columns=columns)
    two = pd.DataFrame([("1", 120, 130), ("1", 450, 480), ("2", 5, 20)], columns=columns)
    rows = consensus.join([one, two]).itertuples(index=False, name=None)
    assert list(rows) == [("1", 100, 500), ("1", 500, 600), ("2", 0, 20)]
    assert consensus.join([one.iloc[:0], two.iloc[:0]]).empty
