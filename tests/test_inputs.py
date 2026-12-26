import gzip
import struct
import zlib
from pathlib import Path

import pytest

from just_pipelines.cli import launch_environment
from just_pipelines.genomes import load_genome
from just_pipelines.headers import read_header
from just_pipelines.pipelines import Column, Container, Pipeline, known_pipelines, load_pipeline
from just_pipelines.rundir import _genome_toml, init_reference, init_run
from just_pipelines.samples import SheetError, read_sheet
from just_pipelines.ui import run_as_message

ANY = Pipeline(
    name="any",
    title="",
    inputs={"paired", "alignment"},
    containers={"tools": Container(build="tools", version="1")},
    columns={"group": Column(description="treated or not", choices=["treated", "control"])},
)
HEADER = (
    "@HD\tVN:1.6\tSO:coordinate\n@SQ\tSN:chr1\tLN:100\tM5:AA\n@SQ\tSN:chrM\tLN:16\tM5:mm\n@RG\tID:1\tSM:s\n"
)


def write_bam(path: Path, text: str = HEADER) -> Path:
    path.write_bytes(gzip.compress(b"BAM\1" + struct.pack("<i", len(text)) + text.encode()))
    return path


def write_cram(path: Path, text: str = HEADER, major: int = 3) -> Path:
    """Only the start of a CRAM file: definition, container header, compressed header block."""
    block = struct.pack("<i", len(text)) + text.encode()
    packed = zlib.compressobj(wbits=31)
    data = packed.compress(block) + packed.flush()
    size = bytes([0x80 | len(data) >> 8, len(data) & 0xFF])  # ITF8 with two bytes
    raw = bytes([0x80 | len(block) >> 8, len(block) & 0xFF])
    container = struct.pack("<i", len(data) + 10) + bytes([0, 0, 0, 0, 0, 0, 1, 1, 0]) + bytes(4)
    path.write_bytes(
        b"CRAM" + bytes([major, 1]) + bytes(20) + container + bytes([1, 0, 0]) + size + raw + data
    )
    return path


@pytest.mark.parametrize(("write", "kind"), [(write_bam, "bam"), (write_cram, "cram")])
def test_headers_are_read_without_other_tools(tmp_path: Path, write, kind: str) -> None:
    header = read_header(write(tmp_path / "x"))
    assert [(s.name, s.length, s.md5) for s in header.sequences] == [("chr1", 100, "aa"), ("chrM", 16, "mm")]
    assert (header.file_format, header.sort_order, header.samples) == (kind, "coordinate", {"s"})


def test_other_cram_versions_are_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="CRAM version 2"):
        read_header(write_cram(tmp_path / "x", major=2))


def _sheet(folder: Path, text: str) -> Path:
    for name in ("a1.fq", "a2.fq", "b.bam"):
        (folder / name).touch()
    (folder / "sheet.tsv").write_text(text)
    return folder / "sheet.tsv"


def test_lanes_of_one_sample_are_grouped(tmp_path: Path) -> None:
    rows = "sample\tsex\treads1\treads2\talignment\nA\tXX\ta1.fq\ta2.fq\t\nB\t\t\t\tb.bam\n"
    samples = read_sheet(_sheet(tmp_path, rows), ANY)
    assert list(samples) == ["A", "B"]
    assert samples["A"][0].reads1 == tmp_path.resolve() / "a1.fq"
    assert samples["B"][0].sex == "unknown"


@pytest.mark.parametrize(
    ("rows", "message"),
    [
        ("A\t\ta1.fq\t\t", "does not read single input"),
        ("A\t\t\ta2.fq\t", "reads2 needs reads1"),
        ("A\t\ta1.fq\ta2.fq\tb.bam", "give one of"),
        ("A\t\t\t\t", "give one of"),
        ("A\tmale\ta1.fq\ta2.fq\t", "sex must be"),
        ("A b\t\ta1.fq\ta2.fq\t", "may hold only"),
        ("A\t\ta1.fq\tnone.fq\t", "does not exist"),
        ("A\t\ta1.fq\ta2.fq\t\nB\t\ta1.fq\ta2.fq\t", "is used in rows"),
        ("A\t\ta1.fq\ta1.fq\t", "same file"),
    ],
)
def test_mistakes_in_the_sheet_are_named(tmp_path: Path, rows: str, message: str) -> None:
    with pytest.raises(SheetError, match=message):
        read_sheet(_sheet(tmp_path, f"sample\tsex\treads1\treads2\talignment\n{rows}\n"), ANY)


