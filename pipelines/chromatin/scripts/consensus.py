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

import numpy as np
import pandas as pd
from fragments_io import count, read_counts, read_fragments, read_table
from peaks import call_peaks

Regions = dict[str, tuple[np.ndarray, np.ndarray]]


def read_peaks(path: Path) -> pd.DataFrame:
    return read_table(
        path, {0: "contig", 1: "start", 2: "end"}, {"contig": "str", "start": "int64", "end": "int64"}
    )


def join(tables: list[pd.DataFrame]) -> pd.DataFrame:
    """Union of regions: whatever overlaps becomes one."""
    table = pd.concat(tables).sort_values(["contig", "start", "end"], ignore_index=True)
    if table.empty:
        return table
    reach = table.groupby("contig")["end"].cummax()
    new = (table["contig"] != table["contig"].shift()) | (table["start"] >= reach.shift())
    joined = table.groupby(new.cumsum()).agg({"contig": "first", "start": "min", "end": "max"})
    return joined.reset_index(drop=True)


def by_contig(table: pd.DataFrame) -> Regions:
    return {str(c): (t["start"].to_numpy(), t["end"].to_numpy()) for c, t in table.groupby("contig")}


def supported(pooled: pd.DataFrame, own: pd.DataFrame) -> np.ndarray:
    """Which of the pooled peaks share half of their length, or half of the other's, with a peak of `own`."""
    regions = by_contig(own)
    result = np.zeros(len(pooled), bool)
    for index, (contig, start, end) in enumerate(pooled.itertuples(index=False)):
        if contig not in regions:
            continue
        starts, ends = regions[contig]
        near = slice(np.searchsorted(ends, start, "right"), np.searchsorted(starts, end, "left"))
        shared = np.minimum(ends[near], end) - np.maximum(starts[near], start)
        result[index] = bool(np.any(2 * shared >= np.minimum(ends[near] - starts[near], end - start)))
    return result


def replicate_peaks(rows: list[dict[str, str]], args: argparse.Namespace, target: Path) -> pd.DataFrame:
    names = [row["sample"] for row in rows]
    controls = sorted({row["control"] for row in rows} - {"-"})
    shape = rows[0]["peaks"]
    prefix = call_peaks(names, controls, rows[0]["assay"], shape, args.max_qvalue, args.threads, args.work)
    file = Path(f"{prefix}_peaks.{shape}Peak")
    pooled = read_peaks(file)
    votes = sum(supported(pooled, read_peaks(own_peaks(row))).astype(int) for row in rows)
    kept = 2 * votes > len(rows)
    lines = file.read_text().replace("macs3_peak_", f"{target.name}_").splitlines(keepends=True)
    Path(f"{target}.{shape}Peak").write_text("".join(np.array(lines, dtype=object)[kept]))
    print(f"{target.name}: {kept.sum()} of {len(pooled)} peaks are supported by most of {', '.join(names)}")
    return pooled[kept]


def own_peaks(row: dict[str, str]) -> Path:
    return Path(f"results/peaks/{row['sample']}.{row['peaks']}Peak")


def count_sample(row: dict[str, str], peaks: dict[str, pd.DataFrame]) -> dict[str, tuple[np.ndarray, int]]:
    """Fragments of one sample in each region, and in any region, of several lists of regions."""
    name = row["sample"]
    fragments = read_fragments(Path(f"fragments/{name}.bed.gz"))
    length = json.loads(Path(f"qc/{name}.signal.json").read_text())["strands"]["fragment_length"]
    result = {}
    for key, table in peaks.items():
        numbers, inside = np.zeros(len(table), np.int64), 0
        for contig, regions in table.groupby("contig"):
            if contig in fragments:
                here = regions["start"].to_numpy(), regions["end"].to_numpy()
                each, any_of_them = count(fragments[str(contig)], *here, length, row["assay"] == "atac")
                numbers[regions.index] = each
                inside += any_of_them
        result[key] = numbers, inside
    return result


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
    sets: dict[str, dict[str, list[dict[str, str]]]] = defaultdict(lambda: defaultdict(list))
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
            else read_peaks(own_peaks(members[0]))
            for group, members in groups.items()
        ]
        table = join(found)
        table.insert(3, "name", [f"{name}_{number}" for number in range(1, len(table) + 1)])
        table.to_csv(f"results/consensus/{name}.bed", sep="\t", header=False, index=False)
        for row in (row for members in groups.values() for row in members):
            own = join([read_peaks(own_peaks(row))])
            numbers = count_sample(row, {"own": own, "common": table})
            table[row["sample"]] = numbers["common"][0]
            total = read_counts(Path(f"qc/{row['sample']}.reads.tsv"))["fragments"]
            summary.append(
                {
                    "sample": row["sample"],
                    "set": name,
                    "group": row["group"],
                    "peaks": len(read_peaks(own_peaks(row))),
                    "bases_in_peaks": int((own["end"] - own["start"]).sum()),
                    "frip": round(numbers["own"][1] / total, 4),
                    "common_peaks": len(table),
                    "frip_common": round(numbers["common"][1] / total, 4),
                }
            )
        table.to_csv(f"results/counts/{name}.tsv", sep="\t", index=False)
    pd.DataFrame(summary).to_csv(args.summary, sep="\t", index=False)


if __name__ == "__main__":
    main()
