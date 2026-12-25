#!/usr/bin/env bash
# Download the pinned oxo-flow binary into .tools/bin. It is the only tool that runs
# outside the containers, because it has to start containers and submit Slurm jobs.
set -euo pipefail

VERSION=0.38.1
SHA256=5b416b18d0e5fccfeb48e2acfce92e717ce476d9e45ed2d1139331627c00ac0c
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
