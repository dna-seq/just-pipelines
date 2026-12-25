#!/usr/bin/env bash
# Align the mitochondrial reads again, to the plain and to the rotated copy of the circle (see mito.py).
#   long_mito_align.sh PLATFORM SAMPLE CRAM REFERENCE MITO_DIR CONTIG THREADS TMP OUTPUT_PREFIX
#
# A read over the cut of one copy, up to the whole circle, is split there in two alignments. Both are used:
# together they cover each base once, and near the cut the calls come from the other copy.
source "$(dirname "$0")/step.sh" "$7" "$8"
platform=$1 sample=$2 cram=$3 reference=$4 copies=$5 contig=$6 output=$9
declare -A presets=([ont]=lr:hq [hifi]=map-hifi)

# Reads that also align to a chromosome come from nuclear copies of mitochondrial DNA (NuMTs): left out.
samtools view -h -T "$reference" -@ 4 -F 0x904 "$cram" "$contig" \
    | awk -F'\t' -v mito="$contig" '
        /^@/ { print; next }
        { nuclear = 0
          for (i = 12; i <= NF; i++) if ($i ~ /^SA:Z:/) {
              n = split(substr($i, 6), parts, ";")
              for (j = 1; j <= n; j++) if (parts[j] != "" && index(parts[j], mito ",") != 1) nuclear = 1
          }
          if (nuclear) left_out++; else { kept++; print } }
        END { printf "%d mitochondrial reads, %d with a nuclear part left out\n", kept, left_out > "/dev/stderr" }' \
    | samtools fastq -n - > "$WORK/reads.fq" 2> "$output.reads.log"
cat "$output.reads.log"

for copy in plain rotated; do
    rammap -a -x "${presets[$platform]}" --secondary no -t "$THREADS" -R "@RG\\tID:$sample\\tSM:$sample" \
        "$copies/$copy.fa" "$WORK/reads.fq" 2> "$output.$copy.rammap.log" \
        | samtools sort -@ 4 -T "$WORK/sort" --write-index -o "$output.$copy.bam##idx##$output.$copy.bam.bai" -
done
