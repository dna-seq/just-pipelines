import gzip
import random
from pathlib import Path

import chromatin_report
import consensus
import fragments_io
import peaks
import polars as pl
import polars_bio as pb
import pytest
import signal_quality

FRAGMENT = ["contig", "start", "end", "copies", "strand"]


def fragments(rows: list[tuple[int, int, str]]) -> pl.LazyFrame:
    return pl.LazyFrame([("1", s, e, 1, strand) for s, e, strand in rows], schema=FRAGMENT, orient="row")


def regions(rows: list[tuple[str, int, int]]) -> pl.DataFrame:
    schema = {"contig": pl.String, "start": pl.Int64, "end": pl.Int64}
    table = pl.DataFrame(rows, schema=schema, orient="row")
    return table.with_columns(name=pl.format("r{}", pl.int_range(pl.len())))


def counted(found: pl.LazyFrame) -> dict[str, int]:
    return dict(found.group_by("name_right").len().collect().iter_rows())


def test_fragments_are_read(tmp_path: Path) -> None:
    file = tmp_path / "a.bed.gz"
    file.write_bytes(gzip.compress(b"1\t5\t9\t.\t2\t.\n1\t7\t12\t.\t1\t+\nX\t0\t4\t.\t1\t-\n"))
    found = fragments_io.scan_fragments(file)
    assert found.collect().rows() == [("1", 5, 9, 2, "."), ("1", 7, 12, 1, "+"), ("X", 0, 4, 1, "-")]
    # Both ends of the pair, the first base of each read, with the number of copies.
    cuts = fragments_io.cuts(found).select("contig", "at", "copies").collect()
    assert sorted(cuts.rows()) == [("1", 5, 2), ("1", 7, 1), ("1", 8, 2), ("X", 3, 1)]
    file.write_bytes(gzip.compress(b""))
    assert fragments_io.scan_fragments(file).collect().is_empty()


def test_regions_that_only_touch_do_not_overlap() -> None:
    table = regions([("1", 100, 200)])
    assert fragments_io.overlap(table, regions([("1", 200, 300), ("1", 0, 100)])).collect().is_empty()
    assert len(fragments_io.overlap(table, regions([("1", 199, 300), ("1", 0, 101)])).collect()) == 2


def test_tables_must_say_how_they_count() -> None:
    table = regions([("1", 100, 200)])
    with pytest.raises(pb.MissingCoordinateSystemError):
        pb.overlap(table, table, cols1=fragments_io.REGION, cols2=fragments_io.REGION)


@pytest.mark.parametrize("by_cut", [False, True])
def test_counting_agrees_with_a_simple_loop(by_cut: bool) -> None:
    rng = random.Random(1)
    rows = sorted({(s, s + rng.randrange(1, 60)) for s in (rng.randrange(1000) for _ in range(300))})
    wanted = [(100, 130), (130, 131), (400, 500), (505, 520), (990, 2000)]

    def hit(fragment: tuple[int, int], region: tuple[int, int]) -> bool:
        if by_cut:
            return any(region[0] <= cut < region[1] for cut in (fragment[0], fragment[1] - 1))
        return fragment[0] < region[1] and fragment[1] > region[0]

    found = fragments_io.hits(
        fragments([(*f, ".") for f in rows]), regions([("1", *r) for r in wanted]), 0, by_cut
    )
    expected = {f"r{i}": sum(hit(f, r) for f in rows) for i, r in enumerate(wanted)}
    assert counted(found) == {name: number for name, number in expected.items() if number}
    assert found.collect()["fragment"].n_unique() == sum(any(hit(f, r) for r in wanted) for f in rows)


def test_single_reads_are_made_as_long_as_the_fragments() -> None:
    reads = fragments([(100, 150, "+"), (100, 150, "-")])
    ahead, behind = regions([("1", 190, 200)]), regions([("1", 20, 51)])
    assert fragments_io.hits(reads, ahead, 200, False).collect()["strand"].to_list() == ["+"]
    assert fragments_io.hits(reads, behind, 100, False).collect()["strand"].to_list() == ["-"]
    # For cuts only the first base of a read counts, however long its fragment is.
    assert counted(fragments_io.hits(reads, regions([("1", 149, 400)]), 200, True)) == {"r0": 1}


