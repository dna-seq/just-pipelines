import random

import pytest
from mito import to_rotated
from mito_pileup import Allele, Settings, call, error_rates, numt_reads, poisson_quality, read_counts

LENGTH = 16569
SEQUENCE = "ACGT" * 1000 + "CCCCCC" + "ACGT" * 3140 + "ACG"
SETTINGS = Settings(min_fraction=0.02, autosomal_depth=30, mask={3107})


def allele(
    position: int, forward: int, reverse: int, depth: int = 4000, ref: str = "A", alt: str = "G"
) -> Allele:
    half = depth // 2
    return Allele(position, ref, alt, (half - forward, half - reverse), (forward, reverse), (half, half))


def filters(*alleles: Allele, settings: Settings = SETTINGS) -> list[str]:
    return [row.split("\t")[5] for row in call(list(alleles), SEQUENCE, settings)]


def test_clear_variants_pass() -> None:
    assert filters(allele(100, 1990, 1995), allele(200, 100, 110)) == ["PASS", "PASS"]


def test_variants_below_the_reported_share_are_left_out() -> None:
    assert filters(allele(100, 20, 20)) == []


def test_reads_from_one_strand_only_are_not_trusted() -> None:
    assert filters(allele(100, 200, 4)) == ["strand_bias"]
    assert filters(allele(100, 200, 0)) == ["weak_evidence;strand_bias"]


def test_variants_below_five_percent_are_reported_but_marked() -> None:
    assert filters(allele(100, 70, 70)) == ["low_fraction"]


def test_nuclear_copies_can_explain_a_few_reads() -> None:
    assert numt_reads(30) == 45
    assert filters(allele(100, 22, 22, depth=600)) == ["possible_numt"]
    assert filters(allele(100, 25, 25, depth=600)) == ["PASS"]
    # A share of one half or more cannot come from a few nuclear copies.
    assert filters(allele(100, 15, 15, depth=30)) == ["PASS"]


def test_length_changes_in_a_run_of_one_base_are_marked_unless_fixed() -> None:
    assert SEQUENCE[4000:4006] == "CCCCCC"
    assert filters(allele(4000, 300, 300, ref="TC", alt="T")) == ["homopolymer"]
    assert filters(allele(4000, 1980, 1980, ref="TC", alt="T")) == ["PASS"]
    assert filters(allele(4000, 300, 300, ref="T", alt="C")) == ["PASS"]


def test_masked_positions_are_marked_also_inside_a_deletion() -> None:
    assert filters(allele(3107, 500, 500)) == ["unreliable_site"]
    assert filters(allele(3105, 500, 500, ref="ACNT", alt="A")) == ["unreliable_site"]


def test_error_rate_is_measured_per_kind_of_change() -> None:
    noisy = [allele(p, 8, 8, ref="C", alt="A") for p in range(1, LENGTH + 1, 2)]
    rates = error_rates(noisy, LENGTH)
    assert rates["CA"] == pytest.approx(0.004, rel=0.01)
    assert "TC" not in rates
    assert allele(1, 1, 1, ref="G", alt="T").kind == "CA"  # the same change seen from the other strand


def test_quality_agrees_with_simulated_errors() -> None:
    rng = random.Random(1)
    expected, count, rounds = 3.0, 8, 20_000
    hits = sum(sum(rng.random() < expected / 300 for _ in range(300)) >= count for _ in range(rounds))
    assert 10 ** (-poisson_quality(count, expected) / 10) == pytest.approx(hits / rounds, rel=0.35)


def test_counts_of_the_rotated_copy_get_their_original_position() -> None:
    position = to_rotated(5, LENGTH)
    across = to_rotated(LENGTH, LENGTH)
    lines = [
        "##header\n",
        f"MT\t{position}\t.\tA\tG,<*>\t.\t.\t.\tPL:ADF:ADR\t0:10,5,0:20,6,0\n",
        f"MT\t{across}\t.\tGAT\tG\t.\t.\tINDEL\tPL:ADF:ADR\t0:10,5:20,6\n",
    ]
    (only,) = read_counts(lines, LENGTH, rotated=True)
    assert (only.position, only.alt_strands, only.depth) == (5, (5, 6), 41)
