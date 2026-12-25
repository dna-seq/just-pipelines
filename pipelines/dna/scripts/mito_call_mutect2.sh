#!/usr/bin/env bash
# Call mitochondrial variants, down to low heteroplasmy, on both copies and join the calls.
#   mito_call_mutect2.sh ALIGNED_PREFIX MITO_DIR MASK_BED COVERAGE_TABLE THREADS TMP OUTPUT_VCF
source "$(dirname "$0")/step.sh" "$5" "$6"
scripts=$(dirname "$0") aligned=$1 copies=$2 mask=$3 coverage=$4 output=$7

pids=()
for copy in plain rotated; do
    gatk --java-options "-Xmx3g" Mutect2 --mitochondria-mode \
        -R "$copies/$copy.fa" -I "$aligned.$copy.bam" -L "$(cat "$copies/$copy.region")" \
        --max-reads-per-alignment-start 75 --max-mnp-distance 0 --annotation StrandBiasBySample \
        --read-filter MateOnSameContigOrNoMappedMateReadFilter \
        --read-filter MateUnmappedAndUnmappedReadFilter \
        -O "$WORK/$copy.vcf.gz" 2> "$aligned.$copy.mutect2.log" &
    pids+=($!)
done
for pid in "${pids[@]}"; do wait "$pid"; done

gatk MergeMutectStats --stats "$WORK/plain.vcf.gz.stats" --stats "$WORK/rotated.vcf.gz.stats" -O "$WORK/merged.stats"
python3 "$scripts/mito.py" merge "$WORK/plain.vcf.gz" "$WORK/rotated.vcf.gz" "$WORK/merged.vcf"
gatk IndexFeatureFile -I "$WORK/merged.vcf"
gatk FilterMutectCalls --mitochondria-mode --max-alt-allele-count 4 -R "$copies/plain.fa" \
    -V "$WORK/merged.vcf" --stats "$WORK/merged.stats" -O "$WORK/filtered.vcf.gz"
if [[ -s $mask ]]; then
    cp "$mask" "$WORK/mask.bed"
    gatk IndexFeatureFile -I "$WORK/mask.bed"
    gatk VariantFiltration -R "$copies/plain.fa" -V "$WORK/filtered.vcf.gz" \
        --mask "$WORK/mask.bed" --mask-name unreliable_site -O "$WORK/masked.vcf.gz"
else
    mv "$WORK/filtered.vcf.gz" "$WORK/masked.vcf.gz"
    mv "$WORK/filtered.vcf.gz.tbi" "$WORK/masked.vcf.gz.tbi"
fi

# Nuclear copies of mitochondrial DNA (NuMTs) can look like heteroplasmy. Variants with no more reads
# than a few such copies would give at this sample's coverage get the filter possible_numt.
median=$(awk -F'\t' 'NR == 1 { for (i = 1; i <= NF; i++) if ($i == "median_coverage") c = i }
                     NR == 2 { print $c }' "$coverage")
echo "median coverage of the genome: $median"
gatk NuMTFilterTool -R "$copies/plain.fa" -V "$WORK/masked.vcf.gz" --autosomal-coverage "$median" -O "$output"
