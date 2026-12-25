import polars as pl
import pytest
import read_share
from long_coverage import copy_numbers, known_share, segments
from read_share import share_of_reads, typical_depth

AUTOSOMES = "^[0-9]+$"


def _windows(depths: dict[str, list[float]]) -> pl.DataFrame:
    rows = [(c, i * 10, i * 10 + 10, d, 1.0) for c, values in depths.items() for i, d in enumerate(values)]
    return pl.DataFrame(rows, schema=["chrom", "start", "end", "depth", "known"], orient="row")


def test_gains_and_losses_are_relative_to_the_chromosome() -> None:
    gain = [30.0] * 20 + [45.0] * 6 + [30.0] * 20
    depths = {"1": gain, "2": [30.0] * 40, "X": [15.0] * 20 + [0.0] * 5 + [15.0] * 20}
    typical, windows = copy_numbers(_windows(depths), AUTOSOMES)
    assert typical == 30
    found = segments(windows).select("chrom", "start", "end", "copies", "usual_copies").rows()
    assert found == [("1", 200, 260, 3, 2), ("X", 200, 250, 0, 1)]


def test_single_odd_windows_are_no_segment() -> None:
    depths = [30.0, 30.0, 90.0, 30.0, 0.0, 0.0, 30.0, 30.0, 30.0, 30.0]
    _, windows = copy_numbers(_windows({"1": depths}), AUTOSOMES)
    assert segments(windows).is_empty()


def test_unknown_sequence_is_no_loss(tmp_path) -> None:
    fasta = tmp_path / "x.fa"
    fasta.write_text(">1 text\n" + "ACGTACGTAC" + "NNNNNNNNNC" + "NNNNCCCCCC\n" + ">unused\nAC\n")
    depth = _windows({"1": [30.0, 3.0, 18.0]}).drop("known")
    shares = known_share(depth, fasta)
    assert shares["known"].to_list() == pytest.approx([1.0, 0.1, 0.6])
    typical, windows = copy_numbers(shares, AUTOSOMES)
    assert typical == pytest.approx(30)
    assert windows["start"].to_list() == [0, 20]


def test_no_reads_on_the_autosomes() -> None:
    typical, windows = copy_numbers(_windows({"1": [0.0] * 6}), AUTOSOMES)
    assert typical == 0
    assert segments(windows).is_empty()


def _summary(rows: list[tuple[str, int, int, float]]) -> str:
    lines = [f"{c}\t{length}\t{bases}\t{mean}\t0\t99" for c, length, bases, mean in rows]
    return "\n".join(["chrom\tlength\tbases\tmean\tmin\tmax", *lines]) + "\n"


def test_depth_is_that_of_a_usual_chromosome() -> None:
    genome = [("1", 1000, 90_000, 90.0), ("2", 800, 73_600, 92.0), ("X", 500, 23_000, 46.0)]
    crowded = [("repeats", 1, 5_000, 5000.0), ("MT", 10, 500_000, 50_000.0), ("total", 0, 9_999_999, 300.0)]
    text = _summary(genome + crowded)
    assert typical_depth(text, {"1", "2", "X", "repeats"}) == 90


def test_depth_when_the_reads_cover_one_chromosome() -> None:
    text = _summary([("1", 10_000, 400, 0.04), ("20", 1000, 97_000, 97.0), ("21", 1000, 120, 0.12)])
    assert typical_depth(text, {"1", "20", "21"}) == 97


def test_no_reads_at_all_have_no_depth() -> None:
    assert typical_depth(_summary([("1", 100, 0, 0.0)]), {"1"}) == 0
    assert typical_depth(_summary([]), {"1"}) == 0


@pytest.mark.parametrize(
    ("depth", "limit", "share"),
    [(110, 55, 0.5), (97, 55, 0.567), (55, 55, 1), (30, 55, 1), (97, 0, 1), (0, 55, 1)],
)
def test_share_of_reads(depth: float, limit: float, share: float) -> None:
    assert share_of_reads(depth, limit) == share


def test_table_of_the_share(tmp_path, monkeypatch, capsys) -> None:
    files = [tmp_path / name for name in ("summary", "nuclear.bed", "share.tsv")]
    files[0].write_text(_summary([("1", 100, 11_000, 110.0)]))
    files[1].write_text("1\t0\t100\n")
    monkeypatch.setattr("sys.argv", ["read_share.py", str(files[0]), str(files[1]), "55", str(files[2])])
    read_share.main()
    assert files[2].read_text() == "depth\tlimit\tshare\n110.00\t55\t0.5\n"
    assert "50.00% of the reads" in capsys.readouterr().out
    # The step takes the last field and passes it on. Without a limit it must be exactly 1.
    monkeypatch.setattr("sys.argv", ["read_share.py", str(files[0]), str(files[1]), "0", str(files[2])])
    read_share.main()
    assert files[2].read_text().split()[-1] == "1"
