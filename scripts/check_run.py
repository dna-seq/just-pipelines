#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = ["polars>=2.1,<2.2", "typer>=0.20"]
# ///
"""Judge the ENCODE experiments of a finished run of `ends`, `rna` or `chromatin`: use, with care, or do not use, and why.

`quality.tsv` says how each library looks. This adds what only a comparison shows: ENCODE's own number of placed reads, whether the
replicates agree, whether genes of another organ or cell are there or those of the named one are missing, and whether the strands are as
ENCODE says.
Samples must be named as `fetch` names them, ENCSR..._rep1. Writes results/checks.tsv in the run folder.

The limits come from ENCODE's experiments with CAGE, RAMPAGE, DNase-seq, ATAC-seq and ChIP-seq and were chosen after seeing their results; see docs/VALIDATION.md.
They say where to look. They prove neither a fault nor its absence.
"""

import csv
import json
import re
import time
import tomllib
import urllib.request
from collections import defaultdict
from pathlib import Path
from typing import Annotated

import polars as pl
import typer

USE, CARE, NO = "use", "with care", "do not use"
MARKERS = Path(__file__).with_name("organ_markers.tsv")
CELLS = Path(__file__).with_name("cell_markers.tsv")
WINDOW = 100  # bases, for the comparison of replicates
STRONG = 10  # ends per million, in a window of at least one replicate
ENOUGH = 10  # crosslinks in a strong window of eCLIP; in a small library 10 per million are only two
AGREE = {"ends": 0.6, "rna": 0.9}  # rank correlation of replicates; rna: ENCODE's own standard
NOWHERE = 0.4  # of the reads of `rna`; at most 30 % in 150 other experiments of ENCODE
BROKEN = (
    55  # transcript integrity of `rna`; 4 of 319 libraries of ENCODE lie below it, half of them at 74 or more
)
FEW_ENDS = 2_000_000
ALMOST_NONE = {
    "procap": 300_000
}  # with 250,000 no pair of four good ones agreed at 0.6; for the others 200,000
MALE_GENES = (
    "RPS4Y1",
    "DDX3Y",
    "UTY",
    "KDM5D",
    "USP9Y",
    "EIF1AY",
)  # of chromosome Y; the first is weak in PRO-cap
FEMALE_GENE = "XIST"  # of the silent X in cells with two
OTHER_ORGAN = 0.01  # of the level in the organ itself; reads given to the wrong library of a lane made 0.002
MIXED_LEVEL = 10  # per million, for genes of a kind of cell that the name does not say
LATE_ORGANS = ("testis",)  # its genes here are of sperm, which a child does not have
PART_OF_ORGAN = {
    "kidney": ("PAX2", "PAX8", "EMX2")
}  # in all its parts; the marker genes are mostly of the cortex
SMALL_RNA = r"^(RN7SL\d+|RN7SK|RMRP|RPPH1)$"  # up to 72 % of the reads of total RNA
MANY_SMALL = 0.25
LOWEST_LEVEL = 5  # per million; also the limit for organs of which we have no sample
CAPPED = ("cage", "rampage", "procap")

OPEN = ("atac", "dnase")
LOWEST_ENRICHMENT = 3  # at gene starts, as in the pipeline chromatin
FEW_PEAKS = 500
FEW_FRAGMENTS = 3_000_000  # different ones
MANY_PEAKS, SURE, SURE_SHARE = (
    200_000,
    20,
    0.25,
)  # so many peaks, and under a quarter with a q-value of SURE or more
STRONGEST = 20_000  # peaks of a replicate that the other one should have
BOUND_AGAIN = 0.8  # 137 of 141 pairs of replicates have it, and 10 of 987 pairs of other experiments
PEAKS_AGREE = 0.8

Finding = tuple[str, str]  # verdict, reason


