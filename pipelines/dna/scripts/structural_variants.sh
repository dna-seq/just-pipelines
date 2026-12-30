#!/usr/bin/env bash
# Structural variants with dysgu. It learns the normal distance of the two reads of a pair and looks for pairs that differ,
# so nothing is called from single reads. The table for the report says so.
#   structural_variants.sh SAMPLE CRAM REFERENCE_DIR THREADS TMP VCF REPORT_JSON
source "$(dirname "$0")/step.sh" "$4" "$5"
sample=$1 cram=$2 reference=$3 vcf=$6 report=$7
rm -f "$vcf" "$vcf.tbi"  # of an earlier run with other reads

# All reads are counted: a file can hold both kinds.
counts=$(samtools flagstat -@ "$THREADS" -O tsv "$cram" \
    | awk -F'\t' '$3 == "paired in sequencing" { p = $1 } $3 == "primary" { n = $1 } END { print p + 0, n + 0 }')
read -r pairs all <<< "$counts"
if (( ! all )); then echo "$sample: $cram holds no reads" >&2; exit 1; fi
share=$(awk -v p="$pairs" -v n="$all" 'BEGIN { printf "%.1f", 100 * p / n }')
echo "$sample: $pairs of $all reads belong to pairs ($share %)"

if (( pairs )); then
    awk -F'\t' -v OFS='\t' 'NR == FNR { nuclear[$1]; next } !($1 in nuclear) { print $1, 0, $2 }' \
        "$reference/nuclear.bed" "$reference/contigs.tsv" > "$WORK/exclude.bed"
    dysgu run -p "$THREADS" --clean --exclude "$WORK/exclude.bed" -o "$WORK/sv.vcf" "$reference/ref.fa" "$WORK/dysgu" "$cram"
    # After an error in reading, dysgu can end with code 0.
    if [[ ! -s $WORK/sv.vcf ]]; then echo "$sample: dysgu stopped without a result, see above. Try again, on another computer if you can." >&2; exit 1; fi
    bcftools sort -T "$WORK/sort" -Oz -o "$vcf" --write-index=tbi "$WORK/sv.vcf"
    state="called from pairs"
    # Pairs joined by chance give translocations with hardly any reads behind them; library_warnings.py judges the number.
    weak=$(bcftools view -H -i 'FILTER="PASS" && INFO/SVTYPE="TRA" && INFO/SU<=5' "$vcf" | wc -l)
    echo "$sample: $weak translocations pass with at most 5 reads or pairs behind them"
else
    echo "$sample: NO structural variants are called: the sample has single reads, and pairs are needed"
    state="not called: single reads, pairs are needed"
    weak=0
fi
cat > "$report" << END
{
 "id": "structural_variants",
 "section_name": "Structural variants",
 "description": "They are found from pairs of reads. Samples with single reads have no file of structural variants.",
 "plot_type": "table",
 "pconfig": {"id": "structural_variants_table", "title": "Structural variants"},
 "headers": {"state": {"title": "Structural variants"},
  "pairs": {"title": "Reads in pairs", "suffix": " %", "min": 0, "max": 100},
  "weak": {"title": "Translocations with at most 5 reads", "format": "{:,.0f}"}},
 "data": {"$sample": {"state": "$state", "pairs": $share, "weak": $weak}}
}
END
