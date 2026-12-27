#!/usr/bin/env bash
# Run the DNA pipeline on a tiny made-up genome and compare with the variants put in.
#   pipelines/dna/test/run.sh WORK_DIR [first|inputs|compare] [options for just-pipelines run]
#
# first   FASTQ files on two lanes: pairs, and the same molecules as single reads
# inputs  the same reads as BAM and CRAM files, to test reusing and repeating an alignment.
#         Needs a finished `first`.
# compare the same molecules as pairs and as single reads, on a genome with many repeats. It prints how many variants
#         each finds and checks nothing.
set -euo pipefail
cd "$(dirname "$0")/../../.."
export PYTHONPATH=tests
mkdir -p "$1"
work=$(cd "$1" && pwd)
stage=${2:-first}
shift $(( $# < 2 ? $# : 2 ))
jp=(uv run --quiet just-pipelines)
genome=$work/data/synthetic.toml
tools() { apptainer exec --bind "$work" "$(scripts/image.sh tools)" "$@"; }

if [[ $stage == first ]]; then
    uv run --quiet python pipelines/dna/test/make_data.py "$work/data"
    "${jp[@]}" reference "$genome" dna --dir "$work/references"
    "${jp[@]}" init dna "$work/first" --samples "$work/data/two_lanes.tsv" --genome "$genome" --references "$work/references"
    "${jp[@]}" run "$work/first" "$@"
    uv run --quiet python pipelines/dna/test/check.py "$work/data/truth.tsv" "$work/first" twolanes single
    # The merged file of the first lane is split into its pairs again.
    rm -f "$work"/restored_?.fastq.gz
    scripts/restore_pairs.py "$work/data/S1.fastq.gz" --reference "$work/references/synthetic/ref.fa" --out "$work/restored" --pairs 5000
    bases() { zcat "$1" | awk 'NR % 4 == 2'; }
    for mate in 1 2; do cmp <(bases "$work/restored_$mate.fastq.gz") <(bases "$work/data/L1_R$mate.fastq.gz"); done
    exit
fi

if [[ $stage == compare ]]; then
    work=$work/compare
    uv run --quiet python pipelines/dna/test/pairs_or_single.py make "$work/data"
    "${jp[@]}" reference "$work/data/synthetic.toml" dna --dir "$work/references"
    "${jp[@]}" init dna "$work/run" --samples "$work/data/samples.tsv" --genome "$work/data/synthetic.toml" --references "$work/references"
    "${jp[@]}" run "$work/run" "$@"
    uv run --quiet python pipelines/dna/test/pairs_or_single.py score "$work/data" "$work/run"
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
# The single reads: duplicates not marked, and unaligned.
single=$work/first/aligned/single.cram
tools samtools view -h -T "$ref" "$single" | awk -F'\t' -v OFS='\t' '!/^@/ { if (int($2 / 1024) % 2) $2 -= 1024 } { print }' \
    | tools samtools view -b --write-index -o "$data/single_unmarked.bam##idx##$data/single_unmarked.bam.bai" -
tools bash -c "samtools view -u -F 0x900 -T $ref $single | samtools reset -O BAM -o $data/single_unaligned.bam -"

# Pairs and single reads in one sample are refused: in FASTQ files by init, in BAM files by the step that aligns.
refused() { # COMMAND: must fail and say why
    local said
    if said=$("$@" 2>&1); then echo "not refused: $*" >&2; exit 1; fi
    grep -q 'has paired and single reads. Give them as two samples' <<< "$said" || { echo "$said" >&2; exit 1; }
}
printf 'sample\treads1\treads2\nmixed\tL1_R1.fastq.gz\tL1_R2.fastq.gz\nmixed\tS2.fastq.gz\t\n' > "$data/mixed.tsv"
refused "${jp[@]}" init dna "$work/mixed" --samples "$data/mixed.tsv" --genome "$genome" --references "$work/references"
printf 'alignment\tmixed.1\t%s\t-\n' "$data/unaligned.bam" "$data/single_unaligned.bam" > "$data/mixed.lanes"
refused tools bash modules/scripts/align.sh mixed "$data/mixed.lanes" "$ref" 2 "$work/tmp" "$work/mixed.cram" "$work/mixed"

{
    printf 'sample\tsex\talignment\n'
    printf 'unmarked\t\tunmarked.bam\nready\tXY\tready.cram\nunproven\t\tunproven.bam\nunaligned\t\tunaligned.bam\n'
    printf 'single_unmarked\t\tsingle_unmarked.bam\nsingle_unaligned\t\tsingle_unaligned.bam\n'
} > "$data/inputs.tsv"
"${jp[@]}" init dna "$work/inputs" --samples "$data/inputs.tsv" --genome "$genome" --references "$work/references"
cut -f1,2 "$work/inputs/samples.tsv" | diff - <(printf 'sample\troute\nunmarked\treuse\nready\treuse\nunproven\trealign\nunaligned\trealign\nsingle_unmarked\treuse\nsingle_unaligned\trealign\n')
"${jp[@]}" run "$work/inputs" "$@"
uv run --quiet python pipelines/dna/test/check.py "$data/truth.tsv" "$work/inputs" unmarked ready unproven unaligned \
    single_unmarked single_unaligned
