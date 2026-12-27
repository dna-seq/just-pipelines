#!/usr/bin/env bash
# Run the nanopore pipeline on a tiny made-up genome and compare with what was put into the reads.
#   pipelines/nanopore/test/run.sh WORK_DIR [first|inputs|depth|signal] [options for just-pipelines run]
#
# first   unaligned BAM with modified bases, as Dorado writes it, and FASTQ
# inputs  a finished alignment (CRAM, kept), an alignment that cannot be trusted (BAM, repeated) and
#         PacBio HiFi reads. Needs a finished `first`.
# depth   the finished alignment again, with a limit for the depth of small variants. Needs a finished `first`.
# signal  only shows the plan and the command for raw signal: basecalling needs a GPU and real signal
set -euo pipefail
cd "$(dirname "$0")/../../.."
export PYTHONPATH=tests
mkdir -p "$1"
work=$(cd "$1" && pwd)
stage=${2:-first}
shift $(( $# < 2 ? $# : 2 ))
jp=(uv run --quiet just-pipelines)
data=$work/data genome=$work/data/synthetic.toml
start=(--genome "$genome" --references "$work/references")
samtools() { apptainer exec --bind "$work" "$(scripts/image.sh nanopore)" samtools "$@"; }
check() { uv run --quiet python pipelines/nanopore/test/check.py "$data/truth.json" "$@"; }

case $stage in
first)
    uv run --quiet python pipelines/nanopore/test/make_data.py "$data"
    samtools view -b -o "$data/reads.bam" "$data/reads.sam"
    "${jp[@]}" reference "$genome" nanopore --dir "$work/references"
    printf 'sample\talignment\treads1\nubam\treads.bam\t\nfastq\t\treads.fastq.gz\n' > "$data/first.tsv"
    "${jp[@]}" init nanopore "$work/first" --samples "$data/first.tsv" "${start[@]}"
    "${jp[@]}" run "$work/first" "$@"
    check "$work/first" ubam fastq:plain
    ;;
inputs)
    ref=$work/references/synthetic/ref.fa
    cp "$work/first/aligned/ubam.cram" "$data/finished.cram"
    # Without checksums in the header nothing proves that the reference was the same.
    samtools view -H "$data/finished.cram" | sed 's/\tM5:[0-9a-f]*//' > "$data/header.sam"
    samtools view -b -T "$ref" -o "$data/finished.bam" "$data/finished.cram"
    samtools reheader "$data/header.sam" "$data/finished.bam" > "$data/unproven.bam"
    samtools view -b -o "$data/hifi.bam" "$data/hifi.sam"
    printf 'sample\talignment\tplatform\nfinished\tfinished.cram\tont\nunproven\tunproven.bam\tont\nhifi\thifi.bam\thifi\n' \
        > "$data/inputs.tsv"
    "${jp[@]}" init nanopore "$work/inputs" --samples "$data/inputs.tsv" "${start[@]}"
    cut -f1,2 "$work/inputs/samples.tsv" | diff - <(printf 'sample\troute\nfinished\treuse\nunproven\trealign\nhifi\trealign\n')
    "${jp[@]}" run "$work/inputs" "$@"
    check "$work/inputs" finished unproven hifi
    ;;
depth)
    cp "$work/first/aligned/ubam.cram" "$data/deep.cram"
    printf 'sample\talignment\ndeep\tdeep.cram\n' > "$data/depth.tsv"
    "${jp[@]}" init nanopore "$work/depth" --samples "$data/depth.tsv" "${start[@]}" --set small_variants_max_depth=25
    "${jp[@]}" run "$work/depth" "$@"
    check "$work/depth" deep --limit 25
    ;;
signal)
    mkdir -p "$data/pod5"
    printf 'sample\tsignal\nraw\tpod5\n' > "$data/signal.tsv"
    "${jp[@]}" init nanopore "$work/signal" --samples "$data/signal.tsv" "${start[@]}"
    "${jp[@]}" run "$work/signal" --dry-run "$@"
    ;;
*)
    echo "unknown stage $stage" >&2
    exit 1
    ;;
esac
