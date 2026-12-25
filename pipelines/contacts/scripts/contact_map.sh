#!/usr/bin/env bash
# From the contacts of one sample to its map: how many contacts lie in each pair of bins, at several bin sizes.
#   contact_map.sh PAIRS_GZ ASSEMBLY RESOLUTIONS THREADS TMP MCOOL ALSO_HIC
#
# RESOLUTIONS are bin sizes, separated by commas; each must be a multiple of the smallest. The counts are raw. Beside
# them each bin size has the weights of an iterative correction (ICE) over the whole genome: count x weight of one bin x
# weight of the other. With ALSO_HIC = true a second file, .hic instead of .mcool, holds the same in Juicer's format.
source "$(dirname "$0")/step.sh" "$4" "$5"
pairs=$1 assembly=$2 mcool=$6 also_hic=$7
export HICTK_NO_TELEMETRY=1  # hictk would report its use to its authors
export LC_ALL=C
threads=$(( THREADS < 2 ? 2 : THREADS > 16 ? 16 : THREADS ))
IFS=, read -r -a sizes <<< "$3"
mapfile -t sizes < <(printf '%s\n' "${sizes[@]}" | sort -n -u)
for size in "${sizes[@]}"; do
    if ! [[ $size =~ ^[1-9][0-9]*$ ]] || (( size % sizes[0] )); then
        echo "resolutions: $size is not a multiple of ${sizes[0]}, the smallest" >&2; exit 1
    fi
done

hictk load --format 4dn --bin-size "${sizes[0]}" --assembly "$assembly" --transpose-lower-triangular-pixels \
    --threads "$threads" --tmpdir "$WORK" --verbosity 2 "$pairs" "$WORK/smallest.cool"
hictk zoomify --resolutions "${sizes[@]}" --threads "$threads" --tmpdir "$WORK" --verbosity 2 "$WORK/smallest.cool" "$WORK/map.mcool"
rm "$WORK/smallest.cool"
hictk balance ice --mode gw --name ICE --threads "$threads" --tmpdir "$WORK" --verbosity 2 "$WORK/map.mcool"
if [[ $also_hic == true ]]; then
    hictk convert --genome "$assembly" --threads "$threads" --tmpdir "$WORK" --verbosity 2 "$WORK/map.mcool" "$WORK/map.hic"
    mv "$WORK/map.hic" "${mcool%.mcool}.hic"
fi
mv "$WORK/map.mcool" "$mcool"
