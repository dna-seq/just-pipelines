"""Estimate mitochondrial copy number and the X and Y count from the depth of each chromosome."""

import argparse
import json
import re
import tomllib
from pathlib import Path
from statistics import median


def summarise(density: dict[str, float], profile: dict, stated_sex: str) -> dict[str, str | float | None]:
    """`density` holds the reads, or the read bases, per base of each sequence."""
    # An autosome without reads was not sequenced, for example when only one chromosome was taken from a file.
    autosomes = [d for name, d in density.items() if d and re.search(profile["autosome_pattern"], name)]
    typical = median(autosomes) if autosomes else 0.0

    def copies(contig: str | None) -> float | None:
        if not typical or contig not in density:
            return None
        return round(2 * density[contig] / typical, 3)

    x, y = copies(profile.get("x_contig")), copies(profile.get("y_contig"))
    if x is None or x < 0.5 or 1.3 <= x < 1.7:  # no cell lives without X, so below 0.5 its reads are missing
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
    parser.add_argument(
        "density", type=Path, help="name of each sequence, and its reads or read bases per base"
    )
    parser.add_argument("profile", type=Path)
    parser.add_argument("sex", choices=["XX", "XY", "unknown"])
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    lines = (line.split("\t") for line in args.density.read_text().splitlines())
    result = summarise(
        {name: float(depth) for name, depth in lines}, tomllib.loads(args.profile.read_text()), args.sex
    )
    if args.sex != "unknown" and result["sex_chromosomes_from_reads"] not in ("unknown", args.sex):
        print(
            f"WARNING: the sample sheet says {args.sex}, the reads say {result['sex_chromosomes_from_reads']}"
        )
    args.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
