# Sourced at the start of a step: source scripts/step.sh THREADS TMP_DIR
# Sets THREADS (never more than this machine or job has), MEMORY_GB and WORK, a temporary
# folder that is removed when the step ends.
# shellcheck shell=bash
set -euo pipefail

THREADS=$(nproc)
if (( THREADS > $1 )); then THREADS=$1; fi

MEMORY_GB=$(awk '/^MemTotal/ {print int($2 / 1048576)}' /proc/meminfo)
# The memory limit may be set on any level above this process (Slurm, systemd, a container).
group=$(sed -n 's/^0:://p' /proc/self/cgroup)
while :; do
    for file in "/sys/fs/cgroup${group%/}/memory.max" /sys/fs/cgroup/memory/memory.limit_in_bytes; do
        limit=$(cat "$file" 2> /dev/null || echo max)
        if [[ $limit =~ ^[0-9]+$ ]] && (( limit / 1073741824 > 0 && limit / 1073741824 < MEMORY_GB )); then
            MEMORY_GB=$(( limit / 1073741824 ))
        fi
    done
    [[ -z ${group%/} ]] && break
    group=${group%/*}
done
# Slurm says what the job asked for, also where the limit cannot be seen from inside a container.
if [[ ${SLURM_MEM_PER_NODE:-} =~ ^[0-9]+$ ]] && (( SLURM_MEM_PER_NODE / 1024 < MEMORY_GB )); then
    MEMORY_GB=$(( SLURM_MEM_PER_NODE / 1024 ))
fi

# dupblaster 0.3.1 stops at read names that Illumina machines do not write, such as those of SRA, when it
# tells sequencing duplicates from PCR duplicates. We mark both the same way, so this is switched off.
# shellcheck disable=SC2034
DUPBLASTER_OPTIONS=(--sequencing-duplicate-detection off)

mkdir -p "$2"
WORK=$(mktemp -d "$(cd "$2" && pwd)/just-pipelines.XXXXXX")
trap 'rm -rf "$WORK"' EXIT
export TMPDIR=$WORK
echo "$(basename "$0" .sh): $THREADS threads, $MEMORY_GB GB of memory, on $(uname -n)"
