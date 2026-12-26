#!/usr/bin/env bash
# Alignments of one sample to the DNA fragments that all later steps use, and counts of what was left out.
#   fragments.sh CRAM REFERENCE_DIR MITO_CONTIG ASSAY MIN_MAPQ THREADS TMP BED_GZ COUNTS
#
# BED_GZ has one line per different fragment: contig, start, end, name (.), copies, strand.
#   pairs         the fragment from end to end, strand "."
#   single reads  the read itself, with its strand
#   copies        how many times it was sequenced, that is 1 plus its PCR duplicates
# MIN_MAPQ is meant for reads of 30 bases or more. Shorter ones cannot reach it, because the mapping quality grows with the
# difference in score to the second best place: from 21 bases on 10 is enough, below that one best place, that is 1.
#
# Left out: mitochondria, low mapping quality, improper pairs, secondary and supplementary alignments, reads
# that failed the machine's own check, and everything that touches the blacklist.
#
# ATAC-seq and CUT&Tag cut with the transposase Tn5, which copies the 9 bases it lands on to both sides.
# Moving each end 4 bases inwards puts it on the middle base, the same one for the fragments on both sides.
# The fragments of STARR-seq were sheared and cloned as they are, so nothing is moved there either.
# DNase I cuts between two bases and copies nothing, so the ends of DNase-seq stay where the reads begin.
source "$(dirname "$0")/step.sh" "$6" "$7"
cram=$1 reference=$2 mito=$3 assay=$4 min_mapq=$5 bed=$8 counts=$9
export LC_ALL=C
helpers=$(( THREADS < 8 ? THREADS : 8 ))
tn5=0
if [[ $assay == atac || $assay == cuttag ]]; then tn5=4; fi

reads() { # without bases and qualities, which CRAM then does not have to decode
    samtools view -@ "$helpers" -T "$reference/ref.fa" --input-fmt-option required_fields=511 "$@" "$cram"
}
by_position() { sort -t $'\t' -S "$(( MEMORY_GB / 4 + 1 ))G" --parallel="$helpers" -T "$WORK" "$@"; }

flag=$(set +o pipefail; reads -F 0x900 2> /dev/null | head -1 | cut -f2)
paired=$(( ${flag:-0} & 1 ))
start_order=(-k1,1 -k2,2n -k3,3n)
if (( paired )); then
    same_place=("${start_order[@]}")
else
    same_place=(-k1,1 -k5,5n -k4,4)  # single reads are copies if they start at the same base of the same strand
fi

# Blacklist, sorted and without overlaps.
by_position -k1,1 -k2,2n "$reference/blacklist.bed" | awk -F'\t' -v OFS='\t' '
    $1 == contig && $2 <= end { if ($3 > end) end = $3; next }
    contig != "" { print contig, start, end }
    { contig = $1; start = $2; end = $3 + 0 }
    END { if (contig != "") print contig, start, end }' > "$WORK/blacklist.bed"

