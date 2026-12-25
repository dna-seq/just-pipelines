#!/usr/bin/env bash
# The map of one sample in the format of Juicer, with the same counts and weights.
#   juicer_map.sh MCOOL ASSEMBLY THREADS TMP HIC
source "$(dirname "$0")/step.sh" "$3" "$4"
export HICTK_NO_TELEMETRY=1  # hictk would report its use to its authors
threads=$(( THREADS < 2 ? 2 : THREADS > 16 ? 16 : THREADS ))
hictk convert --genome "$2" --threads "$threads" --tmpdir "$WORK" --verbosity 2 "$1" "$WORK/map.hic"
mv "$WORK/map.hic" "$5"