def record(accession: str, folder: Path) -> dict:
    """ENCODE's description of an experiment, asked for once."""
    file = folder / f"{accession}.json"
    if not file.is_file():
        request = urllib.request.Request(
            f"https://www.encodeproject.org/experiments/{accession}/?format=json",
            headers={"Accept": "application/json"},
        )
        for wait in (5, 20, 60, 0):
            try:
                with urllib.request.urlopen(request, timeout=60) as answer:
                    text = answer.read()
                break
            except OSError:
                if not wait:
                    raise
                time.sleep(wait)
        folder.mkdir(parents=True, exist_ok=True)
        file.write_bytes(text)
    return json.loads(file.read_text())


def sample_name(experiment: dict) -> str:
    """The cells or the tissue, and the part of the cell if it is not the whole one."""
    replicates = experiment.get("replicates") or [{}]
    biosample = replicates[0].get("library", {}).get("biosample", {})
    part = biosample.get("subcellular_fraction_term_name") if isinstance(biosample, dict) else None
    return experiment["biosample_ontology"]["term_name"] + (f", {part} only" if part else "")


def their_share(experiment: dict, replicate: int) -> float | None:
    """ENCODE's share of the raw reads with one place in GRCh38 or mm10, for one replicate."""
    for file in experiment["files"]:
        if (
            file.get("output_type") != "alignments"
            or file.get("status") != "released"
            or file.get("assembly") not in ("GRCh38", "mm10")
            or file.get("biological_replicates") != [replicate]
        ):
            continue
        for metric in file.get("quality_metrics", []):
            if isinstance(metric, dict) and metric.get("Number of input reads"):
                return metric["Uniquely mapped reads number"] / metric["Number of input reads"]
    return None


def library_findings(row: dict[str, str], assay: str) -> list[Finding]:
    """What the numbers of one library say by themselves."""

    def number(name: str) -> float | None:
        return None if row.get(name, "NA") in ("NA", "") else float(row[name])

    found: list[Finding] = []
    if number("linker_left"):
        found.append(
            (NO, f"{row['linker_left']} bases of a linker are left on the reads, so all starts are off")
        )
    if (same := number("same_umi")) and same > 0.25:
        found.append((CARE, f"{same:.0%} of the reads have the same bases where random ones are expected"))
    near, side, gene = number("near_starts"), number("right_strand"), number("gene_strand")
    if assay in CAPPED:
        if near is not None and near < 0.2:
            found.append((NO, f"only {near:.0%} of the ends lie near a known start: no signal of starts"))
        elif near is not None and near < 0.4:
            found.append((CARE, f"only {near:.0%} of the ends lie near a known start"))
        if side is not None and side < 0.8:
            found.append((NO, f"only {side:.0%} of the ends near known starts are on the right strand"))
    elif assay.startswith("eclip") and gene is not None and gene < 0.8:
        found.append((NO, f"the strand of the gene fits for only {gene:.0%}"))
    if assay in CAPPED:
        different = number("different_ends")
        if different is None:
            # A RAMPAGE run from before this number; else there can be no more different ends than counted ones.
            different = float(row["counted"]) * (1 - float(row["duplicates"]) if assay == "rampage" else 1)
        if different < FEW_ENDS:
            found.append(
                (
                    NO if different < ALMOST_NONE.get(assay, 200_000) else CARE,
                    f"only {different / 1e6:.2f} million different ends",
                )
            )
    unique = number("unique")
    # Many proteins bind repeats, so eCLIP has many such reads by nature.
    if unique is not None and unique < 0.5 and not assay.startswith("eclip"):
        found.append((CARE, f"only {unique:.0%} of the reads have one place"))
    several = number("several_places")
    if assay == "rna" and None not in (unique, several) and (nowhere := 1 - unique - several) >= NOWHERE:
        text = f"{nowhere:.0%} of the reads fit nowhere in the genome: perhaps of another species, such as bacteria"
        found.append((CARE, text))
    integrity = number("transcript_integrity")
    if assay == "rna" and integrity is not None and integrity < BROKEN:
        found.append(
            (CARE, f"the RNA is badly broken: transcript integrity {integrity:.0f}, usually 65 to 80")
        )
    ribosomal = number("ribosomal")
    if ribosomal is not None and ribosomal > 0.3:
        found.append((CARE, f"{ribosomal:.0%} of the reads are ribosomal RNA"))
    return found