def test_complexity_of_a_library() -> None:
    found = signal_quality.complexity(pl.Series([1, 1, 1, 2, 5]))
    assert found == {"nrf": 0.5, "pbc1": 0.6, "pbc2": 3}
    assert signal_quality.complexity(pl.Series([], dtype=pl.Int64))["nrf"] is None


def test_distance_between_strands_is_the_fragment_length() -> None:
    rng = random.Random(1)
    rows = []
    for site in (rng.randrange(1_000, 990_000) for _ in range(100)):
        for start in (site - rng.randrange(180) for _ in range(100)):
            rows.append((start, start + 50, "+") if rng.random() < 0.5 else (start + 130, start + 180, "-"))
    found = signal_quality.strand_correlation(fragments(rows).collect(), 1_000_000, 50)
    assert abs(found["fragment_length"] - 180) <= 10
    assert signal_quality.strand_correlation(fragments(rows[:1]).collect(), 1000, 50)["rsc"] is None


@pytest.mark.parametrize(("enriched", "length"), [(30_000, 180), (0, signal_quality.TYPICAL)])
def test_false_peak_at_the_read_length_is_not_the_fragment_length(enriched: int, length: int) -> None:
    """Reads on both strands of the same places, as repeats show them, a little off: a wide false peak at 76 bases."""
    rng = random.Random(2)
    rows = []
    for _ in range(4_000):
        at = rng.randrange(1_000, 990_000)
        rows += [(at, at + 76, "+"), (at + round(rng.gauss(0, 12)), 0, "-")]
    sites = [rng.randrange(1_000, 990_000) for _ in range(100)]
    for _ in range(enriched):
        at = rng.choice(sites) - rng.randrange(180)
        rows.append((at, at + 76, "+") if rng.random() < 0.5 else (at + 104, 0, "-"))
    rows = [(start, start + 76, strand) for start, _, strand in rows]
    found = signal_quality.strand_correlation(fragments(rows).collect(), 1_000_000, 76)
    assert abs(found["fragment_length"] - length) <= 10
    assert (found["rsc"] >= 0.8) == (enriched > 0)


def test_signal_at_gene_starts(tmp_path: Path) -> None:
    gtf = tmp_path / "g.gtf"
    gtf.write_text(
        "#!genome-build x\n"
        '1\tx\tgene\t5001\t9000\t.\t+\t.\tgene_id "a"; gene_biotype "protein_coding";\n'
        '1\tx\texon\t5001\t5100\t.\t+\t.\tgene_id "a"; gene_biotype "protein_coding";\n'
        '1\tx\tgene\t12001\t20001\t.\t-\t.\tgene_id "b"; gene_type "protein_coding";\n'
        '1\tx\tgene\t70001\t80001\t.\t-\t.\tgene_id "c"; gene_biotype "lncRNA";\n'
    )
    starts = signal_quality.gene_starts(gtf)
    assert sorted(starts.rows()) == [("1", 5000, 1), ("1", 20000, -1)]
    downstream = [*range(5_000, 5_100), *range(19_901, 20_001)]
    points = pl.LazyFrame({"contig": "1", "at": [*range(0, 30_000, 10), *downstream]})
    found = signal_quality.tss_enrichment(points, starts)
    assert found["score"] == pytest.approx(11, rel=0.05)
    assert found["profile"][60] > 9  # downstream of both genes, also of the one on the other strand
    assert found["profile"][-60] == pytest.approx(1)
    assert found["profile"][-1000] == pytest.approx(1)


def test_without_genes_there_is_no_score(tmp_path: Path) -> None:
    gtf = tmp_path / "g.gtf"
    gtf.touch()
    points = pl.LazyFrame({"contig": ["1"], "at": [5]})
    assert signal_quality.tss_enrichment(points, signal_quality.gene_starts(gtf))["score"] is None


