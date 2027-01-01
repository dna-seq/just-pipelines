#!/usr/bin/env bash
# Download the pinned oxo-flow binary into .tools/bin. It is the only tool that runs
# outside the containers, because it has to start containers and submit Slurm jobs.
set -euo pipefail

VERSION=0.39.0
SHA256=3ee6f5740ae826193a80e592c30b8b87725c9988a8392893a56b51d5e90369c8
NAME="oxo-flow-v${VERSION}-x86_64-unknown-linux-musl.tar.gz"

cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
curl -fsSL --retry 3 -o "$tmp/$NAME" "https://github.com/Traitome/oxo-flow/releases/download/v${VERSION}/${NAME}"
echo "$SHA256  $tmp/$NAME" | sha256sum -c -
tar xzf "$tmp/$NAME" -C "$tmp"
mkdir -p .tools/bin
install -m 755 "$(find "$tmp" -type f -name oxo-flow | head -1)" .tools/bin/oxo-flow
.tools/bin/oxo-flow --version
