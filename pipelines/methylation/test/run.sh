#!/usr/bin/env bash
# Run the methylation pipeline on a tiny made-up genome and compare with the levels put in.
#   pipelines/methylation/test/run.sh WORK_DIR [first|inputs] [options for just-pipelines run]
#
# first   FASTQ files: bisulfite on two lanes, single reads, TAPS, RRBS as pairs and as single reads
# inputs  the same reads as CRAM and unaligned BAM files, whose reads are restored and aligned again.
#         Needs a finished `first`.
set -euo pipefail
cd "$(dirname "$0")/../../.."
export PYTHONPATH=tests
mkdir -p "$1"
work=$(cd "$1" && pwd)
stage=${2:-first}
shift $(( $# < 2 ? $# : 2 ))
jp=(uv run --quiet just-pipelines)
genome=$work/data/synthetic.toml data=$work/data
tools() { apptainer exec --bind "$work" "$(scripts/image.sh methylation)" "$@"; }

run() { # samples of the sheet; options for just-pipelines run
    "${jp[@]}" init methylation "$work/$stage" --samples "$data/$1.tsv" --genome "$genome" --references "$work/references"
    "${jp[@]}" run "$work/$stage" "${@:2}"
    local samples
    mapfile -t samples < <(tail -n +2 "$work/$stage/samples.tsv" | cut -f1 | sort -u)
    mkdir -p "$work/$stage/check"
    for sample in "${samples[@]}"; do
        tools bigtools bigwigtobedgraph "$work/$stage/results/$sample.CpG.bw" "$work/$stage/check/$sample.bedGraph"
    done
    uv run --quiet python pipelines/methylation/test/check.py "$data/truth.tsv" "$work/$stage" "${samples[@]}"
}

if [[ $stage == first ]]; then
    uv run --quiet python pipelines/methylation/test/make_data.py "$data"
    "${jp[@]}" reference "$genome" methylation --dir "$work/references"
    run samples "$@"
    exit
fi

cp "$work/first/aligned/wgbs.cram" "$data/wgbs.cram"
tools samtools import -0 "$data/single_R1.fastq.gz" -o "$data/single.bam"
tools samtools import -1 "$data/rrbs_R1.fastq.gz" -2 "$data/rrbs_R2.fastq.gz" -o "$data/rrbs.bam"
# Single reads before the pairs: they are left out, and the log says so.
tools bash -c "{ samtools view -H $data/rrbs.bam; samtools view $data/single.bam | head -n 3000 | sed 's/^/lone/'; samtools view $data/rrbs.bam; } \
    | samtools view -b -o $data/mixed.bam - && mv $data/mixed.bam $data/rrbs.bam"
{
    printf 'sample\tlibrary\talignment\n'
    printf 'wgbs\twgbs\twgbs.cram\nsingle\temseq\tsingle.bam\nrrbs\trrbs\trrbs.bam\n'
} > "$data/inputs.tsv"
run inputs "$@"
grep -h "left out: 3000$" "$work"/inputs/qc/*.restore.log
grep -h "WARNING: .* 3000 are single reads" "$work"/inputs/logs/*
