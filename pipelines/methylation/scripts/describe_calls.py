"""Write down, for other programs, what a table of methylation calls counts and what it leaves out.

describe_calls.py SAMPLE LIBRARY GENOME REFERENCE_DIR MAX_VARIANT_FRACTION SKIP_UNCONVERTED CONTROLS CALLS QC_FOLDER JSON
"""

import csv
import hashlib
import json
import sys
from pathlib import Path

CHEMISTRY = {"wgbs": "bisulfite", "rrbs": "bisulfite", "emseq": "enzymatic", "taps": "TAPS"}
MIN_MAPPING_QUALITY, MIN_BASE_QUALITY = (
    10,
    5,
)  # the defaults of MethylDackel, which methylation_calls.sh keeps
MIN_OPPOSITE_DEPTH = 5  # as in methylation_calls.sh


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def sequences(ref_dict: Path) -> dict[str, dict[str, object]]:
    """Length and MD5 of every sequence: they tell if two results have the same positions, whatever the file was called."""
    found: dict[str, dict[str, object]] = {}
    for line in ref_dict.read_text().splitlines():
        if line.startswith("@SQ"):
            tags = dict(field.split(":", 1) for field in line.split("\t")[1:])
            found[tags["SN"]] = {"length": int(tags["LN"]), "md5": tags["M5"]}
    return found


def masked(genome: dict[str, str]) -> dict[str, int | None]:
    """Bases at the ends of the reads that are not counted because of bias. None: not measured, as for RRBS."""
    names = {
        "r1_mask_5p": "start_of_read_1", "r2_mask_5p": "start_of_read_2",
        "se_mask_5p": "start_of_single_reads", "se_mask_3p": "end_of_single_reads",
    }  # fmt: skip
    return {name: int(genome[column]) if genome.get(column) else None for column, name in names.items()}


def made_by(run: Path) -> dict[str, object]:
    """Which code the run folder holds. `init` writes both files; a folder of before 27 December 2026 has no commit."""
    commit, code = run / "commit.json", run / "code.json"
    known = json.loads(commit.read_text()) if commit.is_file() else {}
    return {
        "pipeline": "just-pipelines/methylation",
        "commit": known.get("commit"),
        "code_changed_since_commit": known.get("changed_since"),
        "sha256_of_code": hashlib.sha256(code.read_bytes()).hexdigest() if code.is_file() else None,
        "older_results_kept": (run / "kept_results.tsv").is_file(),
    }


def describe(
    sample: str, library: str, genome: str, reference: Path, max_variant: str, skip_unconverted: str,
    controls: str, calls: Path, qc: Path,
) -> dict[str, object]:  # fmt: skip
    counts = rows(qc / f"{sample}.cpgs.tsv")[0]
    conversion = {row["scope"]: row for row in rows(qc / f"{sample}.methylsieve.summary.tsv")}["genome"]
    with calls.open("rb") as stream:
        checksum = hashlib.file_digest(stream, "sha256").hexdigest()
    origin = json.loads((reference / "sources.json").read_text())
    known = sequences(reference / "ref.dict")
    return {
        "format": "just-pipelines/methylation-calls",
        "format_version": 2,
        "made_by": made_by(qc.parent),
        "sample": sample,
        "file": {"name": calls.name, "sha256": checksum, "columns": "bedMethyl of modkit, 18 columns"},
        "library": {"kind": library, "chemistry": CHEMISTRY[library]},
        "modification": "5mC and 5hmC together",
        "reference": {
            "genome": genome,
            "assembly": origin["assembly"],
            "downloaded_from": origin["sources"],
            "sequences": known,
        },
        "positions": {
            "context": "CpG",
            "first_base": 0,
            "strands": "added together, at the C of the plus strand",
            "without_reads": "not in the file",
            "numbers_below": "without mitochondria and spike-ins",
            "in_genome": int(counts["cpgs_in_genome"]),
            "with_reads": int(counts["cpgs_covered"]),
            "sequences_left_out": [name for name in controls.split(",") if name in known],
        },
        "reads": {
            "min_mapping_quality": MIN_MAPPING_QUALITY,
            "min_base_quality": MIN_BASE_QUALITY,
            "overlapping_mates": "counted once",
            "pairs_not_aligned_as_expected": "left out",
            "duplicates": "counted, as copies cannot be told apart" if library == "rrbs" else "left out",
            "molecules_that_escaped_conversion": "left out" if skip_unconverted == "true" else "counted",
            "bases_not_counted": masked(conversion),
        },
        "variants": {
            "rule": "a CpG is left out if the opposite strand shows another base than G",
            "min_reads_of_opposite_strand": MIN_OPPOSITE_DEPTH,
            "max_share_of_other_bases": float(max_variant),
            "left_out": int(counts["positions_left_out_as_variants"]),
            "file": calls.name.replace(".bedmethyl.gz", ".left_out.tsv.gz"),
        },
    }


def main() -> None:
    sample, library, genome, reference, max_variant, skip, controls, calls, qc, out = sys.argv[1:]
    content = describe(
        sample, library, genome, Path(reference), max_variant, skip, controls, Path(calls), Path(qc)
    )
    Path(out).write_text(json.dumps(content, indent=1) + "\n")


if __name__ == "__main__":
    main()
