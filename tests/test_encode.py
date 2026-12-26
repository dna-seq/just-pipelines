"""`fetch` with experiments of ENCODE. tests/encode holds what the portal answered on 2026-12-26, cut to the fields we read."""

import copy
import json
import time
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from typer.testing import CliRunner

from just_pipelines import ena, encode
from just_pipelines.cli import app
from just_pipelines.pipelines import load_pipeline
from just_pipelines.samples import SheetError, read_sheet, waived

ANSWERS = Path(__file__).parent / "encode"


def answer(accession: str) -> encode.Record:
    return json.loads((ANSWERS / f"{accession}.json").read_text())


@pytest.fixture(autouse=True)
def portal(monkeypatch: pytest.MonkeyPatch) -> dict[str, encode.Record]:
    """The recorded answers in place of the portal. A test may change them before it asks."""
    known = {file.stem: answer(file.stem) for file in ANSWERS.glob("*.json")}

    def get(address: str, query: dict[str, str | int]) -> str:
        assert query == {"format": "json"}
        accession = address.strip("/").rpartition("/")[2]
        if accession not in known:
            raise ena.EnaError("no") from urllib.error.HTTPError(address, 404, "Not Found", None, None)  # type: ignore[arg-type]
        return json.dumps(known[accession])

    monkeypatch.setattr(encode, "get", get)
    monkeypatch.setattr(encode.TURNS, "between", 0)
    encode._answer.cache_clear()
    encode._experiment_of.cache_clear()
    return known


def sheet_of(runs: list[ena.Run], folder: Path, pipeline: str) -> dict[str, list]:
    """Write the sheet of these runs and read it as `init` does."""
    for run in runs:
        for file in run.files:
            (folder / file.path).parent.mkdir(exist_ok=True)
            (folder / file.path).touch()
    (sheet,) = ena.write_sheets(runs, folder)
    assert sheet.name == f"samples.{pipeline}.tsv"
    return read_sheet(sheet, load_pipeline(pipeline))


def test_atac_pairs_and_replicates(tmp_path: Path) -> None:
    runs, said = encode.find_runs("ENCSR637XSC")
    files = [file for run in runs for file in run.files]
    assert (len(files), sum(file.size for file in files)) == (
        24,
        43_219_460_800,
    )  # as the portal's search says
    assert not said
    first = runs[0]
    assert [file.path.name for file in first.files] == ["ENCFF063GWP.fastq.gz", "ENCFF095PJX.fastq.gz"]
    assert first.files[0].url.startswith("https://encode-public.s3.amazonaws.com/")
    samples = sheet_of(runs, tmp_path, "chromatin")
    assert {name: len(rows) for name, rows in samples.items()} == {
        f"ENCSR637XSC_rep{n}": 4 for n in (1, 2, 3)
    }
    row = samples["ENCSR637XSC_rep1"][0]
    assert row.kind == "paired"
    assert (row.extra["assay"], row.extra["group"], row.extra["control"]) == ("atac", "ENCSR637XSC", "-")
    assert row.notes["note_biosample"] == "GM12878" and row.notes["note_lab"] == "Michael Snyder, Stanford"


def test_histone_with_the_control_of_each_replicate(tmp_path: Path) -> None:
    runs, said = encode.find_runs("ENCSR863PSM")
    assert sum(file.size for run in runs for file in run.files) == 5_713_012_821 + 8_884_600_179
    assert not said
    samples = sheet_of(runs, tmp_path, "chromatin")
    assert {name: rows[0].extra["control"] for name, rows in samples.items()} == {
        "ENCSR863PSM_rep1": "ENCSR455AFK_rep1",
        "ENCSR863PSM_rep2": "ENCSR455AFK_rep2",
        "ENCSR455AFK_rep1": "-",
        "ENCSR455AFK_rep2": "-",
    }
    mark, control = samples["ENCSR863PSM_rep1"][0], samples["ENCSR455AFK_rep1"][0]
    assert (mark.kind, mark.reads1 and mark.reads1.name) == ("single", "ENCFF909EOW.fastq.gz")
    assert control.reads1 and control.reads1.name == "ENCFF392LUJ.fastq.gz"  # `controlled_by` of ENCFF909EOW
    assert (mark.extra["assay"], mark.extra["target"], mark.extra["peaks"]) == ("chip", "H3K4me1", "broad")
    assert (control.extra["assay"], control.extra["target"]) == ("control", "-")


