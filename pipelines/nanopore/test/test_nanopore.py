import polars as pl
import pytest
from long_coverage import copy_numbers, known_share, segments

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
