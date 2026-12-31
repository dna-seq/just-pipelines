import gzip
import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import check_run
import polars as pl
from check_run import CARE, NO, USE


def verdicts(found: list[tuple[str, str]]) -> list[str]:
    return [verdict for verdict, _ in found]


def capped(**changed: str) -> dict[str, str]:
    row = {"near_starts": "0.8", "right_strand": "0.98", "gene_strand": "0.95", "counted": "9000000"}
    return row | {"duplicates": "0.5", "unique": "0.9", "ribosomal": "0.01"} | changed


def test_a_library_is_judged_by_its_own_numbers() -> None:
    assert check_run.library_findings(capped(), "rampage") == []
    assert verdicts(check_run.library_findings(capped(near_starts="0.1"), "cage")) == [NO]
    assert verdicts(check_run.library_findings(capped(near_starts="0.3"), "cage")) == [CARE]
    assert verdicts(check_run.library_findings(capped(same_umi="0.5"), "procap")) == [CARE]
    assert check_run.library_findings(capped(same_umi="NA"), "procap") == []
    assert verdicts(check_run.library_findings(capped(right_strand="0.1"), "procap")) == [NO]
    assert verdicts(check_run.library_findings(capped(duplicates="0.9"), "rampage")) == [CARE]
    assert check_run.library_findings(capped(duplicates="0.9"), "cage") == []
    assert verdicts(check_run.library_findings(capped(counted="900000"), "cage")) == [CARE]
    assert verdicts(check_run.library_findings(capped(different_ends="730449"), "procap")) == [CARE]
    assert verdicts(check_run.library_findings(capped(different_ends="240000"), "procap")) == [check_run.NO]
    assert verdicts(check_run.library_findings(capped(different_ends="240000"), "rampage")) == [CARE]
    assert verdicts(check_run.library_findings(capped(different_ends="50000"), "rampage")) == [NO]
    assert verdicts(check_run.library_findings(capped(unique="0.2"), "cage")) == [CARE]
    assert check_run.library_findings(capped(unique="0.2"), "eclip-paired") == []
    assert verdicts(check_run.library_findings(capped(different_ends="1000000"), "rampage")) == [CARE]


def test_many_reads_that_fit_nowhere_are_told() -> None:
    found = check_run.library_findings({"unique": "0.55", "several_places": "0.02"}, "rna")
    assert verdicts(found) == [CARE]
    assert "43% of the reads fit nowhere" in found[0][1]
    assert check_run.library_findings({"unique": "0.67", "several_places": "0.03"}, "rna") == []
    # Many reads with several places are another matter.
    several = check_run.library_findings({"unique": "0.36", "several_places": "0.62"}, "rna")
    assert [text for _, text in several] == ["only 36% of the reads have one place"]


def test_badly_broken_rna_is_told() -> None:
    found = check_run.library_findings({"transcript_integrity": "50.1"}, "rna")
    assert verdicts(found) == [CARE]
    assert "transcript integrity 50" in found[0][1]
    assert check_run.library_findings({"transcript_integrity": "58.6"}, "rna") == []


def test_shares_are_compared_with_encode() -> None:
    assert check_run.compare_shares(0.8, 0.82) == []
    assert verdicts(check_run.compare_shares(0.5, 0.8)) == [CARE]
    found = check_run.compare_shares(0.7, 0.1)
    assert verdicts(found) == [USE]
    assert "take ours" in found[0][1]


def experiment(term: str, kind: str, *organs: str) -> dict:
    return {"biosample_ontology": {"term_name": term, "classification": kind, "organ_slims": list(organs)}}