def test_paired_eclip_has_the_barcode_in_the_names(tmp_path: Path) -> None:
    runs, said = encode.find_runs("ENCSR154HRN")
    assert not said
    assert sum(file.size for run in runs for file in run.files) == 1_068_812_444 + 909_206_684
    samples = sheet_of(runs, tmp_path, "ends")
    assert {
        name: (rows[0].extra["assay"], rows[0].extra["control"], rows[0].extra["umi"], rows[0].kind)
        for name, rows in samples.items()
    } == {
        "ENCSR154HRN_rep1": ("eclip", "ENCSR898ZCL_rep1", "name", "paired"),
        "ENCSR154HRN_rep2": ("eclip", "ENCSR898ZCL_rep1", "name", "paired"),
        "ENCSR898ZCL_rep1": ("eclip_input", "-", "name", "paired"),
    }
    assert samples["ENCSR154HRN_rep1"][0].extra["target"] == "HNRNPA1"


def test_single_eclip_gets_the_input_that_encode_called_its_peaks_with(tmp_path: Path) -> None:
    """SRSF1. The files name both inputs for both replicates; the peaks of each replicate were called with one."""
    runs, said = encode.find_runs("ENCSR321PWZ")
    assert not said
    assert [(run.sample_accession, run.columns["umi"], run.control) for run in runs] == [
        ("ENCSR321PWZ_rep1", "read1-10", "ENCSR961NOR_rep1"),
        ("ENCSR321PWZ_rep2", "read1-10", "ENCSR961NOR_rep2"),
        ("ENCSR961NOR_rep1", "read1-10", ""),
        ("ENCSR961NOR_rep2", "read1-10", ""),
    ]
    assert len(sheet_of(runs, tmp_path, "ends")) == 4


@pytest.mark.parametrize("peaks", ["none", "with both"])
def test_two_inputs_of_eclip_are_never_pooled(portal: dict, tmp_path: Path, peaks: str) -> None:
    files = portal["ENCSR321PWZ"]["files"]
    for file in [file for file in files if file["file_format"] == "bed"]:
        if peaks == "none":
            files.remove(file)
        elif len(file["biological_replicates"]) == 1:
            file["derived_from"] = ["/files/ENCFF241WHP/", "/files/ENCFF555ISB/"]
    runs, said = encode.find_runs("ENCSR321PWZ")
    assert len(runs) == 4 and not any(run.control for run in runs)
    assert len(said) == 1 and "names 2 controls" in said[0] and "belongs to this replicate" in said[0]
    with pytest.raises(SheetError, match=r"ENCSR321PWZ_rep1.*needs the column control"):  # not unnoticed
        sheet_of(runs, tmp_path, "ends")
    sheet = tmp_path / "samples.ends.tsv"
    lines = [line.split("\t") for line in sheet.read_text().splitlines()]
    for line in lines[1:3]:
        line[lines[0].index("control")] = "ENCSR961NOR_rep1"
    sheet.write_text("\n".join("\t".join(line) for line in lines) + "\n")
    assert len(read_sheet(sheet, load_pipeline("ends"))) == 4


def test_several_controls_of_chip_are_lanes_of_one(tmp_path: Path) -> None:
    runs, said = encode.find_runs("ENCSR000AUF")
    pool = "ENCSR000ASS_rep1_rep2"
    assert {run.control for run in runs if run.sample_accession.startswith("ENCSR000AUF")} == {pool}
    assert any(
        f"names 2 controls, ENCSR000ASS_rep1, ENCSR000ASS_rep2. They are lanes of one control sample, {pool}"
        in line
        for line in said
    )
    samples = sheet_of(runs, tmp_path, "chromatin")
    assert set(samples) == {
        "ENCSR000AUF_rep1",
        pool,
    }  # not its replicates 3 and 4, which ENCODE does not name
    named = {"ENCFF000AHV", "ENCFF000AHM"}
    assert {row.reads1.name.partition(".")[0] for row in samples[pool] if row.reads1} == named
    assert {row.extra["assay"] for row in samples[pool]} == {"control"}


