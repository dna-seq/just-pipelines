import importlib.util
from pathlib import Path

import polars as pl

SCRIPT = Path(__file__).parent.parent / "scripts" / "compare_cuts.py"
spec = importlib.util.spec_from_file_location("compare_cuts", SCRIPT)
compare_cuts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compare_cuts)


def places(rows: list[tuple[str, int, int, str]]) -> pl.DataFrame:
    return compare_cuts.first_bases(
        pl.LazyFrame(rows, schema=["contig", "start", "end", "strand"], orient="row")
    )


def test_reads_are_compared_by_their_first_base_and_strand() -> None:
    ours = places([("1", 100, 136, "+"), ("1", 100, 130, "+"), ("1", 300, 336, "-"), ("EBV", 5, 9, "+")])
    assert sorted(ours.select("at", "strand").rows()) == [(100, "+"), (335, "-")]
    # The other ends differ; the first bases are the same. The third read is on the other strand.
    theirs = places([("chr1", 100, 120, "+"), ("chr1", 310, 336, "-"), ("chr1", 300, 336, "+")])
    assert compare_cuts.percent_shared(ours, theirs, 0) == 100
    assert compare_cuts.percent_shared(ours, theirs, 4) == 0
    # Cuts moved inwards, as for ATAC-seq, are found again 4 bases further out.
    shifted = places([("1", 104, 136, "+"), ("1", 300, 332, "-")])
    assert compare_cuts.percent_shared(shifted, theirs, 0) == 0
    assert compare_cuts.percent_shared(shifted, theirs, -4) == 100


def test_copies_count_when_cuts_are_compared() -> None:
    rows = [("1", 100, 136, "+", 3), ("1", 300, 336, "-", 1), ("2", 5, 41, "+", 1)]
    ours = compare_cuts.first_bases(
        pl.LazyFrame(rows, schema=["contig", "start", "end", "strand", "copies"], orient="row")
    )
    assert ours["reads"].sum() == 5
    theirs = places([("chr1", 100, 136, "+")] * 4 + [("chr1", 300, 336, "-")])
    # Of the four reads at one base we have three, and the one at the other.
    assert compare_cuts.cuts_shared(ours, theirs)[:2] == (80, 80)
    once = ours.with_columns(reads=pl.lit(1, pl.Int64))
    assert compare_cuts.cuts_shared(once, theirs)[:2] == (66.67, 40)
