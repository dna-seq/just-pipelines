#!/usr/bin/env bash
# Align the reads of one 5' end library: rna_align.sh with the settings of the assay.
#   ends_align.sh ASSAY TRIM1 TRIM2 UMI ADAPTER1 ADAPTER2, then all arguments of rna_align.sh
set -euo pipefail
assay=$1 trim1=$2 trim2=$3 umi=$4 adapter1=$5 adapter2=$6
shift 6

# ENCODE cuts these bases from RAMPAGE reads: a barcode and the end of the adapter from read 1, the random primer
# from read 2.
if [[ $trim1 == auto ]]; then if [[ $assay == rampage ]]; then trim1=6; else trim1=0; fi; fi
if [[ $trim2 == auto ]]; then if [[ $assay == rampage ]]; then trim2=15; else trim2=0; fi; fi
for number in "$trim1" "$trim2"; do
    [[ $number =~ ^[0-9]+$ ]] || { echo "trim1 and trim2 must be a number of bases, not $number" >&2; exit 1; }
done
cut=() trim=()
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
    if [[ $place != read1 ]]; then export NEEDS_PAIRS="umi $umi"; fi
    # In a short fragment each read runs into the random bases of the other one, which are not an adapter.
    export PAIR_FILTER=pair_ends.py
    cut+=(--umi --umi_loc "${place/both/per_read}" --umi_len "$size")
fi
if [[ $assay == eclip* ]]; then
    # The adapters of the protocol. As in ENCODE's pipeline at least 18 bases must be left. Read 1 of a short fragment
    # runs into the random barcode before its adapter, which only the comparison of both reads shows.
    export PAIR_FILTER=pair_ends.py
    if [[ $adapter1 == - ]]; then
        adapter1=AGATCGGAAGAGCACACGTCTGAACTCCAGTCAC
        export SINGLE_FILTER=sample_barcode.py # between a single read and its adapter there can be a barcode of the sample
    fi
    if [[ $adapter2 == - ]]; then adapter2=AGATCGGAAGAGCGTCGTGTAG; fi
    trim+=(--length_required 18 --overlap_len_require 18)
fi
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
export CUT_OPTIONS=${cut[*]} TRIM_OPTIONS=${trim[*]} ALIGN_OPTIONS=${align[*]}
echo "$assay: cut ${CUT_OPTIONS:-nothing}; adapters ${TRIM_OPTIONS:-found from the reads}; rustar-aligner $ALIGN_OPTIONS"
exec bash "$(dirname "$0")/rna_align.sh" "$@"
