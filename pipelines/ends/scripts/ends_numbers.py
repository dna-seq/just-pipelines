"""The important numbers of each 5' end library in one table, for people and for MultiQC.

ends_numbers.py GENES_GTF OUT_TSV OUT_MULTIQC SAMPLE...

Reads qc/SAMPLE.Log.final.out, qc/SAMPLE.ends.tsv, qc/SAMPLE.duplicate-metrics.tsv and coverage/SAMPLE.tsv.gz, and for
single eCLIP reads the numbers of sample_barcode.py, qc/LANE.filter.tsv of each lane in lanes/SAMPLE.tsv. What start_bases.py
found is in qc/LANE.start1.tsv and qc/LANE.start2.tsv.
"""

import csv
import sys
from pathlib import Path

import polars as pl
from quality_table import share, star_log, write_tables
from rna_genes import COLUMNS as GTF_COLUMNS

NEAR = 50  # bases

COLUMNS = {
    "reads": "read pairs or single reads after trimming",
    "linker_left": "bases that most reads still have in common at their start, after what was cut: a linker, by its look. Must be 0. Otherwise the starts are at wrong bases; logs/SAMPLE.align.log says what to set in the sample sheet",
    "sample_barcode": "share of single eCLIP reads, before trimming, that ran into a barcode of the sample, which was cut off. 0: no barcode found",
    "unique": "share of them with one place in the genome",
    "several_places": "share of them with 2 to 20 places",
    "counted": "5' ends or crosslinks in the tracks, each read once: the library size",
    "unclear_start": "share of aligned reads left out because more bases at their start do not fit the genome than allowed",
    "cap_g": "share of aligned reads whose first base was an extra G from the cap, which was taken off",
    "umi_copies": "share of aligned reads left out as copies with the same UMI",
    "duplicates": "share of reads or pairs at the same place as another one; they are counted, unless a UMI tells copies, as always in eCLIP",
    "near_starts": f"share of the 5' ends with one place that lie within {NEAR} bases of the start of an annotated transcript on their strand",
    "right_strand": f"share on the strand of the transcript, of all 5' ends within {NEAR} bases of an annotated start. Near 0: the wrong read was counted",
    "gene_strand": "share on the strand of the gene, of the 5' ends with one place that lie in an annotated gene. Near 1 for eCLIP; near 0: the wrong read was counted",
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
    """Share on the strand of the gene. An end in genes of both strands is on the right one."""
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
    right = both.filter("right")["count"].sum()
    return share(right, right + both.filter(pl.col("wrong") & ~pl.col("right"))["count"].sum())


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


def lanes_of(sample: str) -> list[str]:
    return [line.split("\t")[1] for line in Path(f"lanes/{sample}.tsv").read_text().splitlines()]


def linker_left(sample: str) -> int | None:
    """The longest linker that start_bases.py saw in a lane, or nothing if it did not look."""
    files = [Path(f"qc/{lane}.start{read}.tsv") for lane in lanes_of(sample) for read in (1, 2)]
    return max((int(file.read_text().split("\t")[2]) for file in files if file.is_file()), default=None)


def barcode_cut(sample: str) -> float | None:
    """Share of the reads of all lanes from which the barcode of the sample was cut, or nothing if it was not looked for."""
    files = [file for lane in lanes_of(sample) if (file := Path(f"qc/{lane}.filter.tsv")).is_file()]
    tables = [dict(line.split("\t") for line in file.read_text().splitlines()) for file in files]
    return share(sum(int(table["cut"]) for table in tables), sum(int(table["reads"]) for table in tables))


def numbers(sample: str, starts: pl.DataFrame, genes: pl.DataFrame) -> dict[str, float | None]:
    star = star_log(Path(f"qc/{sample}.Log.final.out").read_text())
    lines = Path(f"qc/{sample}.ends.tsv").read_text().splitlines()
    counts = {name: int(value) for name, value in (line.split("\t") for line in lines)}
    with Path(f"qc/{sample}.duplicate-metrics.tsv").open() as stream:
        duplicates = next(csv.DictReader(stream, delimiter="\t"))
    ends = pl.read_csv(
        f"coverage/{sample}.tsv.gz", separator="\t", has_header=False,
        schema={"track": pl.String, "contig": pl.String, "at": pl.Int64, "end": pl.Int64, "count": pl.Int64},
    )  # fmt: skip
    return {
        "reads": int(star["Number of input reads"]),
        "linker_left": linker_left(sample),
        "sample_barcode": barcode_cut(sample),
        "unique": star["Uniquely mapped reads %"],
        "several_places": star["% of reads mapped to multiple loci"],
        "counted": counts["counted"],
        "unclear_start": share(counts["unclear"], counts["reads"]),
        "cap_g": share(counts["cap_g"], counts["reads"]),
        "umi_copies": share(counts["copies"], counts["reads"]),
        "duplicates": round(float(duplicates["frac_duplicates"]), 4),
        **places(ends, starts),
        "gene_strand": in_genes(ends, genes),
        "ribosomal": share(counts["ribosomal"], counts["reads"]) if "ribosomal" in counts else None,
    }


def main() -> None:
    annotation, out_tsv, out_multiqc = map(Path, sys.argv[1:4])
    starts, genes = transcript_starts(annotation), gene_places(annotation)
    samples = {sample: numbers(sample, starts, genes) for sample in sys.argv[4:]}
    write_tables("ends_numbers", COLUMNS, samples, out_tsv, out_multiqc)


if __name__ == "__main__":
    main()
