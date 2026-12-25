#!/usr/bin/env bash
# Count methylated and unmethylated reads at every CpG, both strands together.
#   methylation_calls.sh SAMPLE LIBRARY CRAM REFERENCE_DIR MITO CONTROLS MAX_VARIANT_FRACTION THREADS TMP PREFIX COUNTS
#
# Writes PREFIX.bedmethyl.gz with the 18 columns of modkit, its index, PREFIX.bw with the methylation in percent,
# PREFIX.left_out.tsv.gz with the CpGs that have reads but are left out as variants, and COUNTS with totals for the report. Spike-ins (CONTROLS) and decoys are left out of all of them.
source "$(dirname "$0")/step.sh" "$8" "$9"
sample=$1 library=$2 cram=$(realpath "$3") reference=$4 mito=$5 controls=$6 max_variant=$7
prefix=$(realpath "${10}") counts=$(realpath "${11}")

# MethylDackel cannot be told the reference of a CRAM file. It looks for the path in the file's header, which is
# ref.fa in the current folder.
ln -s "$reference/ref.fa" "$reference/ref.fa.fai" "$WORK/"
cd "$WORK"

# A cytosine that is a T in the sample looks unmethylated. But then the other strand has an A instead of the G,
# which no conversion touches: such CpGs are left out.
# MethylDackel does not name them, so it counts a second time without this rule. The rest is in both results.
half=$(( THREADS > 1 ? THREADS / 2 : 1 ))
MethylDackel extract -@ "$half" --mergeContext -o all ref.fa "$cram" 2> all.log &
everything=$!
MethylDackel extract -@ "$half" --mergeContext --minOppositeDepth 5 --maxVariantFrac "$max_variant" -o calls ref.fa "$cram" \
    2>&1 | tee messages
wait "$everything" || { cat all.log >&2; exit 1; }
variants=$(sed -n 's/^\([0-9]*\) positions were excluded.*variants.*/\1/p' messages)

chromosomes_only "$reference" "$reference/meth/cpgs.tsv" > cpgs.tsv
# MethylDackel counts C as methylated. With TAPS it is the other way round.
chromosomes_only "$reference" calls_CpG.bedGraph | awk -F'\t' -v OFS='\t' -v taps="$([[ $library == taps ]] && echo 1 || echo 0)" -v mito="$mito" -v controls="$controls" \
    -v sample="$sample" -v variants="${variants:-0}" -v counts="$counts" -v percents=percent.bedGraph '
    BEGIN { n = split(controls, names, ","); for (i = 1; i <= n; i++) skip[names[i]] = 1; printf "" > percents }
    FILENAME == ARGV[1] { if (!($1 in skip) && $1 != mito) total += $2; next }
    ($1 in skip) || $5 + $6 == 0 { next }
    { methylated = taps ? $6 : $5; depth = $5 + $6; percent = 100 * methylated / depth
      print $1, $2, $2 + 1, "m", depth, ".", $2, $2 + 1, "255,0,0", depth, sprintf("%.2f", percent), methylated, depth - methylated, 0, 0, 0, 0, 0
      printf "%s\t%d\t%d\t%.2f\n", $1, $2, $3, percent > percents }
    $1 != mito { sites++; reads += depth; all += methylated; if (depth >= 5) five++; if (depth >= 10) ten++ }
    END { print "sample", "cpgs_in_genome", "cpgs_covered", "cpgs_covered_5x", "cpgs_covered_10x", "reads_on_cpgs", "methylated_reads", "positions_left_out_as_variants" > counts
          printf "%s\t%.0f\t%.0f\t%.0f\t%.0f\t%.0f\t%.0f\t%.0f\n", sample, total, sites, five, ten, reads, all, variants > counts }
    ' cpgs.tsv - \
    | bgzip -@ 4 > "$prefix.bedmethyl.gz"
tabix -f -p bed "$prefix.bedmethyl.gz"

# Both files have the same order, so one pass finds the lines that only the first one has.
{ printf 'contig\tstart\tend\treason\treads\tmethylated\tunmethylated\n'
awk -F'\t' -v OFS='\t' '
    function following() { more = (getline line < "calls_CpG.bedGraph") > 0; if (more) split(line, kept, FS) }
    BEGIN { following() }
    /^track/ { next }
    { while (more && line ~ /^track/) following() }
    more && $1 == kept[1] && $2 == kept[2] { following(); next }
    $5 + $6 > 0
    END { if (more) { print "a CpG is only in the shorter result: " line > "/dev/stderr"; exit 1 } }' all_CpG.bedGraph \
    | chromosomes_only "$reference" \
    | awk -F'\t' -v OFS='\t' -v taps="$([[ $library == taps ]] && echo 1 || echo 0)" -v controls="$controls" '
        BEGIN { n = split(controls, names, ","); for (i = 1; i <= n; i++) skip[names[i]] = 1 }
        !($1 in skip) { print $1, $2, $2 + 1, "variant", $5 + $6, taps ? $6 : $5, taps ? $5 : $6 }'
} | bgzip -@ 4 > "$prefix.left_out.tsv.gz"

cut -f1,2 ref.fa.fai > sizes
bigtools bedgraphtobigwig --nthreads "$THREADS" --sorted start percent.bedGraph sizes "$prefix.bw"
