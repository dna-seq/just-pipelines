"""The important numbers of each 5' end library in one table, for people and for MultiQC.

ends_numbers.py GENES_GTF OUT_TSV OUT_MULTIQC OUT_WARNINGS SAMPLE...

Reads qc/SAMPLE.Log.final.out, qc/SAMPLE.ends.tsv, qc/SAMPLE.duplicate-metrics.tsv and coverage/SAMPLE.tsv.gz, and for
single eCLIP reads the numbers of sample_barcode.py, qc/LANE.filter.tsv of each lane in lanes/SAMPLE.tsv. What start_bases.py
found is in qc/LANE.start1.tsv and qc/LANE.start2.tsv.
"""

import csv
import sys
from pathlib import Path

import polars as pl
from quality_table import lanes_of, raw_reads, share, star_log, write_tables, write_warnings
from rna_genes import COLUMNS as GTF_COLUMNS

NEAR = 50  # bases
FEW_ENDS_COUNT = ("rampage", "procap")
FEW_ENDS = 2_000_000  # different ones; how it was chosen: README, "Is the library good enough?"

COLUMNS = {
    "raw_reads": "read pairs or single reads in the files, before trimming",
    "reads": "read pairs or single reads after trimming",
    "linker_left": "bases that most reads still have in common at their start, after what was cut: a linker, by its look. Must be 0. Otherwise the starts are at wrong bases; logs/SAMPLE.align.log says what to set in the sample sheet",
    "same_umi": "share of the first reads with the most frequent random bases (UMI), in the lane and read where it is highest. Should be low: above 0.25 the bases are not random, and different molecules are lost as copies",
    "sample_barcode": "share of single eCLIP reads, before trimming, that ran into a barcode of the sample, which was cut off. 0: no barcode found",
    "unique": "share of them with one place in the genome",
    "unique_of_raw": "share of the raw reads with one place in the genome; ENCODE counts in this way",
    "several_places": "share of them with 2 to 20 places",
    "counted": "5' ends or crosslinks in the tracks, each read once: the library size",
    "different_ends": "counted ends without copies: how many different molecules were seen, about. NA for single reads without a UMI, in which copies cannot be told from a strong start",
    "unclear_start": "share of aligned reads left out because more bases at their start do not fit the genome than allowed",
    "cap_g": "share of aligned reads whose first base was an extra G from the cap, which was taken off",
    "umi_copies": "share of aligned reads left out as copies with the same UMI",
    "duplicates": "share of reads or pairs at the same place as another one; they are counted, unless a UMI tells copies, as always in eCLIP",
    "near_starts": f"share of the 5' ends with one place that lie within {NEAR} bases of the start of an annotated transcript on their strand",
    "right_strand": f"share on the strand of the transcript, of all 5' ends within {NEAR} bases of an annotated start. Near 0: the wrong read was counted",
    "gene_strand": "share on the strand of the gene, of the different bases in annotated genes where 5' ends with one place begin. Each base counts once, so that a few very strong places do not decide. Near 1 for eCLIP; about 0.2: the wrong read was counted",
    "plus": "share of the 5' ends with one place on the plus strand; about half",
    "ribosomal": "share of aligned reads in ribosomal RNA genes of the annotation, mitochondrial ones included",
}


def transcript_starts(annotation: Path) -> pl.DataFrame:
    """Contig, strand and 0-based position of the first base of every transcript, from its exons."""
    exons = pl.scan_csv(
        annotation, separator="\t", comment_prefix="#", has_header=False, quote_char=None,
        new_columns=GTF_COLUMNS,
        schema_overrides={"contig": pl.String, "score": pl.String, "frame": pl.String},
    ).filter(pl.col("feature") == "exon")  # fmt: skip
    return (
        exons.select(
            "contig", "strand", "start", "end",
            transcript=pl.col("notes").str.extract(r'(?:^|\s)transcript_id "([^"]+)"'),
        )
        .group_by("contig", "strand", "transcript")
        .agg(pl.col("start").min() - 1, pl.col("end").max() - 1)
        .select("contig", "strand", at=pl.when(pl.col("strand") == "+").then("start").otherwise("end"))
        .unique()
        .collect(engine="streaming")
    )  # fmt: skip


