#!/usr/bin/env bash
# Align the mitochondrial reads again, to the plain and to the rotated copy of the sequence.
#   mito_align.sh SAMPLE CRAM REFERENCE MITO_DIR CONTIG THREADS TMP OUTPUT_PREFIX
source "$(dirname "$0")/step.sh" "$6" "$7"
sample=$1 cram=$2 reference=$3 copies=$4 contig=$5 output=$8

# Pairs with one read on a chromosome come mostly from nuclear copies of mitochondrial DNA: left out.
samtools view -u -T "$reference" -@ 4 -F 0x900 -e 'rname == rnext || flag.munmap || !flag.paired' "$cram" "$contig" \
    | samtools collate -O -u - "$WORK/collate" \
    | samtools fastq -n -s /dev/null -0 /dev/null - > "$WORK/reads.fq" 2> "$output.reads.log"

pids=()
for copy in plain rotated; do
    (
        bwa-mem3 mem --bam=0 -t "$(( (THREADS + 1) / 2 ))" -K 100000000 -Y -p \
            -R "@RG\\tID:$sample\\tSM:$sample\\tLB:$sample\\tPL:ILLUMINA" "$copies/$copy.fa" "$WORK/reads.fq" \
            2> "$output.$copy.bwa-mem3.log" \
            | dupblaster "${DUPBLASTER_OPTIONS[@]}" --metrics-prefix "$output.$copy" --sample "$sample" --tmp-dir "$WORK" -o - \
                2> "$output.$copy.dupblaster.log" \
            | mako -i /dev/stdin -o "$output.$copy.bam" --order coordinate --threads 2 --tmp-dir "$WORK" \
                2> "$output.$copy.mako.log"
        samtools index "$output.$copy.bam"
    ) &
    pids+=($!)
done
for pid in "${pids[@]}"; do wait "$pid"; done
