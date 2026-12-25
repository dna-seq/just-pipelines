"""Write what was counted at every base of the genome, as raw counts, not per million.

raw_tracks.py SAMPLE ASSAY CONTIGS THREADS WORK_DIR BIGWIG DESCRIPTION

    ATAC-seq, DNase    cuts: both ends of a pair, the first base of a single read
    everything else    fragments that cover the base, controls included. Single reads are made as long as the
                       fragments; those of a control as long as those of the samples it belongs to.
                       For STARR-seq: fragments among the RNA; those among the DNA are the track of its control.

Reads samples.tsv, fragments/SAMPLE.bed.gz, and qc/NAME.reads.tsv and qc/NAME.signal.json.
"""

import argparse
import json
from pathlib import Path
from statistics import fmean

import polars as pl
from fragments_io import CUT_ASSAYS, cuts, dna, read_counts, scan_fragments
from peaks import write_bigwig


def depth(regions: pl.LazyFrame) -> pl.DataFrame:
    """How many regions cover each base, as the lines of a bedGraph file. Bases without any are left out."""
    change = pl.col("change")
    starts = regions.select("contig", at="start", change=pl.lit(1, pl.Int64))
    ends = regions.select("contig", at="end", change=pl.lit(-1, pl.Int64))
    steps = pl.concat([starts, ends]).group_by("contig", "at").agg(change.sum()).filter(change != 0)
    # All regions of a contig have ended before the next contig begins, so one sum runs through all.
    return (
        steps.sort("contig", "at")
        .select("contig", start="at", end=pl.col("at").shift(-1), count=change.cum_sum())
        .filter(pl.col("count") > 0)
        .collect(engine="streaming")
    )


def within_contigs(regions: pl.LazyFrame, sizes: dict[str, int]) -> pl.LazyFrame:
    """Single reads that were made longer may reach over the end of a contig."""
    size = pl.col("contig").replace_strict(sizes, return_dtype=pl.Int64)
    return regions.with_columns(end=pl.min_horizontal("end", size))


def fragment_length(sample: str, sheet: pl.DataFrame) -> int:
    """Average over the samples that this one is a control of, or else its own."""
    treated = sheet.filter(pl.col("control") == sample)["sample"].to_list()
    found = [json.loads(Path(f"qc/{name}.signal.json").read_text()) for name in treated or [sample]]
    return round(fmean(signal["strands"]["fragment_length"] for signal in found))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("sample")
    parser.add_argument("assay")
    parser.add_argument("contigs", type=Path)
    parser.add_argument("threads", type=int)
    parser.add_argument("work", type=Path)
    parser.add_argument("bigwig", type=Path)
    parser.add_argument("description", type=Path)
    args = parser.parse_args()

    sizes = {c[0]: int(c[1]) for c in (line.split("\t") for line in args.contigs.read_text().splitlines())}
    sheet = pl.read_csv("samples.tsv", separator="\t", infer_schema=False, quote_char=None)
    counts = read_counts(Path(f"qc/{args.sample}.reads.tsv"))
    fragments = scan_fragments(Path(f"fragments/{args.sample}.bed.gz"))
    counted, size, length = "fragments", counts["fragments"], None
    if args.assay in CUT_ASSAYS:
        counted, size = "cuts", size * (2 if counts["paired"] else 1)
        regions = cuts(fragments).select("contig", start="at", end=pl.col("at") + 1)
    else:
        if not counts["paired"]:
            length = fragment_length(args.sample, sheet)
            fragments = dna(fragments, length)
        regions = within_contigs(fragments, sizes)
    table = depth(regions)
    if table.is_empty():  # a bigWig file cannot be empty
        table = pl.DataFrame([(next(iter(sizes)), 0, 1, 0)], schema=table.schema, orient="row")
    bedgraph = args.work / "raw.bdg"
    table.write_csv(bedgraph, separator="\t", include_header=False)
    write_bigwig(bedgraph, args.contigs, args.threads, args.bigwig)
    values = {
        "sample": args.sample,
        "file": args.bigwig.name,
        "counted": counted,
        "strand": "both",
        "places": "unique",
        "library_size": size,
        "assay": args.assay,
        "reads_extended_to": length or "-",
    }
    args.description.write_text("\t".join(values) + "\n" + "\t".join(map(str, values.values())) + "\n")
    print(args.description.read_text(), end="")


if __name__ == "__main__":
    main()
