#!/usr/bin/env bash
# Run the RNA pipeline on simulated reads of a few dozen genes and compare with the molecules put in.
#   pipelines/rna/test/run.sh WORK_DIR [first|inputs] [options for just-pipelines run]
#
# first   FASTQ files: a reverse library on two lanes, a forward one, and single reads without strand
# inputs  the same reads as BAM and CRAM files, one of them with the strandedness given by hand.
#         Needs a finished `first`.
set -euo pipefail
cd "$(dirname "$0")/../../.."
export PYTHONPATH=tests
mkdir -p "$1"
work=$(cd "$1" && pwd)
stage=${2:-first}
shift $(( $# < 2 ? $# : 2 ))
jp=(uv run --quiet just-pipelines)
data=$work/data
genome=$data/synthetic.toml
check() { # RUN_DIR SAMPLE...; first the tracks and the alignments as text
    local run=$1 folder=$1/coverage_test file
    mkdir -p "$folder"
    for file in "$run"/results/coverage/*.bw; do
        apptainer exec --bind "$work" "$(scripts/image.sh chromatin)" \
            bigtools bigwigtobedgraph "$file" "$folder/$(basename "$file").bedGraph"
    done
    for file in "$run"/aligned/*.cram; do
        tools bash -c "samtools view -F 4 -T $work/references/synthetic/ref.fa $file | awk -F'\t' -v OFS='\t' '
            { hits = \"-\"; for (i = 12; i <= NF; i++) if (\$i ~ /^NH:i:/) hits = substr(\$i, 6); print \$2, \$3, \$4, \$6, hits }' \
            > $folder/$(basename "$file" .cram).reads.tsv"
    done
    uv run --quiet python pipelines/rna/test/check.py "$data" "$@"
}
tools() { apptainer exec --bind "$work" "$(scripts/image.sh tools)" "$@"; }

if [[ $stage == first ]]; then
    uv run --quiet python pipelines/rna/test/make_data.py "$data"
    "${jp[@]}" reference "$genome" rna --dir "$work/references"
    "${jp[@]}" init rna "$work/first" --samples "$data/samples.tsv" --genome "$genome" --references "$work/references"
    "${jp[@]}" run "$work/first" "$@"
    check "$work/first" reverse forward single
    exit
fi

ref=$work/references/synthetic/ref.fa
aligned=$work/first/aligned
# An alignment with secondary records and marked duplicates, unaligned pairs, and aligned single reads.
cp "$aligned/reverse.cram" "$data/aligned_pairs.cram"
tools bash -c "samtools view -u -F 0x900 -T $ref $aligned/forward.cram | samtools reset -O BAM,level=0 -o - - \
    | samtools collate -o $data/unaligned_pairs.bam -"
# Single reads before the pairs: they are left out, and the log says so.
tools bash -c "{ samtools view -H $data/unaligned_pairs.bam; samtools view -T $ref $aligned/single.cram | awk -F'\t' -v OFS='\t' '
    !(\$1 in seen) && n < 3000 { seen[\$1]; n++; print \"lone\" n, 4, \"*\", 0, 0, \"*\", \"*\", 0, 0, \$10, \$11 }'
    samtools view $data/unaligned_pairs.bam; } | samtools view -b -o $data/given.bam -"
tools samtools view -b -T "$ref" -o "$data/aligned_single.bam" "$aligned/single.cram"
{
    printf 'sample\talignment\tstrandedness\n'
    printf 'aligned_pairs\taligned_pairs.cram\tauto\n'
    printf 'unaligned_pairs\tunaligned_pairs.bam\t\n'
    printf 'aligned_single\taligned_single.bam\tunstranded\n'
    printf 'given\tgiven.bam\tunstranded\n'
} > "$data/inputs.tsv"
"${jp[@]}" init rna "$work/inputs" --samples "$data/inputs.tsv" --genome "$genome" --references "$work/references"
"${jp[@]}" run "$work/inputs" "$@"
grep -h "left out: 3000$" "$work"/inputs/qc/*.restore.log
grep -h "WARNING: .* 3000 are single reads" "$work"/inputs/logs/*
check "$work/inputs" aligned_pairs:reverse unaligned_pairs:forward aligned_single:single given:forward:unstranded
