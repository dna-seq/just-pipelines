"""Peaks that replicates agree on, one common set per assay and target, and counts in it for every sample.

1. Replicates (same assay, target, shape and group): peaks are called once more on all their fragments
   together. Such a peak is kept if more than half of the replicates have a peak there of their own, so
   both of two, two of three. "There" means that half of either peak lies in the other one.
2. The peaks of all groups of one assay and target are joined where they overlap.
3. In these every sample is counted, for a differential analysis with DESeq2, edgeR, limma and so on.
"""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import polars as pl
from fragments_io import CUT_ASSAYS, cuts, hits, join, overlap, read_counts, read_peaks, scan_fragments
from peaks import call_peaks

Row = dict[str, str]


def own_peaks(row: Row) -> pl.DataFrame:
    return read_peaks(Path(f"results/peaks/{row['sample']}.{row['peaks']}Peak"))


def supported(pooled: pl.DataFrame, own: list[pl.DataFrame]) -> pl.DataFrame:
    """The pooled peaks that more than half of the tables in `own` support."""
    votes = pl.concat([table.with_columns(voter=pl.lit(number)) for number, table in enumerate(own)])
    shared = pl.min_horizontal("end", "end_right") - pl.max_horizontal("start", "start_right")
    shorter = pl.min_horizontal(pl.col("end") - pl.col("start"), pl.col("end_right") - pl.col("start_right"))
    enough = (
        overlap(pooled, votes)
        .filter(2 * shared >= shorter)
        .group_by("name")
        .agg(pl.col("voter_right").n_unique())
        .filter(2 * pl.col("voter_right") > len(own))
        .collect()
    )
    return pooled.filter(pl.col("name").is_in(enough["name"].implode()))


def replicate_peaks(rows: list[Row], args: argparse.Namespace, target: Path) -> pl.DataFrame:
    names = [row["sample"] for row in rows]
    controls = sorted({row["control"] for row in rows} - {"-"})
    shape = rows[0]["peaks"]
    prefix = call_peaks(names, controls, rows[0]["assay"], shape, args.max_qvalue, args.threads, args.work)
    pooled = read_peaks(Path(f"{prefix}_peaks.{shape}Peak"))
    kept = supported(pooled, [own_peaks(row) for row in rows])
    named = kept.with_columns(pl.col("name").str.replace("macs3_peak", target.name, literal=True))
    named.write_csv(f"{target}.{shape}Peak", separator="\t", include_header=False, quote_style="never")
    print(f"{target.name}: {len(kept)} of {len(pooled)} peaks are supported by most of {', '.join(names)}")
    return kept


def share_of_cuts(fragments: pl.LazyFrame, regions: pl.DataFrame) -> float:
    """Share of the cuts that lie in the regions, which must not overlap. Like SPOT, ENCODE's measure for DNase-seq."""
    points = cuts(fragments).with_columns(start="at", end=pl.col("at") + 1)
    inside = overlap(points, regions).select(pl.len()).collect(engine="streaming").item()
    return inside / points.select(pl.len()).collect().item()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("samples", type=Path, help="samples.tsv of the run")
    parser.add_argument("max_qvalue", type=float)
    parser.add_argument("threads", type=int)
    parser.add_argument("work", type=Path)
    parser.add_argument("summary", type=Path)
    args = parser.parse_args()

    with args.samples.open() as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    sets: dict[str, dict[str, list[Row]]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        if row["assay"] != "control":
            name = ".".join(part for part in (row["assay"], row["target"], row["peaks"]) if part != "-")
            group = row["group"] if row["group"] != "-" else row["sample"]
            sets[name][group].append(row)

    for folder in ("results/consensus", "results/counts"):
        Path(folder).mkdir(parents=True, exist_ok=True)
    summary = []
    for name, groups in sets.items():
        found = [
            replicate_peaks(members, args, Path(f"results/consensus/{name}.{group}"))
            if len(members) > 1
            else own_peaks(members[0])
            for group, members in groups.items()
        ]
        number = pl.int_range(1, pl.len() + 1)
        table = common = join(found).with_columns(name=pl.format("{}_{}", pl.lit(name), number))
        common.write_csv(f"results/consensus/{name}.bed", separator="\t", include_header=False)
        for row in (row for members in groups.values() for row in members):
            sample = row["sample"]
            own = own_peaks(row)
            own_joined = join([own])
            fragments = scan_fragments(Path(f"fragments/{sample}.bed.gz")).collect().lazy()
            length = json.loads(Path(f"qc/{sample}.signal.json").read_text())["strands"]["fragment_length"]
            in_own, in_common = (
                hits(fragments, regions, length, row["assay"] in CUT_ASSAYS).collect(engine="streaming")
                for regions in (own_joined, common)
            )
            counts = in_common.group_by(name="name_right").agg(pl.len().alias(sample))
            table = table.join(counts, on="name", how="left", maintain_order="left").with_columns(
                pl.col(sample).fill_null(0)
            )
            if row["assay"] == "dnase":
                frip, frip_common = (share_of_cuts(fragments, regions) for regions in (own_joined, common))
            else:
                total = read_counts(Path(f"qc/{sample}.reads.tsv"))["fragments"]
                frip, frip_common = (found["fragment"].n_unique() / total for found in (in_own, in_common))
            summary.append(
                {
                    "sample": sample,
                    "set": name,
                    "group": row["group"],
                    "peaks": len(own),
                    "bases_in_peaks": (own_joined["end"] - own_joined["start"]).sum(),
                    "frip": round(frip, 4),
                    "common_peaks": len(common),
                    "frip_common": round(frip_common, 4),
                }
            )
        table.write_csv(f"results/counts/{name}.tsv", separator="\t")
    pl.DataFrame(summary).write_csv(args.summary, separator="\t")


if __name__ == "__main__":
    main()
