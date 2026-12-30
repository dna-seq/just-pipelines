#!/bin/bash
# Build containers/NAME.sif from containers/NAME/Containerfile, without root. From the repository root:
#   mkdir -p logs && sbatch scripts/build-image.sbatch NAME
#
# Apptainer cannot read a Containerfile by itself, so a static rootless Podman is unpacked for this job.
# It also works for accounts without /etc/subuid entries: all files then belong to one user id.
#SBATCH --job-name=jp-image
#SBATCH --account=cluster
#SBATCH --partition=requeue
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=01:30:00
#SBATCH --output=logs/build-image.%j.log

set -euo pipefail
NAME="${1:?usage: sbatch scripts/build-image.sbatch NAME}"
[ -f "containers/$NAME/Containerfile" ] || { echo "no containers/$NAME/Containerfile" >&2; exit 1; }
PODMAN=6.2.1
PODMAN_SHA256=e95435d3ad37be41ec00a6b10ea5063563c9f8b485da47fbb1cbc21eb102464f

scratch=/scratch
[ -w "$scratch" ] || scratch="${TMPDIR:-/tmp}"
T="$(mktemp -d "$scratch/$USER.jp-image.XXXXXX")"
# Files of the image belong to ids of the user namespace, so Podman has to remove them.
trap '"$T/podman/usr/local/bin/podman" unshare rm -rf "$T/storage" 2>/dev/null || true; rm -rf "$T"' EXIT

curl -fsSL --retry 3 -o "$T/podman.tar.gz" \
    "https://github.com/mgoltzsche/podman-static/releases/download/v$PODMAN/podman-linux-amd64.tar.gz"
echo "$PODMAN_SHA256  $T/podman.tar.gz" | sha256sum -c -
mkdir -p "$T/podman" "$T/tmp" "$T/run" "$T/home/.config/containers"
chmod 700 "$T/run"
tar xzf "$T/podman.tar.gz" -C "$T/podman" --strip-components=1

# Podman keeps its settings, images and sockets in the job's folder, not in the home folder.
export HOME="$T/home" XDG_RUNTIME_DIR="$T/run" TMPDIR="$T/tmp" APPTAINER_TMPDIR="$T/tmp"
export PATH="$T/podman/usr/local/bin:$PATH"
settings="$HOME/.config/containers"
cp "$T"/podman/etc/containers/{policy.json,registries.conf} "$settings/"
# File locks: the default ones are shared by all jobs of a user on a node, and jobs could block each other.
cat > "$settings/containers.conf" <<END
[engine]
lock_type = "file"
cgroup_manager = "cgroupfs"
events_logger = "file"
helper_binaries_dir = ["$T/podman/usr/local/lib/podman", "$T/podman/usr/local/bin"]
conmon_path = ["$T/podman/usr/local/lib/podman/conmon"]
runtime = "crun"
[engine.runtimes]
crun = ["$T/podman/usr/local/bin/crun"]
[containers]
seccomp_profile = "$T/podman/etc/containers/seccomp.json"
END
cat > "$settings/storage.conf" <<END
[storage]
driver = "overlay"
graphroot = "$T/storage"
runroot = "$T/run/storage"
[storage.options.overlay]
ignore_chown_errors = "true"
END

# The network of the host is used because the proxy of a cluster is often only reachable from there.
# Podman fails on files whose group is not the main group of the user, so it gets a plain copy of the folder.
cp -r --no-preserve=all "containers/$NAME" "$T/context"
podman build --network host --jobs 4 --build-arg JOBS="${SLURM_CPUS_PER_TASK:-4}" \
    -t "just-pipelines-$NAME" "$T/context"
podman save -o "$T/image.tar" "just-pipelines-$NAME"
apptainer build --disable-cache --force "$T/image.sif" "docker-archive:$T/image.tar"
mv "$T/image.sif" "containers/$NAME.sif"
sha256sum "containers/$NAME.sif"
