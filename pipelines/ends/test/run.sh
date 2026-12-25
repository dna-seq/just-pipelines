#!/usr/bin/env bash
# Run the pipeline on simulated CAGE, RAMPAGE and PRO-cap reads and compare every base with the RNAs put in.
#   pipelines/ends/test/run.sh WORK_DIR [first|inputs] [options for just-pipelines run]
#
# first   FASTQ files: CAGE on two lanes, RAMPAGE, paired PRO-cap, single PRO-cap with random barcodes
# inputs  the same reads as BAM and CRAM files. Needs a finished `first`.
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
ref=$work/references/synthetic/ref.fa
image() { apptainer exec --bind "$work" --bind "$PWD" "containers/$1.sif" "${@:2}"; }

check() { # RUN_DIR SAMPLE...; first the tracks as text, and tracks with the extra G of the cap left in
    local run=$1 folder=$1/coverage_test file sample assay options
    mkdir -p "$folder/wrong"
    for file in "$run"/results/coverage/*.bw; do
        image chromatin bigtools bigwigtobedgraph "$file" "$folder/$(basename "$file").bedGraph"
    done
    : > "$folder/decoy.tsv"
    while IFS=$'\t' read -r sample assay; do
        file=$run/aligned/$sample.cram
        printf '%s\t%s\n' "$sample" "$(image rna samtools view -c -T "$ref" "$file" EBV)" >> "$folder/decoy.tsv"
        [[ $assay != procap ]] || continue
        options="-F 0xA04"
        if [[ $assay == rampage ]]; then options+=" -f 0x40"; fi
        image rna bash -c "samtools view $options -T $ref $file \
            | python3 $PWD/pipelines/ends/scripts/count_ends.py $sample $ref $folder/wrong"
        for strand in plus minus; do
            mv "$folder/wrong/$sample.unique.$strand.bw.tsv" "$folder/$sample.unique.$strand.no_cap_g.tsv"
        done
    done < <(tail -n +2 "$run/samples.tsv" | cut -f1,4)
    uv run --quiet python pipelines/ends/test/check.py "$data" "$@"
}

if [[ $stage == first ]]; then
    uv run --quiet python pipelines/ends/test/make_data.py "$data"
    "${jp[@]}" reference "$genome" ends --dir "$work/references"
    "${jp[@]}" init ends "$work/first" --samples "$data/samples.tsv" --genome "$genome" --references "$work/references"
    "${jp[@]}" run "$work/first" "$@"
    check "$work/first" cage rampage procap procap_umi
    exit
fi

# Our own CRAM files: the bases of the library are gone from their reads already. And reads that were never aligned.
cp "$work/first/aligned/cage.cram" "$work/first/aligned/rampage.cram" "$data/"
image tools samtools import -1 "$data/procap_L1_R1.fastq.gz" -2 "$data/procap_L1_R2.fastq.gz" -o "$data/procap.bam"
image tools samtools import -0 "$data/procap_umi_L1_R1.fastq.gz" -o "$data/procap_umi.bam"
image tools samtools view -b -T "$ref" -o "$data/cage.bam" "$data/cage.cram"
{
    printf 'sample\tassay\ttrim1\ttrim2\tumi\talignment\n'
    printf 'cage_cram\tcage\t\t\t\tcage.cram\n'
    printf 'cage_bam\tcage\t\t\t\tcage.bam\n'
    printf 'rampage_cram\trampage\t0\t0\t\trampage.cram\n'
    printf 'procap_bam\tprocap\t7\t\t\tprocap.bam\n'
    printf 'umi_bam\tprocap\t\t\tread1-10\tprocap_umi.bam\n'
} > "$data/inputs.tsv"
"${jp[@]}" init ends "$work/inputs" --samples "$data/inputs.tsv" --genome "$genome" --references "$work/references"
"${jp[@]}" run "$work/inputs" "$@"
check "$work/inputs" cage_cram:cage cage_bam:cage rampage_cram:rampage procap_bam:procap umi_bam:procap_umi
