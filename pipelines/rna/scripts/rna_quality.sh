#!/usr/bin/env bash
# Quality of one RNA library: RustQC, and the shares of ribosomal and mitochondrial reads.
#   rna_quality.sh SAMPLE CRAM REFERENCE_DIR MITO_CONTIG LIBRARY_JSON RRNA_BED THREADS TMP OUTDIR SHARES
#
# LIBRARY_JSON is salmon's lib_format_counts.json, which says how the library is stranded.
source "$(dirname "$0")/step.sh" "$7" "$8"
sample=$1 cram=$2 reference=$3 mito=$4 library=$5 rrna=$6 outdir=$9 shares=${10}

options=()
flags=$(samtools head -h 0 -n 1 -T "$reference/ref.fa" "$cram" | cut -f2)
if (( flags & 1 )); then options+=(--paired); fi
case $(sed -n 's/.*"expected_format": *"\([A-Z]*\)".*/\1/p' "$library") in
    *SF) options+=(--stranded forward) ;;
    *SR) options+=(--stranded reverse) ;;
    *) options+=(--stranded unstranded) ;;
esac
echo "RustQC options: ${options[*]}"
# Left out: what other steps report already, and per-read tables of several gigabytes.
rustqc rna "$cram" --gtf "$reference/genes.gtf" --reference "$reference/ref.fa" "${options[@]}" --quiet \
    --threads "$THREADS" --outdir "$outdir" --sample-name "$sample" \
    --tools dupradar,featurecounts,qualimap,infer_experiment,read_distribution,gene_body_coverage,tin,junction_saturation,idxstats
# MultiQC names the plot of the coverage along the genes after this folder, so it cannot have the same name for all samples.
rm -rf "${outdir:?}/$sample"
mv "$outdir/qualimap" "$outdir/$sample"

# Reads on a decoy, such as a virus, are not part of the library.
chromosomes_only "$reference" "$reference/contigs.tsv" | awk -F'\t' -v OFS='\t' '{ print $1, 0, $2 }' > "$WORK/chromosomes.bed"
# Each read once, at its best place. Ribosomal genes have many copies, so reads with several places count too.
count() { samtools view -c -F 0x904 -@ "$THREADS" -T "$reference/ref.fa" "$@"; }
{
    printf 'mapped\t%s\n' "$(count -L "$WORK/chromosomes.bed" "$cram")"
    printf 'mitochondrial\t%s\n' "$(count "$cram" "$mito")"
    if [[ -s $rrna ]]; then printf 'ribosomal\t%s\n' "$(count -M -L "$rrna" "$cram")"; fi
} > "$shares"