def test_controls_of_two_experiments(tmp_path: Path) -> None:
    runs, _ = encode.find_runs("ENCSR057DTZ")
    samples = sheet_of(runs, tmp_path, "chromatin")
    (pool,) = {rows[0].extra["control"] for name, rows in samples.items() if name.startswith("ENCSR057DTZ")}
    assert pool.startswith("pool2_") and len(samples) == 3 and len(samples[pool]) == 2
    assert samples[pool][0].notes["note_experiment"] == "ENCSR161EAA, ENCSR446IEV"


def test_controls_that_are_not_pooled(portal: dict, tmp_path: Path) -> None:
    """Made from the experiment above: one control gets reads of another length, another machine, or single reads."""
    files = [file for file in portal["ENCSR446IEV"]["files"] if file["file_format"] == "fastq"]
    for file in files:
        file["read_length"] = 36
    runs, said = encode.find_runs("ENCSR057DTZ")
    assert not any(run.control for run in runs)
    assert {run.sample_accession for run in runs} > {"ENCSR161EAA_rep1", "ENCSR446IEV_rep1"}  # to choose from
    assert "length of the reads (36 to 101 bases)" in "".join(said)
    with pytest.raises(SheetError, match=r"\(ENCSR057DTZ_rep1\).*--set allow_no_control=true"):
        sheet_of(runs, tmp_path, "chromatin")
    allowed = read_sheet(
        tmp_path / "samples.chromatin.tsv", load_pipeline("chromatin"), {"allow_no_control": True}
    )
    assert waived(allowed, load_pipeline("chromatin"), {"allow_no_control": True}) == [
        "WARNING: without `control`, because allow_no_control is true: ENCSR057DTZ_rep1, ENCSR057DTZ_rep2"
    ]
    for change, reason in (
        (
            {"read_length": 100, "platform": {"term_name": "ABI SOLiD System 4.0"}},
            "maker of the sequencing machine",
        ),
        ({"run_type": "single-ended"}, "having pairs"),
    ):
        for file in files:
            file.update(change)
        encode._answer.cache_clear()
        runs, said = encode.find_runs("ENCSR057DTZ")
        assert not any(run.control for run in runs) and reason in "".join(said)


def test_replicates_that_share_a_control_get_all_of_them(portal: dict) -> None:
    """Else the shared one would count twice where the peaks of the replicates are called together."""
    keep = {file["accession"] for file in portal["ENCSR161EAA"]["files"]}
    for file in portal["ENCSR057DTZ"]["files"]:
        if (file.get("replicate") or {}).get("biological_replicate_number") == 1:
            file["controlled_by"] = [c for c in file["controlled_by"] if c.split("/")[2] in keep]
    runs, _ = encode.find_runs("ENCSR057DTZ")
    treated = [run.control for run in runs if run.sample_accession.startswith("ENCSR057DTZ")]
    assert len(set(treated)) == 1 and treated[0].startswith("pool2_")


def test_a_control_in_two_pools(portal: dict, tmp_path: Path) -> None:
    """Another experiment has one of the two controls alone. Its files are listed twice, but fetched once."""
    other = copy.deepcopy(portal["ENCSR057DTZ"]) | {"accession": "ENCSR000ZZZ"}
    other["possible_controls"] = [{"@id": "/experiments/ENCSR161EAA/"}]
    for file in other["files"]:
        file.pop("controlled_by", None)
        file["accession"] = file["accession"].replace("ENCFF", "ENCZZ")
        if file.get("paired_with"):
            file["paired_with"] = file["paired_with"].replace("ENCFF", "ENCZZ")
    portal["ENCSR000ZZZ"] = other
    runs = encode.find_runs("ENCSR057DTZ")[0] + encode.find_runs("ENCSR000ZZZ")[0]
    lanes = [
        run for run in runs if run.accession.startswith("ENCFF") and "ENCSR161EAA" in run.files[0].path.parts
    ]
    assert len(lanes) == 2 and len(ena.files_of(lanes)) == len(lanes[0].files)
    samples = sheet_of(runs, tmp_path, "chromatin")
    assert (
        len(samples) == 6
        and samples["ENCSR161EAA_rep1"][0].reads1
        == next(rows for name, rows in samples.items() if name.startswith("pool2_"))[0].reads1
    )
    before = (tmp_path / "samples.chromatin.tsv").read_text()
    assert ena.write_sheets(runs, tmp_path) == [tmp_path / "samples.chromatin.tsv"]  # and again
    assert (tmp_path / "samples.chromatin.tsv").read_text() == before


