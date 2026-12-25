import gzip
import importlib.util
import random
import sys
from pathlib import Path

import pytest
from synthetic import COMPLEMENT, sequence

SCRIPT = Path(__file__).parent.parent / "scripts" / "restore_pairs.py"
spec = importlib.util.spec_from_file_location("restore_pairs", SCRIPT)
assert spec and spec.loader
tool = importlib.util.module_from_spec(spec)
sys.modules["restore_pairs"] = tool
spec.loader.exec_module(tool)

LENGTH, PAIRS = 60, 3000
GENOME = sequence(random.Random(1), 300_000)
SEEDS = {GENOME[i : i + 25]: i for i in range(len(GENOME) - 25)}


def _align(reads: dict[int, bytes]) -> dict[int, object]:
    """Reads without errors are found by their first bases."""
    found = {}
    for name, raw in reads.items():
        bases = raw.decode()
        for reverse, text in ((False, bases), (True, bases.translate(COMPLEMENT)[::-1])):
            at = SEEDS.get(text[:25])
            if at is not None:
                found[name] = tool.Locus("1", at, at + len(text), reverse)
    return found


def _pairs(count: int = PAIRS) -> list[tuple[str, str]]:
    rng = random.Random(2)
    pairs = []
    for _ in range(count):
        start, size = rng.randrange(len(GENOME) - 500), rng.randrange(200, 500)
        ends = [GENOME[start : start + LENGTH], GENOME[start + size - LENGTH : start + size]]
        ends[1] = ends[1].translate(COMPLEMENT)[::-1]
        if rng.random() < 0.5:
            ends.reverse()
        pairs.append((ends[0], ends[1]))
    return pairs


def _merge(pairs: list[tuple[str, str]], blocks: list[int], swap: bool = False) -> list[tuple[int, str]]:
    """Blocks of first mates, each followed by its second mates."""
    reads, at = [], 0
    for size in blocks:
        for mate in (2, 1) if swap else (1, 2):
            reads += [(mate, pair[mate - 1]) for pair in pairs[at : at + size]]
        at += size
    assert at == len(pairs)
    return reads


def _write(path: Path, reads: list[tuple[int, str]], marked: bool) -> Path:
    with gzip.open(path, "wt") as out:
        for number, (mate, bases) in enumerate(reads, start=1):
            name = f"@RUN1.{number} {number}/{mate}" if marked else f"@RUN1.{number}"
            out.write(f"{name}\n{bases}\n+\n{'F' * len(bases)}\n")
    return path


def _bases(path: Path) -> list[str]:
    with gzip.open(path, "rt") as stream:
        return [line.strip() for line in stream][1::4]


def _names(path: Path) -> list[str]:
    with gzip.open(path, "rt") as stream:
        return [line.strip() for line in stream][::4]


@pytest.mark.parametrize("marked", [True, False], ids=["marks", "no marks"])
@pytest.mark.parametrize(
    ("name", "blocks"),
    [
        ("halves", [PAIRS]),
        ("interleaved", [1] * PAIRS),
        ("blocks", [700, 700, 700, 700, 200]),
    ],
)
def test_each_layout_is_found_and_written(tmp_path: Path, name: str, blocks: list[int], marked: bool) -> None:
    pairs = _pairs()
    file = _write(tmp_path / "merged.fastq.gz", _merge(pairs, blocks), marked)
    layout = tool.restore(file, _align, pairs=500)
    assert layout is not None and layout.name == name
    paths = tool.write(file, layout, tmp_path / "out", tmp_path / "no.sif", 2)
    assert list(zip(_bases(paths[0]), _bases(paths[1]), strict=True)) == pairs
    assert _names(paths[0]) == _names(paths[1]) == [f"@RUN1.{n}" for n in range(1, PAIRS + 1)]
    assert sorted(p.name for p in tmp_path.iterdir()) == [
        "merged.fastq.gz",
        "out_1.fastq.gz",
        "out_2.fastq.gz",
    ]


@pytest.mark.parametrize("blocks", [[PAIRS], [1] * PAIRS, [100, 2000, 900]])
def test_second_mates_may_come_first(tmp_path: Path, blocks: list[int]) -> None:
    pairs = _pairs()
    file = _write(tmp_path / "merged.fastq.gz", _merge(pairs, blocks, swap=True), True)
    layout = tool.restore(file, _align, pairs=500)
    paths = tool.write(file, layout, tmp_path / "out", tmp_path / "no.sif", 2)
    assert list(zip(_bases(paths[0]), _bases(paths[1]), strict=True)) == pairs


def _shuffled(reads: list[tuple[int, str]]) -> list[tuple[int, str]]:
    random.Random(3).shuffle(reads)
    return reads


def _second_mates_shuffled(reads: list[tuple[int, str]]) -> list[tuple[int, str]]:
    return reads[:PAIRS] + _shuffled(reads[PAIRS:])


def _some_first_mates_lost(reads: list[tuple[int, str]]) -> list[tuple[int, str]]:
    return reads[:100] + reads[102:]


@pytest.mark.parametrize("marked", [True, False], ids=["marks", "no marks"])
@pytest.mark.parametrize("spoil", [_shuffled, _second_mates_shuffled, _some_first_mates_lost])
def test_without_an_order_nothing_is_written(
    tmp_path: Path, monkeypatch, capsys, spoil, marked: bool
) -> None:
    file = _write(tmp_path / "merged.fastq.gz", spoil(_merge(_pairs(), [PAIRS])), marked)
    (tmp_path / "ref.fa").touch()
    (tmp_path / "tools.sif").touch()
    monkeypatch.setattr(tool, "bwa", lambda *_: _align)
    before = sorted(tmp_path.iterdir())
    with pytest.raises(tool.typer.Exit) as stop:
        tool.main(
            file, reference=tmp_path / "ref.fa", out=tmp_path / "out", pairs=500, image=tmp_path / "tools.sif"
        )
    assert stop.value.exit_code == 1
    assert "Nothing was written" in capsys.readouterr().err
    assert sorted(tmp_path.iterdir()) == before


def test_without_a_reference_the_file_is_only_described(tmp_path: Path, capsys) -> None:
    file = _write(tmp_path / "merged.fastq.gz", _merge(_pairs(50), [50]), True)
    assert tool.restore(file, None) is None
    said = capsys.readouterr().out
    assert "50 x /1, 50 x /2" in said and "Possible layouts: halves" in said and "Not tested" in said


def test_a_cut_file_is_an_error(tmp_path: Path) -> None:
    file = _write(tmp_path / "merged.fastq.gz", _merge(_pairs(), [PAIRS]), False)
    file.write_bytes(file.read_bytes()[:-2000])
    with pytest.raises(ValueError, match="damaged or incomplete"):
        tool.restore(file, _align)
