#!/usr/bin/env bash
# Trim the RNA reads of one sample, align them to genome and splice junctions, mark duplicates, sort,
# and write CRAM, all in one stream.
#   rna_align.sh SAMPLE LANES REFERENCE_DIR THREADS TMP CRAM JUNCTIONS QC_PREFIX
#
# LANES has one line per FASTQ file or pair, or per BAM or CRAM file:
#   fastq      LANE_ID  READS_1  READS_2 (or -)
#   alignment  LANE_ID  FILE     REFERENCE_OF_THE_FILE (or -)
#
# A pipeline may set, as words with spaces between:
#   CUT_OPTIONS    for fasterp: bases of the library at the start of the reads, cut before adapters are looked for
#   TRIM_OPTIONS   for fasterp: adapters
#   ALIGN_OPTIONS  for rustar-aligner
# and
#   PAIR_FILTER    a script beside this one through which trimmed pairs go, interleaved
#   SINGLE_FILTER  the same for single reads, before adapters are looked for; its argument is a file for its numbers
#   MATE_TAGS      if not empty, each read of a pair says how its mate is aligned (tag MC)
#   NEEDS_PAIRS    what in the sample sheet makes sense for pairs only; single reads are then refused
source "$(dirname "$0")/step.sh" "$4" "$5"
sample=$1 lanes=$2 reference=$3 cram=$6 junctions=$7 qc=$8
helpers=$(( THREADS < 8 ? THREADS : 8 ))
folder=$(dirname "$qc")
read -ra cut_options <<< "${CUT_OPTIONS:-}"
read -ra trim_options <<< "${TRIM_OPTIONS:-}"
read -ra align_options <<< "${ALIGN_OPTIONS:---alignSJDBoverhangMin 1}"

is_paired() { # lane of the table
    local kind file other options=()
    IFS=$'\t' read -r kind _ file other <<< "$1"
    if [[ $kind == fastq ]]; then [[ $other != - ]]; return; fi
    if [[ $other != - ]]; then options=(--reference "$other"); fi
    (( $(samtools head -h 0 -n 1 "${options[@]}" "$file" | cut -f2) & 1 ))
}

# Reads of an aligned or unaligned file, in their original orientation and with their original qualities.
restored() { # lane file its_reference
    local options=()
    if [[ $3 != - ]]; then options=(--reference "$3"); fi
    if [[ $layout == single ]]; then
        samtools fastq -n -O -@ "$helpers" "${options[@]}" "$2" 2> "$folder/$1.restore.log"
        return
    fi
    samtools collate -O -u -@ "$helpers" "${options[@]}" "$2" "$WORK/$1.collate" \
        | samtools fastq -n -O -s "$WORK/$1.unpaired.fq" -0 /dev/null - 2> "$folder/$1.restore.log"
    printf 'reads without a mate, left out: %s\n' "$(( $(wc -l < "$WORK/$1.unpaired.fq") / 4 ))" >> "$folder/$1.restore.log"
}

# In one pass with the adapters, fasterp (as fastp) leaves the bases cut from one read at the far end of the other.
cut_start() { # lane, then the input for fasterp
    local lane=$1
    shift
    fasterp "$@" "${cut_options[@]}" --stdout --thread "$helpers" --json "$WORK/$lane.cut.json" \
        --html "$WORK/$lane.cut.html" --disable_adapter_trimming --disable_trim_poly_g \
        --disable_quality_filtering --disable_length_filtering 2> "$folder/$lane.cut.log"
}

pair_filter() {
    if [[ -n ${PAIR_FILTER:-} ]]; then python3 "$(dirname "$0")/$PAIR_FILTER"; else cat; fi
}

single_filter() { # lane
    if [[ $layout == single && -n ${SINGLE_FILTER:-} ]]; then
        python3 "$(dirname "$0")/$SINGLE_FILTER" "$folder/$1.filter.tsv"
    else
        cat
    fi
}

