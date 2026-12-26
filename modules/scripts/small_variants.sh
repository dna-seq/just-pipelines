#!/usr/bin/env bash
# Call small variants on the nuclear chromosomes with DeepVariant.
#   small_variants.sh SAMPLE CRAM REFERENCE_DIR COPIES_JSON HAPLOID_CONTIGS PAR_BED THREADS TMP VCF GVCF MODEL JEMALLOC [SHARE]
# MODEL is the name of a model of DeepVariant, for example WGS, ONT_R104 or PACBIO.
# JEMALLOC is yes or no: the memory allocator of the first stage. Our image reads this variable (containers/deepvariant).
# SHARE below 1 calls from a random share of the reads, always the same ones. They are chosen by name, so the number
# of threads does not matter, as it does for the option downsample_fraction of DeepVariant.
#
# A whole genome takes hours, so whole chromosomes are called in up to about ten parts. Finished parts wait in
# VCF.parts, and a step that was stopped goes on after the last one. They are deleted when all are joined.
source "$(dirname "$0")/step.sh" "$7" "$8"
sample=$1 cram=$2 reference=$3 copies=$4 haploid=$5 par=$6 vcf=$9 gvcf=${10} model=${11} share=${13:-1}
export JEMALLOC=${12}
[[ $JEMALLOC == yes || $JEMALLOC == no ]] || { echo "deepvariant_jemalloc must be yes or no" >&2; exit 1; }

options=()
if [[ $haploid != - ]] && grep -q '"sex_chromosomes": "XY"' "$copies"; then
    options=(--haploid_contigs="$haploid" --par_regions_bed="$par")
fi
# The last stage needs 2 to 3 GB of memory for each of its processes.
last=$(( MEMORY_GB / 4 < THREADS ? MEMORY_GB / 4 : THREADS ))

# Parts of another alignment, model, share, sex or list of chromosomes are of no use.
parts=$vcf.parts
made_from=$(stat -L -c '%s %Y' "$cram"; echo "$model ${options[*]} share=$share"; cksum "$reference/nuclear.bed" "$0")
if [[ $(cat "$parts/made_from" 2> /dev/null) != "$made_from" ]]; then
    rm -rf "$parts"
    mkdir -p "$parts"
    echo "$made_from" > "$parts/made_from"
fi

# Chromosomes stay in the order of the reference. A part is full when it holds a tenth of the genome.
awk -F'\t' -v folder="$WORK" '
    NR == FNR { all += $3 - $2; next }
    { print > sprintf("%s/%03d.bed", folder, part); held += $3 - $2 }
    held >= all / 10 { part++; held = 0 }' "$reference/nuclear.bed" "$reference/nuclear.bed"

vcfs=() gvcfs=()
for bed in "$WORK"/*.bed; do
    part=$(basename "$bed" .bed)
    vcfs+=("$parts/$part.vcf.gz") gvcfs+=("$parts/$part.g.vcf.gz")
    if [[ -f $parts/$part.done ]]; then
        echo "Part $part is there already"
        continue
    fi
    echo "Part $part: $(cut -f1 "$bed" | head -n 5 | paste -sd ' ')"
    # DeepVariant asks for the reads of every thousand bases on their own. From CRAM that is slow, because a whole block is
    # unpacked each time, so it reads a BAM copy of the part. The calls are the same.
    reads=$WORK/reads.bam some=()
    if [[ $share != 1 ]]; then
        some=(--subsample "$share" --subsample-seed 1)
        echo "Part $part: called from a share of $share of the reads"
    fi
    samtools view --threads "$THREADS" -b -1 "${some[@]}" -T "$reference/ref.fa" -M -L "$bed" --write-index \
        -o "$reads##idx##$reads.bai" "$cram"
    /opt/deepvariant/bin/run_deepvariant --model_type="$model" --ref="$reference/ref.fa" --reads="$reads" \
        --regions="$bed" --sample_name="$sample" --num_shards="$THREADS" \
        --postprocess_cpus="$(( last > 0 ? last : 1 ))" --intermediate_results_dir="$WORK/deepvariant" \
        --output_vcf="$parts/$part.vcf.gz" --output_gvcf="$parts/$part.g.vcf.gz" "${options[@]}"
    rm -rf "$WORK/deepvariant" "$reads" "$reads.bai"
    touch "$parts/$part.done"
done

bcftools concat --threads "$THREADS" -O z -o "$vcf" "${vcfs[@]}"
bcftools concat --threads "$THREADS" -O z -o "$gvcf" "${gvcfs[@]}"
bcftools index --tbi --threads "$THREADS" "$vcf"
bcftools index --tbi --threads "$THREADS" "$gvcf"
rm -rf "$parts"
