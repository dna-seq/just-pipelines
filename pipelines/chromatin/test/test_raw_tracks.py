import json
import random
from collections import Counter

import polars as pl
import raw_tracks


def regions(rows: list[tuple[str, int, int]]) -> pl.LazyFrame:
    return pl.LazyFrame(rows, schema={"contig": pl.String, "start": pl.Int64, "end": pl.Int64}, orient="row")


def test_depth_agrees_with_a_simple_loop() -> None:
    rng = random.Random(1)
    rows = [
        (rng.choice(("1", "10", "2")), s, s + rng.randrange(1, 50)) for s in rng.choices(range(900), k=300)
    ]
    found = raw_tracks.depth(regions(rows))
    expected = Counter((contig, at) for contig, start, end in rows for at in range(start, end))
    assert expected == {(c, at): n for c, start, end, n in found.rows() for at in range(start, end)}
    assert found.select("contig", "start").rows() == sorted(found.select("contig", "start").rows())


def test_regions_that_touch_are_one_step() -> None:
    assert raw_tracks.depth(regions([("1", 0, 5), ("1", 5, 9), ("2", 0, 1)])).rows() == [
        ("1", 0, 9, 1),
        ("2", 0, 1, 1),
    ]
    assert raw_tracks.depth(regions([])).is_empty()


def test_nothing_reaches_over_the_end_of_a_contig() -> None:
    found = raw_tracks.within_contigs(regions([("1", 90, 130), ("2", 90, 130)]), {"1": 100, "2": 200})
    assert found.collect().rows() == [("1", 90, 100), ("2", 90, 130)]


def test_reads_of_a_control_get_the_length_of_its_samples(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "qc").mkdir()
    for name, length in (("a", 180), ("b", 220), ("input", 300)):
        signal = {"strands": {"fragment_length": length}}
        (tmp_path / "qc" / f"{name}.signal.json").write_text(json.dumps(signal))
    sheet = pl.DataFrame({"sample": ["a", "b", "input"], "control": ["input", "input", "-"]})
    assert raw_tracks.fragment_length("input", sheet) == 200
    assert raw_tracks.fragment_length("a", sheet) == 180
