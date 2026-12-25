#!/usr/bin/env bash
# Join nuclear and mitochondrial variants into the file just-dna-lite reads.
# Records that failed a filter are kept with their FILTER value; reference calls are not.
#   final_vcf.sh SAMPLE NUCLEAR_VCF MITO_VCF REFERENCE_FASTA ASSEMBLY COPIES_JSON HAPLOID_CONTIGS PAR_BED TMP VCF
source "$(dirname "$0")/step.sh" 4 "$9"
scripts=$(dirname "$0")
sample=$1 nuclear=$2 mito=$3 reference=$4 assembly=$5 copies=$6 haploid=$7 par=$8 vcf=${10}
printf '%s\n' "$sample" > "$WORK/name"
printf '##reference=%s.fa\n' "$assembly" > "$WORK/reference"

one_copy=(cat)
if [[ $haploid != - ]] && grep -q '"sex_chromosomes": "XY"' "$copies"; then
    one_copy=(python3 "$scripts/genotypes.py" haploid "$haploid" "$par")
fi
bcftools view -i 'GT="alt"' "$nuclear" | "${one_copy[@]}" | bcftools reheader -s "$WORK/name" \
    | bcftools view -Oz -o "$WORK/nuclear.vcf.gz" --write-index=tbi -
bcftools norm -m -any -f "$reference" "$mito" | python3 "$scripts/genotypes.py" mito \
    | bcftools reheader -s "$WORK/name" | bcftools view -Oz -o "$WORK/mito.vcf.gz" --write-index=tbi -
bcftools concat -a "$WORK/nuclear.vcf.gz" "$WORK/mito.vcf.gz" \
    | bcftools annotate -h "$WORK/reference" \
    | bcftools sort -T "$WORK/sort" -Oz -o "$vcf" --write-index=tbi -
