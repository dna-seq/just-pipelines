import math

import contacts_report as report
import pytest


def test_possible_pairs_agree_with_counting() -> None:
    lengths = [7, 20, 1]
    for start in range(22):
        for end in range(start + 1, 25):
            counted = sum(
                start <= b - a < end for length in lengths for a in range(length) for b in range(a, length)
            )
            assert report.possible_pairs(lengths, start, end) == counted


def simulated(power: float) -> dict:
    lengths = {"1": 50_000_000, "2": 20_000_000}
    borders = [0, *(round(10 ** (n / 8)) for n in range(16, 65))]
    counts = {}
    for start, end in zip(borders, [*borders[1:], 10**9], strict=True):
        possible = report.possible_pairs(list(lengths.values()), start, end)
        counts[str(start)] = round(possible * math.sqrt(max(start, 1) * (end - 1)) ** power * 100)
    by_strand = {strands: counts for strands in ("+-", "-+", "++", "--")}
    return {"dist_freq": by_strand, "chromsizes": lengths, "cis": 4 * sum(counts.values())}


def test_slope_is_found_again() -> None:
    rows = report.decay(simulated(-1.3))
    assert report.slope(rows) == pytest.approx(-1.3, abs=0.01)
    assert rows[-1]["distance_to"] <= 100_000_000  # nothing beyond the longest chromosome
    assert sum(row["possible_pairs"] for row in rows) == sum(
        n * (n + 1) // 2 for n in (50_000_000, 20_000_000)
    )


def test_row_of_a_sample_and_of_an_empty_one() -> None:
    library = {"total": 90, "total_mapped": 80, "total_dups": 20, "total_nodups": 60}
    left_out = {"mitochondrial": 8, "decoy": 2, "same_fragment": 15}
    contacts = {"total": 45, "cis": 30, "trans": 15, "cis_1kb+": 27, "cis_20kb+": 9}
    row = report.one_row("DpnII", library, left_out, contacts, [])
    assert (row["read_pairs"], row["placed"], row["mitochondrial"]) == (100, 0.8, 0.08)
    assert (row["duplicates"], row["same_fragment"], row["contacts"]) == (0.25, 0.25, 45)
    assert (row["cis"], row["cis_1kb"], row["cis_20kb"], row["trans"]) == (0.6667, 0.6, 0.2, 0.3333)
    assert row["decay_slope"] is None
    nothing = report.one_row(
        "-", dict.fromkeys(library, 0), dict.fromkeys(left_out, 0), dict.fromkeys(contacts, 0), []
    )
    assert nothing["same_fragment"] is None and nothing["cis"] is None
