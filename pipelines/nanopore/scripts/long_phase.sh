#!/usr/bin/env bash
# Phase the small variants of one sample, then mark every read with its haplotype (tags HP and PS).
#   long_phase.sh PLATFORM VCF CRAM REFERENCE THREADS TMP PHASED_VCF TAGGED_CRAM
source "$(dirname "$0")/step.sh" "$5" "$6"
platform=$1 vcf=$2 cram=$3 reference=$4 phased=$7 tagged=$8
declare -A machines=([ont]=--ont [hifi]=--pb)

# LongPhase leaves out the reads of every sequence that the header of the VCF does not name.
gzip -dc "$vcf" | sed '/^#CHROM/q' | sed -n 's/^##contig=<ID=\([^,>]*\).*/\1/p' | sort > "$WORK/named"
missing=$(cut -f1 "$reference.fai" | sort | comm -23 - "$WORK/named" | head -3 | paste -sd' ' -)
if [[ -n $missing ]]; then echo "The header of $vcf does not name $missing" >&2; exit 1; fi

longphase phase "${machines[$platform]}" --indels -s "$vcf" -b "$cram" -r "$reference" -t "$THREADS" -o "$WORK/phased"
bgzip -@ "$THREADS" -c "$WORK/phased.vcf" > "$phased"
longphase haplotag -s "$WORK/phased.vcf" -b "$cram" -r "$reference" -t "$THREADS" --tagSupplementary --cram -o "${tagged%.cram}"
samtools index -@ "$THREADS" "$tagged"