def test_columns_of_a_pipeline_are_checked(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, "sample\talignment\tgroup\nA\tb.bam\ttreated\n")
    assert read_sheet(sheet, ANY)["A"][0].extra == {"group": "treated"}
    sheet = _sheet(tmp_path, "sample\talignment\tgroup\nA\tb.bam\tboth\n")
    with pytest.raises(SheetError, match="group must be one of treated, control"):
        read_sheet(sheet, ANY)
    sheet = _sheet(tmp_path, "sample\talignment\tcolour\nA\tb.bam\tred\n")
    with pytest.raises(SheetError, match="unknown column colour"):
        read_sheet(sheet, ANY)


def test_a_column_may_name_another_sample(tmp_path: Path) -> None:
    control = Column(description="input", names_sample=True)
    pipeline = ANY.model_copy(update={"columns": {"control": control}})
    good = "sample\treads1\treads2\talignment\tcontrol\nA\ta1.fq\ta2.fq\t\tB\nB\t\t\tb.bam\t\n"
    assert read_sheet(_sheet(tmp_path, good), pipeline)["A"][0].extra == {"control": "B"}
    for wrong in ("C", "A"):
        with pytest.raises(SheetError, match="A: control must name another sample of this sheet"):
            read_sheet(_sheet(tmp_path, good.replace("\tB\n", f"\t{wrong}\n", 1)), pipeline)


@pytest.mark.parametrize(
    ("cells", "message"),
    [
        ("dnase\t\t\t", None),
        ("dnase\t\t\tnarrow", None),
        ("dnase\tB\t\t", "control 'B' does not go with assay 'dnase'"),
        ("dnase\t\tCTCF\t", "target 'CTCF' does not go with assay 'dnase'"),
        ("dnase\t\t\tbroad", "peaks 'broad' does not go with assay 'dnase'"),
        ("chip\tB\tCTCF\tbroad", None),
    ],
)
def test_dnase_has_no_control_no_target_and_no_broad_peaks(
    tmp_path: Path, cells: str, message: str | None
) -> None:
    text = f"sample\tassay\tcontrol\ttarget\tpeaks\treads1\nA\t{cells}\ta1.fq\nB\tcontrol\t\t\t\ta2.fq\n"
    sheet, chromatin = _sheet(tmp_path, text), load_pipeline("chromatin")
    if message is None:
        assert read_sheet(sheet, chromatin)["A"][0].extra["assay"] == cells.split("\t")[0]
    else:
        with pytest.raises(SheetError, match=message):
            read_sheet(sheet, chromatin)


def test_starr_needs_its_input_and_no_antibody(tmp_path: Path) -> None:
    head, chromatin = "sample\tassay\tcontrol\ttarget\tpeaks\treads1\n", load_pipeline("chromatin")
    for cells, message in (
        ("starr\tB\t\t", None),
        ("starr\t\t\t", "assay 'starr' needs the column control"),
        ("starr\tC\t\t", "control must name another sample"),
        ("starr\tB\tCTCF\t", "target 'CTCF' does not go with assay 'starr'"),
        ("starr\tB\t\tbroad", "peaks 'broad' does not go with assay 'starr'"),
        ("cutrun\t\tCTCF\t", None),
        ("cuttag\t\tCTCF\t", None),
        ("atac\t\t\t", None),
        (
            "chip\t\tCTCF\t",
            r"row 1 \(A\): assay 'chip' needs the column control .* --set allow_no_control=true",
        ),
    ):
        sheet = _sheet(tmp_path, f"{head}A\t{cells}\ta1.fq\nB\tcontrol\t\t\t\ta2.fq\n")
        if message is None:
            assert list(read_sheet(sheet, chromatin)) == ["A", "B"]
        else:
            with pytest.raises(SheetError, match=message):
                read_sheet(sheet, chromatin)
    without = _sheet(tmp_path, "sample\tassay\treads1\nA\tstarr\ta1.fq\n")
    for settings in ({}, {"allow_no_control": True}):  # which is for ChIP-seq only
        with pytest.raises(SheetError, match="needs the column control [^.]*$"):
            read_sheet(without, chromatin, settings)
    chip = _sheet(tmp_path, "sample\tassay\treads1\nA\tchip\ta1.fq\n")
    assert read_sheet(chip, chromatin, {"allow_no_control": True})["A"][0].extra["control"] == "-"


