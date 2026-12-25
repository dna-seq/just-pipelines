import gzip
import json
import random
import shutil
from collections import Counter
from pathlib import Path

import polars as pl
import raw_tracks


def regions(rows: list[tuple[str, int, int]]) -> pl.LazyFrame:
    schema = {"contig": pl.String, "start": pl.Int64, "end": pl.Int64}
    return pl.LazyFrame(rows, schema=schema, orient="row").with_columns(times=pl.lit(1, pl.Int64))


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


def test_a_region_counts_as_often_as_it_says() -> None:
    twice = regions([("1", 0, 5), ("1", 3, 9)]).with_columns(times=pl.Series([1, 4]))
    assert raw_tracks.depth(twice).rows() == [("1", 0, 3, 1), ("1", 3, 5, 5), ("1", 5, 9, 4)]


def test_nothing_reaches_over_the_end_of_a_contig() -> None:
    found = raw_tracks.within_contigs(regions([("1", 90, 130), ("2", 90, 130)]), {"1": 100, "2": 200})
    assert found.drop("times").collect().rows() == [("1", 90, 100), ("2", 90, 130)]


def test_reads_of_a_control_get_the_length_of_its_samples(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "qc").mkdir()
    for name, length in (("a", 180), ("b", 220), ("input", 300)):
        signal = {"strands": {"fragment_length": length}}
        (tmp_path / "qc" / f"{name}.signal.json").write_text(json.dumps(signal))
    sheet = pl.DataFrame({"sample": ["a", "b", "input"], "control": ["input", "input", "-"]})
    assert raw_tracks.fragment_length("input", sheet) == 200
    assert raw_tracks.fragment_length("a", sheet) == 180


def tracks(folder: Path, assay: str, paired: int, rows: str, monkeypatch) -> list[dict[str, str]]:
    """What the script writes about the tracks of the sample `s`, with the numbers it gives to the bigWig file."""
    for name in ("qc", "fragments", "work"):
        (folder / name).mkdir(exist_ok=True)
    monkeypatch.chdir(folder)
    Path("contigs.tsv").write_text("1\t1000\t1000\n")
    Path("samples.tsv").write_text("sample\tcontrol\ns\t-\n")
    Path("qc/s.reads.tsv").write_text(f"paired\t{paired}\nfragments\t{len(rows.splitlines())}\n")
    Path("qc/s.signal.json").write_text(json.dumps({"strands": {"fragment_length": 100}}))
    with gzip.open("fragments/s.bed.gz", "wt") as stream:
        stream.write(rows)
    monkeypatch.setattr(raw_tracks, "write_bigwig", lambda bdg, _contigs, _threads, to: shutil.copy(bdg, to))
    arguments = [
        "raw_tracks.py",
        "s",
        assay,
        "30",
        "10",
        "contigs.tsv",
        "1",
        "work",
        "s.raw.bw",
        "qc/s.tracks.tsv",
    ]
    monkeypatch.setattr("sys.argv", arguments)
    raw_tracks.main()
    found = pl.read_csv("qc/s.tracks.tsv", separator="\t", infer_schema=False).to_dicts()
    return [row | {"track": Path(row["file"]).read_text()} for row in found]


def test_dnase_has_a_track_with_copies_and_one_without(tmp_path, monkeypatch) -> None:
    single = "1\t10\t46\t.\t3\t+\n1\t20\t56\t.\t1\t-\n"
    found = tracks(tmp_path, "dnase", 0, single, monkeypatch)
    assert [(r["file"], r["library_size"], r["duplicates"], r["track"]) for r in found] == [
        ("s.raw.bw", "4", "each copy counts 1", "1\t10\t11\t3\n1\t55\t56\t1\n"),
        (
            "s.raw.once.bw",
            "2",
            "reads with the same first base and strand count 1",
            "1\t10\t11\t1\n1\t55\t56\t1\n",
        ),
        ("s.raw.smoothed.bw", "4", "each copy counts 1", "1\t5\t15\t3\n1\t50\t60\t1\n"),
    ]
    assert [(r["counted"], r["reads_extended_to"]) for r in found] == [
        ("cuts", "-"),
        ("cuts", "-"),
        ("smoothed cuts", "10"),
    ]
    assert {r["several_places"] for r in found} == {"left out (mapping quality below 30)"}
    assert [r["library_size"] for r in tracks(tmp_path, "dnase", 1, "1\t10\t46\t.\t3\t.\n", monkeypatch)] == [
        "6",
        "2",
        "6",
    ]


def test_other_assays_leave_copies_out(tmp_path, monkeypatch) -> None:
    Path(tmp_path / "s.raw.once.bw").write_text("of an earlier run as DNase-seq")
    row, smoothed = tracks(tmp_path, "atac", 1, "1\t10\t46\t.\t3\t.\n", monkeypatch)
    assert (row["library_size"], row["duplicates"]) == ("2", "each different fragment counts 1")
    assert (smoothed["library_size"], smoothed["track"]) == ("2", "1\t5\t15\t1\n1\t40\t50\t1\n")
    assert not (tmp_path / "s.raw.once.bw").exists()
    (row,) = tracks(tmp_path, "chip", 1, "1\t10\t46\t.\t3\t.\n", monkeypatch)
    assert not (tmp_path / "s.raw.smoothed.bw").exists()
    assert (row["library_size"], row["track"]) == ("1", "1\t10\t46\t1\n")


def test_a_spread_cut_stays_on_its_contig() -> None:
    cuts = regions([("1", 2, 3), ("1", 50, 51), ("1", 98, 99)])
    found = raw_tracks.spread(cuts, 10, {"1": 100}).drop("times").collect().rows()
    assert found == [("1", 0, 7), ("1", 45, 55), ("1", 93, 100)]
    assert raw_tracks.spread(cuts, 1, {"1": 100}).collect().equals(cuts.collect())
    assert raw_tracks.spread(cuts, 5, {"1": 100}).collect().rows()[1][1:3] == (
        48,
        53,
    )  # odd: the same on both sides