@pytest.mark.parametrize("accession", ["ENCSR154HRN", "ENCSR321PWZ"])
def test_a_barcode_that_the_metadata_does_not_place(portal: dict, accession: str) -> None:
    for file in portal[accession]["files"]:
        file.pop("flowcell_details", None)
    for replicate in portal[accession]["replicates"]:
        replicate["library"]["documents"] = []
    runs, said = encode.find_runs(accession)
    assert {run.columns["umi"] for run in runs if run.columns["assay"] == "eclip"} == {""}
    assert any("where the random barcode is" in line for line in said)


def test_linker_of_old_dnase(tmp_path: Path) -> None:
    runs, said = encode.find_runs("ENCSR000EJX")
    assert any("`adapter1` is TCGTATGCCGTCTTCTGCTTG" in line for line in said)
    rows = sheet_of(runs, tmp_path, "chromatin")["ENCSR000EJX_rep1"]
    assert [row.extra["adapter1"] for row in rows] == ["TCGTATGCCGTCTTCTGCTTG"] * 2


@pytest.mark.parametrize(
    ("laboratory", "length", "adapters", "filled", "noted"),
    [
        ("Gregory Crawford, Duke", 20, [], False, False),  # DNA only
        ("Somebody Else", 36, [], False, True),
        ("Somebody Else", 36, [{"type": "read1 3' adapter", "sequence": "GATCGGAAGAGC"}], False, False),
        ("Somebody Else", 50, [], False, False),
    ],
)
def test_linker_only_where_it_is_known(
    portal: dict, laboratory: str, length: int, adapters: list, filled: bool, noted: bool
) -> None:
    experiment = portal["ENCSR000EJX"]
    experiment["lab"]["title"] = laboratory
    for file in experiment["files"]:
        file["read_length"] = length
    for replicate in experiment["replicates"]:
        replicate["library"]["adapters"] = adapters
    runs, said = encode.find_runs("ENCSR000EJX")
    assert all(bool(run.columns.get("adapter1")) == filled for run in runs)
    assert any("can end in a linker" in line for line in said) == noted


def test_procap(tmp_path: Path) -> None:
    runs, said = encode.find_runs("ENCSR046BCI")
    assert (len(runs), sum(file.size for run in runs for file in run.files)) == (4, 39_139_971_768)
    assert len(said) == 1 and "`umi` is both-6" in said[0]
    samples = sheet_of(runs, tmp_path, "ends")
    assert {name: len(rows) for name, rows in samples.items()} == {
        "ENCSR046BCI_rep1": 2,
        "ENCSR046BCI_rep2": 2,
    }
    extra = samples["ENCSR046BCI_rep1"][0].extra
    assert (extra["assay"], extra["umi"], extra["adapter1"][:6]) == ("procap", "both-6", "TGGAAT")


def test_procap_of_another_laboratory(portal: dict) -> None:
    portal["ENCSR046BCI"]["lab"]["title"] = "John Lis, Cornell"
    runs, said = encode.find_runs("ENCSR046BCI")
    assert not any(run.columns.get("umi") for run in runs)
    assert any("trim1" in line for line in said)