def test_only_controls_may_share_a_file(tmp_path: Path) -> None:
    """One input can be a part of two pooled controls. Anything else that is there twice is a mistake."""
    chromatin, head = load_pipeline("chromatin"), "sample\tassay\treads1\n"
    good = f"{head}A\tcontrol\ta1.fq\nB\tcontrol\ta1.fq\nB\tcontrol\ta2.fq\n"
    assert [len(rows) for rows in read_sheet(_sheet(tmp_path, good), chromatin).values()] == [1, 2]
    for rows in (
        "A\tcontrol\ta1.fq\nA\tcontrol\ta1.fq\n",
        "A\tcontrol\ta1.fq\nB\tatac\ta1.fq\n",
        "A\tatac\ta1.fq\nB\tatac\ta1.fq\n",
    ):
        with pytest.raises(SheetError, match="is used in rows 1 and 2"):
            read_sheet(_sheet(tmp_path, head + rows), chromatin)


def test_eclip_needs_its_input_and_random_barcodes(tmp_path: Path) -> None:
    head, ends = "sample\tassay\tcontrol\tumi\ttarget\treads1\n", load_pipeline("ends")
    others = "B\teclip_input\t\tread1-10\t\tb.fq\nC\teclip\tB\tread1-10\tFUS\tc.fq\n"
    (tmp_path / "b.fq").touch()
    (tmp_path / "c.fq").touch()
    for cells, message in (
        ("eclip\tB\tread1-10\tFUS", None),
        ("eclip\tB\tname\t", None),
        ("eclip\t\tread1-10\t", "needs the column control .* --set allow_no_input=true"),
        ("eclip\tC\tread1-10\t", "control 'C' must be a sample with assay eclip_input, not 'eclip'"),
        ("eclip\tB\t\t", "needs the column umi"),
        ("eclip_input\tB\tread1-10\t", "control 'B' does not go with assay 'eclip_input'"),
        ("eclip_input\t\tread1-10\tFUS", "target 'FUS' does not go with"),
        ("cage\tB\t\t", "control 'B' does not go with assay 'cage'"),
        ("cage\t\t\t", None),
    ):
        sheet = _sheet(tmp_path, f"{head}A\t{cells}\ta1.fq\n{others}")
        if message is None:
            assert list(read_sheet(sheet, ends)) == ["A", "B", "C"]
        else:
            with pytest.raises(SheetError, match=message):
                read_sheet(sheet, ends)
    sheet = _sheet(tmp_path, f"{head}A\teclip\t\tread1-10\t\ta1.fq\n")
    assert read_sheet(sheet, ends, {"allow_no_input": True})["A"][0].extra["control"] == "-"
    with pytest.raises(SheetError, match="needs the column control"):
        read_sheet(sheet, ends, {"allow_no_input": False})


@pytest.mark.parametrize("name", known_pipelines())
def test_every_pipeline_takes_notes(tmp_path: Path, name: str) -> None:
    pipeline = load_pipeline(name)
    assert not any(column.startswith("note_") for column in pipeline.columns)
    needed = {c: d.choices[0] for c, d in pipeline.columns.items() if d.required}
    head = "\t".join(["sample", "alignment", *needed, "note_age", "note_treatment"])
    row = "\t".join(["A", "b.bam", *needed.values(), "", "dexamethasone, 1 µM; it's $HOME"])
    text = f"{head}\n{row}\n"
    [found] = read_sheet(_sheet(tmp_path, text), pipeline)["A"]
    assert found.notes == {"note_age": "-", "note_treatment": "dexamethasone, 1 µM; it's $HOME"}
    assert not any(column.startswith("note_") for column in found.extra)
    for mistake, message in (
        (text.replace("note_age", "not_age").replace("\t\tdex", "\t5\tdex"), "unknown column not_age"),
        (text.replace("note_age", "note_treatment"), "note_treatment is there more than once"),
        (text.replace("it's", '5"'), "may not hold quotation marks"),
    ):
        with pytest.raises(SheetError, match=message):
            read_sheet(_sheet(tmp_path, mistake), pipeline)


