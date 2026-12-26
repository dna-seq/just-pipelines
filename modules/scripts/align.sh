#!/usr/bin/env bash
# Align the reads of one sample, mark duplicates, sort, and write CRAM, all in one stream.
#   align.sh SAMPLE LANES REFERENCE THREADS TMP CRAM QC_PREFIX [LIBRARY [ADAPTER1 ADAPTER2]]
#
# LIBRARY is `fragments` if left out. With `contacts` (Hi-C and its relatives) the two reads of a pair are aligned on their own, because they come from
# places that can be far apart. The CRAM then keeps the order of the reads, without duplicate marks and without an index.
#
# ADAPTER1 and ADAPTER2 are what read 1 and read 2 run into in short fragments. If left out, or "-", they are found from
# the reads.
#
# LANES is a table with one line per FASTQ file or pair of files, or per BAM or CRAM file:
#   fastq      LANE_ID  READS_1  READS_2 (or - for single-end reads)
#   alignment  LANE_ID  FILE     REFERENCE_OF_THE_FILE (or -)
source "$(dirname "$0")/step.sh" "$4" "$5"
sample=$1 lanes=$2 reference=$3 cram=$6 qc=$7 library=${8:-fragments}
adapter1=${9:--} adapter2=${10:--}
# Its first 12 bases are looked for. The machine can write N further on, and with the whole adapter fasterp then finds nothing;
# reads without an adapter are cut by chance equally rarely, 27 of 100,000. The DNA before it is good, however many N stand
# behind it: 50 is the most fasterp takes.
readarray -t adapters < <(adapter_options "${adapter1:0:12}" "${adapter2:0:12}")
if (( ${#adapters[@]} )); then adapters+=(--n_base_limit 50); fi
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
    trim_adapters "$(dirname "$qc")" "$1" "$(( THREADS < 8 ? THREADS : 8 ))" "${files[@]}" "${adapters[@]}"
}

# Reads of an aligned or unaligned file, pairs interleaved, in their original orientation and with their
# original qualities where the file kept them. Read groups travel along in the comment field.
# Single-end reads are kept; one read of a pair whose mate is missing is not.
restored() { # lane file its_reference
    local options=()
    if [[ $3 != - ]]; then options=(--reference "$3"); fi
    # The names of single reads need not differ, see one_name.
    local number=cat
    if [[ $layouts == single ]] && samtools head -h 0 -n 3 "${options[@]}" "$2" | awk '{ print "@" $1 "\n\n+\n" }' | one_name; then
        number=number_names
    fi
    samtools collate -O -u -@ "$(( THREADS < 8 ? THREADS : 8 ))" "${options[@]}" "$2" "$WORK/collate" \
        | samtools fastq -n -O -T RG -s "$WORK/unpaired.fq" - 2> "$(dirname "$qc")/$1.restore.log" | "$number"
    printf 'reads without a mate, left out: %s\n' "$(( $(wc -l < "$WORK/unpaired.fq") / 4 ))" >> "$(dirname "$qc")/$1.restore.log"
    rm -f "$WORK/unpaired.fq"
}

# How long the reads of one lane are after trimming: the median of the first 25,000, or of the untrimmed ones if none is left.
# It is measured on a small part first, so that the reads themselves go the same way as always.
lane_length() { # line of LANES
    local kind lane file other part=$WORK/part.fq files=()
    IFS=$'\t' read -r kind lane file other <<< "$1"
    bases() { awk 'NR % 4 == 2 { print length($1) }'; }
    median() { sort -n | awk '{ n[NR] = $1 } END { print NR ? n[int((NR + 1) / 2)] : 0 }'; }
    if [[ $kind == alignment ]]; then
        if [[ $other != - ]]; then files=(--reference "$other"); fi
        samtools head -h 0 -n 25000 "${files[@]}" "$file" | awk -F'\t' '$10 != "*" { print length($10) }' | median
        return
    fi
    (set +o pipefail; zcat -f "$file" 2> /dev/null | head -n 100000 > "$part")
    files=(-i "$part")
    if [[ $other != - ]]; then
        (set +o pipefail; zcat -f "$other" 2> /dev/null | head -n 100000 > "$part.2")
        files+=(-I "$part.2")
    fi
    mkdir -p "$WORK/part"
    local trimmed
    trimmed=$(trim_adapters "$WORK/part" "$lane" 2 "${files[@]}" "${adapters[@]}" 2> /dev/null | bases | median) || trimmed=0
    if (( trimmed )); then echo "$trimmed"; else bases < "$part" | median; fi
}

# bwa-mem3 reports nothing with a score below 30, that is no read under 30 bases, and none of 36 with two wrong bases. Reads
# of less than 40 bases get a lower limit: two wrong bases (each costs 5), but never less than 20 bases that fit, because
# less fits somewhere in a large genome by chance. The seed is shorter too: with 19 bases, places that fit almost as well are
# overlooked, and the mapping quality is then too good. Not under 22 bases: nearly every such read has places that fit almost
# as well, and too few would be left. How this was measured: pipelines/chromatin/README.md.
length=$(while IFS= read -r line; do lane_length "$line" < /dev/null; done < "$lanes" | sort -n | sed -n 1p)
short_reads=()
if (( length < 40 )) && [[ $library != contacts ]]; then
    short_reads=(-k "$(( length < 22 ? 19 : 12 ))" -T "$(( length > 30 ? length - 10 : 20 ))")
    echo "$sample: short reads, $length bases after trimming; bwa-mem3 with ${short_reads[*]}"
fi

# With -p, neighbours of the same name are aligned as a pair and all other reads as single-end reads.
align() { # further options for bwa-mem3; reads on standard input
    if [[ $library == contacts ]]; then set -- --hic "$@"; fi  # no pairing, no search near the mate
    bwa-mem3 mem --bam=0 -t "$THREADS" -K 100000000 -Y -p "${short_reads[@]}" "$@" "$reference" - 2> "$qc.bwa-mem3.log"
}

finish() {
    if [[ $library == contacts ]]; then
        samtools view -C -T "$reference" -@ "$(( THREADS < 8 ? THREADS : 8 ))" -o "$cram" -
        return
    fi
    dupblaster "${DUPBLASTER_OPTIONS[@]}" --metrics-prefix "$qc" --sample "$sample" --tmp-dir "$WORK" -o - 2> "$qc.dupblaster.log" \
        | mako "${SORT_OPTIONS[@]}" -i /dev/stdin -o /dev/stdout --order coordinate --compression-level 0 \
            --memory-per-thread false --max-memory "$(( MEMORY_GB / 5 + 1 ))G" \
            --threads "$(( THREADS < 16 ? THREADS : 16 ))" --tmp-dir "$WORK" 2> "$qc.mako.log" \
        | samtools view -C -T "$reference" -@ "$(( THREADS < 8 ? THREADS : 8 ))" \
            --write-index -o "$cram##idx##$cram.crai" -
}

percent() { echo "$(( $2 ? 100 * $1 / $2 : 0 )) %"; } # PART ALL

# Says so if most reads were lost: too short, thrown away for other reasons, or not aligned.
warn_of_losses() {
    local name lane file all=0 aligned total
    declare -A reads=([passed_filter]=0 [too_short]=0 [adapter_dimer]=0 [too_many_N]=0 [low_quality]=0)
    while IFS=$'\t' read -r name lane _; do
        file=$(dirname "$qc")/$lane.fastp.json
        if [[ $name != fastq ]]; then continue; fi
        for name in "${!reads[@]}"; do
            total=$(grep -o "\"${name}_reads\":[0-9]*" "$file" | sed -n '1s/.*://p')
            reads[$name]=$(( reads[$name] + ${total:-0} )) all=$(( all + ${total:-0} ))
        done
    done < "$lanes"
    if (( 2 * reads[passed_filter] < all )); then
        local advice="Look at the reads: if a linker or adapter stands behind the DNA, name it in \`adapter1\`."
        if (( 2 * reads[low_quality] > all - reads[passed_filter] )); then
            advice="Most of them have low base qualities, as in many files from before 2010. An adapter is not the reason. Take another library or control if there is one."
        fi
        echo "WARNING: $sample: only $(percent "${reads[passed_filter]}" "$all") of the reads are left after trimming." \
            "Thrown away: $(percent $(( reads[too_short] + reads[adapter_dimer] )) "$all") shorter than 15 bases without their adapter," \
            "$(percent "${reads[too_many_N]}" "$all") with too many N, $(percent "${reads[low_quality]}" "$all") of low quality." \
            "$advice"
        return
    fi
    if [[ $library == contacts ]]; then return; fi
    read -r aligned total < <(awk -F'\t' '
        NR == 1 { for (i = 1; i <= NF; i++) column[$i] = i; next }
        { print $column["mapped_pairs"] + $column["mapped_orphans"], $column["total_templates"] }' "$qc.duplicate-metrics.tsv")
    if (( 2 * aligned < total )); then
        echo "WARNING: $sample: only $(percent "$aligned" "$total") of the reads align. They are $length bases long." \
            "Look at the reads: are they of this species, and does a linker or adapter stand behind the DNA (\`adapter1\`)?"
    fi
}

if [[ $(wc -l < "$lanes") -eq 1 && $(cut -f1 "$lanes") == fastq ]]; then
    IFS=$'\t' read -r _ lane first second < "$lanes"
    trimmed "$lane" "$first" "$second" | align -R "$(read_group "$lane" | sed 's/\t/\\t/g')" | finish
    warn_of_losses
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
warn_of_losses
