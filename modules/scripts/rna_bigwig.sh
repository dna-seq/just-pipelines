#!/usr/bin/env bash
# The tracks of one sample as bigWig files.
#   rna_bigwig.sh SAMPLE DEPTH_GZ TRACKS CONTIGS THREADS TMP OUTDIR DONE
#
# DEPTH_GZ and TRACKS come from rna_coverage.sh. DONE is a copy of TRACKS, written when all files are there.
source "$(dirname "$0")/step.sh" "$5" "$6"
sample=$1 depth=$2 tracks=$3 contigs=$4 outdir=$7 finished=$8

# An earlier run may have found another strandedness, or had another assay in the sheet.
rm -f "${outdir:?}/${sample:?}".{,ip.,input.}{unique,multi}.{plus,minus,both}.bw
while IFS=$'\t' read -r _ name _; do
    # A bigWig file cannot be empty. A track without reads gets one base with the value 0.
    gzip -dc "$depth" | awk -F'\t' -v OFS='\t' -v name="$name" -v contigs="$contigs" '
        $1 == name { print $2, $3, $4, $5; found = 1 }
        END { if (!found) { getline line < contigs; split(line, first, "\t"); print first[1], 0, 1, 0 } }' \
        | bigtools bedgraphtobigwig --nthreads "$THREADS" - "$contigs" "$WORK/$name"
    mv "$WORK/$name" "$outdir/$name"
done < <(tail -n +2 "$tracks")
cp "$tracks" "$finished"