def test_lanes_of_a_sample_have_the_same_notes(tmp_path: Path) -> None:
    text = "sample\treads1\treads2\talignment\tnote_age\nA\ta1.fq\ta2.fq\t\t5\nA\t\t\tb.bam\t{}\n"
    assert len(read_sheet(_sheet(tmp_path, text.format(5)), ANY)["A"]) == 2
    with pytest.raises(SheetError, match="A: its rows differ in their notes"):
        read_sheet(_sheet(tmp_path, text.format("")), ANY)


def _reference(folder: Path) -> Path:
    genome, _ = load_genome("human")
    folder.mkdir()
    for name in ("ref.fa", "ref.fa.fai", "contigs.tsv", "nuclear.bed", "genes.gtf"):
        (folder / name).touch()
    (folder / "ref.dict").write_text(HEADER)
    (folder / "genome.toml").write_text(_genome_toml(genome))
    return folder


def test_foreign_cram_needs_its_own_reference(tmp_path: Path) -> None:
    genome, file = load_genome("human")
    write_cram(tmp_path / "other.cram", HEADER.replace("M5:mm", "M5:zz"))
    sheet = tmp_path / "s.tsv"
    pipeline = ANY.model_copy(update={"name": "dna"})
    where = (_reference(tmp_path / "ref"), tmp_path / "run")
    sheet.write_text("sample\talignment\nA\tother.cram\n")
    with pytest.raises(SheetError, match="`reference` column"):
        init_run(pipeline, genome, file, sheet, *where)
    (tmp_path / "other.fa").touch()
    sheet.write_text("sample\talignment\treference\nA\tother.cram\tother.fa\n")
    assert init_run(pipeline, genome, file, sheet, *where)["A"].route == "realign"
    assert (tmp_path / "run/lanes/A.tsv").read_text().endswith("other.fa\n")


def test_a_changed_profile_does_not_use_the_old_reference(tmp_path: Path) -> None:
    genome, file = load_genome("human")
    sheet = tmp_path / "s.tsv"
    sheet.write_text(f"sample\talignment\nA\t{write_bam(tmp_path / 'a.bam').name}\n")
    reference = _reference(tmp_path / "ref")
    for change in ({"assembly": "other"}, {"blacklist": []}, {"annotation": []}):
        changed = genome.model_copy(update=change)
        with pytest.raises(SheetError, match="another version of the profile"):
            init_run(ANY, changed, file, sheet, reference, tmp_path / "run")
        before = (reference / "genome.toml").read_text()
        with pytest.raises(ValueError, match="another version of the profile"):
            init_reference(changed, [ANY], reference)
        assert (reference / "genome.toml").read_text() == before


def test_a_new_mask_does_not_need_a_new_reference(tmp_path: Path) -> None:
    genome, file = load_genome("human")
    sheet = tmp_path / "s.tsv"
    sheet.write_text(f"sample\talignment\nA\t{write_bam(tmp_path / 'a.bam').name}\n")
    changed = genome.model_copy(update={"mito_mask": [7]})
    init_run(
        ANY.model_copy(update={"name": "dna"}),
        changed,
        file,
        sheet,
        _reference(tmp_path / "ref"),
        tmp_path / "run",
    )
    assert (tmp_path / "run/mito_mask.bed").read_text() == "MT\t6\t7\n"
    assert "mito_mask = [7]" in (tmp_path / "run/genome.toml").read_text()


