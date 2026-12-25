#!/usr/bin/env bash
# How many reads cover each base, as raw counts: one track per strand of the RNA, and separately for reads with
# one place in the genome and with several.
#   rna_coverage.sh SAMPLE CRAM REFERENCE_DIR LIBRARY_JSON THREADS TMP DEPTH_GZ TRACKS
#
# LIBRARY_JSON is salmon's lib_format_counts.json, which says how the library is stranded.
# DEPTH_GZ gets the lines of a bedGraph behind the name of their track. TRACKS describes the tracks.
#
# Every alignment counts one on each base it is aligned to: not in introns and deletions, both mates where they
# overlap, duplicates too, and a read with several places at each of them.
source "$(dirname "$0")/step.sh" "$5" "$6"
sample=$1 cram=$2 reference=$3 library=$4 depth=$7 tracks=$8
export LC_ALL=C

# In a forward library read 1 has the direction of the RNA and read 2 the opposite one, in a reverse library the
# other way round. A single read counts as read 1.
declare -A strands
case $(sed -n 's/.*"expected_format": *"\([A-Z]*\)".*/\1/p' "$library") in
    *SF) strandedness=forward strands=([plus]='!flag.reverse == !flag.read2' [minus]='!flag.reverse != !flag.read2') ;;
    *SR) strandedness=reverse strands=([plus]='!flag.reverse != !flag.read2' [minus]='!flag.reverse == !flag.read2') ;;
    *) strandedness=unstranded strands=([both]='1') ;;
esac
# How a read with several places counts, in words for the table.
declare -A several=([unique]='left out' [multi]='each place counts 1; reads with one place are left out')
declare -A places=([unique]='[NH] == 1' [multi]='[NH] > 1')
echo "$sample: $strandedness library"

# Without unmapped reads, reads that failed the machine's own check, and supplementary alignments.
one_track() { # name filter
    samtools view -u -T "$reference/ref.fa" -F 0xA04 -e "$2" "$cram" \
        | samtools depth -g SECONDARY,DUP - \
        | awk -F'\t' -v OFS='\t' '
            function put() { if (count) print contig, start - 1, end, count }
            $1 == contig && $2 == end + 1 && $3 == count { end = $2; next }
            { put(); contig = $1; start = end = $2; count = $3 }
            END { put() }' \
        | chromosomes_only "$reference" \
        | sort -s -t $'\t' -k1,1 -S "$(( MEMORY_GB / 8 + 1 ))G" -T "$WORK" \
        | awk -v OFS='\t' -v name="$1" '{ print name, $0 }' | gzip -1 > "$WORK/$1.gz"
}

cat "$reference/nuclear.bed" "$reference/mito.bed" > "$WORK/chromosomes.bed"
size=$(samtools view -c -F 0xB04 -M -L "$WORK/chromosomes.bed" -@ "$THREADS" -T "$reference/ref.fa" "$cram")

running=() names=()
printf 'sample\tfile\tcounted\tstrand\tplaces\tseveral_places\tduplicates\tlibrary_size\tassay\tstrandedness\n' > "$WORK/tracks.tsv"
for place in unique multi; do
    for strand in plus minus both; do
        [[ -n ${strands[$strand]:-} ]] || continue
        name=$sample.$place.$strand.bw
        one_track "$name" "${places[$place]} && (${strands[$strand]})" &
        running+=($!) names+=("$WORK/$name.gz")
        printf '%s\t%s\treads\t%s\t%s\t%s\teach copy counts 1\t%s\trna\t%s\n' "$sample" "$name" "$strand" "$place" "${several[$place]}" "$size" "$strandedness" \
            >> "$WORK/tracks.tsv"
    done
done
for process in "${running[@]}"; do wait "$process"; done
cat "${names[@]}" > "$depth"
cp "$WORK/tracks.tsv" "$tracks"
cat "$tracks"
