#!/usr/bin/env bash
# Lengths of the short tandem repeats of the genome on each haplotype, from reads that carry the tag HP.
#   long_repeats.sh SAMPLE CRAM REFERENCE_DIR COPIES_JSON HAPLOID_CONTIGS THREADS TMP VCF
source "$(dirname "$0")/step.sh" "$6" "$7"
sample=$1 cram=$2 reference=$3 copies=$4 haploid=$5 vcf=$8

options=()
if [[ $haploid != - ]] && grep -q '"sex_chromosomes": "XY"' "$copies"; then options=(--haploid "$haploid"); fi
STRdust --region-file "$reference/repeats.bed" --threads "$THREADS" --sample "$sample" --sorted "${options[@]}" \
    "$reference/ref.fa" "$cram" | bgzip > "$vcf"
tabix -f -p vcf "$vcf"
