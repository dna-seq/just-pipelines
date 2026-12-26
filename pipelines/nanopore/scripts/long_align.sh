#!/usr/bin/env bash
# Long reads of one sample to one sorted CRAM, all in one stream. Base modification tags are kept.
#   long_align.sh ROUTE PLATFORM SAMPLE LANES REFERENCE MIN_QUALITY MIN_LENGTH THREADS TMP CRAM QC_PREFIX
#
# LANES is a table with one line per file: kind, lane, file, and for CRAM files the FASTA they were written with.
# ROUTE reuse keeps the alignment that a file already has. Every other route filters and aligns the reads.
source "$(dirname "$0")/step.sh" "$8" "$9"
route=$1 platform=$2 sample=$3 lanes=$4 reference=$5 quality=$6 length=$7 cram=${10} qc=${11}
helpers=$(( THREADS < 8 ? THREADS : 8 ))

# One read group per sample. It records which model called the bases, if the files tell.
models=$(while IFS=$'\t' read -r kind _ file its_reference; do
    [[ $kind == alignment ]] || continue
    options=(); if [[ $its_reference != - ]]; then options=(--reference "$its_reference"); fi
    samtools view -H "${options[@]}" "$file" | grep '^@RG' | grep -o 'basecall_model=[^[:space:]]*' || true
done < "$lanes" | sort -u | paste -sd, -)
if [[ $models == *r9.4* ]]; then
    echo "WARNING: reads of the old pores R9.4.1. DeepVariant is trained for R10.4.1: do not trust the small variants."
fi
declare -A machines=([ont]=ONT [hifi]=PACBIO)
group="@RG\\tID:$sample\\tSM:$sample\\tPL:${machines[$platform]}${models:+\\tDS:$models}"

sort_to_cram() { # SAM or BAM on standard input
    samtools view -u -@ 2 - \
        | mako "${SORT_OPTIONS[@]}" -i /dev/stdin -o /dev/stdout --order coordinate --compression-level 0 \
            --memory-per-thread false --max-memory "$(( MEMORY_GB / 5 + 1 ))G" \
            --threads "$(( THREADS < 16 ? THREADS : 16 ))" --tmp-dir "$WORK" 2> "$qc.mako.log" \
        | samtools view -C -T "$reference" -@ "$helpers" --write-index -o "$cram##idx##$cram.crai" -
}

if [[ $route == reuse ]]; then
    IFS=$'\t' read -r _ _ file _ < "$lanes"
    # Haplotypes are assigned again later, with the variants found here.
    kept=(samtools view -u -T "$reference" -@ "$helpers" -x HP -x PS -x PC "$file")
    grouped=(samtools addreplacerg -u -@ 2 -w -m overwrite_all -r "$group" -o - -)
    if [[ -n $(samtools view -H -T "$reference" "$file" | sed -n '/^@HD.*SO:coordinate/p') ]]; then
        echo "$sample: sorted already: alignment kept as it is"
        "${kept[@]}" | "${grouped[@]}" | samtools view -C -T "$reference" -@ "$helpers" --write-index -o "$cram##idx##$cram.crai" -
    else
        echo "$sample: sorting; alignments are kept"
        "${kept[@]}" | "${grouped[@]}" | sort_to_cram
    fi
    exit
fi

# FASTQ of one file: reads in their original orientation, filtered by length and mean quality.
reads() { # kind lane file its_reference
    local filter=(chopper --quality "$quality" --minlength "$length" --threads "$helpers" --output-format fastq)
    if [[ $1 == fastq ]]; then
        "${filter[@]}" --input "$3" 2>> "$qc.chopper.log"
        return
    fi
    local options=(); if [[ $4 != - ]]; then options=(--reference "$4"); fi
    # Of the tags only the modified bases are passed on, in the comment after the read name.
    samtools reset -O bam,level=0 --keep-tag MM,ML,MN,Mm,Ml --no-RG --no-PG -@ "$helpers" "${options[@]}" "$3" \
        | "${filter[@]}" 2>> "$qc.chopper.log"
}

# Accurate reads (Q20 and better) and HiFi have their own settings in minimap2 and rammap.
declare -A presets=([ont]=lr:hq [hifi]=map-hifi)
: > "$qc.chopper.log"
# -Y: supplementary alignments keep the whole read, otherwise its modification tags would not fit.
while IFS=$'\t' read -r kind lane file its_reference; do
    reads "$kind" "$lane" "$file" "$its_reference"
done < "$lanes" \
    | rammap -a -x "${presets[$platform]}" -Y -y -L --secondary no -t "$THREADS" -R "$group" "$reference" - 2> "$qc.rammap.log" \
    | sort_to_cram
cat "$qc.chopper.log"
