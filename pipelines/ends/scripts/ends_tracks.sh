#!/usr/bin/env bash
# How many RNAs start at each base, or were crosslinked there (eCLIP), as raw counts: one track per strand of the RNA, and separately for reads with one
# place in the genome and with several.
#   ends_tracks.sh SAMPLE CRAM REFERENCE_DIR ASSAY START_READ UMI MAX_CLIP RRNA_BED THREADS TMP DEPTH_GZ TRACKS COUNTS
#
# DEPTH_GZ gets the lines of a bedGraph behind the name of their track. TRACKS describes the tracks, for
# rna_bigwig.sh and tracks_table.py. COUNTS has the numbers of reads for the quality table.
source "$(dirname "$0")/step.sh" "$9" "${10}"
sample=$1 cram=$2 reference=$3 assay=$4 start_read=$5 umi=$6 max_clip=$7 rrna=$8
depth=${11} tracks=${12} counts=${13}
export LC_ALL=C

paired=$(( $(samtools head -h 0 -n 1 -T "$reference/ref.fa" "$cram" | cut -f2) & 1 ))
if (( ! paired )); then
    if [[ $start_read == read2 ]]; then echo "$sample has single reads, so there is no read 2" >&2; exit 1; fi
    start_read=read1
elif [[ $start_read == auto ]]; then
    if [[ $assay == procap || $assay == eclip* ]]; then start_read=read2; else start_read=read1; fi
fi
only=()
if (( paired )); then
    if [[ $start_read == read1 ]]; then only=(-f 0x40); else only=(-f 0x80); fi
fi
options=(--max-clip "$max_clip")
# In PRO-cap an enzyme takes the cap off before the adapter is joined to the RNA, so there is no extra G.
# In eCLIP the read begins where reverse transcription stopped, just after the crosslinked base.
counted='5 prime ends' role=- prefix=$sample
case $assay in
    procap) ;;
    eclip) options+=(--crosslink) counted='crosslinks' role=ip prefix=$sample.ip ;;
    eclip_input) options+=(--crosslink) counted='background of the input' role=input prefix=$sample.input ;;
    *) options+=(--cap-g) ;;
esac
duplicates='each copy counts 1'
if [[ $umi != - ]]; then options+=(--umi); duplicates='copies with the same barcode count 1'; fi
# How a read with several places counts, in words for the table.
declare -A several=([unique]='left out' [multi]='each place counts 1; reads with one place are left out')
echo "$sample: $assay, starts from $start_read, ${options[*]}"

# Not the unmapped reads, reads that failed the machine's own check, and supplementary alignments. Duplicates stay.
cat "$reference/nuclear.bed" "$reference/mito.bed" > "$WORK/chromosomes.bed"
alignments() { # further options of samtools view
    samtools view -F 0xA04 "${only[@]}" -M -L "$WORK/chromosomes.bed" -@ "$THREADS" -T "$reference/ref.fa" "$@" "$cram"
}
alignments | python3 "$(dirname "$0")/count_ends.py" "$sample" "$reference/ref.fa" "$WORK" "${options[@]}"

: > "$WORK/depth.gz"
size=$(awk '$1 == "counted" { print $2 }' "$WORK/$sample.counts.tsv")
printf 'sample\tfile\tcounted\tstrand\tplaces\tseveral_places\tduplicates\tlibrary_size\tassay\tstart_read\trole\n' > "$WORK/tracks.tsv"
for place in unique multi; do
    for strand in plus minus; do
        name=$prefix.$place.$strand.bw
        chromosomes_only "$reference" "$WORK/$sample.$place.$strand.bw.tsv" \
            | sort -s -t $'\t' -k1,1 -S "$(( MEMORY_GB / 4 + 1 ))G" -T "$WORK" \
            | awk -v OFS='\t' -v name="$name" '{ print name, $0 }' | gzip -1 >> "$WORK/depth.gz"
        printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
            "$sample" "$name" "$counted" "$strand" "$place" "${several[$place]}" "$duplicates" "$size" "$assay" "$start_read" "$role" >> "$WORK/tracks.tsv"
    done
done

# Each read once, at its best place. Ribosomal genes have many copies, so reads with several places count too.
{
    cat "$WORK/$sample.counts.tsv"
    if [[ -s $rrna ]]; then
        printf 'ribosomal\t%s\n' "$(samtools view -c -F 0xB04 "${only[@]}" -M -L "$rrna" -@ "$THREADS" -T "$reference/ref.fa" "$cram")"
    fi
} > "$counts"
mv "$WORK/depth.gz" "$depth"
cp "$WORK/tracks.tsv" "$tracks"
cat "$tracks" "$counts"