def strand_finding(row: dict[str, str], experiment: dict) -> list[Finding]:
    """Strands found in the reads of `rna` beside ENCODE's statement."""
    named = {
        (replicate.get("library") or {}).get("strand_specificity") for replicate in experiment["replicates"]
    }
    stated = "stranded" if named & {"forward", "reverse", "strand-specific"} else "unstranded"
    seen = "unstranded" if row["strandedness"] == "unstranded" else "stranded"
    if named == {None}:
        return [(USE, f"{seen}; ENCODE says nothing about strands")]
    if seen != stated:
        return [(USE, f"{seen}, although ENCODE calls it {stated}")]  # we measured it
    return []


def reads_of(run: Path, sample: str) -> set[str]:
    """ENCODE's names of the files with reads of a sample."""
    return set(re.findall(r"ENCFF\w{6}", (run / "lanes" / f"{sample}.tsv").read_text()))


def dna_findings(row: dict[str, str]) -> list[Finding]:
    """DNA among the RNA: its reads lie on both strands alike, also between genes."""
    between = float(row["intergenic"]) if row.get("intergenic", "NA") not in ("NA", "") else 0.0
    wrong = 0.0
    if row["strandedness"] in ("forward", "reverse") and row.get("forward_share", "NA") not in ("NA", ""):
        forward = float(row["forward_share"])
        wrong = 1 - forward if row["strandedness"] == "forward" else forward
    seen = f"{wrong:.0%} of the reads in genes on the wrong strand, {between:.0%} between genes"
    if wrong > 0.2 and between > 0.15:
        return [(NO, f"probably mostly DNA: {seen}")]
    if wrong > 0.1 or between > 0.15:  # 6 and 5 % at most in 25 good libraries
        return [(CARE, f"perhaps DNA among the RNA: {seen}")]
    return []


def among_coding(tpm: pl.DataFrame, samples: list[str]) -> pl.DataFrame:
    """Levels per million of the RNA of protein-coding genes. A few small RNA genes can hold nearly all TPM of a library and
    make every other gene look weak."""
    coding = tpm.filter(pl.col("gene_type") == "protein_coding")
    return tpm.with_columns(pl.col(s) * 1e6 / max(coding[s].sum(), 1e-9) for s in samples)


def small_rna_finding(counts: pl.DataFrame, sample: str) -> list[Finding]:
    small = counts.filter(pl.col("gene_name").str.contains(SMALL_RNA))[sample].sum()
    share = small / max(counts[sample].sum(), 1)
    if share < MANY_SMALL:
        return []
    return [(USE, f"{share:.0%} of the counted reads are of a few small RNA genes: scale by the other genes")]


def joined_libraries(experiment: dict, reads: set[str]) -> list[Finding]:
    """Several libraries in one sample of RNA-seq, where ENCODE warns that some of its tables disagree. `reads` are
    ENCODE's names of the files that the run took."""
    libraries = {
        name
        for file in experiment["files"]
        if file.get("accession") in reads
        for name in file.get("technical_replicates", [])
    }
    warned = any(
        entry.get("category") == "low replicate concordance"
        for level in (experiment.get("audit") or {}).values()
        for entry in level
    )
    if len(libraries) > 1 and warned:
        text = f"joins {len(libraries)} libraries, and ENCODE warns of replicates that disagree: compare them"
        return [(CARE, text)]
    return []


def compare_shares(ours: float, theirs: float) -> list[Finding]:
    if theirs < 1 / 3 and ours > theirs + 0.1:
        return [(USE, f"ENCODE placed only {theirs:.0%} of the reads, we {ours:.0%}: take ours")]
    if ours < theirs - 0.15:
        return [(CARE, f"we placed only {ours:.0%} of the reads, ENCODE {theirs:.0%}")]
    return []


