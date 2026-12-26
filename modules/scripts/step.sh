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
# A step that was killed outright leaves its folder behind. Each folder names the computer and the process it belongs
# to; one of this computer whose process is gone is removed here. Folders of other computers are left alone.
for old in "$2"/just-pipelines.??????; do
    if [[ -f $old/owner ]] && read -r host pid < "$old/owner" && [[ $host == "$(uname -n)" && $pid =~ ^[0-9]+$ ]] \
        && ! kill -0 "$pid" 2> /dev/null; then
        echo "$(basename "$0" .sh): removing $old, left by a step that was killed"
        rm -rf "$old"
    fi
done
WORK=$(mktemp -d "$(cd "$2" && pwd)/just-pipelines.XXXXXX")
echo "$(uname -n) $$" > "$WORK/owner"
trap 'rm -rf "$WORK"' EXIT
export TMPDIR=$WORK
echo "$(basename "$0" .sh): $THREADS threads, $MEMORY_GB GB of memory, on $(uname -n)"

# How many of the first 10,000 reads of a BAM or CRAM file belong to pairs. 0 means single reads.
paired_reads() { # FILE [REFERENCE]
    samtools head -h 0 -n 10000 ${2:+--reference "$2"} "$1" | awk -F'\t' '$2 % 2 { n++ } END { print n + 0 }'
}

# Lines of a table whose first column is a chromosome of the sample or its mitochondria. Decoys, such as a virus,
# only catch reads that belong nowhere else, and never get into a result.
chromosomes_only() { # REFERENCE_DIR [TABLE], otherwise standard input
    awk -F'\t' 'FNR == 1 { file++ } file < 3 { keep[$1]; next } $1 in keep' "$1/nuclear.bed" "$1/mito.bed" "${2:--}"
}

# Trim adapters; the reads go to standard output, pairs interleaved.
trim_adapters() { # REPORT_DIR LANE THREADS, then the input for fasterp
    local folder=$1 lane=$2 threads=$3
    shift 3
    fasterp "$@" --stdout --thread "$threads" --json "$folder/$lane.fastp.json" --html "$folder/$lane.fastp.html" \
        2> "$folder/$lane.fasterp.log"
    # MultiQC takes the report for one of fastp only with this spacing and with the command in it.
    sed -i "s/^{/{\"command\": \"fasterp -i $lane\",\n/; s/\"before_filtering\":{/\n\"before_filtering\": {/" \
        "$folder/$lane.fastp.json"
}
