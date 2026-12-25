#!/usr/bin/env bash
# Call small variants on the nuclear chromosomes with DeepVariant.
#   small_variants.sh SAMPLE CRAM REFERENCE_DIR COPIES_JSON HAPLOID_CONTIGS PAR_BED THREADS TMP VCF GVCF MODEL
# MODEL is the name of a model of DeepVariant, for example WGS, ONT_R104 or PACBIO.
source "$(dirname "$0")/step.sh" "$7" "$8"
sample=$1 cram=$2 reference=$3 copies=$4 haploid=$5 par=$6 vcf=$9 gvcf=${10} model=${11}

options=()
if [[ $haploid != - ]] && grep -q '"sex_chromosomes": "XY"' "$copies"; then
    options=(--haploid_contigs="$haploid" --par_regions_bed="$par")
fi
# The last stage needs 2 to 3 GB of memory for each of its processes.
last=$(( MEMORY_GB / 4 < THREADS ? MEMORY_GB / 4 : THREADS ))
/opt/deepvariant/bin/run_deepvariant --model_type="$model" --ref="$reference/ref.fa" --reads="$cram" \
    --regions="$reference/nuclear.bed" --sample_name="$sample" --num_shards="$THREADS" \
    --postprocess_cpus="$(( last > 0 ? last : 1 ))" --intermediate_results_dir="$WORK/deepvariant" --output_vcf="$vcf" --output_gvcf="$gvcf" "${options[@]}"