def own_share(run: Path, row: dict[str, str]) -> float:
    """Our share of the raw reads with one place. Older runs do not have it in their table."""
    if "unique_of_raw" in row:
        return float(row["unique_of_raw"])
    raw = 0
    for line in (run / "lanes" / f"{row['sample']}.tsv").read_text().splitlines():
        report = json.loads((run / "qc" / f"{line.split('\t')[1]}.fastp.json").read_text())
        raw += report["read1_before_filtering"]["total_reads"]
    log = (run / "qc" / f"{row['sample']}.Log.final.out").read_text()
    return int(re.search(r"Uniquely mapped reads number \|\s*(\d+)", log)[1]) / raw


def read_ends(file: Path) -> pl.DataFrame:
    """Counted ends with one place: strand, contig, 0-based base, count."""
    names = {"track": pl.String, "contig": pl.String, "at": pl.Int64, "end": pl.Int64, "count": pl.Int64}
    table = pl.read_csv(file, separator="\t", has_header=False, schema=names)
    return table.filter(pl.col("track").str.contains(".unique.", literal=True)).select(
        "contig",
        "at",
        "count",
        strand=pl.when(pl.col("track").str.ends_with(".plus.bw")).then(pl.lit("+")).otherwise(pl.lit("-")),
    )


def windows(ends: pl.DataFrame, contig: str | None = "1") -> pl.DataFrame:
    """Ends per million in each window of the first chromosome, or with None of the whole genome."""
    return (
        (ends if contig is None else ends.filter(pl.col("contig") == contig))
        .group_by("contig", "strand", window=pl.col("at") // WINDOW)
        .agg(pl.col("count").sum(), level=pl.col("count").sum() * 1e6 / ends["count"].sum())
    )


def rank_agreement(one: pl.DataFrame, two: pl.DataFrame, on: list[str], strong: float) -> float | None:
    """Rank correlation where at least one of two libraries is strong."""
    both = one.join(two, on=on, how="full", coalesce=True, suffix="_two").fill_null(0)
    both = both.filter(pl.max_horizontal("level", "level_two") >= strong)
    if both.height < 100:
        return None
    return both.select(pl.corr("level", "level_two", method="spearman")).item()


def bound_again(one: pl.DataFrame, two: pl.DataFrame) -> float | None:
    """Share of the strong windows of an eCLIP library that have at least a quarter of their level in another one. Most
    are just above the limit, so their ranks say little."""
    strong = one.filter(pl.col("level") >= STRONG, pl.col("count") >= ENOUGH)
    if strong.height < 30:
        return None
    both = strong.join(two, on=["contig", "strand", "window"], how="left", suffix="_two").fill_null(0)
    return both.select((pl.col("level_two") >= pl.col("level") / 4).mean()).item()


def wanted_genes(annotation: Path, names: set[str]) -> pl.DataFrame:
    """The marker genes, from 200 bases before their start to their end."""
    columns = ["contig", "source", "feature", "start", "end", "score", "strand", "frame", "notes"]
    schema = {name: pl.Int64 if name in ("start", "end") else pl.String for name in columns}
    return (
        pl.scan_csv(
            annotation, separator="\t", comment_prefix="#", has_header=False, quote_char=None, schema=schema
        )
        .filter(pl.col("feature") == "gene")
        .with_columns(gene=pl.col("notes").str.extract(r'gene_name "([^"]+)"'))
        .filter(pl.col("gene").is_in(sorted(names)))
        .select(
            "gene",
            "contig",
            "strand",
            first=pl.col("start") - 1 - pl.when(pl.col("strand") == "+").then(200).otherwise(0),
            last=pl.col("end") + pl.when(pl.col("strand") == "-").then(200).otherwise(0),
        )
        .collect()
    )


def gene_levels(ends: pl.DataFrame, genes: pl.DataFrame) -> dict[str, float]:
    """Ends per million on the strand of each gene."""
    total = ends["count"].sum()
    here = ends.filter(pl.col("contig").is_in(genes["contig"].unique().to_list()))
    levels: dict[str, float] = {}
    for gene, contig, strand, first, last in genes.rows():
        inside = here.filter(
            pl.col("contig") == contig, pl.col("strand") == strand, pl.col("at").is_between(first, last - 1)
        )
        levels[gene] = max(levels.get(gene, 0), inside["count"].sum() * 1e6 / total)
    return levels


def markers() -> dict[str, dict]:
    """By organ: its genes with their level in the organ, the names that ENCODE gives to it and to its relatives, and its own."""
    organs: dict[str, dict] = {}
    with MARKERS.open() as stream:
        for row in csv.DictReader((line for line in stream if line[0] != "#"), delimiter="\t"):
            related = row["related"].split(";")
            organ = organs.setdefault(
                row["organ"], {"genes": {}, "related": set(related), "itself": related[0]}
            )
            organ["genes"][row["gene"]] = float(row["level"] or 0)
    return organs


def other_organs(
    levels: dict[str, float], own: set[str], organs: dict[str, dict]
) -> list[tuple[str, float, int]]:
    """Organs that are not the sample's own, of which half of the genes are there: name, share of the organ's level, genes."""
    found = []
    for name, organ in organs.items():
        if own & organ["related"]:
            continue
        genes = organ["genes"]
        there = [
            g for g, usual in genes.items() if levels.get(g, 0) >= max(LOWEST_LEVEL, OTHER_ORGAN * usual)
        ]
        if len(there) * 2 > len(genes):
            shares = sorted(levels.get(g, 0) / usual for g, usual in genes.items() if usual)
            found.append((name, shares[len(shares) // 2] if shares else 0.0, len(there)))
    return found


def missing_organ(levels: dict[str, float], term: str, organs: dict[str, dict]) -> list[Finding]:
    """A tissue without the genes of the organ that ENCODE names. One may be there by chance. Only for whole organs: a part,
    such as the muscle around the gut, need not have them."""
    found = []
    for name, organ in organs.items():
        if organ["itself"] != term or name in LATE_ORGANS:
            continue
        genes = organ["genes"]
        there = sum(levels.get(g, 0) >= max(LOWEST_LEVEL, OTHER_ORGAN * usual) for g, usual in genes.items())
        if there < 2:
            text = f"only {there} of {len(genes)} genes of the {name}"
            everywhere = PART_OF_ORGAN.get(name, ())
            if everywhere and all(levels.get(gene, 0) >= LOWEST_LEVEL for gene in everywhere):
                text += f", but {', '.join(everywhere)} are active: probably only a part of it"
                found.append((CARE, text))
            else:
                found.append((NO, f"{text}: probably not this organ"))
    return found


def organ_findings(levels: dict[str, float], experiment: dict, organs: dict[str, dict]) -> list[Finding]:
    sample = experiment["biosample_ontology"]
    own = {*sample.get("organ_slims", []), *sample.get("cell_slims", []), sample["term_name"]}
    tumour = re.search(
        r"carcinoma|sarcoma|melanoma|glioma|tumou?r|cancer|metasta", sample["term_name"], re.IGNORECASE
    )
    if tumour:  # "Colon Carcinoma Metastatic in the Brain" is both
        words = set(re.findall(r"\w+", sample["term_name"].lower()))
        own |= {name for organ in organs.values() for name in organ["related"] if name in words}
    found = (
        missing_organ(levels, sample["term_name"], organs)
        if sample["classification"] == "tissue" and not tumour
        else []
    )
    for name, share, count in other_organs(levels, own, organs):
        genes = f"{count} of {len(organs[name]['genes'])} genes of the {name}"
        size = f", at {share:.0%} of its level there" if share else ""
        if sample["classification"] in ("tissue", "organoid") and not tumour:
            verdict = NO if share >= 0.05 else CARE
            found.append((verdict, f"probably holds {name} too: {genes}{size}"))
        else:  # cells in culture and tumours can switch on genes of other organs themselves
            found.append((CARE, f"{genes}{size}; cells can make them themselves"))
    return found


def cell_markers() -> dict[str, dict]:
    """By kind of cell: its genes, and patterns for the names of samples that are, or may hold, such cells."""
    with CELLS.open() as stream:
        rows = csv.DictReader((line for line in stream if line[0] != "#"), delimiter="\t")
        return {row["cell"]: {**row, "genes": row["genes"].split()} for row in rows}


def cell_findings(levels: dict[str, float], experiment: dict, cells: dict[str, dict]) -> list[Finding]:
    """Cells without the genes of the kind that ENCODE names, or with nearly all genes of another kind."""
    sample = experiment["biosample_ontology"]
    if sample["classification"] not in ("primary cell", "in vitro differentiated cells"):
        return []  # cell lines may have lost them, and a tissue holds many kinds
    found = []
    for name, cell in cells.items():
        genes = cell["genes"]
        named = re.search(cell["name"], sample["term_name"])
        there = sum(levels.get(gene, 0) >= (LOWEST_LEVEL if named else MIXED_LEVEL) for gene in genes)
        if named:
            if there <= len(genes) / 4:
                text = f"only {there} of {len(genes)} genes of {name} cells: probably not such cells"
                found.append((NO, text))
        elif (
            cell["mixed"] != "-"
            and sample["classification"] == "primary cell"
            and there >= 0.75 * len(genes)
            and not re.search(cell["mixed"], sample["term_name"])
        ):
            found.append((CARE, f"{there} of {len(genes)} genes of {name} cells: probably holds such cells"))
    return found


def sex_finding(levels: dict[str, float], experiment: dict, replicate: int) -> list[Finding]:
    """The sex that the reads show beside the one of ENCODE's donor. Silent where the genes do not decide it."""
    named = {
        ((library.get("biosample") or {}).get("donor") or {}).get("sex")
        for entry in experiment["replicates"]
        if entry.get("biological_replicate_number") == replicate and (library := entry.get("library"))
    }
    male, female = sorted(levels.get(gene, 0) for gene in MALE_GENES), levels.get(FEMALE_GENE, 0)
    # The third strongest: one or two genes of chromosome Y may be hit by reads of their relatives on X.
    if male[-3] >= 5 and sum(male) >= 30 * female and named == {"female"}:
        seen, stated = "male", "female"
    elif female >= 1 and male[-1] <= female / 2 and named == {"male"}:
        seen, stated = "female", "male"
    else:
        return []
    text = f"the reads are of {seen} cells, ENCODE's donor is {stated}: do not trust its sex, age and donor"
    return [(USE, text)]  # the track itself is right


def read_peaks(file: Path) -> pl.DataFrame:
    schema = {"contig": pl.String, "start": pl.Int64, "end": pl.Int64, "name": pl.String, "score": pl.String}
    schema |= {"strand": pl.String, "strength": pl.Float64, "p": pl.Float64, "q": pl.Float64}
    if not file.stat().st_size:
        return pl.DataFrame(schema=schema)
    table = pl.read_csv(file, separator="\t", has_header=False, infer_schema=False)
    return table.select(
        pl.col(old).cast(kind).alias(new)
        for old, (new, kind) in zip(table.columns[:9], schema.items(), strict=True)
    )


def found_again(one: pl.DataFrame, two: pl.DataFrame) -> float:
    """Share of the strongest peaks of one replicate that overlap a peak of the other."""
    strongest = one.sort("q", descending=True).head(STRONGEST).with_columns(last=pl.col("end") - 1)
    if not strongest.height or not two.height:
        return 0.0
    # The furthest end of all peaks that begin at or before the last base of this one.
    others = two.sort("contig", "start").select(
        "contig", "start", until=pl.col("end").cum_max().over("contig")
    )
    both = strongest.sort("contig", "last").join_asof(
        others.rename({"start": "at"}), left_on="last", right_on="at", by="contig", check_sortedness=False
    )
    return (both["until"].fill_null(-1) > both["start"]).mean()


def peak_findings(row: dict[str, str], peaks: pl.DataFrame) -> list[Finding]:
    """What the numbers and peaks of one library of `chromatin` say."""
    found: list[Finding] = []
    enrichment = float(row["tss_enrichment"]) if row.get("tss_enrichment") else None
    if peaks.height < FEW_PEAKS:
        found.append((NO, f"only {peaks.height} peaks"))
    sure = peaks.filter(pl.col("q") >= SURE).height
    if row["assay"] in OPEN:
        if enrichment is not None and enrichment < LOWEST_ENRICHMENT:
            found.append((NO, f"almost no signal at gene starts, {enrichment:.1f}"))
        elif peaks.height > MANY_PEAKS and sure < SURE_SHARE * peaks.height:
            text = f"deep but weakly enriched: of the {peaks.height:,} peaks take only the {sure:,} with a q-value (column 9) of {SURE} or more"
            found.append((CARE, text))
    different = float(row["fragments"]) * (1 - float(row["duplicates"]))
    if different < FEW_FRAGMENTS:
        found.append((CARE, f"only {different / 1e6:.1f} million different fragments"))
    return found


def settings(run: Path) -> dict:
    return tomllib.loads((run / "main.oxoflow").read_text())["config"]


def judge(findings: list[Finding]) -> str:
    verdicts = {verdict for verdict, _ in findings}
    return next((verdict for verdict in (NO, CARE) if verdict in verdicts), USE)


def judge_experiment(libraries: dict[str, list[Finding]], together: list[Finding]) -> tuple[str, str]:
    """One verdict for all replicates. If only some are unusable, the others can still be taken."""
    single = {name: judge(found) for name, found in libraries.items()}
    good = [name for name, verdict in single.items() if verdict != NO]
    short = {name: name.partition("_")[2] for name in libraries}
    if not good:
        verdict = NO
    elif len(good) < len(libraries):
        verdict = f"only {', '.join(short[name] for name in good)}"
    else:
        verdict = judge([*together, *((v, "") for v in single.values())])
    reasons = [f"{short[name]}: {text}" for name, found in libraries.items() for _, text in found]
    return verdict, "; ".join([*reasons, *(text for _, text in together)])


def main(
    run: Annotated[Path, typer.Argument(help="A finished run folder of `ends`, `rna` or `chromatin`")],
    records: Annotated[
        Path | None, typer.Option(help="Folder for ENCODE's descriptions; default: encode/ in the run folder")
    ] = None,
) -> None:
    config, organs, cells = settings(run), markers(), cell_markers()
    pipeline = config["pipeline"]
    if pipeline not in (*AGREE, "chromatin"):
        raise typer.BadParameter(
            f"{run} is a run of {pipeline}; only {', '.join(AGREE)} and chromatin can be checked"
        )
    with (run / "samples.tsv").open() as stream:
        sheet = {row["sample"]: row for row in csv.DictReader(stream, delimiter="\t")}
    with (run / "results" / "quality.tsv").open() as stream:
        table = {row["sample"]: row for row in csv.DictReader(stream, delimiter="\t")}
    experiments: dict[str, list[str]] = defaultdict(list)
    for sample in table:
        if sheet[sample].get("assay") == "control":
            continue
        if match := re.fullmatch(r"(ENCSR\w{6})_rep\d+\w*", sample):
            experiments[match[1]].append(sample)
    human = config["genome"].startswith("human")
    names = {gene for organ in organs.values() for gene in organ["genes"]} | {*MALE_GENES, FEMALE_GENE}
    names |= {gene for part in PART_OF_ORGAN.values() for gene in part}
    names |= {gene for cell in cells.values() for gene in cell["genes"]}
    if pipeline == "ends":
        genes = wanted_genes(Path(config["reference"]) / "genes.gtf", names)
    elif pipeline == "rna":
        symbols = pl.read_csv(run / "results/genes.tsv", separator="\t", infer_schema=False)
        symbols = symbols.select("gene_id", "gene_name", "gene_type")
        tpm, counts = (
            pl.read_csv(run / "results" / file, separator="\t", infer_schema=False)
            .with_columns(pl.col(list(table)).cast(pl.Float64))
            .join(symbols, on="gene_id")
            for file in ("gene_tpm.tsv", "gene_counts.tsv")
        )
        tpm = among_coding(tpm, list(table))
        wanted = tpm.filter(pl.col("gene_name").is_in(sorted(names)))  # XIST makes no protein
        tpm = tpm.filter(pl.col("gene_type") == "protein_coding")

    lines = []
    for accession, samples in sorted(experiments.items()):
        experiment = record(accession, records or run / "encode")
        libraries: dict[str, list[Finding]] = {}
        compared = {}
        for sample in sorted(samples):
            row, assay = table[sample], sheet[sample].get("assay", "rna")
            if pipeline == "chromatin":
                file = next((run / "results" / "peaks").glob(f"{sample}.*Peak"))
                peaks = read_peaks(file)
                libraries[sample] = peak_findings(row, peaks)
                if judge(libraries[sample]) != NO:  # otherwise the comparison says nothing about the good one
                    compared[sample] = peaks
                continue
            found, dna = library_findings(row, assay), []
            replicate = int(re.search(r"_rep(\d+)", sample)[1])
            if theirs := their_share(experiment, replicate):
                found += compare_shares(own_share(run, row), theirs)
            if pipeline == "rna":
                found += strand_finding(row, experiment)
                found += joined_libraries(experiment, reads_of(run, sample))
                dna = dna_findings(row)
                found += dna
                levels = dict(wanted.select("gene_name", sample).rows())
                found += small_rna_finding(counts, sample)
                compared[sample] = tpm.select("gene_id", level=pl.col(sample))
            else:
                ends = read_ends(run / "coverage" / f"{sample}.tsv.gz")
                compared[sample] = windows(ends, None if assay.startswith("eclip") else "1")
                levels = gene_levels(ends, genes) if assay in CAPPED else {}
            if human and levels:  # none for eCLIP
                if judge(dna) != NO:  # DNA gives every gene a few reads
                    found += organ_findings(levels, experiment, organs)
                    found += cell_findings(levels, experiment, cells)
                found += sex_finding(levels, experiment, replicate)
            libraries[sample] = found
        together: list[Finding] = []
        agreements = []
        binding = any(sheet[sample].get("assay", "").startswith("eclip") for sample in samples)
        for index, one in enumerate(sorted(compared)):
            for two in sorted(compared)[index + 1 :]:
                if pipeline == "chromatin":
                    pair = compared[one], compared[two]
                    agreements.append(min(found_again(*pair), found_again(*reversed(pair))))
                    continue
                if binding:
                    pair = compared[one], compared[two]
                    shares = [bound_again(*pair), bound_again(*reversed(pair))]
                    agreements += [share for share in shares if share is not None]
                    continue
                on = ["gene_id"] if pipeline == "rna" else ["contig", "strand", "window"]
                value = rank_agreement(compared[one], compared[two], on, 1 if pipeline == "rna" else STRONG)
                if value is not None:
                    agreements.append(value)
        if pipeline == "chromatin":
            if agreements and min(agreements) < PEAKS_AGREE:
                text = f"only {min(agreements):.0%} of the strongest peaks of a replicate are in the other: take those in both"
                together.append((CARE, text))
        elif binding:
            if agreements and min(agreements) < BOUND_AGAIN:
                text = f"only {min(agreements):.0%} of the strong sites of a replicate are in the other, as with an unrelated protein"
                together.append((CARE, text))
        elif agreements and min(agreements) < AGREE[pipeline]:
            together.append((CARE, f"its replicates do not agree well, {min(agreements):.2f}"))
        if len(samples) == 1:
            together.append((USE, "one replicate, so its repeatability is not known"))
        verdict, why = judge_experiment(libraries, together)
        agreement = f"{min(agreements):.3f}" if agreements else "NA"
        name = sample_name(experiment)
        lines.append([accession, name, str(len(samples)), verdict, agreement, why or "-"])
        print(*lines[-1], sep="\t", flush=True)
    head = ["experiment", "biosample", "replicates", "verdict", "replicates_agree", "why"]
    text = "".join("\t".join(line) + "\n" for line in [head, *lines])
    (run / "results" / "checks.tsv").write_text(text)


if __name__ == "__main__":
    typer.run(main)