def gene_places(annotation: Path) -> pl.DataFrame:
    """Contig, strand, 0-based start and end of the genes, those of one strand that overlap joined."""
    genes = pl.scan_csv(
        annotation, separator="\t", comment_prefix="#", has_header=False, quote_char=None,
        new_columns=GTF_COLUMNS,
        schema_overrides={"contig": pl.String, "score": pl.String, "frame": pl.String},
    ).filter(pl.col("feature") == "gene")  # fmt: skip
    strand = ["contig", "strand"]
    before = pl.col("end").cum_max().shift(1).over(strand)
    return (
        genes.select("contig", "strand", pl.col("start") - 1, "end")
        .sort("contig", "strand", "start")
        .with_columns(block=(pl.col("start") > before).fill_null(True).cum_sum().over(strand))
        .group_by("contig", "strand", "block")
        .agg(pl.col("start").min(), pl.col("end").max())
        .drop("block")
        .collect()
    )


def in_genes(ends: pl.DataFrame, genes: pl.DataFrame) -> float | None:
    """Share on the strand of the gene, each base counted once. One in genes of both strands is on the right one."""
    names = {"+": "plus", "-": "minus"}
    parts = []
    for strand, name in names.items():
        inside = ends.filter(pl.col("track").str.ends_with(f".unique.{name}.bw")).sort("contig", "at")
        for column, side in (("right", strand), ("wrong", "-" if strand == "+" else "+")):
            blocks = genes.filter(pl.col("strand") == side).select("contig", "start", last="end")
            inside = inside.join_asof(
                blocks.sort("contig", "start"), left_on="at", right_on="start", by="contig",
                check_sortedness=False,
            ).with_columns((pl.col("at") < pl.col("last")).fill_null(False).alias(column))  # fmt: skip
            inside = inside.drop("start", "last", strict=False)
        parts.append(inside)
    both = pl.concat(parts)
    right = both.filter("right").height
    return share(right, right + both.filter(pl.col("wrong") & ~pl.col("right")).height)


def near(ends: pl.DataFrame, starts: pl.DataFrame) -> int:
    """Sum of the counts within NEAR bases of a start, whatever the strand columns say."""
    places = starts.select("contig", "at").unique().sort("contig", "at").with_columns(start=pl.col("at"))
    joined = ends.sort("contig", "at").join_asof(
        places, on="at", by="contig", strategy="nearest", tolerance=NEAR, check_sortedness=False
    )
    return joined.filter(pl.col("start").is_not_null())["count"].sum()


def places(ends: pl.DataFrame, starts: pl.DataFrame) -> dict[str, float | None]:
    """Where the 5' ends lie: `ends` has track, contig, at and count."""
    strands = {"+": "plus", "-": "minus"}
    unique = {
        strand: ends.filter(pl.col("track").str.ends_with(f".unique.{name}.bw"))
        for strand, name in strands.items()
    }
    total = {strand: table["count"].sum() for strand, table in unique.items()}
    on = {strand: starts.filter(pl.col("strand") == strand) for strand in strands}
    right = sum(near(unique[strand], on[strand]) for strand in strands)
    wrong = near(unique["+"], on["-"]) + near(unique["-"], on["+"])
    return {
        "near_starts": share(right, sum(total.values())),
        "right_strand": share(right, right + wrong),
        "plus": share(total["+"], sum(total.values())),
    }


def linker_left(sample: str) -> int | None:
    """The longest linker that start_bases.py saw in a lane, or nothing if it did not look."""
    files = [Path(f"qc/{lane}.start{read}.tsv") for lane in lanes_of(sample) for read in (1, 2)]
    return max((int(file.read_text().split("\t")[2]) for file in files if file.is_file()), default=None)


def same_umi(sample: str) -> float | None:
    """The highest share of one UMI that start_bases.py saw in a lane."""
    files = [Path(f"qc/{lane}.start{read}.tsv") for lane in lanes_of(sample) for read in (1, 2)]
    fields = [file.read_text().rstrip("\n").split("\t") for file in files if file.is_file()]
    return max((float(field[3]) for field in fields if len(field) > 3 and field[3] != "NA"), default=None)


