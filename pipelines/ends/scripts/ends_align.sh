#!/usr/bin/env bash
# Align the reads of one 5' end library: rna_align.sh with the settings of the assay.
#   ends_align.sh ASSAY TRIM1 TRIM2 UMI ADAPTER1 ADAPTER2, then all arguments of rna_align.sh
set -euo pipefail
assay=$1 trim1=$2 trim2=$3 umi=$4 adapter1=$5 adapter2=$6
shift 6

# RAMPAGE: read 1 begins with a barcode of 6 bases and the GGG of the primer at which reverse transcription switches the
# template, read 2 with a random primer of 15 bases (https://www.encodeproject.org/documents/28a9fcd3-1a6a-4c88-9e30-bd4e43afce42/).
# ENCODE cuts 6 and 15 and lets the aligner leave out the GGG; here the first base of the read is the start.
if [[ $trim1 == auto ]]; then if [[ $assay == rampage ]]; then trim1=9; else trim1=0; fi; fi
if [[ $trim2 == auto ]]; then if [[ $assay == rampage ]]; then trim2=15; else trim2=0; fi; fi
for number in "$trim1" "$trim2"; do
    [[ $number =~ ^[0-9]+$ ]] || { echo "trim1 and trim2 must be a number of bases, not $number" >&2; exit 1; }
done
cut=() trim=() random1=0 random2=0
while IFS=$'\t' read -r _ lane _; do rm -f "$(dirname "$8")/$lane.filter.tsv"; done < "$2" # of an earlier run
if [[ $umi != - ]]; then export MATE_TAGS=yes; fi # count_ends.py compares the ends of fragments
# Always both: fasterp cuts read 2 like read 1 if nothing is said about it.
if (( trim1 + trim2 )); then cut+=(--trim_front1 "$trim1" --trim_front2 "$trim2"); fi
if [[ $umi != - && $umi != name ]]; then # it goes to the name of the read
    [[ $umi =~ ^(read1|read2|both)-([1-9][0-9]*)$ ]] \
        || { echo "umi must look like read1-6 or both-6, or be name, not $umi" >&2; exit 1; }
    place=${BASH_REMATCH[1]} size=${BASH_REMATCH[2]}
    # For both reads the name gets the two parts with "_" between them. Of single reads fasterp would take one part only
    # and say nothing.
    if [[ $place != read1 ]]; then export NEEDS_PAIRS="umi $umi" random2=$size; fi
    if [[ $place != read2 ]]; then random1=$size; fi
    # In a short fragment each read runs into the random bases of the other one, which are not an adapter.
    export PAIR_FILTER=pair_ends.py
    cut+=(--umi --umi_loc "${place/both/per_read}" --umi_len "$size")
fi
if [[ $assay == eclip* ]]; then
    # The adapters of the protocol. As in ENCODE's pipeline at least 18 bases must be left. Read 1 of a short fragment
    # runs into the random barcode before its adapter, which only the comparison of both reads shows.
    export PAIR_FILTER=pair_ends.py PAIR_LINKERS=eclip
    if [[ $adapter1 == - ]]; then
        adapter1=AGATCGGAAGAGCACACGTCTGAACTCCAGTCAC
        export SINGLE_FILTER=sample_barcode.py # between a single read and its adapter there can be a barcode of the sample
    fi
    if [[ $adapter2 == - ]]; then adapter2=AGATCGGAAGAGCGTCGTGTAG; fi
    trim+=(--length_required 18 --overlap_len_require 18)
fi
# For pair_ends.py: what the reads of a pair without RNA begin with. The trim behind the random bases would move this place.
if (( trim1 + trim2 == 0 )); then export EMPTY_PAIR="$adapter1 $random1 $adapter2 $random2"; fi
if [[ $adapter1 != - ]]; then trim+=(--adapter_sequence "$adapter1"); fi
if [[ $adapter2 != - ]]; then trim+=(--adapter_sequence_r2 "$adapter2"); fi

# At least 5 bases on both sides of a known junction. With 1, as in `rna`, a read that starts one or two bases before
# an exon is put at the end of the exon before it, far away, whenever those bases fit there as well.
align=(--alignSJDBoverhangMin 5)
if [[ $assay == procap ]]; then # RNA that is still being made has few splices: ENCODE's limits
    align+=(--alignIntronMax 1000 --alignMatesGapMax 1000 --outFilterMismatchNmax 1)
elif [[ $assay == eclip* ]]; then # as ENCODE: whole reads, so that the first base is never left out
    align+=(--alignEndsType EndToEnd --alignSJoverhangMin 8 --outFilterIntronMotifs RemoveNoncanonicalUnannotated)
else # ENCODE's limits for RAMPAGE and CAGE
    align+=(--alignSJoverhangMin 8 --outFilterMismatchNoverReadLmax 0.04)
    align+=(--outFilterIntronMotifs RemoveNoncanonicalUnannotated)
fi
# The start of a read can be good where its end is bad. In RAMPAGE and eCLIP these reads were seen to help
# (docs/VALIDATION.md).
low=${MAX_LOW_QUALITY:-auto}
if [[ $low == auto ]]; then if [[ $assay == rampage || $assay == eclip* ]]; then low=100; else low=40; fi; fi
[[ $low =~ ^[0-9]+$ ]] && (( low <= 100 )) || { echo "max_low_quality must be auto or a percent from 0 to 100, not $low" >&2; exit 1; }
trim+=(--unqualified_percent_limit "$low")
export CUT_OPTIONS=${cut[*]} TRIM_OPTIONS=${trim[*]} ALIGN_OPTIONS=${align[*]}
echo "$assay: cut ${CUT_OPTIONS:-nothing}; trim $TRIM_OPTIONS; rustar-aligner $ALIGN_OPTIONS"

# Look at the first reads of each file, as they are, for a linker that nobody told us of.
first_reads() { # 1 or 2, the read of the pair; then kind, file, second file or reference
    local options=() flags=(-F 0x980) fastq=$3
    if [[ $2 == fastq ]]; then
        if [[ $1 == 2 ]]; then fastq=$4; fi
        if [[ $fastq != - ]]; then { zcat -f "$fastq" 2> /dev/null || true; } | head -n 800000; fi
        return
    fi
    if [[ $4 != - ]]; then options=(--reference "$4"); fi
    if [[ $1 == 2 ]]; then flags=(-f 0x80 -F 0x900); fi
    samtools head -n 400000 "${options[@]}" "$3" | samtools fastq -n "${flags[@]}" - 2> /dev/null
}
if [[ $assay == cage || $assay == rampage ]]; then cap=yes; else cap=no; fi
checks=$(dirname "$8")
while IFS=$'\t' read -r kind lane file other; do
    first_reads 1 "$kind" "$file" "$other" | python3 "$(dirname "$0")/start_bases.py" \
        "trim1=$trim1" "$(( random1 + trim1 ))" "$cap" "$random1" "$checks/$lane.start1.tsv" "$adapter1"
    first_reads 2 "$kind" "$file" "$other" | python3 "$(dirname "$0")/start_bases.py" \
        "trim2=$trim2" "$(( random2 + trim2 ))" no "$random2" "$checks/$lane.start2.tsv" "$adapter2"
done < "$2"
exec bash "$(dirname "$0")/rna_align.sh" "$@"
