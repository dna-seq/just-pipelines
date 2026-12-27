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

# mako takes a long pause of the program before it for a deadlock and stops, by default after one minute. On a busy or slow
# computer the aligner can need longer for one batch of reads. It stops after six times this many seconds.
# shellcheck disable=SC2034
SORT_OPTIONS=(--deadlock-timeout 300)

# When one program of a stream stops, the others complain about a broken or empty stream, which hides the cause.
trap 'codes="${PIPESTATUS[*]}"; if [[ $codes == *" "* ]]; then
    echo "$(basename "$0" .sh): line $LINENO: a stream of programs failed. Their exit codes, in order: $codes. Not the cause: 0, and 141, a program" \
        "whose reader was gone. Look at the logs of the others in the folder qc." >&2; fi' ERR
set -o errtrace  # also in functions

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

# The pairs of an aligned or unaligned file, in their original orientation and with their original qualities: one read after the
# other on standard output, or in files with -1 and -2. A step that aligns pairs cannot use other reads; how many there were
# is written into the log, and a warning says so if it is more than one read of 100.
restored_pairs() { # LANE FILE ITS_REFERENCE (or -) LOG; further options for samtools fastq
    local lane=$1 file=$2 log=$4 helpers=$(( THREADS < 8 ? THREADS : 8 )) options=() mates single all
    if [[ $3 != - ]]; then options=(--reference "$3"); fi
    samtools collate -O -u -@ "$helpers" "${options[@]}" "$file" "$WORK/$lane.collate" \
        | samtools fastq -n -O "${@:5}" -s "$WORK/$lane.mates.fq" -0 "$WORK/$lane.single.fq" - 2> "$log"
    mates=$(( $(wc -l < "$WORK/$lane.mates.fq") / 4 )) single=$(( $(wc -l < "$WORK/$lane.single.fq") / 4 ))
    rm -f "$WORK/$lane".{mates,single}.fq
    printf 'reads without a mate, left out: %s\nsingle reads among the pairs, left out: %s\n' "$mates" "$single" >> "$log"
    all=$(sed -n 's/.*processed \([0-9]*\) reads.*/\1/p' "$log")
    if (( 100 * (mates + single) > ${all:-0} )); then
        echo "WARNING: $lane: $(( mates + single )) of ${all:-?} reads are left out: $mates lost their mate, and $single are single reads in a" \
            "file of pairs. To use the single reads, give them as a sample of their own." >&2
    fi
}

# Lines of a table whose first column is a chromosome of the sample or its mitochondria. Decoys, such as a virus,
# only catch reads that belong nowhere else, and never get into a result.
chromosomes_only() { # REFERENCE_DIR [TABLE], otherwise standard input
    awk -F'\t' 'FNR == 1 { file++ } file < 3 { keep[$1]; next } $1 in keep' "$1/nuclear.bed" "$1/mito.bed" "${2:--}"
}

# Until about 2011 Illumina's software wrote a base quality as the sign with its value + 64 (at first from -5 on), today it is
# + 33. Read on the wrong scale, every quality is 31 too high. The first million reads tell: on the old scale no sign lies
# below ";" or above "i", and good bases lie above "O", which today would be better than any machine writes. Reads that
# show neither, such as those with one quality for all bases, stay as they are.
old_scale() { # FASTQ on standard input
    LC_ALL=C awk '
        NR % 4 { next }
        /[!-:j-~]/ { today = 1; exit }
        /[P-i]/ { old = 1 }
        NR == 4000000 { exit }
        END { exit !(old && !today) }'
}

# Qualities from the old scale to that of today. Not with the option --phred64 of fasterp 0.4.0: it stops at values below 0.
SCALE_OF_TODAY='4~4y/;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghi/!!!!!!"#$%&'\''()*+,-.\/0123456789:;<=>?@ABCDEFGHIJ/'

# The file to read instead of FILE: itself, or a converted copy if its qualities are on the old scale.
present_scale() { # FILE COPY
    if (set +o pipefail; zcat -f "$1" 2> /dev/null | old_scale); then
        echo "$(basename "$1"): base qualities on the old scale of Illumina (+64), converted to that of today (+33)" >&2
        zcat -f "$1" | LC_ALL=C sed "$SCALE_OF_TODAY" > "$2" && echo "$2"
    else
        echo "$1"
    fi
}

# Some old files of single reads have the same name for all reads. Neighbours of one name would be taken for a pair by the
# aligner, and for one molecule when duplicates are marked, so such reads get a number before their name.
one_name() { # FASTQ on standard input: do the first three reads have the same name?
    awk 'NR % 4 == 1 { if (n++ && $1 != last) other = 1; last = $1 } n == 3 { exit } END { exit !(n == 3 && !other) }'
}
number_names() {
    awk 'NR % 4 == 1 { $0 = "@" ++n ":" substr($0, 2) } { print }'  # not with sub(): mawk then takes longer with every read
}

run_fasterp() { # with the variables of trim_adapters
    fasterp "${options[@]}" --stdout --thread "$threads" --json "$folder/$lane.fastp.json" --html "$folder/$lane.fastp.html" \
        2> "$folder/$lane.fasterp.log"
}

# Trim adapters; the reads go to standard output, pairs interleaved.
trim_adapters() { # REPORT_DIR LANE THREADS, then the input for fasterp
    local folder=$1 lane=$2 threads=$3 options=() copies=() file number=
    shift 3
    while (( $# )); do
        options+=("$1")
        case $1 in
            -i | -I) # a file and not a stream: only in files does fasterp look for adapters by itself
                copies+=("$WORK/$lane.scale$1.fq")
                file=$(present_scale "$2" "${copies[-1]}") || return 1
                options+=("$file")
                if (set +o pipefail; [[ $1 == -i && " $* " != *" -I "* ]] && zcat -f "$file" 2> /dev/null | one_name); then number=yes; fi
                shift
                ;;
            --stdin)
                copies+=("$WORK/$lane.first.fq")
                ;;
        esac
        shift
    done
    if [[ " ${options[*]} " == *" --stdin "* ]]; then
        head -c 50000000 > "${copies[0]}"
        if old_scale < "${copies[0]}"; then
            echo "$lane: base qualities on the old scale of Illumina (+64), converted to that of today (+33)" >&2
            cat "${copies[0]}" - | LC_ALL=C sed "$SCALE_OF_TODAY"
        else
            cat "${copies[0]}" -
        fi | if [[ " ${options[*]} " != *" --interleaved_in "* ]] && one_name < "${copies[0]}"; then
            run_fasterp | number_names
        else
            run_fasterp
        fi
    elif [[ -n $number ]]; then
        echo "$lane: all reads have the same name, so each gets a number" >&2
        run_fasterp | number_names
    else
        run_fasterp
    fi
    rm -f "${copies[@]}"
    # MultiQC takes the report for one of fastp only with this spacing and with the command in it.
    sed -i "s/^{/{\"command\": \"fasterp -i $lane\",\n/; s/\"before_filtering\":{/\n\"before_filtering\": {/" \
        "$folder/$lane.fastp.json"
}

# Options of fasterp for the columns adapter1 and adapter2 of the sample sheet; "-" if nothing was given.
adapter_options() { # ADAPTER1 ADAPTER2
    if [[ $1 != - ]]; then printf '%s\n' --adapter_sequence "$1"; fi
    if [[ $2 != - ]]; then printf '%s\n' --adapter_sequence_r2 "$2"; fi
}
