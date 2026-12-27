#!/usr/bin/env bash
# Run the contacts pipeline on simulated Hi-C and Micro-C and compare with the truth.
#   pipelines/contacts/test/run.sh WORK_DIR [first|inputs|broken] [options for just-pipelines run]
#
# first   two samples from FASTQ files, one of them on two lanes
# inputs  the same reads again from a CRAM and a BAM file; they must give the same contacts
# broken  counter-checks: the pipeline with one step broken on purpose. The comparison must notice each.
# The last two need a finished `first`.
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
tools() { apptainer exec --bind "$work" "$(scripts/image.sh tools)" "$@"; }
contacts() { apptainer exec --bind "$work" "$(scripts/image.sh contacts)" "$@"; }
init() { "${jp[@]}" init contacts "$1" --samples "$2" --genome "$genome" --references "$work/references" "${@:3}"; }
compare() { # RUN_DIR [SAMPLE ...]
    mkdir -p "$1/maps_as_text"
    local map name
    for map in "$1"/results/maps/*.mcool; do
        name=$1/maps_as_text/$(basename "$map" .mcool)
        contacts hictk dump --join --resolution 10000 "$map" > "$name.raw.tsv"
        contacts hictk dump --join --resolution 10000 --balance weight "$map" > "$name.balanced.tsv"
        if [[ -f ${map%.mcool}.hic ]]; then
            contacts hictk dump --join --resolution 10000 "${map%.mcool}.hic" > "$name.hic.tsv"
        fi
    done
    uv run --quiet python pipelines/contacts/test/check.py "$data" "$@"
}
# Places and strands of the contacts. Which of several copies gives its name to a contact depends on the order of the reads.
places() { gzip -dc "$1" | grep -v '^#' | cut -f2-7 | LC_ALL=C sort; }

if [[ $stage == first ]]; then
    uv run --quiet python pipelines/contacts/test/make_data.py "$data"
    "${jp[@]}" reference "$genome" contacts --dir "$work/references"
    sed 's/DpnII/DpnIII/' "$data/first.tsv" > "$data/wrong.tsv"
    if init "$work/wrong" "$data/wrong.tsv"; then echo "init accepted an unknown enzyme"; exit 1; fi
    init "$work/first" "$data/first.tsv"
    "${jp[@]}" run "$work/first" "$@"
    compare "$work/first"
    for map in hic microc; do  # the file begins with HIC, a zero byte and the version of the format
        version=$(od -An -j4 -N4 -t d4 "$work/first/results/maps/$map.hic" | tr -d ' ')
        [[ $version == 8 || $version == 9 ]] || { echo "$map.hic has version $version"; exit 1; }
    done
    # With a profile that takes only 1, X and Y for chromosomes, 2 counts as unplaced: no .hic file may have it.
    sed "s/^autosome_pattern.*/autosome_pattern = '^1$'/" "$work/first/genome.toml" > "$data/without_2.toml"
    contacts bash "$work/first/scripts/juicer_map.sh" "$work/first/results/pairs/hic.pairs.gz" "$data/without_2.toml" \
        "$work/references/synthetic" synthetic 10000,100000 4 "$work/first/maps_as_text/tmp" "$work/first/maps_as_text/without_2.hic"
    contacts hictk dump --join --resolution 10000 "$work/first/maps_as_text/without_2.hic" | LC_ALL=C sort > "$data/without_2.tsv"
    awk '$1 != "2" && $4 != "2"' "$work/first/maps_as_text/hic.raw.tsv" | LC_ALL=C sort | cmp - "$data/without_2.tsv"
    echo "a sequence that is no chromosome stays out of the .hic file, the other counts are the same"
    # The index finds the contacts of a region.
    pairs=$work/first/results/pairs/hic.pairs.gz
    found=$(contacts pairix "$pairs" '1:1-400000|2:1-400000' | wc -l)
    expected=$(gzip -dc "$pairs" | awk -F'\t' '!/^#/ && $2 == "1" && $4 == "2" && $3 <= 400000 && $5 <= 400000' | wc -l)
    (( found == expected && found > 0 )) || { echo "the index finds $found contacts instead of $expected"; exit 1; }
    echo "the index finds all $found contacts of a region"
elif [[ $stage == inputs ]]; then
    tools samtools import -1 "$data/microc_L1_R1.fastq.gz" -2 "$data/microc_L1_R2.fastq.gz" -o "$data/microc.bam"
    {
        printf 'sample\tenzyme\talignment\n'
        printf 'hic\tDpnII\t%s\n' "$work/first/aligned/hic.cram"
        printf 'microc\t\tmicroc.bam\n'
    } > "$data/inputs.tsv"
    init "$work/inputs" "$data/inputs.tsv" --set hic=no
    [[ $(cut -f2 "$work/inputs/samples.tsv" | sort | uniq -c | awk '$2 == "realign" { print $1 }') == 2 ]]
    "${jp[@]}" run "$work/inputs" "$@"
    compare "$work/inputs"
    if ls "$work"/inputs/results/maps/*.hic 2> /dev/null; then echo "nobody asked for .hic files"; exit 1; fi
    for name in hic microc; do
        cmp <(places "$work/first/results/pairs/$name.pairs.gz") <(places "$work/inputs/results/pairs/$name.pairs.gz")
    done
    echo "BAM and CRAM files gave the same contacts as FASTQ files"
elif [[ $stage == broken ]]; then
    broken() { # NAME SCRIPT CHANGE_FOR_SED WHAT_THE_COMPARISON_MUST_SAY
        local run=$work/broken_$1
        init "$run" "$data/first.tsv"
        sed -i "$3" "$run/scripts/$2"
        if cmp -s "$run/scripts/$2" "$work/first/scripts/$2"; then echo "$1: nothing was broken"; exit 1; fi
        "${jp[@]}" run "$run" "${@:5}"
        if compare "$run" > "$run/check.txt"; then echo "$1: the comparison did not notice"; exit 1; fi
        grep WRONG "$run/check.txt"
        grep -q "WRONG $4" "$run/check.txt" || { echo "$1: noticed, but not as expected"; exit 1; }
        echo "$1: noticed"
    }
    broken pairing align.sh 's/set -- --hic "\$@"/true/' "contacts at the wrong copy of the repeat" "$@"
    broken duplicates contacts_pairs.sh 's/kira-pairs dedup/kira-pairs dedup --output-dups - --no-mark-dups/' \
        "molecules that count more than once" "$@"
    broken enzyme contacts_pairs.sh 's/| different_fragments/| cat/' "same fragment" "$@"
else
    echo "unknown stage: $stage" >&2; exit 1
fi
