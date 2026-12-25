#!/usr/bin/env bash
# Reads per base of every chromosome, for the numbers of X, Y and mitochondria, and reads per sequence for the report.
#   read_density.sh CRAM REFERENCE_DIR MITO THREADS DENSITY_TSV IDXSTATS_TSV
#
# Of a chromosome, the median over windows of 10 kb counts. A few repeats can hold millions of reads that belong
# elsewhere: on Y of a man with 45x, one million bases had 2 million reads instead of 100,000.
set -euo pipefail
cram=$1 reference=$2 mito=$3 threads=$4 density=$5 idxstats=$6
export LC_ALL=C

samtools idxstats -@ "$(( threads - 1 ))" --input-fmt-option "reference=$reference/ref.fa" "$cram" > "$idxstats"
# About 50 million reads are enough. All of them would take many minutes at 30x.
share=$(awk -F'\t' '{ n += $3 } END { print (n > 5e7 ? 5e7 / n : 1) }' "$idxstats")
sample=()
[[ $share == 1 ]] || sample=(--subsample "$share" --subsample-seed 1)

# 2308: no unmapped, secondary or supplementary reads. required_fields=15: name, flag, sequence and position alone.
samtools view -@ "$(( threads - 1 ))" -T "$reference/ref.fa" --input-fmt-option required_fields=15 -F 2308 "${sample[@]}" "$cram" \
    | awk -F'\t' -v OFS='\t' -v share="$share" '
        { window[$3 OFS int(($4 - 1) / 10000)]++ }
        END { for (key in window) print key, window[key] / share }' \
    | sort -k1,1 -k3,3gr \
    | awk -F'\t' -v OFS='\t' -v mito="$mito" '
        function put(    windows) {
            if (contig == "") return
            seen[contig]
            windows = int(known[contig] / 10000 + 0.5)  # a window without reads counts as 0, unknown sequence does not count
            if (contig == mito || windows < 5) print contig, total / known[contig]
            else print contig, (reads[int((windows + 1) / 2)] + reads[int(windows / 2) + 1]) / 2 / 10000
        }
        NR == FNR { known[$1] = $3; names[++all] = $1; next }
        $1 != contig { put(); split("", reads); contig = $1; found = total = 0 }
        { reads[++found] = $3; total += $3 }
        END {
            put()
            for (i = 1; i <= all; i++)  # no reads at all, for example Y of a woman
                if (!(names[i] in seen) && known[names[i]] > 0) print names[i], 0
        }' "$reference/contigs.tsv" - > "$density"
