#!/bin/bash
# Build containers/tools.sif on a Haumea compute node. Submit from the repository root:
#   sbatch scripts/build-image.sbatch
#SBATCH --job-name=jp-image
#SBATCH --account=cluster
#SBATCH --partition=test
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=01:30:00
#SBATCH --output=logs/build-image.%j.log

set -euo pipefail
export APPTAINER_CACHEDIR="$PWD/.cache/apptainer"
APPTAINER_TMPDIR="$(mktemp -d "/scratch/$USER.jp-image.XXXXXX")"
export APPTAINER_TMPDIR
export JP_BUILD_JOBS="$SLURM_CPUS_PER_TASK"
trap 'rm -rf "$APPTAINER_TMPDIR"' EXIT
mkdir -p "$APPTAINER_CACHEDIR"

apptainer build --force "$APPTAINER_TMPDIR/tools.sif" containers/tools.def
mv "$APPTAINER_TMPDIR/tools.sif" containers/tools.sif
sha256sum containers/tools.sif
