#!/usr/bin/env bash
# Call mitochondrial variants with their share of molecules from the reads on both copies.
#   mito_call.sh SAMPLE ALIGNED_PREFIX MITO_DIR CONTIG MASK_BED COVERAGE_TABLE MIN_FRACTION THREADS TMP OUTPUT_VCF [OPTIONS]
# OPTIONS replace the settings of bcftools mpileup that are made for short reads.
source "$(dirname "$0")/step.sh" "$8" "$9"
scripts=$(dirname "$0") sample=$1 aligned=$2 copies=$3 contig=$4 mask=$5 coverage=$6 fraction=$7 output=${10}
options=("${@:11}")
if (( ! ${#options[@]} )); then options=(--min-BQ 20 --gap-frac 0.01 --min-ireads 3); fi

# bcftools skips insertions and deletions above 250 reads and below 5 % unless told otherwise.
pids=()
for copy in plain rotated; do
    bcftools mpileup --fasta-ref "$copies/$copy.fa" --regions "$(cat "$copies/$copy.region")" \
        --max-depth 1000000 --max-idepth 1000000 --min-MQ 20 "${options[@]}" --annotate FORMAT/ADF,FORMAT/ADR \
        -o "$WORK/$copy.vcf" "$aligned.$copy.bam" 2> "$aligned.$copy.mpileup.log" &
    pids+=($!)
done
for pid in "${pids[@]}"; do wait "$pid"; done

python3 "$scripts/mito_pileup.py" "$WORK/plain.vcf" "$WORK/rotated.vcf" "$WORK/calls.vcf" --sample "$sample" \
    --contig "$contig" --fasta "$copies/plain.fa" \
    --coverage "$coverage" --mask "$mask" --min-fraction "$fraction"
bcftools norm -f "$copies/plain.fa" "$WORK/calls.vcf" | bcftools sort -T "$WORK/sort" -Oz -o "$output" --write-index=tbi -
