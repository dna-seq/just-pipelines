#!/usr/bin/env bash
# Reads per transcript with salmon. It translates the spliced alignments to the transcripts of the
# annotation, so the reads are not aligned a second time.
#   rna_quantify.sh CRAM REFERENCE_DIR STRANDEDNESS THREADS TMP OUTDIR
source "$(dirname "$0")/step.sh" "$4" "$5"
cram=$1 reference=$2 strandedness=$3 outdir=$6

flags=$(samtools head -h 0 -n 1 -T "$reference/ref.fa" "$cram" | cut -f2)
pairs=
if (( flags & 1 )); then pairs=I; fi
case $strandedness in
    auto | -) library=A ;;
    unstranded) library=${pairs}U ;;
    forward) library=${pairs}SF ;;
    reverse) library=${pairs}SR ;;
    *) echo "strandedness $strandedness: use auto, unstranded, forward or reverse" >&2; exit 1 ;;
esac

# salmon writes a large temporary file into its output folder and reads it back. On a slow shared storage this took hours.
samtools collate -O -u -@ "$(( THREADS < 8 ? THREADS : 8 ))" --reference "$reference/ref.fa" "$cram" "$WORK/collate" \
    | salmon quant --alignments /dev/stdin --annotation "$reference/genes.gtf" --genome "$reference/ref.fa" \
        --libType "$library" --threads "$THREADS" --output "$WORK/salmon"
rm -rf "${outdir:?}"
mkdir -p "$(dirname "$outdir")"
cp -r "$WORK/salmon" "$outdir"
