import random
import subprocess
from pathlib import Path

import pytest
import restriction

FILTER = Path(restriction.__file__).with_name("same_fragment.awk")


def test_sites_of_two_enzymes_and_overlaps() -> None:
    assert restriction.find_sites("AAGATCGATCTT", ("GATC",)) == [(2, 6), (6, 10)]
    assert restriction.find_sites("GATCGANTC", ("GATC", "GANTC")) == [(0, 4)]  # an unknown base is no site
    # The second and the third site share their last and first base.
    assert restriction.find_sites("GACTCAAGATCGATTC", ("GATC", "GANTC")) == [(0, 5), (7, 11), (11, 16)]
    assert restriction.find_sites("AAAA", ("GATC",)) == []


def test_every_enzyme_cuts_both_strands_alike() -> None:
    for patterns in restriction.ENZYMES.values():
        for pattern in patterns:
            assert pattern.translate(str.maketrans("ACGTN", "TGCAN"))[::-1] == pattern


@pytest.mark.parametrize("enzyme", ["DpnII", "Arima", "DpnII+DdeI"])
def test_filter_agrees_with_a_simple_loop(tmp_path, enzyme: str) -> None:
    rng = random.Random(3)
    genome = {name: "".join(rng.choices("ACGT", k=3_000)) for name in ("1", "2")} | {"3": "A" * 500}
    patterns = restriction.ENZYMES[enzyme]
    for name, bases in genome.items():
        lines = [f"{s}\t{e}\n" for s, e in restriction.find_sites(bases, patterns)]
        (tmp_path / name).write_text("".join(lines))

    def apart(contig: str, first: int, second: int) -> bool:
        """Is there a whole site between the two bases, without them?"""
        between = genome[contig][first : second - 1]
        return bool(restriction.find_sites(between, patterns))

    pairs = []
    for contig, bases in genome.items():
        for _ in range(3_000):
            first = rng.randrange(1, len(bases))
            pairs.append((contig, first, min(len(bases), first + rng.randrange(400))))
    pairs.sort()
    text = "#columns: x\n" + "".join(f"r\t{c}\t{a}\t{c}\t{b}\t+\t-\tUU\n" for c, a, b in pairs)
    text += "r\t1\t5\t2\t7\t+\t+\tUU\n"
    command = ["awk", "-v", f"sites={tmp_path}", "-v", f"left_out={tmp_path / 'n'}", "-f", str(FILTER)]
    done = subprocess.run(command, input=text, capture_output=True, text=True, check=True)
    kept = [line.split("\t") for line in done.stdout.splitlines()[1:]]
    expected = [pair for pair in pairs if apart(*pair)]
    assert [(k[1], int(k[2]), int(k[4])) for k in kept[:-1]] == expected
    assert kept[-1][3] == "2"
    assert 0 < len(expected) < len(pairs)
    assert int((tmp_path / "n").read_text()) == len(pairs) - len(expected)