def test_replicates_must_support_a_peak() -> None:
    pooled = regions([("1", 100, 200), ("1", 500, 600), ("2", 100, 200), ("3", 0, 9)])
    one = regions([("1", 160, 400), ("1", 540, 560), ("2", 140, 900)])
    two = regions([("1", 100, 200), ("2", 100, 200), ("2", 120, 140)])
    assert consensus.supported(pooled, [one])["name"].to_list() == ["r1", "r2"]
    assert consensus.supported(pooled, [one, two])["name"].to_list() == ["r2"]
    assert consensus.supported(pooled, [one, one, two])["name"].to_list() == ["r1", "r2"]
    assert consensus.supported(pooled, [one.clear(), one.clear()]).is_empty()


def test_overlapping_peaks_are_joined() -> None:
    one = regions([("1", 100, 500), ("1", 500, 600), ("2", 0, 9)])
    two = regions([("1", 120, 130), ("1", 450, 480), ("2", 5, 20)])
    assert fragments_io.join([one, two]).rows() == [("1", 100, 500), ("1", 500, 600), ("2", 0, 20)]
    assert fragments_io.join([one.clear(), two.clear()]).is_empty()


def test_share_of_cuts_counts_ends_not_fragments() -> None:
    # Cuts at 100, 199, 100, 299, and 149 of the read on the reverse strand; the read forward cuts at 180.
    found = fragments([(100, 200, "."), (100, 300, "."), (100, 150, "-"), (180, 230, "+")])
    peaks = regions([("1", 100, 101), ("1", 149, 150), ("1", 200, 230)])
    assert consensus.share_of_cuts(found, peaks) == pytest.approx(3 / 6)
    assert consensus.share_of_cuts(found, peaks.clear()) == 0


@pytest.mark.parametrize(
    ("assay", "paired", "shown"), [("dnase", 0, None), ("dnase", 1, 90), ("chip", 0, 90)]
)
def test_report_claims_nothing_that_single_dnase_reads_do_not_show(assay, paired, shown) -> None:
    names = (
        "fragments",
        "reads",
        "mitochondrial",
        "mapped",
        "nuclear_duplicates",
        "nuclear",
        "nrf",
        "pbc1",
        "pbc2",
    )
    strands = {"fragment_length": 90, "rsc": 1.2}
    signal = dict.fromkeys(names, 1) | {
        "assay": assay,
        "paired": paired,
        "strands": strands,
        "tss": {"score": 9},
    }
    row = chromatin_report.one_row(signal, {})
    assert row["fragment_length"] == shown
    assert row["rsc"] == (1.2 if assay == "chip" else None)


@pytest.mark.parametrize("assay", ["atac", "dnase"])
def test_peaks_of_cuts_look_at_both_sides_of_the_cut(tmp_path: Path, monkeypatch, assay: str) -> None:
    monkeypatch.chdir(tmp_path)
    for folder in ("fragments", "qc"):
        (tmp_path / folder).mkdir()
    (tmp_path / "qc/a.reads.tsv").write_text("paired\t0\neffective_genome_size\t1000\n")
    lines = b"1\t100\t136\t.\t1\t+\n1\t100\t136\t.\t1\t-\n1\t100\t136\t.\t1\t.\n"
    (tmp_path / "fragments/a.bed.gz").write_bytes(gzip.compress(lines))
    options = peaks.macs3_options(["a"], [], assay, tmp_path)
    assert options[options.index("--shift") + 1] == "-75"
    assert options[options.index("--extsize") + 1] == "150"
    starts = [int(line.split("\t")[1]) for line in (tmp_path / "cuts.bed").read_text().splitlines()]
    assert starts == [100, 135, 100, 135]


def test_a_library_without_open_chromatin_gets_a_warning() -> None:
    poor = {"assay": "dnase", "tss_enrichment": 2.59, "peaks": 494532}
    assert "494,532 peaks" in str(chromatin_report.warning(poor))
    assert chromatin_report.warning(poor | {"tss_enrichment": 4.99}) is None
    assert chromatin_report.warning(poor | {"assay": "chip"}) is None
    assert chromatin_report.warning(poor | {"tss_enrichment": None}) is None
