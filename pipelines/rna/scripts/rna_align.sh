#!/usr/bin/env bash
# Trim the RNA reads of one sample, align them to genome and splice junctions, mark duplicates, sort,
# and write CRAM, all in one stream.
#   rna_align.sh SAMPLE LANES REFERENCE_DIR THREADS TMP CRAM JUNCTIONS QC_PREFIX
#
# LANES has one line per FASTQ file or pair, or per BAM or CRAM file:
#   fastq      LANE_ID  READS_1  READS_2 (or -)
#   alignment  LANE_ID  FILE     REFERENCE_OF_THE_FILE (or -)
source "$(dirname "$0")/step.sh" "$4" "$5"
sample=$1 lanes=$2 reference=$3 cram=$6 junctions=$7 qc=$8
helpers=$(( THREADS < 8 ? THREADS : 8 ))
folder=$(dirname "$qc")

is_paired() { # lane of the table
    local kind file other options=()
    IFS=$'\t' read -r kind _ file other <<< "$1"
    if [[ $kind == fastq ]]; then [[ $other != - ]]; return; fi
    if [[ $other != - ]]; then options=(--reference "$other"); fi
    (( $(samtools head -h 0 -n 1 "${options[@]}" "$file" | cut -f2) & 1 ))
}

# Reads of one lane with adapters trimmed; pairs are interleaved.
trimmed() { # lane, then the input for fasterp
    local lane=$1; shift
    fasterp "$@" --stdout --thread "$helpers" --json "$folder/$lane.fastp.json" --html "$folder/$lane.fastp.html" \
        2> "$folder/$lane.fasterp.log"
    # MultiQC takes the report for one of fastp only with this spacing and with the command in it.
    sed -i "s/^{/{\"command\": \"fasterp -i $lane\",\n/; s/\"before_filtering\":{/\n\"before_filtering\": {/" \
        "$folder/$lane.fastp.json"
}

# Reads of an aligned or unaligned file, in their original orientation.
restored() { # lane file its_reference
    local options=()
    if [[ $3 != - ]]; then options=(--reference "$3"); fi
    if [[ $layout == single ]]; then
        samtools fastq -n -@ "$helpers" "${options[@]}" "$2" 2> "$folder/$1.restore.log"
        return
    fi
    samtools collate -O -u -@ "$helpers" "${options[@]}" "$2" "$WORK/$1.collate" \
        | samtools fastq -n -s "$WORK/$1.unpaired.fq" -0 /dev/null - 2> "$folder/$1.restore.log"
    printf 'reads without a mate, left out: %s\n' "$(( $(wc -l < "$WORK/$1.unpaired.fq") / 4 ))" >> "$folder/$1.restore.log"
}

lane_reads() { # kind lane file other
    local pairs=()
    if [[ $1 == fastq ]]; then
        if [[ $layout == paired ]]; then pairs=(-I "$4"); fi
        trimmed "$2" -i "$3" "${pairs[@]}"
    else
        if [[ $layout == paired ]]; then pairs=(--interleaved_in); fi
        restored "$2" "$3" "$4" | trimmed "$2" --stdin "${pairs[@]}"
    fi
}

layouts=$(while IFS= read -r line; do if is_paired "$line"; then echo paired; else echo single; fi; done < "$lanes" | sort -u)
if [[ $layouts == *$'\n'* ]]; then
    echo "$sample has paired and single reads. Give them as two samples." >&2
    exit 1
fi
layout=$layouts
echo "$sample: $layout reads"

# rustar-aligner wants one file per mate. Each lane gets named pipes, filled in the background.
first=() second=() groups=() feeders=()
trap 'kill "${feeders[@]}" 2> /dev/null || true; rm -rf "$WORK"' EXIT
while IFS=$'\t' read -r kind lane file other; do
    mkfifo "$WORK/$lane.1.fq" "$WORK/$lane.2.fq"
    first+=("$WORK/$lane.1.fq") second+=("$WORK/$lane.2.fq")
    groups+=(, "ID:$lane" "SM:$sample" "LB:$sample" PL:ILLUMINA)
    if [[ $layout == paired ]]; then
        lane_reads "$kind" "$lane" "$file" "$other" \
            | python3 "$(dirname "$0")/split_pairs.py" "$WORK/$lane.1.fq" "$WORK/$lane.2.fq" &
    else
        lane_reads "$kind" "$lane" "$file" "$other" > "$WORK/$lane.1.fq" &
    fi
    feeders+=($!)
done < "$lanes"
reads=("$(IFS=,; echo "${first[*]}")")
if [[ $layout == paired ]]; then reads+=("$(IFS=,; echo "${second[*]}")"); fi

mkdir "$WORK/star"
# Reads with up to 20 places are kept, as ENCODE does: gene families and ribosomal RNA need it.
rustar-aligner --runThreadN "$THREADS" --genomeDir "$reference/index/rustar" --readFilesIn "${reads[@]}" \
    --outSAMattrRGline "${groups[@]:1}" --outSAMattributes NH HI AS nM --outSAMunmapped Within \
    --outFilterMultimapNmax 20 --alignSJDBoverhangMin 1 \
    --outSAMtype BAM Unsorted --outStd BAM_Unsorted --outBAMcompression 0 --outFileNamePrefix "$WORK/star/" \
    2> "$qc.rustar.log" \
    | dupblaster "${DUPBLASTER_OPTIONS[@]}" --metrics-prefix "$qc" --sample "$sample" --tmp-dir "$WORK" -o - \
        2> "$qc.dupblaster.log" \
    | mako -i /dev/stdin -o /dev/stdout --order coordinate --compression-level 0 \
        --memory-per-thread false --max-memory "$(( MEMORY_GB / 5 + 1 ))G" \
        --threads "$(( THREADS < 16 ? THREADS : 16 ))" --tmp-dir "$WORK" 2> "$qc.mako.log" \
    | samtools view -C -T "$reference/ref.fa" -@ "$helpers" --write-index -o "$cram##idx##$cram.crai" -
for feeder in "${feeders[@]}"; do wait "$feeder"; done

mv "$WORK/star/Log.final.out" "$qc.Log.final.out"
mv "$WORK/star/SJ.out.tab" "$junctions"
