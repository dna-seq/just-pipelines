"""Write what was counted at every base of the genome, as raw counts, not per million.

raw_tracks.py SAMPLE ASSAY MIN_MAPQ CUT_WINDOW CONTIGS THREADS WORK_DIR BIGWIG DESCRIPTION

    ATAC-seq, DNase    cuts: both ends of a pair, the first base of a single read
    everything else    fragments that cover the base, controls included. Single reads are made as long as the
                       fragments; those of a control as long as those of the samples it belongs to.
                       For STARR-seq: fragments among the RNA; those among the DNA are the track of its control.

Each different fragment counts once. Only the track of DNase-seq counts every copy, because ENCODE's signal does.
A second one beside it, SAMPLE.raw.once.bw, has each different fragment once.

ATAC-seq and DNase-seq also get SAMPLE.raw.smoothed.bw: the cuts of SAMPLE.raw.bw, each counting 1 on every one of the
CUT_WINDOW bases around it. This is the pileup from which ENCODE makes its signal of ATAC-seq.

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
    """How many regions cover each base, as the lines of a bedGraph file. Bases without any are left out.

    A region counts as often as its column `times` says.
    """
    change = pl.col("change")
    starts = regions.select("contig", at="start", change=pl.col("times"))
    ends = regions.select("contig", at="end", change=-pl.col("times"))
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


def spread(points: pl.LazyFrame, window: int, sizes: dict[str, int]) -> pl.LazyFrame:
    """The bases around each cut. Of an even number one more lies before the cut, as with `macs3 --shift -75 --extsize 150`."""
    start = pl.col("start") - window // 2
    return within_contigs(points.with_columns(start=start.clip(0), end=start + window), sizes)


def ways_to_count(assay: str, paired: bool) -> list[tuple[str, bool, bool, str]]:
    """The tracks of a sample: what comes before .bw in the name, whether cuts are spread, whether copies count, and that in words."""
    once = (
        "each different fragment counts 1" if paired else "reads with the same first base and strand count 1"
    )
    if assay == "dnase":
        copies = "each copy counts 1"
        return [("", False, True, copies), (".once", False, False, once), (".smoothed", True, True, copies)]
    plain = ("", False, False, once)
    return [plain, (".smoothed", True, False, once)] if assay in CUT_ASSAYS else [plain]


def fragment_length(sample: str, sheet: pl.DataFrame) -> int:
    """Average over the samples that this one is a control of, or else its own."""
    treated = sheet.filter(pl.col("control") == sample)["sample"].to_list()
    found = [json.loads(Path(f"qc/{name}.signal.json").read_text()) for name in treated or [sample]]
    return round(fmean(signal["strands"]["fragment_length"] for signal in found))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("sample")
    parser.add_argument("assay")
    parser.add_argument("min_mapq", type=int)
    parser.add_argument(
        "cut_window", type=int, help="bases over which each cut is spread in the smoothed track"
    )
    parser.add_argument("contigs", type=Path)
    parser.add_argument("threads", type=int)
    parser.add_argument("work", type=Path)
    parser.add_argument("bigwig", type=Path)
    parser.add_argument("description", type=Path)
    args = parser.parse_args()
    if args.cut_window < 1:
        raise SystemExit(f"cut_window is {args.cut_window}, but must be 1 or more")

    sizes = {c[0]: int(c[1]) for c in (line.split("\t") for line in args.contigs.read_text().splitlines())}
    sheet = pl.read_csv("samples.tsv", separator="\t", infer_schema=False, quote_char=None)
    counts = read_counts(Path(f"qc/{args.sample}.reads.tsv"))
    fragments = scan_fragments(Path(f"fragments/{args.sample}.bed.gz"))
    limit = counts.get(
        "mapping_quality_limit", args.min_mapq
    )  # lower for short reads; not in old run folders
    counted, ends, length = "fragments", 1, None
    if args.assay in CUT_ASSAYS:
        counted, ends = "cuts", 2 if counts["paired"] else 1
        regions = cuts(fragments).select("contig", "copies", start="at", end=pl.col("at") + 1)
    else:
        if not counts["paired"]:
            length = fragment_length(args.sample, sheet)
            fragments = dna(fragments, length)
        regions = within_contigs(fragments, sizes)
    # An earlier run may have had another assay in the sheet.
    for name in (".once", ".smoothed"):
        args.bigwig.with_suffix(f"{name}.bw").unlink(missing_ok=True)
    rows = []
    for name, smoothed, with_copies, in_words in ways_to_count(args.assay, bool(counts["paired"])):
        times = pl.col("copies") if with_copies else pl.lit(1, pl.Int64)
        size = ends * fragments.with_columns(times=times).select(pl.col("times").sum()).collect().item()
        counts_on = spread(regions, args.cut_window, sizes) if smoothed else regions
        table = depth(counts_on.with_columns(times=times))
        if table.is_empty():  # a bigWig file cannot be empty
            table = pl.DataFrame([(next(iter(sizes)), 0, 1, 0)], schema=table.schema, orient="row")
        bedgraph = args.work / "raw.bdg"
        table.write_csv(bedgraph, separator="\t", include_header=False)
        bigwig = args.bigwig.with_suffix(f"{name}.bw")
        write_bigwig(bedgraph, args.contigs, args.threads, bigwig)
        rows.append(
            {
                "sample": args.sample,
                "file": bigwig.name,
                "counted": f"smoothed {counted}" if smoothed else counted,
                "strand": "both",
                "places": "unique",
                "several_places": f"left out (mapping quality below {limit})",
                "duplicates": in_words,
                "library_size": size,
                "assay": args.assay,
                "reads_extended_to": str(args.cut_window if smoothed else length or "-"),
            }
        )
    pl.DataFrame(rows).write_csv(args.description, separator="\t")
    print(args.description.read_text(), end="")


if __name__ == "__main__":
    main()
