import importlib.util
import random
from pathlib import Path

import polars as pl
import pytest

SCRIPT = Path(__file__).parent.parent / "scripts" / "compare_contacts.py"
spec = importlib.util.spec_from_file_location("compare_contacts", SCRIPT)
compare_contacts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compare_contacts)


def pixels(counts: dict[tuple[int, int], int]) -> pl.DataFrame:
    rows = [(i, j, n) for (i, j), n in counts.items() if n]
    return pl.DataFrame(rows, schema={"i": pl.Int64, "j": pl.Int64, "count": pl.Int64}, orient="row")


def test_ratios_agree_with_a_simple_loop() -> None:
    rng = random.Random(4)
    counts = {(i, j): rng.randrange(4) for i in range(12) for j in range(i, 12) if 5 not in (i, j)}
    table = compare_contacts.full_table(pixels(counts), 12, 6)
    expected = {}
    for distance in range(1, 7):
        cells = {(i, i + distance): counts.get((i, i + distance)) for i in range(12 - distance)}
        seen = {cell: n for cell, n in cells.items() if n is not None}  # bin 5 has no contacts
        for cell, n in seen.items():
            expected[cell] = n / (sum(seen.values()) / len(seen))
    found = {(row["i"], row["j"]): row["ratio"] for row in table.rows(named=True)}
    assert found == pytest.approx(expected)


def test_distance_alone_is_no_agreement() -> None:
    def simulated(seed: int, special: set[int]) -> pl.DataFrame:
        rng = random.Random(seed)
        cells = [(i, j) for i in range(60) for j in range(i, 60)]
        return pixels(
            {
                (i, j): int(
                    9_000 / (j - i + 1) * rng.uniform(0.9, 1.1) * (1 + 2 * (i in special and j in special))
                )
                for i, j in cells
            }
        )

    one, same, other = (
        compare_contacts.full_table(simulated(*args), 60, 60)
        for args in ((1, set(range(0, 60, 3))), (2, set(range(0, 60, 3))), (3, {7, 8, 31, 50, 52}))
    )
    assert compare_contacts.agreement(one, same)["pearson"] > 0.95
    assert abs(compare_contacts.agreement(one, other)["pearson"]) < 0.2