lane_reads() { # kind lane file other
    local pairs=()
    if (( ${#cut_options[@]} )); then
        if [[ $layout == paired ]]; then pairs=(--interleaved_in); fi
        if [[ $1 != fastq ]]; then restored "$2" "$3" "$4" | cut_start "$2" --stdin "${pairs[@]}"
        elif [[ $layout == paired ]]; then cut_start "$2" -i "$3" -I "$4"
        else cut_start "$2" -i "$3"
        fi | single_filter "$2" | trim_adapters "$folder" "$2" "$helpers" --stdin "${pairs[@]}" "${trim_options[@]}"
    elif [[ $1 == fastq && $layout == single && -n ${SINGLE_FILTER:-} ]]; then
        zcat -f "$3" | single_filter "$2" | trim_adapters "$folder" "$2" "$helpers" --stdin "${trim_options[@]}"
    elif [[ $1 == fastq ]]; then
        if [[ $layout == paired ]]; then pairs=(-I "$4"); fi
        trim_adapters "$folder" "$2" "$helpers" -i "$3" "${pairs[@]}" "${trim_options[@]}"
    else
        if [[ $layout == paired ]]; then pairs=(--interleaved_in); fi
        restored "$2" "$3" "$4" | single_filter "$2" | trim_adapters "$folder" "$2" "$helpers" --stdin "${pairs[@]}" "${trim_options[@]}"
    fi
}

layouts=$(while IFS= read -r line; do if is_paired "$line"; then echo paired; else echo single; fi; done < "$lanes" | sort -u)
if [[ $layouts == *$'\n'* ]]; then
    echo "$sample has paired and single reads. Give them as two samples." >&2
    exit 1
fi
layout=$layouts
if [[ $layout == single && -n ${NEEDS_PAIRS:-} ]]; then
    echo "$sample has single reads, but $NEEDS_PAIRS needs pairs." >&2
    exit 1
fi
echo "$sample: $layout reads"

# rustar-aligner wants one file per mate. Each lane gets named pipes, filled in the background.
first=() second=() groups=() feeders=()
trap 'kill "${feeders[@]}" 2> /dev/null || true; rm -rf "$WORK"' EXIT
while IFS=$'\t' read -r kind lane file other; do
    mkfifo "$WORK/$lane.1.fq" "$WORK/$lane.2.fq"
    first+=("$WORK/$lane.1.fq") second+=("$WORK/$lane.2.fq")
    groups+=(, "ID:$lane" "SM:$sample" "LB:$sample" PL:ILLUMINA)
    if [[ $layout == paired ]]; then
        lane_reads "$kind" "$lane" "$file" "$other" | pair_filter \
            | python3 "$(dirname "$0")/split_pairs.py" "$WORK/$lane.1.fq" "$WORK/$lane.2.fq" &
    else
        lane_reads "$kind" "$lane" "$file" "$other" > "$WORK/$lane.1.fq" &
    fi
    feeders+=($!)
done < "$lanes"
reads=("$(IFS=,; echo "${first[*]}")")
if [[ $layout == paired ]]; then reads+=("$(IFS=,; echo "${second[*]}")"); fi

if [[ -n ${MATE_TAGS:-} ]]; then DUPBLASTER_OPTIONS+=(--add-mate-tags); fi
mkdir "$WORK/star"
# Reads with up to 20 places are kept, as ENCODE does: gene families and ribosomal RNA need it.
rustar-aligner --runThreadN "$THREADS" --genomeDir "$reference/index/rustar" --readFilesIn "${reads[@]}" \
    --outSAMattrRGline "${groups[@]:1}" --outSAMattributes NH HI AS nM --outSAMunmapped Within \
    --outFilterMultimapNmax 20 "${align_options[@]}" \
    --outSAMtype BAM Unsorted --outStd BAM_Unsorted --outBAMcompression 0 --outFileNamePrefix "$WORK/star/" \
    2> "$qc.rustar.log" \
    | dupblaster "${DUPBLASTER_OPTIONS[@]}" --metrics-prefix "$qc" --sample "$sample" --tmp-dir "$WORK" -o - \
        2> "$qc.dupblaster.log" \
    | mako "${SORT_OPTIONS[@]}" -i /dev/stdin -o /dev/stdout --order coordinate --compression-level 0 \
        --memory-per-thread false --max-memory "$(( MEMORY_GB / 5 + 1 ))G" \
        --threads "$(( THREADS < 16 ? THREADS : 16 ))" --tmp-dir "$WORK" 2> "$qc.mako.log" \
    | samtools view -C -T "$reference/ref.fa" -@ "$helpers" --write-index -o "$cram##idx##$cram.crai" -
for feeder in "${feeders[@]}"; do wait "$feeder"; done

mv "$WORK/star/Log.final.out" "$qc.Log.final.out"
chromosomes_only "$reference" "$WORK/star/SJ.out.tab" > "$junctions"
