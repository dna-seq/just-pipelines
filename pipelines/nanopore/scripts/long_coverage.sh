#!/usr/bin/env bash
# Depth per chromosome and per window, and copy numbers from it.
#   long_coverage.sh CRAM REFERENCE_DIR SEX THREADS TMP QC_PREFIX WINDOWS_BED_GZ SEGMENTS_BED
source "$(dirname "$0")/step.sh" "$4" "$5"
scripts=$(dirname "$0") cram=$1 reference=$2 sex=$3 qc=$6 windows=$7 segments=$8

mosdepth --no-per-base --by 10000 --threads "$(( THREADS < 4 ? THREADS : 4 ))" --fasta "$reference/ref.fa" "$qc" "$cram"
python3 "$scripts/long_coverage.py" "$qc.regions.bed.gz" "$qc.mosdepth.summary.txt" "$reference/ref.fa" genome.toml \
    --chromosomes "$reference/nuclear.bed" \
    --bases "$qc.bases.tsv" --median "$qc.depth.tsv" --windows "$WORK/windows.bed" --segments "$segments"
bgzip -c "$WORK/windows.bed" > "$windows"
tabix -f -p bed "$windows"
# Long reads differ in length, so bases are counted here instead of reads.
python3 "$scripts/copies.py" "$qc.bases.tsv" "$reference/contigs.tsv" genome.toml "$sex" "$qc.copies.json"
rm "$qc.regions.bed.gz" "$qc.regions.bed.gz.csi"