def test_genes_of_another_organ() -> None:
    organs = {
        "testis": {"genes": dict.fromkeys("abcd", 1000.0), "related": {"testis"}, "itself": "testis"},
        "placenta": {"genes": dict.fromkeys("wxyz", 0.0), "related": {"placenta"}, "itself": "placenta"},
    }
    prostate = experiment("prostate gland", "tissue", "prostate gland")
    much, little = dict.fromkeys("abc", 100.0), dict.fromkeys("abc", 20.0)
    assert verdicts(check_run.organ_findings(much, prostate, organs)) == [NO]
    assert verdicts(check_run.organ_findings(little, prostate, organs)) == [CARE]
    assert (
        check_run.organ_findings(dict.fromkeys("abcd", 2.0), prostate, organs) == []
    )  # wrong library of a lane
    assert (
        check_run.organ_findings(dict.fromkeys("ab", 100.0), prostate, organs) == []
    )  # only half of the genes
    assert check_run.organ_findings(much, experiment("testis", "tissue", "testis"), organs) == []
    assert verdicts(check_run.organ_findings(much, experiment("K562", "cell line", "blood"), organs)) == [
        CARE
    ]
    assert verdicts(check_run.organ_findings(dict.fromkeys("wxy", 9.0), prostate, organs)) == [CARE]


def test_genes_of_the_named_organ_are_missing() -> None:
    organs = check_run.markers()
    assert {organ["itself"] for organ in organs.values()} >= {"thyroid gland", "musculature of body", "brain"}
    thyroid = experiment("thyroid gland", "tissue", "endocrine gland", "thyroid gland")
    # Levels of ENCSR000AGY, replicate 1, which holds no thyroid.
    assert check_run.organ_findings({"TG": 5.0, "TPO": 16.0, "SLC26A7": 49.0}, thyroid, organs) == [
        (NO, "only 1 of 5 genes of the thyroid: probably not this organ")
    ]
    assert check_run.organ_findings({"TG": 900.0, "TPO": 90.0}, thyroid, organs) == []
    # A part of an organ, a relative, an organ whose genes come late, cells and tumours need not have them.
    for name, kind, organ in (
        ("sigmoid colon", "tissue", "intestine"),
        ("esophagus", "tissue", "esophagus"),
        ("testis", "tissue", "testis"),
        ("thyroid epithelial cell", "primary cell", "thyroid gland"),
        ("thyroid carcinoma", "tissue", "thyroid gland"),
    ):
        assert check_run.organ_findings({}, experiment(name, kind, organ), organs) == []


def test_a_part_of_the_kidney_is_still_kidney() -> None:
    organs = check_run.markers()
    kidney = experiment("kidney", "tissue", "kidney")
    inside = {"PAX2": 39.0, "PAX8": 42.0, "EMX2": 40.0, "UMOD": 0.0, "SLC34A1": 1.0}  # ENCSR660UDB
    assert check_run.organ_findings(inside, kidney, organs) == [
        (CARE, "only 0 of 6 genes of the kidney, but PAX2, PAX8, EMX2 are active: probably only a part of it")
    ]
    assert verdicts(check_run.organ_findings({**inside, "EMX2": 0.0}, kidney, organs)) == [NO]


def test_nerve_cells_may_have_the_genes_of_the_brain() -> None:
    organs = check_run.markers()
    brain = {gene: usual or 100 for gene, usual in organs["brain"]["genes"].items()}
    neuron = experiment(
        "neuron", "in vitro differentiated cells"
    )  # ENCSR342WAR: ENCODE names no organ for it
    assert verdicts(check_run.organ_findings(brain, neuron, organs)) == [CARE]
    neuron["biosample_ontology"]["cell_slims"] = ["neural cell"]
    assert check_run.organ_findings(brain, neuron, organs) == []


def test_sites_of_eclip_that_the_other_replicate_has() -> None:
    def library(levels: list[float], reads: int = 10) -> pl.DataFrame:
        rows = [("7", "+", at, reads, level) for at, level in enumerate(levels)]
        return pl.DataFrame(rows, schema=["contig", "strand", "window", "count", "level"], orient="row")

    one, two = library([20.0] * 40), library([5.0] * 30 + [4.0] * 10)
    assert check_run.bound_again(one, two) == 0.75
    assert check_run.bound_again(library([20.0] * 40, reads=9), two) is None  # too few to be repeatable
    assert check_run.bound_again(two, one) is None  # no strong sites
    ends = pl.DataFrame({"contig": ["1", "2"], "at": [5, 5], "count": [1, 3], "strand": ["+", "+"]})
    assert check_run.windows(ends)["level"].to_list() == [250_000]
    assert sorted(check_run.windows(ends, None)["level"]) == [250_000, 750_000]