# Fragments: contig, start, end, strand, first base of a single read, marked as duplicate
reads -F 0x900 | awk -F'\t' -v OFS='\t' -v paired="$paired" -v mito="$mito" -v min_mapq="$min_mapq" -v tn5="$tn5" -v counts="$counts" \
    -v chromosomes="$reference/nuclear.bed" '
    BEGIN { while ((getline line < chromosomes) > 0) { split(line, bed, "\t"); chromosome[bed[1]] } }
    function has(flag) { return int($2 / flag) % 2 }
    function reference_length(cigar,    n, length_) {
        while (match(cigar, /^[0-9]+/)) {
            n = substr(cigar, 1, RLENGTH) + 0
            if (index("MDN=X", substr(cigar, RLENGTH + 1, 1))) length_ += n
            cigar = substr(cigar, RLENGTH + 2)
        }
        return length_
    }
    function read_length(cigar,    n, length_) {
        while (match(cigar, /^[0-9]+/)) {
            n = substr(cigar, 1, RLENGTH) + 0
            if (index("MIS=X", substr(cigar, RLENGTH + 1, 1))) length_ += n
            cigar = substr(cigar, RLENGTH + 2)
        }
        return length_
    }
    function limit(bases,    short) {
        short = bases < 21 ? 1 : 10
        return bases < 30 && short < min_mapq ? short : min_mapq
    }
    function sure() { return $5 >= min_mapq || $5 >= limit(read_length($6)) }
    { total++ }
    has(1) != paired { other_kind++; next }
    has(4) || has(512) { next }
    { mapped++ }
    $3 == mito { mitochondrial++; next }
    !($3 in chromosome) { decoy++; next }  # such as a virus: only there to catch its reads
    { nuclear++; duplicates += has(1024) }
    !paired {
        if (!sure()) { low_mapq++; next }
        length_ = reference_length($6); bases += length_; used++; by_limit[limit(length_)]++
        start = $4 - 1; end = start + length_
        if (has(16)) { end -= tn5; print $3, start, end, "-", end - 1, has(1024) }
        else { start += tn5; print $3, start, end, "+", start, has(1024) }
        next
    }
    !has(2) { improper++; next }
    {   # the outer end of this read; -1 if the read is not good enough
        length_ = reference_length($6)
        here = !sure() ? -1 : has(16) ? $4 - 1 + length_ : $4 - 1
        if (!($1 in waiting)) { waiting[$1] = here; next }
        mate = waiting[$1]; delete waiting[$1]
        if (here < 0 || mate < 0) { low_mapq += 2; next }
        bases += length_; used++; by_limit[limit(length_)]++
        start = (has(16) ? mate : here) + tn5
        end = (has(16) ? here : mate) - tn5
        if (start < end) print $3, start, end, ".", 0, has(1024); else improper += 2
    }
    END {
        print "paired", paired > counts
        print "reads", total + 0 > counts
        print "mapped", mapped + 0 > counts
        print "mitochondrial", mitochondrial + 0 > counts
        print "decoy", decoy + 0 > counts
        print "nuclear", nuclear + 0 > counts
        print "nuclear_duplicates", duplicates + 0 > counts
        print "nuclear_low_mapq", low_mapq + 0 > counts
        print "nuclear_improper_pair", improper + 0 > counts
        print "paired_and_single_reads_mixed", other_kind + 0 > counts
        print "read_length", used ? int(bases / used + 0.5) : 0 > counts
        lowest = min_mapq  # that at least 1 % of the reads needed
        for (some in by_limit) if (some + 0 < lowest && by_limit[some] >= used / 100) lowest = some + 0
        print "mapping_quality_limit", lowest > counts
    }' \
    | by_position "${same_place[@]}" \
    | awk -F'\t' -v OFS='\t' -v paired="$paired" '
        function put() { if (kept) print contig, start, end, ".", copies, strand }
        { place = $1 FS (paired ? $2 FS $3 : $5 FS $4) }
        place != last { put(); last = place; copies = kept = 0 }
        { copies++ }
        !$6 && !kept { kept = 1; contig = $1; start = $2; end = $3; strand = $4 }
        END { put() }' \
    | if (( paired )); then cat; else by_position "${start_order[@]}"; fi \
    | awk -F'\t' -v OFS='\t' -v list="$WORK/blacklist.bed" -v counts="$WORK/kept" '
        BEGIN {
            while ((getline line < list) > 0) {
                split(line, region, "\t")
                n = ++regions[region[1]]; from[region[1], n] = region[2]; to[region[1], n] = region[3]
            }
        }
        $1 != contig { contig = $1; n = 1 }
        { while (n <= regions[contig] && to[contig, n] <= $2 + 0) n++ }
        n <= regions[contig] && from[contig, n] < $3 + 0 { blacklisted++; next }
        { kept++; print }
        END { print "blacklisted_fragments", blacklisted + 0 > counts; print "fragments", kept + 0 > counts }' \
    | bgzip -@ "$helpers" > "$bed"
tabix -f -p bed "$bed"

# Bases of the genome that reads can come from: known, on a chromosome, not in the blacklist.
excluded=$(awk '{ n += $3 - $2 } END { print n + 0 }' "$WORK/blacklist.bed")
known=$(awk 'NR == FNR { chromosome[$1]; next } $1 in chromosome { n += $3 } END { printf "%.0f", n }' \
    "$reference/nuclear.bed" "$reference/contigs.tsv")
{ cat "$WORK/kept"; printf 'effective_genome_size\t%s\n' "$(( known - excluded ))"; } >> "$counts"
mixed=$(awk '$1 == "paired_and_single_reads_mixed" { print $2 }' "$counts")
if (( mixed )); then echo "WARNING: paired and single-end reads are mixed; $mixed reads of the kind that does not come first were left out"; fi
cat "$counts"
