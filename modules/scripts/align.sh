#!/usr/bin/env bash
# Align the reads of one sample, mark duplicates, sort, and write CRAM, all in one stream.
#   align.sh SAMPLE LANES REFERENCE THREADS TMP CRAM QC_PREFIX [contacts]
#
# With `contacts` (Hi-C and its relatives) the two reads of a pair are aligned on their own, because they come from
# places that can be far apart. The CRAM then keeps the order of the reads, without duplicate marks and without an index.
#
# LANES is a table with one line per FASTQ file or pair of files, or per BAM or CRAM file:
#   fastq      LANE_ID  READS_1  READS_2 (or - for single-end reads)
#   alignment  LANE_ID  FILE     REFERENCE_OF_THE_FILE (or -)
source "$(dirname "$0")/step.sh" "$4" "$5"
sample=$1 lanes=$2 reference=$3 cram=$6 qc=$7 library=${8:-fragments}
groups=$WORK/read_groups.sam
: > "$groups"

read_group() { printf '@RG\tID:%s\tSM:%s\tLB:%s\tPL:ILLUMINA\n' "$1" "$sample" "$sample"; }

# Later steps treat a sample as pairs or as single reads, so it cannot be both. `init` has checked the FASTQ files.
layouts=$(while IFS=$'\t' read -r kind _ file other; do
    if [[ $other == - ]]; then other=; fi
    if [[ $kind == fastq ]]; then pairs=${other:+1}; else pairs=$(paired_reads "$file" "$other") || exit 1; fi
    if (( pairs )); then echo paired; else echo single; fi
done < "$lanes" | sort -u)
if [[ $layouts == *$'\n'* ]]; then
    echo "$sample has paired and single reads. Give them as two samples." >&2
    exit 1
fi
echo "$sample: $layouts reads"

# Reads of one lane, adapters trimmed, pairs interleaved.
trimmed() { # lane reads_1 reads_2
    local files=(-i "$2")
    if [[ $3 != - ]]; then files+=(-I "$3"); fi
    trim_adapters "$(dirname "$qc")" "$1" "$(( THREADS < 8 ? THREADS : 8 ))" "${files[@]}"
}

# Reads of an aligned or unaligned file, pairs interleaved, in their original orientation and with their
# original qualities where the file kept them. Read groups travel along in the comment field.
# Single-end reads are kept; one read of a pair whose mate is missing is not.
restored() { # lane file its_reference
    local options=()
    if [[ $3 != - ]]; then options=(--reference "$3"); fi
    samtools collate -O -u -@ "$(( THREADS < 8 ? THREADS : 8 ))" "${options[@]}" "$2" "$WORK/collate" \
        | samtools fastq -n -O -T RG -s "$WORK/unpaired.fq" - 2> "$(dirname "$qc")/$1.restore.log"
    printf 'reads without a mate, left out: %s\n' "$(( $(wc -l < "$WORK/unpaired.fq") / 4 ))" >> "$(dirname "$qc")/$1.restore.log"
    rm -f "$WORK/unpaired.fq"
}

# With -p, neighbours of the same name are aligned as a pair and all other reads as single-end reads.
align() { # further options for bwa-mem3; reads on standard input
    if [[ $library == contacts ]]; then set -- --hic "$@"; fi  # no pairing, no search near the mate
    bwa-mem3 mem --bam=0 -t "$THREADS" -K 100000000 -Y -p "$@" "$reference" - 2> "$qc.bwa-mem3.log"
}

finish() {
    if [[ $library == contacts ]]; then
        samtools view -C -T "$reference" -@ "$(( THREADS < 8 ? THREADS : 8 ))" -o "$cram" -
        return
    fi
    dupblaster "${DUPBLASTER_OPTIONS[@]}" --metrics-prefix "$qc" --sample "$sample" --tmp-dir "$WORK" -o - 2> "$qc.dupblaster.log" \
        | mako -i /dev/stdin -o /dev/stdout --order coordinate --compression-level 0 \
            --memory-per-thread false --max-memory "$(( MEMORY_GB / 5 + 1 ))G" \
            --threads "$(( THREADS < 16 ? THREADS : 16 ))" --tmp-dir "$WORK" 2> "$qc.mako.log" \
        | samtools view -C -T "$reference" -@ "$(( THREADS < 8 ? THREADS : 8 ))" \
            --write-index -o "$cram##idx##$cram.crai" -
}

if [[ $(wc -l < "$lanes") -eq 1 && $(cut -f1 "$lanes") == fastq ]]; then
    IFS=$'\t' read -r _ lane first second < "$lanes"
    trimmed "$lane" "$first" "$second" | align -R "$(read_group "$lane" | sed 's/\t/\\t/g')" | finish
    exit
fi

# Several lanes: align them as one stream so that duplicates are found across lanes. Each read
# carries its read group as a SAM tag in the FASTQ comment, which bwa-mem3 -C copies to the output.
while IFS=$'\t' read -r kind lane file its_reference; do
    if [[ $kind == alignment ]]; then
        options=()
        if [[ $its_reference != - ]]; then options=(--reference "$its_reference"); fi
        samtools view -H "${options[@]}" "$file" | awk -v s="$sample" -F'\t' -v OFS='\t' '
            /^@RG/ { found = 0
                     for (i = 2; i <= NF; i++) if ($i ~ /^SM:/) { $i = "SM:" s; found = 1 }
                     if (!found) $0 = $0 OFS "SM:" s
                     print }' > "$WORK/groups"
        if [[ -s $WORK/groups ]]; then cat "$WORK/groups" >> "$groups"; continue; fi
    fi
    read_group "$lane" >> "$groups"
done < "$lanes"
sort -u "$groups" -o "$groups"
twice=$(tr '\t' '\n' < "$groups" | sed -n 's/^ID://p' | sort | uniq -d | paste -sd' ' -)
if [[ -n $twice ]]; then echo "$sample: several input files use the same read group for different reads: $twice" >&2; exit 1; fi

while IFS=$'\t' read -r kind lane file other; do
    tag="RG:Z:$lane"
    if [[ $kind == fastq ]]; then
        trimmed "$lane" "$file" "$other" | awk -v t="$tag" 'NR % 4 == 1 { print $1 "\t" t; next } { print }'
    # Not with grep -q: it ends at the first match, and a long header then breaks the pipe, which counts as "no".
    elif [[ -n $(samtools view -H "$file" | sed -n '/^@RG/p') ]]; then
        restored "$lane" "$file" "$other"
    else
        restored "$lane" "$file" "$other" | awk -v t="$tag" 'NR % 4 == 1 { print $1 "\t" t; next } { print }'
    fi
done < "$lanes" | align -C -H "$groups" | finish