def test_the_name_says_which_part_of_the_cell() -> None:
    nucleus = {"library": {"biosample": {"subcellular_fraction_term_name": "nucleus"}}}
    assert (
        check_run.sample_name(experiment("K562", "cell line") | {"replicates": [nucleus]})
        == "K562, nucleus only"
    )
    assert check_run.sample_name(experiment("K562", "cell line")) == "K562"


def test_small_rna_genes_do_not_hide_the_others() -> None:
    names = {"gene_name": ["RN7SL1", "GENE", "OTHER"], "gene_type": ["misc_RNA", *["protein_coding"] * 2]}
    tpm = pl.DataFrame({**names, "a": [980_000.0, 5_000.0, 15_000.0]})
    assert check_run.among_coding(tpm, ["a"])["a"].to_list()[1:] == [250_000, 750_000]
    counts = pl.DataFrame({**names, "a": [60.0, 20.0, 20.0], "b": [10.0, 45.0, 45.0]})
    assert verdicts(check_run.small_rna_finding(counts, "a")) == [USE]
    assert check_run.small_rna_finding(counts, "b") == []


def test_dna_among_the_rna() -> None:
    def of(strandedness: str, forward: str, between: str) -> list[str]:
        row = {"strandedness": strandedness, "forward_share": forward, "intergenic": between}
        return verdicts(check_run.dna_findings(row))

    assert of("reverse", "0.4234", "0.2551") == [check_run.NO]  # umbilical cord ENCSR000AFM, replicate 2
    assert of("reverse", "0.0115", "0.0135") == of("forward", "0.9832", "0.0244") == []
    assert of("forward", "0.85", "0.02") == of("unstranded", "0.5", "0.2") == [CARE]
    assert of("unstranded", "0.5", "0.02") == []


def test_unlike_libraries_in_one_replicate() -> None:
    def of(category: str) -> dict:
        files = [
            {"accession": "ENCFF000AAA", "technical_replicates": ["1_1"]},
            {"accession": "ENCFF000BBB", "technical_replicates": ["1_2"]},
        ]
        return {"files": files, "audit": {"WARNING": [{"category": category}]}}

    both, warned = {"ENCFF000AAA", "ENCFF000BBB"}, of("low replicate concordance")
    assert verdicts(check_run.joined_libraries(warned, both)) == [CARE]
    assert check_run.joined_libraries(warned, {"ENCFF000BBB"}) == []  # the run took one of them only
    assert check_run.joined_libraries(of("low read depth"), both) == []


def test_a_tumour_has_the_genes_of_its_origin() -> None:
    organs = check_run.markers()
    intestine = {gene: usual or 100 for gene, usual in organs["intestine"]["genes"].items()}
    assert check_run.organ_findings(intestine, experiment("spleen", "tissue", "spleen"), organs)[0][0] == NO
    colon = experiment("Colon Carcinoma Metastatic in the Brain", "tissue")
    assert "intestine" not in str(check_run.organ_findings(intestine, colon, organs))
    lung = experiment("Metastatic Liver Carcinoma in the Lung", "tissue")
    assert set(verdicts(check_run.organ_findings(intestine, lung, organs))) <= {CARE}


