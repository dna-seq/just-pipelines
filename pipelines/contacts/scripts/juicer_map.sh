#!/usr/bin/env bash
# The map of one sample in the format of Juicer: raw counts and ICE weights, between chromosomes only.
#   juicer_map.sh PAIRS_GZ GENOME_TOML REFERENCE_DIR ASSEMBLY RESOLUTIONS THREADS TMP HIC
#
# hictk 2.2.0 writes the index of the whole file again after each pair of contigs and each bin size. The unplaced
# sequences of the human reference make 2,174 pairs of 300, most with a handful of contacts, and take most of the time.
# So they are left out here, and the weights are worked out without them.
source "$(dirname "$0")/step.sh" "$6" "$7"
pairs=$1 genome=$2 reference=$3 assembly=$4 resolutions=$5 hic=$8
export HICTK_NO_TELEMETRY=1  # hictk would report its use to its authors
export LC_ALL=C
threads=$(( THREADS < 2 ? 2 : THREADS > 16 ? 16 : THREADS ))
scripts=$(dirname "$0")

python3 "$scripts/main_chromosomes.py" "$genome" "$reference/nuclear.bed" > "$WORK/chromosomes.txt"
echo "chromosomes: $(paste -sd ' ' "$WORK/chromosomes.txt")"
gzip -dc "$pairs" | awk -F'\t' -v list="$WORK/chromosomes.txt" '
    BEGIN { while ((getline name < list) > 0) keep[name] }
    /^#chromsize/ { split($0, field, /[ \t]+/); if (field[2] in keep) print; next }
    /^#/ || ($2 in keep && $4 in keep)' \
    | bash "$scripts/contact_map.sh" - "$assembly" "$resolutions" "$THREADS" "$WORK" "$WORK/chromosomes.mcool"
hictk convert --genome "$assembly" --threads "$threads" --tmpdir "$WORK" --verbosity 2 "$WORK/chromosomes.mcool" "$WORK/map.hic"
mv "$WORK/map.hic" "$hic"
