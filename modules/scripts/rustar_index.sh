#!/usr/bin/env bash
# Index of rustar-aligner (STAR in Rust) with the genes of the annotation.
#   rustar_index.sh REFERENCE CONTIGS GENES THREADS TMP INDEX_DIR
#
# CONTIGS has the name and length of every sequence. Two settings of STAR depend on them (its manual, 2.2.5).
source "$(dirname "$0")/step.sh" "$4" "$5"
reference=$1 contigs=$2 genes=$3 index=$6

read -r bases prefix bin < <(awk '
    { bases += $2; number++ }
    END { prefix = int(log(bases) / log(2) / 2 - 1); if (prefix > 14) prefix = 14
          mean = bases / number; if (mean < 100) mean = 100
          bin = int(log(mean) / log(2)); if (bin > 18) bin = 18
          printf "%.0f %d %d\n", bases, prefix, bin }' "$contigs")

# The index takes about 10 bytes per base and is held in memory while aligning: 30 GB for human, by the
# measurements of its authors. With less memory, only every second position is stored: about 19 GB (calculated).
sparse=1
if (( bases * 10 / 1000000000 + 4 > MEMORY_GB )); then
    sparse=2
    echo "little memory: building the smaller and slower kind of index"
fi

rm -rf "$index"
rustar-aligner --runMode genomeGenerate --runThreadN "$THREADS" --genomeDir "$index" \
    --genomeFastaFiles "$reference" --sjdbGTFfile "$genes" --sjdbOverhang 100 \
    --genomeSAindexNbases "$prefix" --genomeChrBinNbits "$bin" --genomeSAsparseD "$sparse" \
    --outFileNamePrefix "$WORK/"
