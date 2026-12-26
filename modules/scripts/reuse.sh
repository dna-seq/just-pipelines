#!/usr/bin/env bash
# Keep the alignment of a BAM or CRAM file that was made on exactly our reference.
# Only what is missing is added: duplicate marks, sort order, index, read group.
#   reuse.sh SAMPLE FILE REFERENCE THREADS TMP CRAM QC_PREFIX
source "$(dirname "$0")/step.sh" "$4" "$5"
sample=$1 file=$2 reference=$3 cram=$6 qc=$7
helpers=$(( THREADS < 8 ? THREADS : 8 ))

to_cram() {
    samtools view -C -T "$reference" -@ "$helpers" --write-index -o "$cram##idx##$cram.crai" -
}

samtools view -H -T "$reference" "$file" > "$WORK/header.sam"

read_all() { # uncompressed BAM on standard output, always with a read group
    if grep -q '^@RG' "$WORK/header.sam"; then
        # Its read groups get the name of our sample, because later steps take the name from there.
        awk -v s="$sample" -F'\t' -v OFS='\t' '
            /^@RG/ { found = 0
                     for (i = 2; i <= NF; i++) if ($i ~ /^SM:/) { $i = "SM:" s; found = 1 }
                     if (!found) $0 = $0 OFS "SM:" s }
            { print }' "$WORK/header.sam" > "$WORK/renamed.sam"
        samtools reheader "$WORK/renamed.sam" "$file" | samtools view -u -T "$reference" -@ "$helpers" -
    else
        samtools addreplacerg -u --reference "$reference" -@ "$helpers" \
            -r "@RG\tID:$sample\tSM:$sample\tLB:$sample\tPL:ILLUMINA" -o - "$file"
    fi
}

# Is any read marked as a duplicate? head closes the stream at the first one found.
marked=$(set +o pipefail; samtools view -T "$reference" -@ "$helpers" -f 1024 "$file" 2> /dev/null | head -1 | wc -l)
sorted=$(grep -c '^@HD.*SO:coordinate' "$WORK/header.sam" || true)

order() {
    mako "${SORT_OPTIONS[@]}" -i /dev/stdin -o /dev/stdout --order coordinate --compression-level 0 \
        --memory-per-thread false --max-memory "$(( MEMORY_GB / 5 + 1 ))G" \
        --threads "$THREADS" --tmp-dir "$WORK" 2> "$qc.mako.log"
}

if (( marked && sorted )); then
    echo "$sample: sorted, duplicates already marked: alignment kept as it is"
    read_all | to_cram
elif (( marked )); then
    echo "$sample: duplicates already marked: sorting"
    read_all | order | to_cram
else
    echo "$sample: marking duplicates; alignments are kept"
    read_all | samtools collate -O -u -@ "$helpers" - "$WORK/collate" \
        | dupblaster --ignore-unmated "${DUPBLASTER_OPTIONS[@]}" --metrics-prefix "$qc" --sample "$sample" --tmp-dir "$WORK" -o - \
            2> "$qc.dupblaster.log" \
        | order | to_cram
fi
