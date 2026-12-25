#!/usr/bin/env bash
# Share of modified cytosines at every CpG, over all reads and for each haplotype (bedMethyl files).
#   modified_bases.sh CRAM REFERENCE_DIR THREADS TMP OUTPUT_PREFIX SUMMARY_TSV
# Reads without the tags MM and ML, for example from FASTQ files, give empty files.
source "$(dirname "$0")/step.sh" "$3" "$4"
cram=$1 reference=$2 output=$5 summary=$6
declare -A names=([combined]=all [hp1]=haplotype1 [hp2]=haplotype2)

tagged=$(set +o pipefail; samtools view -T "$reference/ref.fa" -F 0x904 "$cram" 2> /dev/null | head -20000 | grep -c $'\tM[Mm]:Z:' || true)
echo "$tagged of the first 20000 reads carry modified bases"
mkdir "$WORK/bed"
if (( tagged )); then
    modkit pileup "$cram" "$WORK/bed" --reference "$reference/ref.fa" --cpg --modified-bases 5mC 5hmC --combine-strands --phased \
        --threads "$THREADS"
else
    touch "$WORK"/bed/{combined,hp1,hp2}.bedmethyl
fi
for name in "${!names[@]}"; do
    chromosomes_only "$reference" "$WORK/bed/$name.bedmethyl" | bgzip -@ "$THREADS" > "$output.${names[$name]}.bed.gz"
    tabix -f -p bed "$output.${names[$name]}.bed.gz"
done
awk -F'\t' -v OFS='\t' -v OFMT=%.0f '
    { valid[$4] += $10; modified[$4] += $12 }
    END { print "modification", "modified", "valid"
          print "5mC", modified["m"] + 0, valid["m"] + 0
          print "5hmC", modified["h"] + 0, valid["h"] + 0 }' <(chromosomes_only "$reference" "$WORK/bed/combined.bedmethyl") > "$summary"
cat "$summary"
