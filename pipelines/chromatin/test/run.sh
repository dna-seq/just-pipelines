#!/usr/bin/env bash
# Run the chromatin pipeline on simulated ATAC-seq, DNase-seq, ChIP-seq, CUT&Tag and STARR-seq samples and compare with the truth.
#   pipelines/chromatin/test/run.sh WORK_DIR [first|inputs] [options for just-pipelines run]
#
# first   fifteen samples from FASTQ files, pairs and single reads
# inputs  some of them again from BAM and CRAM files: alignments that are reused, and reads that are aligned
#         again. Needs a finished `first`.
set -euo pipefail
cd "$(dirname "$0")/../../.."
export PYTHONPATH=tests
mkdir -p "$1"
work=$(cd "$1" && pwd)
stage=${2:-first}
shift $(( $# < 2 ? $# : 2 ))
jp=(uv run --quiet just-pipelines)
data=$work/data
genome=$data/synthetic.toml
tools() { apptainer exec --bind "$work" containers/tools.sif "$@"; }
raw_tracks() { # RUN_DIR: the bigWig files with raw counts as text
    mkdir -p "$1/coverage_test"
    for file in "$1"/results/coverage/*.raw*.bw; do
        apptainer exec --bind "$work" containers/chromatin.sif \
            bigtools bigwigtobedgraph "$file" "$1/coverage_test/$(basename "$file").bedGraph"
    done
}

if [[ $stage == first ]]; then
    uv run --quiet python pipelines/chromatin/test/make_data.py "$data"
    "${jp[@]}" reference "$genome" chromatin --dir "$work/references"
    # A control that is not in the sheet is found before anything runs.
    sed 's/\tinput\t/\tinptu\t/' "$data/first.tsv" > "$data/wrong.tsv"
    if "${jp[@]}" init chromatin "$work/wrong" --samples "$data/wrong.tsv" --genome "$genome" --references "$work/references"; then
        echo "init accepted a control that does not exist"; exit 1
    fi
    # DNase-seq has no control.
    sed 's/\tdnase\t\tcells\t\t/\tdnase\t\tcells\tinput\t/' "$data/first.tsv" > "$data/wrong.tsv"
    if "${jp[@]}" init chromatin "$work/wrong" --samples "$data/wrong.tsv" --genome "$genome" --references "$work/references"; then
        echo "init accepted a control of DNase-seq"; exit 1
    fi
    # ChIP-seq needs its input, unless a setting allows to go without.
    sed 's/\tchip\tTF\tcells\tinput\t/\tchip\tTF\tcells\t\t/' "$data/first.tsv" > "$data/wrong.tsv"
    if "${jp[@]}" init chromatin "$work/wrong" --samples "$data/wrong.tsv" --genome "$genome" --references "$work/references"; then
        echo "init accepted ChIP-seq without its input"; exit 1
    fi
    "${jp[@]}" init chromatin "$work/no_control" --samples "$data/wrong.tsv" --genome "$genome" --references "$work/references" \
        --set allow_no_control=true | tee "$work/no_control.txt"
    grep -q '^WARNING: without `control`.*: tf_1, tf_2$' "$work/no_control.txt"
    # STARR-seq needs the DNA of its library.
    sed 's/\tstarr_input\t/\t\t/' "$data/first.tsv" > "$data/wrong.tsv"
    if "${jp[@]}" init chromatin "$work/wrong" --samples "$data/wrong.tsv" --genome "$genome" --references "$work/references"; then
        echo "init accepted STARR-seq without its input"; exit 1
    fi
    "${jp[@]}" init chromatin "$work/first" --samples "$data/first.tsv" --genome "$genome" --references "$work/references"
    "${jp[@]}" run "$work/first" "$@"
    # The lanes of a control are one sample, and each read still says which lane it comes from.
    for name in input single_input; do
        tools samtools view -T "$work/references/synthetic/ref.fa" "$work/first/aligned/$name.cram" \
            | grep -o 'RG:Z:[^[:space:]]*' | sort | uniq -c | awk '{ print $2, ($1 > 20000 ? "many" : $1) }' > "$work/groups.txt"
        diff "$work/groups.txt" <(printf 'RG:Z:%s.1 many\nRG:Z:%s.2 many\n' "$name" "$name")
        diff <(tools samtools view -H "$work/first/aligned/$name.cram" | grep '^@RG' | grep -o 'SM:[^[:space:]]*' | sort | uniq -c | awk '{ print $1, $2 }') \
            <(echo "2 SM:$name")
    done
    mkdir -p "$work/first/coverage_test"
    for pair in atac_1:atac.narrow dnase_1:dnase.narrow dnase_single:dnase.narrow tf_1:chip.TF.narrow starr_1:starr.narrow; do
        table=$work/first/coverage_test/${pair%%:*}
        awk -v OFS='\t' '{ print $1, $2, $3, $1 "_" $2 "_" $3 }' "$work/first/results/consensus/${pair#*:}.bed" > "$table.bed"
        apptainer exec --bind "$work" containers/chromatin.sif bigtools bigwigaverageoverbed \
            "$work/first/results/coverage/${pair%%:*}.bw" "$table.bed" "$table.tsv"
    done
    raw_tracks "$work/first"
    # STARR-seq called without its input, as a counter-check.
    mkdir -p "$work/first/coverage_test/tmp"
    (cd "$work/first" && apptainer exec --bind "$work" "$OLDPWD/containers/chromatin.sif" python3 scripts/peaks.py \
        starr_1 - starr narrow 0.01 "$work/references/synthetic/contigs.tsv" 4 coverage_test/tmp \
        coverage_test/starr_without_input.narrowPeak coverage_test/tmp/table.xls coverage_test/tmp/signal.bw)
    uv run --quiet python pipelines/chromatin/test/check.py "$data" "$work/first"
    exit
fi

ref=$work/references/synthetic/ref.fa
aligned=$work/first/aligned
# Pairs that were never aligned.
tools samtools import -1 "$data/tf_1_R1.fastq.gz" -2 "$data/tf_1_R2.fastq.gz" -o "$data/tf_1.bam"
# Aligned single reads without checksums in the header: nothing proves the reference, so they are aligned again.
for name in single dnase_single; do
    tools samtools view -H "$aligned/$name.cram" | sed 's/\tM5:[0-9a-f]*//' > "$data/header.sam"
    tools bash -c "samtools view -b -T $ref $aligned/$name.cram | samtools reheader $data/header.sam - > $data/$name.bam"
done
{
    printf 'sample\tassay\ttarget\tcontrol\talignment\n'
    printf 'atac_1\tatac\t\t\t%s\n' "$aligned/atac_1.cram"
    printf 'dnase_1\tdnase\t\t\t%s\n' "$aligned/dnase_1.cram"
    printf 'dnase_single\tdnase\t\t\tdnase_single.bam\n'
    printf 'tf_1\tchip\tTF\tinput\ttf_1.bam\n'
    printf 'input\tcontrol\t\t\t%s\n' "$aligned/input.cram"
    printf 'single\tchip\tTF\tsingle_input\tsingle.bam\n'
    printf 'single_input\tcontrol\t\t\t%s\n' "$aligned/single_input.cram"
} > "$data/inputs.tsv"
"${jp[@]}" init chromatin "$work/inputs" --samples "$data/inputs.tsv" --genome "$genome" --references "$work/references"
cut -f1,2 "$work/inputs/samples.tsv" | LC_ALL=C sort > "$work/routes.txt"
diff "$work/routes.txt" - <<'END'
atac_1	reuse
dnase_1	reuse
dnase_single	realign
input	reuse
sample	route
single	realign
single_input	reuse
tf_1	realign
END
"${jp[@]}" run "$work/inputs" "$@"
raw_tracks "$work/inputs"
uv run --quiet python pipelines/chromatin/test/check.py "$data" "$work/inputs" atac_1 dnase_1 dnase_single tf_1 input single single_input
for name in atac_1 dnase_1 input single_input; do
    cmp <(gzip -dc "$work/first/fragments/$name.bed.gz") <(gzip -dc "$work/inputs/fragments/$name.bed.gz")
done
echo "the reused alignments gave the same fragments"