def barcode_cut(sample: str) -> float | None:
    """Share of the reads of all lanes from which the barcode of the sample was cut, or nothing if it was not looked for."""
    files = [file for lane in lanes_of(sample) if (file := Path(f"qc/{lane}.filter.tsv")).is_file()]
    tables = [dict(line.split("\t") for line in file.read_text().splitlines()) for file in files]
    return share(sum(int(table["cut"]) for table in tables), sum(int(table["reads"]) for table in tables))


def different_ends(counted: int, duplicates: float, paired: bool, umi: bool) -> int | None:
    """With a UMI the copies are left out already."""
    if umi:
        return counted
    return round(counted * (1 - duplicates)) if paired else None


def warnings(assay: str, different: int | None) -> list[str]:
    if assay not in FEW_ENDS_COUNT or different is None or different >= FEW_ENDS:
        return []
    text = (
        f"only {different / 1e6:.1f} million different ends: weak starts are probably not repeatable. "
        "The strongest starts can still be right"
    )
    return [text]


def numbers(
    sample: str, sheet: dict[str, str], starts: pl.DataFrame, genes: pl.DataFrame
) -> dict[str, float | None]:
    star = star_log(Path(f"qc/{sample}.Log.final.out").read_text())
    lines = Path(f"qc/{sample}.ends.tsv").read_text().splitlines()
    counts = {name: int(value) for name, value in (line.split("\t") for line in lines)}
    with Path(f"qc/{sample}.duplicate-metrics.tsv").open() as stream:
        duplicates = next(csv.DictReader(stream, delimiter="\t"))
    ends = pl.read_csv(
        f"coverage/{sample}.tsv.gz", separator="\t", has_header=False,
        schema={"track": pl.String, "contig": pl.String, "at": pl.Int64, "end": pl.Int64, "count": pl.Int64},
    )  # fmt: skip
    raw = raw_reads(sample)
    paired = int(duplicates["mapped_pairs"]) > 0
    return {
        "raw_reads": raw,
        "reads": int(star["Number of input reads"]),
        "linker_left": linker_left(sample),
        "same_umi": same_umi(sample),
        "sample_barcode": barcode_cut(sample),
        "unique": star["Uniquely mapped reads %"],
        "unique_of_raw": share(star["Uniquely mapped reads number"], raw),
        "several_places": star["% of reads mapped to multiple loci"],
        "counted": counts["counted"],
        "different_ends": different_ends(
            counts["counted"], float(duplicates["frac_duplicates"]), paired, sheet["umi"] != "-"
        ),
        "unclear_start": share(counts["unclear"], counts["reads"]),
        "cap_g": share(counts["cap_g"], counts["reads"]),
        "umi_copies": share(counts["copies"], counts["reads"]),
        "duplicates": round(float(duplicates["frac_duplicates"]), 4),
        **places(ends, starts),
        "gene_strand": in_genes(ends, genes),
        "ribosomal": share(counts["ribosomal"], counts["reads"]) if "ribosomal" in counts else None,
    }


def main() -> None:
    annotation, out_tsv, out_multiqc, out_warnings = map(Path, sys.argv[1:5])
    starts, genes = transcript_starts(annotation), gene_places(annotation)
    with Path("samples.tsv").open() as stream:
        sheet = {row["sample"]: row for row in csv.DictReader(stream, delimiter="\t")}
    samples = {sample: numbers(sample, sheet[sample], starts, genes) for sample in sys.argv[5:]}
    write_tables("ends_numbers", COLUMNS, samples, out_tsv, out_multiqc)
    write_warnings(
        {
            sample: warnings(sheet[sample]["assay"], row["different_ends"])
            for sample, row in samples.items()
            if sheet[sample]["assay"] in FEW_ENDS_COUNT
        },
        "RAMPAGE and PRO-cap libraries with few different molecules. The limit comes from 45 pairs of RAMPAGE replicates and held in 14 others; for PRO-cap it comes from four pairs that were thinned.",
        out_warnings,
    )


if __name__ == "__main__":
    main()
