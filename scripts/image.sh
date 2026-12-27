#!/usr/bin/env bash
# Print the image NAME for apptainer: containers/NAME.sif if it was built here, else the published one. Like `init` does.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
if [[ -f $root/containers/$1.sif ]]; then echo "$root/containers/$1.sif"; exit; fi
version=$(sed -n "s/.*build = \"$1\", version = \"\([^\"]*\)\".*/\1/p" "$root"/pipelines/*/pipeline.toml | sort -u)
if [[ -z $version || $version == *$'\n'* ]]; then echo "no single version of the image $1 in pipelines/*/pipeline.toml" >&2; exit 1; fi
echo "docker://ghcr.io/dna-seq/just-pipelines-$1:$version"
