#!/usr/bin/env bash
# Turn the raw signal of one sample into reads with Dorado. Needs a GPU; the command takes minutes per read without.
#   basecall.sh LANES MODEL MODIFIED_BASES THREADS TMP FOLDER NEW_LANES
#
# LANES names one POD5 folder per line. Each becomes FOLDER/LANE_ID.bam, an unaligned BAM file with the
# probability of every modified base in the tags MM and ML. NEW_LANES lists these files in the same
# format, so the next step reads them like files that came basecalled.
source "$(dirname "$0")/step.sh" "$4" "$5"
lanes=$1 model=$2 modified=$3 folder=$6 new_lanes=$7
if [[ $modified != none ]]; then model=$model,$modified; fi
mkdir -p "$folder"
: > "$WORK/lanes.tsv"

while IFS=$'\t' read -r _ lane signal _; do
    # Dorado reads the chemistry from the POD5 files and downloads the model that fits it. An interrupted file is continued.
    options=()
    if [[ -s $folder/$lane.part.bam ]]; then
        mv "$folder/$lane.part.bam" "$folder/$lane.before.bam"
        options=(--resume-from "$folder/$lane.before.bam")
    fi
    dorado basecaller "$model" "$signal" --recursive --device "${DORADO_DEVICE:-auto}" \
        --models-directory "$folder" "${options[@]}" > "$folder/$lane.part.bam"
    mv "$folder/$lane.part.bam" "$folder/$lane.bam"
    rm -f "$folder/$lane.before.bam"
    printf 'alignment\t%s\t%s\t-\n' "$lane" "$folder/$lane.bam" >> "$WORK/lanes.tsv"
done < "$lanes"
mv "$WORK/lanes.tsv" "$new_lanes"
