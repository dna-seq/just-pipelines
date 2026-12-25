import gzip
from pathlib import Path

import pytest
from mito import merge, plain_region, prepare, rotated_region, shift_of, to_original, to_rotated

HUMAN, DOG, CAT = 16569, 16727, 17009


@pytest.mark.parametrize("length", [HUMAN, DOG, CAT])
def test_every_position_is_called_exactly_once_and_far_from_the_cut(length: int) -> None:
    start, end = plain_region(length)
    from_plain = set(range(start, end + 1))
    r_start, r_end = rotated_region(length)
    assert r_start < r_end
    from_rotated = {to_original(p, length) for p in range(r_start, r_end + 1)}
    assert not from_plain & from_rotated
    assert from_plain | from_rotated == set(range(1, length + 1))
    for low, high in ((start, end), (r_start, r_end)):
        assert min(low, length - high) > 4000


@pytest.mark.parametrize("length", [HUMAN, DOG, CAT])
def test_rotation_is_reversible(length: int) -> None:
    assert all(to_original(to_rotated(p, length), length) == p for p in range(1, length + 1))


def test_rotated_copy_holds_the_same_base_at_the_converted_position(tmp_path: Path) -> None:
    sequence = "".join("ACGT"[(i * i + i // 7) % 4] for i in range(1001))
    fasta = tmp_path / "ref.fa"
    lines = [sequence[i : i + 60] for i in range(0, len(sequence), 60)]
    fasta.write_text(">other\nAC\n>MT\n" + "\n".join(lines) + "\n")
    (tmp_path / "ref.fa.fai").write_text(f"other\t2\t7\t2\t3\nMT\t{len(sequence)}\t14\t60\t61\n")
    prepare(fasta, "MT", tmp_path / "mito")
    copy = "".join((tmp_path / "mito" / "rotated.fa").read_text().splitlines()[1:])
    assert copy == sequence[shift_of(1001) :] + sequence[: shift_of(1001)]
    assert all(copy[p - 1] == sequence[to_original(p, 1001) - 1] for p in range(1, 1002))


def _vcf(path: Path, positions: list[tuple[int, str, str]]) -> Path:
    rows = "".join(f"MT\t{p}\t.\t{r}\t{a}\t.\t.\t.\tGT\t0/1\n" for p, r, a in positions)
    with gzip.open(path, "wt") as out:
        out.write(f"##fileformat=VCFv4.2\n##contig=<ID=MT,length={HUMAN}>\n#CHROM\tPOS\n{rows}")
    return path


def test_merge_takes_each_call_from_its_own_copy(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    start, _ = plain_region(HUMAN)
    plain = _vcf(tmp_path / "plain.vcf.gz", [(start, "A", "G"), (start - 1, "C", "T"), (8000, "G", "A")])
    rotated_calls = [
        (to_rotated(8000, HUMAN), "G", "A"),
        (to_rotated(HUMAN, HUMAN), "GAT", "G"),
        (to_rotated(1, HUMAN), "G", "A"),
        (to_rotated(start - 1, HUMAN), "C", "T"),
    ]
    rotated = _vcf(tmp_path / "rotated.vcf.gz", rotated_calls)
    merge(plain, rotated, tmp_path / "out.vcf")
    records = [
        r.split("\t") for r in (tmp_path / "out.vcf").read_text().splitlines() if not r.startswith("#")
    ]
    assert [int(r[1]) for r in records] == [1, start - 1, start, 8000]
    assert "Left out 1 deletion" in capsys.readouterr().out
