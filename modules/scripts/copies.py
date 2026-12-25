"""Estimate mitochondrial copy number and the X and Y count from reads per chromosome."""

import argparse
import json
import re
import tomllib
from pathlib import Path
from statistics import median


def summarise(
    reads: dict[str, int], bases: dict[str, int], profile: dict, stated_sex: str
) -> dict[str, str | float | None]:
    """`bases` holds the non-N length of each sequence."""
    density = {name: reads[name] / bases[name] for name in reads if bases.get(name)}
    autosomes = [d for name, d in density.items() if re.search(profile["autosome_pattern"], name)]
    typical = median(autosomes) if autosomes else 0.0

    def copies(contig: str | None) -> float | None:
        if not typical or contig not in density:
            return None
        return round(2 * density[contig] / typical, 3)

    x, y = copies(profile.get("x_contig")), copies(profile.get("y_contig"))
    if x is None or 1.3 <= x < 1.7:
        inferred = "unknown"
    else:
        inferred = "XX" if x >= 1.7 else "XY"
    if inferred == "XX" and y is not None and y > 0.4:
        inferred = "unknown"  # for example XXY: do not force one copy of X
    return {
        "sex_chromosomes": inferred if stated_sex == "unknown" else stated_sex,
        "sex_chromosomes_from_reads": inferred,
        "sex_chromosomes_from_sample_sheet": stated_sex,
        "x_copies": x,
        "y_copies": y,
        "mitochondrial_copies_per_cell": copies(profile["mito_contig"]),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("idxstats", type=Path)
    parser.add_argument("contigs", type=Path, help="name, length and non-N bases of each sequence")
    parser.add_argument("profile", type=Path)
    parser.add_argument("sex", choices=["XX", "XY", "unknown"])
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    reads = {f[0]: int(f[2]) for f in (r.split("\t") for r in args.idxstats.read_text().splitlines())}
    bases = {f[0]: int(f[2]) for f in (r.split("\t") for r in args.contigs.read_text().splitlines())}
    result = summarise(reads, bases, tomllib.loads(args.profile.read_text()), args.sex)
    if args.sex != "unknown" and result["sex_chromosomes_from_reads"] not in ("unknown", args.sex):
        print(
            f"WARNING: the sample sheet says {args.sex}, the reads say {result['sex_chromosomes_from_reads']}"
        )
    args.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