def test_cage_has_linkers_on_both_sides(tmp_path: Path) -> None:
    runs, said = encode.find_runs("ENCSR000CJN")
    assert any("`trim1` is 9" in line for line in said)
    samples = sheet_of(runs, tmp_path, "ends")
    assert set(samples) == {"ENCSR000CJN_rep1", "ENCSR000CJN_rep2"}
    for (row,) in samples.values():
        assert (row.extra["assay"], row.extra["trim1"], row.extra["umi"]) == ("cage", "9", "-")
        assert row.extra["adapter1"] == "TCGTATGCCGTCTTCTGCTTG"


def test_cage_of_another_laboratory(portal: dict) -> None:
    portal["ENCSR000CJN"]["lab"]["title"] = "Somebody Else"
    runs, said = encode.find_runs("ENCSR000CJN")
    assert not any(run.columns.get("trim1") or run.columns.get("adapter1") for run in runs)
    assert any("begin with the same bases" in line for line in said)


def test_old_cage_is_built_in_another_way(portal: dict) -> None:
    portal["ENCSR000CIR"] = portal["ENCSR000CJN"] | {"accession": "ENCSR000CIR"}
    runs, said = encode.find_runs("ENCSR000CIR")
    assert not any(run.columns.get("trim1") or run.columns.get("adapter1") for run in runs)
    assert any("gone" in line for line in said)
    with pytest.raises(encode.NoReadsError, match="against the RNA"):
        encode.find_runs("ENCSR000CIO")


def test_rna(tmp_path: Path) -> None:
    runs, said = encode.find_runs("ENCSR527JGN")
    assert (len(runs), sum(file.size for run in runs for file in run.files)) == (11, 42_270_070_309)
    assert not said
    samples = sheet_of(runs, tmp_path, "rna")
    assert {name: len(rows) for name, rows in samples.items()} == {
        "ENCSR527JGN_rep1": 10,
        "ENCSR527JGN_rep2": 1,
    }
    row = samples["ENCSR527JGN_rep2"][0]
    assert row.extra["strandedness"] == "reverse"
    assert "17β-estradiol" in row.notes["note_summary"]


def test_strand_that_differs_or_is_vague(portal: dict) -> None:
    portal["ENCSR527JGN"]["replicates"][0]["library"]["strand_specificity"] = "strand-specific"
    runs, said = encode.find_runs("ENCSR527JGN")
    assert {run.sample_accession: run.columns["strandedness"] for run in runs} == {
        "ENCSR527JGN_rep1": "",
        "ENCSR527JGN_rep2": "reverse",
    }
    assert said == [line for line in said if line.startswith("ENCSR527JGN_rep1: ") and "strandedness" in line]


def test_unstranded_is_left_to_the_reads(portal: dict) -> None:
    for replicate in portal["ENCSR527JGN"]["replicates"]:
        replicate["library"]["strand_specificity"] = "unstranded"
    runs, said = encode.find_runs("ENCSR527JGN")
    assert {run.columns["strandedness"] for run in runs} == {""}
    assert all("can be wrong" in line for line in said) and said


def test_files_that_nobody_should_use(portal: dict) -> None:
    files = {file["accession"]: file for file in portal["ENCSR637XSC"]["files"]}
    files["ENCFF063GWP"]["status"] = "revoked"  # and its mate is left alone
    files["ENCFF453JCV"]["output_type"] = "index reads"
    files["ENCFF525KYE"]["no_file_available"] = True
    del files["ENCFF525KYE"]["cloud_metadata"]
    runs, said = encode.find_runs("ENCSR637XSC")
    assert [run.accession for run in runs if run.sample_accession.endswith("rep1")] == ["ENCFF711IDE"]
    text = "\n".join(said)
    assert "1 of its 24 FASTQ files are not open" in text and "1 FASTQ files that are not released" in text
    for lost in ("ENCFF095PJX", "ENCFF759NXZ", "ENCFF850AYG"):
        assert lost in text
    for file in files.values():
        file["status"] = "archived"
    encode._answer.cache_clear()
    with pytest.raises(ena.EnaError, match="no released FASTQ files"):
        encode.find_runs("ENCSR637XSC")


