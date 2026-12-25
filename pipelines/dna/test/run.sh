#!/usr/bin/env bash
# Run the DNA pipeline on a tiny made-up genome and compare with the variants put in.
#   pipelines/dna/test/run.sh WORK_DIR [first|inputs] [options for just-pipelines run]
#
# first   FASTQ files on two lanes
# inputs  the same reads as BAM and CRAM files, to test reusing and repeating an alignment.
#         Needs a finished `first`.
set -euo pipefail
cd "$(dirname "$0")/../../.."
export PYTHONPATH=tests
mkdir -p "$1"
work=$(cd "$1" && pwd)
stage=${2:-first}
shift $(( $# < 2 ? $# : 2 ))
jp=(uv run --quiet just-pipelines)
genome=$work/data/synthetic.toml
tools() { apptainer exec --bind "$work" containers/tools.sif "$@"; }

if [[ $stage == first ]]; then
    uv run --quiet python pipelines/dna/test/make_data.py "$work/data"
    "${jp[@]}" reference "$genome" dna --dir "$work/references"
    "${jp[@]}" init dna "$work/first" --samples "$work/data/two_lanes.tsv" --genome "$genome" --references "$work/references"
    "${jp[@]}" run "$work/first" "$@"
    uv run --quiet python pipelines/dna/test/check.py "$work/data/truth.tsv" "$work/first" twolanes
    exit
fi

ref=$work/references/synthetic/ref.fa
cram=$work/first/aligned/twolanes.cram
data=$work/data
# Same reference and checksums, duplicates not marked: the alignment is kept, duplicates get marked.
tools samtools view -h -T "$ref" "$cram" | awk -F'\t' -v OFS='\t' '!/^@/ { if (int($2 / 1024) % 2) $2 -= 1024 } { print }' \
    | tools samtools view -b --write-index -o "$data/unmarked.bam##idx##$data/unmarked.bam.bai" -
# Same reference, sorted and marked: nothing to do.
cp "$cram" "$data/ready.cram"
# No checksums in the header: aligned again.
tools samtools view -H "$cram" | sed 's/\tM5:[0-9a-f]*//' > "$data/header.sam"
tools bash -c "samtools view -b -T $ref $cram | samtools reheader $data/header.sam - > $data/unproven.bam"
# Unaligned reads, grouped by name.
tools bash -c "samtools view -u -F 0x900 -T $ref $cram | samtools reset -O BAM,level=0 -o - - | samtools collate -o $data/unaligned.bam - "
{
    printf 'sample\tsex\talignment\n'
    printf 'unmarked\t\tunmarked.bam\nready\tXY\tready.cram\nunproven\t\tunproven.bam\nunaligned\t\tunaligned.bam\n'
} > "$data/inputs.tsv"
"${jp[@]}" init dna "$work/inputs" --samples "$data/inputs.tsv" --genome "$genome" --references "$work/references"
cut -f1,2 "$work/inputs/samples.tsv" | diff - <(printf 'sample\troute\nunmarked\treuse\nready\treuse\nunproven\trealign\nunaligned\trealign\n')
"${jp[@]}" run "$work/inputs" "$@"
uv run --quiet python pipelines/dna/test/check.py "$data/truth.tsv" "$work/inputs" unmarked ready unproven unaligned