def test_sex_beside_the_donor_of_encode() -> None:
    def of(sex: str) -> dict:
        library = {"biosample": {"donor": {"sex": sex}}}
        return {"replicates": [{"biological_replicate_number": 1, "library": library}]}

    def levels(*values: float) -> dict[str, float]:
        return dict(zip((*check_run.MALE_GENES, check_run.FEMALE_GENE), values, strict=True))

    male, female = levels(1045, 18.8, 5.2, 5.0, 5.8, 39.1, 0.02), levels(4.9, 0, 0, 0, 0.1, 0.2, 18.2)
    aorta = levels(1.5, 32.5, 66.6, 5.3, 16.6, 6.9, 0.1)  # PRO-cap ENCSR384HWB: RPS4Y1 is weak there
    mother = levels(33.8, 4.1, 3.1, 2.8, 4.7, 2.2, 75.2)  # placenta ENCSR000CUL: mostly cells of the mother
    assert "reads are of female cells" in check_run.sex_finding(mother, of("male"), 1)[0][1]
    assert "reads are of male cells" in check_run.sex_finding(aorta, of("female"), 1)[0][1]
    assert "reads are of male cells" in check_run.sex_finding(male, of("female"), 1)[0][1]
    assert "reads are of female cells" in check_run.sex_finding(female, of("male"), 1)[0][1]
    assert verdicts(check_run.sex_finding(male, of("female"), 1)) == [check_run.USE]
    assert check_run.sex_finding(male, of("male"), 1) == check_run.sex_finding(female, of("female"), 1) == []
    assert check_run.sex_finding(male, of("female"), 2) == []  # nothing known about this replicate
    assert check_run.sex_finding(male, of("unknown"), 1) == []
    for mixed in (levels(69, 30, 20, 9, 9, 9, 5), levels(174, 60, 30, 9, 9, 40, 182)):  # decides nothing
        assert check_run.sex_finding(mixed, of("male"), 1) == []
    assert check_run.sex_finding(levels(0, 0, 0, 0, 0, 0, 0), of("male"), 1) == []  # a lost Y chromosome


def test_verdict_of_an_experiment() -> None:
    bad, good = [(NO, "bad")], []
    assert check_run.judge_experiment({"E_rep1": good, "E_rep2": good}, []) == (USE, "")
    assert check_run.judge_experiment({"E_rep1": bad, "E_rep2": good}, []) == ("only rep2", "rep1: bad")
    assert check_run.judge_experiment({"E_rep1": bad, "E_rep2": bad}, [])[0] == NO
    assert check_run.judge_experiment({"E_rep1": good}, [(CARE, "x")]) == (CARE, "x")


def test_strands() -> None:
    def stated(value: str | None) -> dict:
        return {"replicates": [{"library": {"strand_specificity": value}}]}

    assert check_run.strand_finding({"strandedness": "reverse"}, stated("reverse")) == []
    assert verdicts(check_run.strand_finding({"strandedness": "reverse"}, stated("unstranded"))) == [USE]
    assert verdicts(check_run.strand_finding({"strandedness": "reverse"}, stated(None))) == [USE]


def test_cells_that_are_not_what_the_name_says() -> None:
    cells = check_run.cell_markers()
    found = lambda levels, name, kind="primary cell": check_run.cell_findings(
        levels, experiment(name, kind), cells
    )
    vessel = dict.fromkeys(cells["endothelial"]["genes"], 40.0)
    assert verdicts(found({}, "regular cardiac myocyte")) == [NO]
    assert sorted(verdicts(found(vessel, "epithelial cell of umbilical artery"))) == sorted([NO, CARE])
    assert found(vessel, "endothelial cell of umbilical vein") == []
    # Traces of other cells, a poor library with 3 of 8 genes, and samples that hold several kinds are no reason to warn.
    collagen = dict.fromkeys(cells["fibroblast"]["genes"], 900.0)
    assert found(collagen | dict.fromkeys(vessel, 7.0), "cardiac atrium fibroblast") == []
    assert found({"EPCAM": 6.0, "CDH1": 12.0, "CLDN7": 31.0}, "bronchial epithelial cell") == []
    blood = {gene: 90.0 for kind in ("B", "T", "natural killer") for gene in cells[kind]["genes"]}
    assert found(blood, "peripheral blood mononuclear cell") == []
    assert verdicts(found(blood, "natural killer cell")) == [CARE]
    assert found({}, "HepG2", "cell line") == found({}, "heart left ventricle", "tissue") == []


def test_names_of_cells_find_their_genes() -> None:
    cells = check_run.cell_markers()
    named = lambda name: {kind for kind, cell in cells.items() if re.search(cell["name"], name)}
    assert named("cardiac ventricle fibroblast") == {"fibroblast"}
    assert named("CD4-positive, alpha-beta T cell") == named("T-helper 17 cell") == named("T-cell") == {"T"}
    assert named("activated B cell") == {"B"}
    assert named("type B pancreatic cell") == named("retinal pigment epithelial cell") == set()
    assert named("aortic smooth muscle cell") == set()  # in culture its genes are those of fibroblasts