def test_control_of_another_experiment_or_none(portal: dict) -> None:
    """The control is found by the file, if the experiment does not name it; and only one sample needs no naming."""
    portal["ENCSR863PSM"]["possible_controls"] = []
    portal["ENCFF392LUJ"] = portal["ENCFF641ZFS"] = {"dataset": "/experiments/ENCSR455AFK/"}
    runs, said = encode.find_runs("ENCSR863PSM")
    assert [run.control for run in runs] == ["ENCSR455AFK_rep1", "ENCSR455AFK_rep2", "", ""] and not said
    # Nothing but the experiment is named, and it has two samples: ENCODE's pipeline takes both.
    encode._answer.cache_clear()
    portal["ENCSR863PSM"]["possible_controls"] = [{"@id": "/experiments/ENCSR455AFK/"}]
    for file in portal["ENCSR863PSM"]["files"]:
        file.pop("controlled_by", None)
    runs, said = encode.find_runs("ENCSR863PSM")
    assert [run.control for run in runs] == ["ENCSR455AFK_rep1_rep2"] * 2 + ["", ""]
    assert len(said) == 1 and "names 2 controls, ENCSR455AFK_rep1, ENCSR455AFK_rep2" in said[0]
    # Now it has one sample.
    encode._answer.cache_clear()
    portal["ENCSR455AFK"]["files"] = [
        next(file for file in portal["ENCSR455AFK"]["files"] if file["file_format"] == "fastq")
    ]
    runs, said = encode.find_runs("ENCSR863PSM")
    assert len({run.control for run in runs[:2]} - {""}) == 1 and not said
    # The control is gone.
    encode._answer.cache_clear()
    del portal["ENCSR455AFK"]
    runs, said = encode.find_runs("ENCSR863PSM")
    assert len(runs) == 2 and any("no reads of a control" in line for line in said)


def test_a_silent_portal_is_not_an_experiment_without_control(
    monkeypatch: pytest.MonkeyPatch, portal: dict
) -> None:
    known = encode.get

    def get(address: str, query: dict[str, str | int]) -> str:
        if "ENCSR455AFK" in address:
            raise ena.EnaError("does not answer") from TimeoutError()
        return known(address, query)

    monkeypatch.setattr(encode, "get", get)
    with pytest.raises(ena.EnaError, match="does not answer"):
        encode.find_runs("ENCSR863PSM")


def test_pairs_and_single_reads_become_two_samples(portal: dict, tmp_path: Path) -> None:
    file = next(f for f in portal["ENCSR637XSC"]["files"] if f["accession"] == "ENCFF063GWP")
    extra = copy.deepcopy(file) | {
        "@id": "/files/ENCFF000ZZZ/",
        "accession": "ENCFF000ZZZ",
        "run_type": "single-ended",
    }
    del extra["paired_end"], extra["paired_with"]
    portal["ENCSR637XSC"]["files"].append(extra)
    runs, said = encode.find_runs("ENCSR637XSC")
    assert any("pairs and single reads" in line for line in said)
    samples = sheet_of(runs, tmp_path, "chromatin")
    assert samples["ENCSR637XSC_rep1_single"][0].extra["group"] == "ENCSR637XSC_single"
    assert samples["ENCSR637XSC_rep1_paired"][0].extra["group"] == "ENCSR637XSC_paired"


@pytest.mark.parametrize(
    ("methods", "enzyme"),
    [
        (["chemical (MboI restriction)"], "MboI"),
        (["chemical (MboI restriction)", "chemical (MseI restriction)"], None),
        (["chemical (micrococcal nuclease)"], ""),
        ([], None),
    ],
)
def test_enzyme(methods: list[str], enzyme: str | None) -> None:
    assert encode._enzyme([{"fragmentation_methods": methods}]) == enzyme


def test_no_experiment(portal: dict) -> None:
    portal["ENCSR000AAA"] = {"accession": "ENCSR000AAA", "@type": ["Annotation", "Dataset"]}
    with pytest.raises(ena.EnaError, match="is no experiment, but a Annotation"):
        encode.find_runs("ENCSR000AAA")
    with pytest.raises(ena.EnaError, match="shows no ENCSR999ZZZ"):
        encode.find_runs("ENCSR999ZZZ")


