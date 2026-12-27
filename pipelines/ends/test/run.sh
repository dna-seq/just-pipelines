#!/usr/bin/env bash
# Run the pipeline on simulated CAGE, RAMPAGE, PRO-cap and eCLIP reads and compare every base with the RNAs put in.
#   pipelines/ends/test/run.sh WORK_DIR [first|inputs] [options for just-pipelines run]
#
# first   FASTQ files: CAGE on two lanes, RAMPAGE, paired PRO-cap, the same with random barcodes in both reads, single
#         PRO-cap with random barcodes, paired and single eCLIP with their inputs on two lanes; and `init` has to refuse eCLIP
#         without an input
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
image() { apptainer exec --bind "$work" --bind "$PWD" "$(scripts/image.sh "$1")" "${@:2}"; }

check() { # RUN_DIR SAMPLE...; first the tracks as text, and wrong ones: with the extra G of the cap or the copies of the PCR left in
    local run=$1 folder=$1/coverage_test file sample assay options wrong how half strand
    mkdir -p "$folder/wrong"
    for file in "$run"/results/coverage/*.bw; do
        image chromatin bigtools bigwigtobedgraph "$file" "$folder/$(basename "$file").bedGraph"
    done
    : > "$folder/decoy.tsv"
    while IFS=$'\t' read -r sample assay; do
        [[ $sample != linker_uncut ]] || continue # its reads do not align, which is the point
        file=$run/aligned/$sample.cram
        printf '%s\t%s\n' "$sample" "$(image rna samtools view -c -T "$ref" "$file" EBV)" >> "$folder/decoy.tsv"
        if [[ $sample == *both* ]]; then # what the barcode of one read alone would give
            for half in 1 2; do
                image rna bash -c "samtools view -F 0xA04 -f 0x80 -T $ref $file \
                    | sed -E 's/^([^\t]*:)([ACGTN]+)_([ACGTN]+)\t/\1\\$(( half + 1 ))\t/' \
                    | python3 $PWD/pipelines/ends/scripts/count_ends.py $sample $ref $folder/wrong --umi"
                for strand in plus minus; do
                    mv "$folder/wrong/$sample.unique.$strand.bw.tsv" "$folder/$sample.unique.$strand.half$half.tsv"
                done
            done
        fi
        [[ $assay != procap ]] || continue
        options="-F 0xA04" wrong=no_cap_g how=
        if [[ $assay == rampage ]]; then options+=" -f 0x40"; fi
        if [[ $assay == eclip* ]]; then
            wrong=copies how=--crosslink
            if [[ $(image rna samtools view -c -f 1 -T "$ref" "$file") != 0 ]]; then options+=" -f 0x80"; fi
        fi
        image rna bash -c "samtools view $options -T $ref $file \
            | python3 $PWD/pipelines/ends/scripts/count_ends.py $sample $ref $folder/wrong $how"
        for strand in plus minus; do
            mv "$folder/wrong/$sample.unique.$strand.bw.tsv" "$folder/$sample.unique.$strand.$wrong.tsv"
        done
    done < <(tail -n +2 "$run/samples.tsv" | cut -f1,4)
    uv run --quiet python pipelines/ends/test/check.py "$data" "$@"
}

if [[ $stage == first ]]; then
    uv run --quiet python pipelines/ends/test/make_data.py "$data" ${SEED:+--seed "$SEED"} # other random numbers
    "${jp[@]}" reference "$genome" ends --dir "$work/references"
    # Without its input an eCLIP sample is refused, unless a setting allows it.
    sed 's/\teclip\teclip_input\t/\teclip\t\t/' "$data/samples.tsv" > "$data/no_input.tsv"
    if "${jp[@]}" init ends "$work/no_input" --samples "$data/no_input.tsv" --genome "$genome" \
        --references "$work/references" > "$work/refused.txt" 2>&1; then
        echo "init took an eCLIP sample without its input" >&2
        exit 1
    fi
    tr -s ' \n' ' ' < "$work/refused.txt" | grep 'needs the column control'
    "${jp[@]}" init ends "$work/no_input" --samples "$data/no_input.tsv" --genome "$genome" \
        --references "$work/references" --set allow_no_input=true
    "${jp[@]}" init ends "$work/first" --samples "$data/samples.tsv" --genome "$genome" --references "$work/references"
    "${jp[@]}" run "$work/first" "$@"
    check "$work/first" cage rampage procap procap_both procap_umi eclip eclip_input seclip seclip_input \
        cage_linker
    exit
fi

# Our own CRAM files: the bases of the library are gone from their reads already. And reads that were never aligned.
cp "$work/first/aligned/cage.cram" "$work/first/aligned/rampage.cram" "$data/"
image tools samtools import -1 "$data/procap_L1_R1.fastq.gz" -2 "$data/procap_L1_R2.fastq.gz" -o "$data/procap.bam"
image tools samtools import -1 "$data/procap_both_L1_R1.fastq.gz" -2 "$data/procap_both_L1_R2.fastq.gz" \
    -o "$data/procap_both.bam"
cp "$work/first/aligned/procap_both.cram" "$data/"
image tools samtools import -0 "$data/procap_umi_L1_R1.fastq.gz" -o "$data/procap_umi.bam"
image tools samtools import -1 "$data/eclip_L1_R1.fastq.gz" -2 "$data/eclip_L1_R2.fastq.gz" -o "$data/eclip.bam"
cp "$work/first/aligned/eclip_input.cram" "$data/"
image tools samtools import -0 "$data/seclip_L1_R1.fastq.gz" -o "$data/seclip.bam"
image tools samtools import -0 "$data/cage_linker_L1_R1.fastq.gz" -o "$data/cage_linker.bam"
image tools samtools view -b -T "$ref" -o "$data/cage.bam" "$data/cage.cram"
{
    printf 'sample\tassay\ttrim1\ttrim2\tumi\talignment\tcontrol\n'
    printf 'cage_cram\tcage\t\t\t\tcage.cram\n'
    printf 'cage_bam\tcage\t\t\t\tcage.bam\n'
    printf 'linker_uncut\tcage\t\t\t\tcage_linker.bam\n' # nobody says that a linker is there
    printf 'rampage_cram\trampage\t0\t0\t\trampage.cram\n'
    printf 'procap_bam\tprocap\t7\t\t\tprocap.bam\n'
    printf 'both_bam\tprocap\t7\t3\tboth-6\tprocap_both.bam\n'
    printf 'both_cram\tprocap\t\t\tname\tprocap_both.cram\n' # both parts of the barcode are in the names already
    printf 'umi_bam\tprocap\t\t\tread1-10\tprocap_umi.bam\n'
    printf 'eclip_bam\teclip\t7\t\tread2-10\teclip.bam\tinput_cram\n'
    printf 'seclip_bam\teclip\t\t\tread1-10\tseclip.bam\tinput_cram\n'
    printf 'input_cram\teclip_input\t\t\tname\teclip_input.cram\n' # the random barcode is in the names already
} > "$data/inputs.tsv"
"${jp[@]}" init ends "$work/inputs" --samples "$data/inputs.tsv" --genome "$genome" --references "$work/references"
"${jp[@]}" run "$work/inputs" "$@"
grep -h 'WARNING.*ACACAGCAG.*trim1 to 9' "$work/inputs/logs/linker_uncut.align.log"
[[ $(awk -F'\t' 'NR == 1 { for (i = 1; i <= NF; i++) if ($i == "linker_left") at = i } $1 == "linker_uncut" { print $at }' \
    "$work/inputs/results/quality.tsv") == 9 ]]
check "$work/inputs" cage_cram:cage cage_bam:cage rampage_cram:rampage procap_bam:procap \
    both_bam:procap_both both_cram:procap_both umi_bam:procap_umi \
    eclip_bam:eclip seclip_bam:seclip input_cram:eclip_input