def test_every_marker_belongs_to_one_organ() -> None:
    genes = [gene for organ in check_run.markers().values() for gene in organ["genes"]]
    assert len(genes) == len(set(genes)) > 100
    assert all(len(organ["genes"]) >= 5 for organ in check_run.markers().values())


def peaks(number: int, sure: int, at: int = 0) -> pl.DataFrame:
    starts = pl.DataFrame({"start": [at + 1_000 * index for index in range(number)]})
    return starts.select(
        pl.lit("1").alias("contig"),
        "start",
        end=pl.col("start") + 200,
        q=pl.when(pl.int_range(pl.len()) < sure).then(30.0).otherwise(4.0),
    )


def test_peaks_of_one_library() -> None:
    row = {"assay": "dnase", "tss_enrichment": "8", "fragments": "50000000", "duplicates": "0.2"}
    good, weak = peaks(100_000, 10_000), peaks(300_000, 20_000)
    assert check_run.peak_findings(row, good) == []
    assert verdicts(check_run.peak_findings(row, weak)) == [CARE]
    assert "the 20,000 with" in check_run.peak_findings(row, weak)[0][1]
    assert check_run.peak_findings(row | {"assay": "chip"}, weak) == []
    assert verdicts(check_run.peak_findings(row | {"tss_enrichment": "2.6"}, weak)) == [NO]
    assert verdicts(check_run.peak_findings(row | {"assay": "chip"}, peaks(3, 0))) == [NO]
    assert verdicts(check_run.peak_findings(row | {"duplicates": "0.95"}, good)) == [CARE]


def test_peaks_that_the_other_replicate_has(tmp_path: Path) -> None:
    one = peaks(1_000, 10)
    assert check_run.found_again(one, one) == 1
    assert check_run.found_again(one, peaks(1_000, 10, at=199)) == 1  # they share one base
    assert check_run.found_again(one, peaks(1_000, 10, at=200)) == 0
    assert check_run.found_again(one, peaks(500, 10)) == 0.5
    assert check_run.found_again(one, one.clear()) == 0
    file = tmp_path / "x.narrowPeak"
    file.write_text("")
    assert check_run.read_peaks(file).height == 0
    file.write_text("chr1\t5\t9\tname\t10\t.\t2.5\t7\t4.5\t2\n")
    assert check_run.read_peaks(file).select("contig", "start", "end", "q").row(0) == ("chr1", 5, 9, 4.5)


def test_whole_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Two libraries whose ends lie at the same places in the opposite order of strength."""
    run = tmp_path / "run"
    for folder in ("results", "coverage", "encode", "lanes", "qc"):
        (run / folder).mkdir(parents=True)
    (run / "main.oxoflow").write_text(
        f'[config]\npipeline = "ends"\ngenome = "human"\nreference = "{tmp_path}"\n'
    )
    (tmp_path / "genes.gtf").write_text(
        '1\tx\tgene\t1001\t2000\t.\t+\t.\tgene_id "A"; gene_name "PRM1"; gene_biotype "protein_coding";\n'
    )
    names = ["ENCSR000AAA_rep1", "ENCSR000AAA_rep2"]
    (run / "samples.tsv").write_text("sample\tassay\n" + "".join(f"{n}\trampage\n" for n in names))
    row = capped(unique_of_raw="0.8", different_ends="5000000")
    head = "sample\t" + "\t".join(row) + "\n"
    (run / "results/quality.tsv").write_text(
        head + "".join(f"{n}\t" + "\t".join(row.values()) + "\n" for n in names)
    )
    for name, order in zip(names, (1, -1), strict=True):
        with gzip.open(run / "coverage" / f"{name}.tsv.gz", "wt") as stream:
            for index in range(200):
                count = (index if order > 0 else 200 - index) + 1
                stream.write(f"{name}.unique.plus.bw\t1\t{index * 100}\t{index * 100 + 1}\t{count}\n")
    description = experiment("spleen", "tissue", "spleen") | {"files": [], "replicates": []}
    (run / "encode/ENCSR000AAA.json").write_text(json.dumps(description))
    check_run.main(run, None)
    line = (run / "results/checks.tsv").read_text().splitlines()[1].split("\t")
    assert line[:5] == ["ENCSR000AAA", "spleen", "2", CARE, "-1.000"]