def test_a_repeated_fetch_adds_the_control_under_the_name_that_the_user_gave(tmp_path: Path) -> None:
    runs, _ = encode.find_runs("ENCSR154HRN")
    ena.write_sheets(runs[2:], tmp_path)  # first only the input
    sheet = tmp_path / "samples.ends.tsv"
    sheet.write_text(
        sheet.read_text()
        .replace("ENCSR898ZCL_rep1", "my_input")
        .replace("\tnote_lab", "\tnote_lab\ttarget\tcontrol")
    )
    ena.write_sheets(runs, tmp_path)
    lines = [line.split("\t") for line in sheet.read_text().splitlines()]
    column = lines[0].index("control")
    assert [line[0] for line in lines[1:]] == ["my_input", "ENCSR154HRN_rep1", "ENCSR154HRN_rep2"]
    assert [line[column] for line in lines[2:]] == ["my_input", "my_input"]


def test_command(tmp_path: Path) -> None:
    accessions = ["ENCSR863PSM", "ENCSR154HRN", "ENCSR321PWZ"]
    shown = CliRunner().invoke(app, ["fetch", *accessions, "--dry-run", "--dir", str(tmp_path)])
    assert shown.exit_code == 0, shown.output
    assert "To download: 20.7 GB of 20.7 GB in 14 files" in shown.output
    assert "NOTE" not in shown.output
    assert not list(tmp_path.iterdir())
    refused = CliRunner().invoke(app, ["fetch", "ENCSR863PSM", "--source", "ncbi", "--dry-run"])
    assert refused.exit_code != 0


def test_an_experiment_without_reads_does_not_stop_the_others(tmp_path: Path) -> None:
    gone, there = "ENCSR999ZZZ", "ENCSR637XSC"
    shown = CliRunner().invoke(app, ["fetch", gone, there, "--dry-run", "--dir", str(tmp_path)])
    assert shown.exit_code == 0 and f"NOTE SKIPPED ENCODE shows no {gone}" in shown.output
    assert "in 24 files" in shown.output
    for only in ([gone], [gone, "ENCSR999ZZY"]):
        assert CliRunner().invoke(app, ["fetch", *only, "--dry-run", "--dir", str(tmp_path)]).exit_code != 0


def test_many_experiments_are_asked_for_together(portal: dict, monkeypatch: pytest.MonkeyPatch) -> None:
    """Each once, with the controls; and what is wrong with one of them does not stop the others."""
    known, asked, told = encode.get, [], []

    def get(address: str, query: dict[str, str | int]) -> str:
        asked.append(address.strip("/").rpartition("/")[2])
        return known(address, query)

    monkeypatch.setattr(encode, "get", get)
    del portal["ENCSR637XSC"]["files"][0]["file_format"]
    names = ["ENCSR057DTZ", "ENCSR637XSC", "ENCSR999ZZZ", "ENCSR863PSM", "ENCSR863PSM"]
    encode.prepare(names, told.append)
    controls = ["ENCSR161EAA", "ENCSR446IEV", "ENCSR455AFK"]
    assert sorted(asked) == sorted([*set(names), *controls])
    assert told == ["ENCODE: 4 of 4 experiments", "ENCODE: 3 of 3 controls"]
    asked.clear()
    assert encode.find_runs("ENCSR863PSM") and encode.find_runs("ENCSR057DTZ") and not asked
    with pytest.raises(encode.NoReadsError, match="not as expected"):
        encode.find_runs("ENCSR637XSC")

    def silent(address: str, query: dict[str, str | int]) -> str:
        raise ena.EnaError("does not answer") from TimeoutError()

    monkeypatch.setattr(encode, "get", silent)
    with pytest.raises(ena.EnaError, match="does not answer"):
        encode.prepare(["ENCSR154HRN", "ENCSR321PWZ"], told.append)


def test_questions_wait_for_their_turn() -> None:
    turns, begin = encode.Turns(50), time.monotonic()
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(lambda _: turns.wait(), range(11)))
    assert time.monotonic() - begin >= 0.2
