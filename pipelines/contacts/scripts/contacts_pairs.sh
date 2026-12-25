#!/usr/bin/env bash
# From the alignments of one sample to its different contacts, and counts of what was left out.
#   contacts_pairs.sh CRAM REFERENCE_DIR MITO_CONTIG ENZYME MIN_MAPQ THREADS TMP PAIRS_GZ QC_PREFIX
#
# PAIRS_GZ is a file in the format .pairs of 4DN with one line per contact, sorted by both chromosomes and then both
# positions, and its index of pairix. A position is the first base of the read.
# Left out: pairs with an end that finds no place or several, mitochondria, decoys, duplicates, and with an enzyme
# pairs within one piece of DNA between two of its sites.
#
# QC_PREFIX.library.txt describes the library (with duplicates, before the filter by enzyme) in the format of
# `pairtools stats`, QC_PREFIX.contacts.json the contacts that are kept. QC_PREFIX.left_out.tsv counts the rest.
source "$(dirname "$0")/step.sh" "$6" "$7"
cram=$1 reference=$2 mito=$3 enzyme=$4 min_mapq=$5 pairs=$8 qc=$9
scripts=$(cd "$(dirname "$0")" && pwd)
export LC_ALL=C
helpers=$(( THREADS < 8 ? THREADS : 8 ))
settings=(--quiet --tmpdir "$WORK" --threads "$helpers")
genome=$(sed -n 's/^assembly = "\(.*\)"/\1/p' "$reference/genome.toml" | head -1)

# Chromosomes and unplaced pieces, in the order of the reference, without mitochondria and decoys.
awk -F'\t' -v OFS='\t' 'NR == FNR { chromosome[$1]; next } $1 in chromosome { print $1, $2 }' \
    "$reference/nuclear.bed" "$reference/contigs.tsv" > "$WORK/chromosomes.tsv"

different_fragments() { cat; }
echo 0 > "$WORK/same_fragment"
if [[ $enzyme != - ]]; then
    python3 "$scripts/restriction.py" "$enzyme" "$reference/ref.fa" "$WORK/chromosomes.tsv" "$WORK/sites"
    different_fragments() {
        awk -v sites="$WORK/sites" -v left_out="$WORK/same_fragment" -f "$scripts/same_fragment.awk"
    }
fi

# A read with a junction in it has several places. The outermost one counts, which is the end of the molecule. If that one
# is not sure, the pair is left out; the next piece would only be the other end once more, as a false short contact.
samtools view -u -T "$reference/ref.fa" -@ "$helpers" "$cram" \
    | kira-pairs parse "${settings[@]}" --chroms-path "$WORK/chromosomes.tsv" --assembly "$genome" --min-mapq "$min_mapq" \
        --walks-policy 5any --drop-sam \
    | awk -F'\t' -v mito="$mito" -v chromosomes="$WORK/chromosomes.tsv" -v counts="$WORK/elsewhere" '
        BEGIN { while ((getline line < chromosomes) > 0) { split(line, c, "\t"); known[c[1]] } known["!"] }
        # The header names only what is left; pairs come after it.
        /^#chromsize:/ { split($0, c, /[ \t]+/); if (c[2] in known) print; next }
        /^#samheader: @SQ/ { next }
        /^#/ || ($2 in known && $4 in known) { print; next }
        $2 == mito || $4 == mito { mitochondrial++; next }
        { decoy++ }  # such as a virus: only there to catch its reads
        END { printf "mitochondrial\t%d\ndecoy\t%d\n", mitochondrial, decoy > counts }' \
    | kira-pairs sort "${settings[@]}" --memory "$(( MEMORY_GB / 2 + 1 ))G" \
    | kira-pairs dedup "${settings[@]}" --output-stats "$qc.library.txt" \
    | different_fragments \
    | bgzip -@ "$helpers" > "$pairs"
pairix -f -p pairs "$pairs"
kira-pairs stats "${settings[@]}" --json -o "$qc.contacts.json" "$pairs"
{ cat "$WORK/elsewhere"; printf 'same_fragment\t%s\n' "$(cat "$WORK/same_fragment")"; } | tee "$qc.left_out.tsv"