def test_basecalling_gets_the_gpu(tmp_path: Path) -> None:
    genome, file = load_genome("human")
    (tmp_path / "pod5").mkdir()
    sheet = tmp_path / "s.tsv"
    sheet.write_text("sample\tsignal\nA\tpod5\n")
    basecaller = {"basecaller": Container(build="basecaller", version="1", gpu=True)}
    pipeline = ANY.model_copy(update={"name": "dna", "inputs": {"signal"}, "containers": basecaller})
    run = tmp_path / "run"
    where = (_reference(tmp_path / "ref"), run)
    assert init_run(pipeline, genome, file, sheet, *where, engine="docker")["A"].route == "signal"
    assert 'gpus = "all"' in (run / "main.oxoflow").read_text()
    assert launch_environment(run, None)["APPTAINER_NV"] == "1"


def test_the_results_have_the_sheet_and_no_command_sees_the_notes(tmp_path: Path) -> None:
    genome, file = load_genome("human")
    for name in ("a", "b", "c"):
        write_bam(tmp_path / f"{name}.bam")
    sheet, run = tmp_path / "s.tsv", tmp_path / "run"
    where = (_reference(tmp_path / "ref"), run)
    pipeline = ANY.model_copy(update={"name": "dna"})
    text = "sample\tsex\tgroup\talignment\tnote_age\nA\tXX\ttreated\ta.bam\t{}\nA\tXX\ttreated\tb.bam\t{}\nB\t\t\tc.bam\t\n"
    for age in ("52 years; µ", "53"):  # a second `init` brings a corrected note into the results
        sheet.write_text(text.format(age, age), encoding="utf-8")
        init_run(pipeline, genome, file, sheet, *where)
        assert (run / "results/samples.tsv").read_text(encoding="utf-8") == (
            "sample\tsex\tgroup\tnote_age\talignment\n"
            f"A\tXX\ttreated\t{age}\ta.bam,b.bam\n"
            "B\tunknown\t-\t-\tc.bam\n"
        )
        assert "note" not in (run / "samples.tsv").read_text() + (run / "main.oxoflow").read_text()
    assert "results/samples.tsv" in run_as_message(run, 1)["include_files"]


def _dna_sheet(folder: Path, rows: str) -> Path:
    for name in ("a1.fq", "a2.fq", "s.fq"):
        (folder / name).write_text("@r1\nAC\n+\nFF\n@r2\nAC\n+\nFF\n")
    (folder / "pairs.fq").write_text("@r1/1\nAC\n+\nFF\n@r1/2\nAC\n+\nFF\n")
    (folder / "sheet.tsv").write_text(f"sample\treads1\treads2\n{rows}")
    return folder / "sheet.tsv"


def test_dna_takes_pairs_or_single_reads_but_not_both_in_one_sample(tmp_path: Path) -> None:
    dna = load_pipeline("dna")
    samples = read_sheet(_dna_sheet(tmp_path, "A\ta1.fq\ta2.fq\nB\ts.fq\t\n"), dna)
    assert [samples[name][0].kind for name in "AB"] == ["paired", "single"]
    with pytest.raises(SheetError, match=r"A has paired and single reads\. Give them as two samples"):
        read_sheet(_dna_sheet(tmp_path, "A\ta1.fq\ta2.fq\nA\ts.fq\t\n"), dna)


def test_pairs_in_one_file_are_not_taken_for_single_reads(tmp_path: Path) -> None:
    sheet = _dna_sheet(tmp_path, "A\tpairs.fq\t\n")
    with pytest.raises(SheetError, match=r"pairs\.fq holds pairs"):
        read_sheet(sheet, load_pipeline("dna"))
    (tmp_path / "pairs.fq").write_bytes(gzip.compress((tmp_path / "pairs.fq").read_bytes()))
    with pytest.raises(SheetError, match=r"pairs\.fq holds pairs"):
        read_sheet(sheet, load_pipeline("dna"))


def test_single_reads_may_all_have_one_name(tmp_path: Path) -> None:
    sheet = _dna_sheet(tmp_path, "A\ts.fq\t\n")
    (tmp_path / "s.fq").write_text("@0:0:0:0\nAC\n+\nFF\n" * 3)
    assert read_sheet(sheet, load_pipeline("dna"))["A"][0].kind == "single"
