#!/usr/bin/env bash
# Coverage, insert size, GC bias and alignment metrics of one CRAM file, in one pass.
#   wgs_metrics.sh CRAM REFERENCE THREADS TMP QC_PREFIX
source "$(dirname "$0")/step.sh" "$3" "$4"
cram=$1 reference=$2 qc=$5

tools=(wgs alignment basic gcbias) options=()
pairs=$(paired_reads "$cram" "$reference")
if (( pairs )); then
    tools+=(isize)
else
    # riker leaves reads without a mate out of the coverage unless told otherwise: it would be 0.
    echo "single reads: they count for the coverage, and there is no insert size"
    options=(--wgs::include-unpaired-reads)
fi
riker multi --threads "$THREADS" -i "$cram" -r "$reference" -o "$qc" --tools "${tools[@]}" "${options[@]}"
