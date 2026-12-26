#!/usr/bin/env bash
# Align the converted reads of one sample and write CRAM, all in one stream.
#   align_methylation.sh SAMPLE LIBRARY LANES REFERENCE_DIR THREADS TMP SEPARATE SKIP_UNCONVERTED CRAM QC_PREFIX
#
# LANES has one line per input, see modules/scripts/align.sh; READS_2 is - for single reads.
# SEPARATE names sequences that get a conversion rate of their own: mitochondria and spike-ins.
source "$(dirname "$0")/step.sh" "$5" "$6"
sample=$1 library=$2 lanes=$3 reference=$4 separate=$7 skip_unconverted=$8 cram=$9 qc=${10}
helpers=$(( THREADS < 8 ? THREADS : 8 ))
reports=$(dirname "$qc")

case $library in
    taps) aligner=taps chemistry=taps ;; # converts the methylated cytosines, the others the unmethylated ones
    emseq) aligner=emseq chemistry=em-seq ;;
    *) aligner=emseq chemistry=bisulfite ;;
esac

# Reads of a BAM or CRAM file in their original orientation and with their original qualities. Pairs come one after the other; reads that
# lost their mate are left out.
restored() { # file its_reference; further options for samtools fastq
    local options=()
    if [[ $2 != - ]]; then options=(--reference "$2"); fi
    samtools collate -O -u -@ "$helpers" "${options[@]}" "$1" "$WORK/collate" | samtools fastq -n -O "${@:3}" -s /dev/null -
}

has_pairs() { # file its_reference
    local options=() flag
    if [[ $2 != - ]]; then options=(--reference "$2"); fi
    flag=$(set +o pipefail; samtools view "${options[@]}" "$1" 2> /dev/null | head -1 | cut -f2)
    (( flag & 1 ))
}

trim() { # lane; options of fasterp for the input
    trim_adapters "$reports" "$1" "$helpers" "${@:2}"
}

# RRBS: the enzyme leaves two bases to fill in at the end of each fragment, always without methylation. They are
# cut off here: at the start of read 2, and before the adapter in read 1. Trim Galore writes files.
trim_rrbs() { # lane reads_1 reads_2 (or -)
    local out=$WORK/$1 options=(--rrbs --cores "$helpers" --dont_gzip --basename reads --output_dir "$WORK/$1")
    mkdir -p "$out"
    local first second=-
    first=$(present_scale "$2" "$WORK/$1.scale1.fq") || return 1
    if [[ $3 != - ]]; then second=$(present_scale "$3" "$WORK/$1.scale2.fq") || return 1; fi
    if [[ $second == - ]]; then
        trim_galore "${options[@]}" "$first" < /dev/null 2> "$reports/$1.trim_galore.log" >&2
        cat "$out/reads_trimmed.fq"
    else
        trim_galore "${options[@]}" --paired "$first" "$second" < /dev/null 2> "$reports/$1.trim_galore.log" >&2
        paste <(paste - - - - < "$out/reads_val_1.fq") <(paste - - - - < "$out/reads_val_2.fq") | tr '\t' '\n'
    fi
    for report in "$out"/*_trimming_report.*; do cp "$report" "$reports/$1.$(basename "$report")"; done
    rm -rf "$out" "$WORK/$1".scale?.fq
}

reads() { # kind lane file second_file: pairs one after the other, or single reads
    if [[ $library == rrbs ]]; then
        local first=$3 second=$4
        if [[ $1 == alignment ]]; then
            first=$WORK/restored_1.fq second=-
            if has_pairs "$3" "$4"; then
                second=$WORK/restored_2.fq
                restored "$3" "$4" -1 "$first" -2 "$second" -0 /dev/null 2> "$reports/$2.restore.log" >&2
            else
                restored "$3" "$4" -0 "$first" 2> "$reports/$2.restore.log" >&2
            fi
        fi
        trim_rrbs "$2" "$first" "$second"
        rm -f "$WORK"/restored_?.fq
    elif [[ $1 == fastq && $4 == - ]]; then
        trim "$2" -i "$3"
    elif [[ $1 == fastq ]]; then
        trim "$2" -i "$3" -I "$4"
    elif has_pairs "$3" "$4"; then
        restored "$3" "$4" -0 /dev/null 2> "$reports/$2.restore.log" | trim "$2" --stdin --interleaved_in
    else
        restored "$3" "$4" 2> "$reports/$2.restore.log" | trim "$2" --stdin
    fi
}

# Every read carries its read group as a SAM tag in the comment, which bwa-mem3 copies to its output.
grouped() {
    while IFS=$'\t' read -r kind lane file other; do
        reads "$kind" "$lane" "$file" "$other" \
            | awk -v tag="RG:Z:$lane" 'NR % 4 == 1 { print $1 "\t" tag; next } { print }'
    done < "$lanes"
}
awk -F'\t' -v s="$sample" '{ printf "@RG\tID:%s\tSM:%s\tLB:%s\tPL:ILLUMINA\n", $2, s, s }' "$lanes" > "$WORK/groups.sam"

# Biased read ends get the quality 2, so that no caller counts them. How many bases is learned from the reads.
# Not for RRBS: there all reads start at the enzyme's site, so the first CpG is a place, not a bias.
sieve=(--reference "$reference/ref.fa" --chemistry "$chemistry" --sample "$sample" --metrics-prefix "$qc.methylsieve")
if [[ $library != rrbs ]]; then sieve+=(--mbias-mask); fi
if [[ $skip_unconverted != true ]]; then sieve+=(--no-qc-fail); fi
for contig in ${separate//,/ }; do
    if grep -q "^$contig"$'\t' "$reference/ref.fa.fai"; then sieve+=(--control-contig "$contig"); fi
done

# In RRBS all copies of a fragment start and end at the same place, so duplicates cannot be told apart.
duplicates() {
    if [[ $library == rrbs ]]; then cat; return; fi
    dupblaster --methylation-mode directional "${DUPBLASTER_OPTIONS[@]}" --metrics-prefix "$qc" --sample "$sample" \
        --tmp-dir "$WORK" -o - 2> "$qc.dupblaster.log"
}

grouped \
    | bwa-mem3 mem --meth="$aligner" --meth-tags ^XM --bam=0 -t "$THREADS" -K 100000000 -Y -p -H "$WORK/groups.sam" \
        "$reference/meth/ref" - 2> "$qc.bwa-mem3.log" \
    | methylsieve "${sieve[@]}" -i - -o - 2> "$qc.methylsieve.log" \
    | duplicates \
    | mako "${SORT_OPTIONS[@]}" -i /dev/stdin -o /dev/stdout --order coordinate --compression-level 0 \
        --memory-per-thread false --max-memory "$(( MEMORY_GB / 5 + 1 ))G" \
        --threads "$(( THREADS < 16 ? THREADS : 16 ))" --tmp-dir "$WORK" 2> "$qc.mako.log" \
    | samtools view -C -T "$reference/ref.fa" -@ "$helpers" --write-index -o "$cram##idx##$cram.crai" -
