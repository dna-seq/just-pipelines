"""Call peaks of one sample, or of replicates together, with MACS3, and write its signal as bigWig.

What MACS3 counts depends on the data:
    ATAC-seq, DNase    every cut, widened to 150 bases around it. Whole fragments would also fill
                       the nucleosomes between two open regions.
    other pairs        the sequenced fragments themselves
    other single ends  reads made as long as the fragments, a length that comes from the strand correlation

Reads fragments/NAME.bed.gz, qc/NAME.reads.tsv and qc/NAME.signal.json of all samples and controls.
"""

import argparse
import json
import shutil
import subprocess
from pathlib import Path

from fragments_io import CUT_ASSAYS, read_counts

CUT_WINDOW = 150
BROAD_CUTOFF = "0.1"


def write_cuts(samples: list[str], target: Path) -> None:
    """Every cut as a read of one base."""
    files = " ".join(f"fragments/{sample}.bed.gz" for sample in samples)
    program = """{ if ($6 != "-") print $1, $2, $2 + 1, ".", 0, "+"
                   if ($6 != "+") print $1, $3 - 1, $3, ".", 0, "+" }"""
    command = f"set -o pipefail; gzip -dc {files} | awk -F'\\t' -v OFS='\\t' '{program}'"
    with target.open("w") as out:
        subprocess.run(["bash", "-c", command], stdout=out, check=True)


def macs3_options(samples: list[str], controls: list[str], assay: str, work: Path) -> list[str]:
    counts = {name: read_counts(Path(f"qc/{name}.reads.tsv")) for name in (*samples, *controls)}
    if len({c["paired"] for c in counts.values()}) > 1:
        raise SystemExit(f"{', '.join(counts)}: paired and single-end samples cannot be compared or joined")
    paired = counts[samples[0]]["paired"]
    options = ["-g", str(counts[samples[0]]["effective_genome_size"])]
    if assay in CUT_ASSAYS:
        write_cuts(samples, work / "cuts.bed")
        half = CUT_WINDOW // 2
        options += ["-t", str(work / "cuts.bed"), "-f", "BED", "--nomodel", "--shift", str(-half)]
        # Without --max-gap it would be the length of a read, here 1.
        return [
            *options,
            "--extsize",
            str(CUT_WINDOW),
            "--max-gap",
            str(half),
            "--min-length",
            str(CUT_WINDOW),
        ]
    options += ["-t", *(f"fragments/{name}.bed.gz" for name in samples)]
    if controls:
        options += ["-c", *(f"fragments/{name}.bed.gz" for name in controls)]
    if paired:
        return [*options, "-f", "BEDPE"]
    lengths = [
        json.loads(Path(f"qc/{s}.signal.json").read_text())["strands"]["fragment_length"] for s in samples
    ]
    return [*options, "-f", "BED", "--nomodel", "--extsize", str(round(sum(lengths) / len(lengths)))]


def call_peaks(
    samples: list[str],
    controls: list[str],
    assay: str,
    shape: str,
    max_qvalue: float,
    threads: int,
    work: Path,
) -> Path:
    """Run MACS3; return the prefix of its files."""
    empty = [name for name in samples if not read_counts(Path(f"qc/{name}.reads.tsv"))["fragments"]]
    if empty:
        raise SystemExit(f"{', '.join(empty)}: no fragments are left, see qc/{empty[0]}.reads.tsv")
    command = ["macs3", "callpeak", *macs3_options(samples, controls, assay, work)]
    command += ["-q", str(max_qvalue), "--keep-dup", "all", "--threads", str(threads)]
    command += ["-B", "--SPMR", "--tempdir", str(work), "--outdir", str(work), "-n", "macs3"]
    if shape == "broad":
        command += ["--broad", "--broad-cutoff", BROAD_CUTOFF]
    print(" ".join(command), flush=True)
    subprocess.run(command, check=True)
    return work / "macs3"


def write_bigwig(bedgraph: Path, contigs: Path, threads: int, target: Path) -> None:
    """MACS3 does not know where a contig ends, so its widened reads are cut there."""
    clipped = bedgraph.with_suffix(".clipped")
    program = """NR == FNR { size[$1] = $2; next }
                 $2 + 0 < size[$1] + 0 { if ($3 + 0 > size[$1] + 0) $3 = size[$1]; print }"""
    with clipped.open("w") as out:
        subprocess.run(["awk", "-F\t", "-v", "OFS=\t", program, contigs, bedgraph], stdout=out, check=True)
    command = ["bigtools", "bedgraphtobigwig", "--nthreads", str(threads), clipped, contigs, target]
    subprocess.run(command, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("sample")
    parser.add_argument("control", help="or - if there is none")
    parser.add_argument("assay")
    parser.add_argument("shape", choices=["narrow", "broad"])
    parser.add_argument("max_qvalue", type=float)
    parser.add_argument("contigs", type=Path)
    parser.add_argument("threads", type=int)
    parser.add_argument("work", type=Path)
    parser.add_argument("peaks", type=Path)
    parser.add_argument("table", type=Path, help="MACS3's own table, which MultiQC reads")
    parser.add_argument("bigwig", type=Path)
    args = parser.parse_args()

    controls = [] if args.control == "-" else [args.control]
    prefix = call_peaks(
        [args.sample], controls, args.assay, args.shape, args.max_qvalue, args.threads, args.work
    )
    write_bigwig(Path(f"{prefix}_treat_pileup.bdg"), args.contigs, args.threads, args.bigwig)
    shutil.copyfile(f"{prefix}_peaks.xls", args.table)
    text = Path(f"{prefix}_peaks.{args.shape}Peak").read_text()
    args.peaks.write_text(text.replace("macs3_peak_", f"{args.sample}_peak_"))
    print(f"{args.sample}: {text.count(chr(10))} peaks")


if __name__ == "__main__":
    main()
