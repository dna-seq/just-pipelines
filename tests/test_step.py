"""The shared start of every step: what it does with folders that killed steps left behind."""

import gzip
import platform
import shlex
import subprocess
from pathlib import Path

import pytest

STEP = Path(__file__).parent.parent / "modules" / "scripts" / "step.sh"


def start_step(tmp: Path) -> subprocess.CompletedProcess[str]:
    script = f'source {STEP} 1 {tmp}; test -f "$WORK/owner"; echo "work $WORK"'
    return subprocess.run(["bash", "-c", script], capture_output=True, text=True, check=True)


def leftover(tmp: Path, name: str, owner: str | None) -> Path:
    folder = tmp / f"just-pipelines.{name}"
    folder.mkdir(parents=True)
    (folder / "part.bam").write_text("half a file")
    if owner is not None:
        (folder / "owner").write_text(owner + "\n")
    return folder


def test_a_killed_steps_folder_is_removed_and_others_stay(tmp_path: Path) -> None:
    gone = subprocess.Popen(["true"])
    gone.wait()
    alive = subprocess.Popen(["sleep", "30"])
    try:
        killed = leftover(tmp_path, "aaaaaa", f"{platform.node()} {gone.pid}")
        running = leftover(tmp_path, "bbbbbb", f"{platform.node()} {alive.pid}")
        elsewhere = leftover(tmp_path, "cccccc", f"another-computer {gone.pid}")
        unknown = leftover(tmp_path, "dddddd", None)
        answer = start_step(tmp_path)
    finally:
        alive.kill()
    assert not killed.exists()
    assert "left by a step that was killed" in answer.stdout
    assert running.exists() and elsewhere.exists() and unknown.exists()
    work = Path(answer.stdout.strip().splitlines()[-1].removeprefix("work "))
    assert not work.exists(), "the step's own folder goes when it ends"


def test_an_empty_temporary_folder_is_no_problem(tmp_path: Path) -> None:
    assert "work " in start_step(tmp_path / "new").stdout


def fastq(qualities: list[str]) -> str:
    return "".join(f"@r{n}\n{'ACGT' * 9}\n+\n{line}\n" for n, line in enumerate(qualities))


def in_step(tmp: Path, command: str) -> subprocess.CompletedProcess[str]:
    script = f"source {STEP} 1 {tmp}/work > /dev/null; {command}"
    return subprocess.run(["bash", "-c", script], capture_output=True, text=True, check=True)


GOOD, MIXED, BAD = "h" * 36, "h" * 20 + "B" * 16, ";" * 30 + "@" * 6  # signs of the old scale


@pytest.mark.parametrize(
    ("qualities", "converted"),
    [
        ([GOOD, MIXED], ["I" * 36, "I" * 20 + "#" * 16]),
        ([GOOD, BAD], ["I" * 36, "!" * 36]),  # the oldest software went down to -5
        (["I" * 36, "#" * 36], None),
        (["I" * 36, "K" * 36], None),  # one quality for all, or only good ones: nothing shows an old scale
        (["~" * 36], None),
        (["B" * 36], None),
        ([GOOD, "~" * 36], None),  # better than any base of the old scale
        ([GOOD, "#" * 36], None),
    ],
)
@pytest.mark.parametrize("packed", [False, True])
def test_old_scale_of_base_qualities(
    tmp_path: Path, qualities: list[str], converted: list[str] | None, packed: bool
) -> None:
    text = fastq(qualities)
    file = tmp_path / "reads.fq"
    file.write_bytes(gzip.compress(text.encode()) if packed else text.encode())
    answer = in_step(tmp_path, f"f=$(present_scale {file} {tmp_path}/copy.fq); echo $f; zcat -f $f")
    name, _, reads = answer.stdout.partition("\n")
    assert reads == fastq(converted or qualities)
    assert (name == str(file)) == (converted is None) == (not answer.stderr)


def test_every_sign_of_the_old_scale_is_converted(tmp_path: Path) -> None:
    old = "".join(map(chr, range(59, 106)))
    new = "".join(chr(max(33, ord(sign) - 31)) for sign in old)
    answer = in_step(tmp_path, f"printf '@r\\nA\\n+\\n%s\\n' {shlex.quote(old)} | sed \"$SCALE_OF_TODAY\"")
    assert answer.stdout.splitlines()[3] == new


def test_a_stream_reaches_fasterp_whole(tmp_path: Path) -> None:
    """`cat` in the place of fasterp shows what it is given: the stream as it was, or converted."""
    today, old = fastq(["I#" * 18] * 400_000), fastq([MIXED] * 100)
    (tmp_path / "today.fq").write_text(today)
    (tmp_path / "old.fq").write_text(old)
    fake = "run_fasterp() { cat; echo '{' > \"$folder/$lane.fastp.json\"; }"
    for name, expected in (("today", today), ("old", fastq(["I" * 20 + "#" * 16] * 100))):
        command = f"{fake}; trim_adapters {tmp_path} L1 1 --stdin < {tmp_path}/{name}.fq"
        assert in_step(tmp_path, command).stdout == expected


def test_options_for_adapters(tmp_path: Path) -> None:
    assert in_step(tmp_path, "adapter_options - -").stdout == ""
    assert in_step(tmp_path, "adapter_options ACGT -").stdout.split() == ["--adapter_sequence", "ACGT"]
    assert in_step(tmp_path, "adapter_options - TT").stdout.split() == ["--adapter_sequence_r2", "TT"]


def test_reads_that_share_one_name_get_numbers(tmp_path: Path) -> None:
    """Of single reads only, from a file and from a stream. `cat` stands for fasterp again."""
    one, two = tmp_path / "one.fq", tmp_path / "two.fq"
    one.write_text("@0:0 x\nAC\n+\nII\n" * 3)
    two.write_text("@a\nAC\n+\nII\n@a\nAC\n+\nII\n@b\nAC\n+\nII\n")
    fake = 'run_fasterp() { if [[ $FROM ]]; then cat "$FROM"; else cat; fi; echo \'{\' > "$folder/$lane.fastp.json"; }'
    numbered = "".join(f"@{n}:0:0 x\nAC\n+\nII\n" for n in (1, 2, 3))
    for command, expected in (
        (f"FROM={one}; trim_adapters {tmp_path} L 1 -i {one}", numbered),
        (f"FROM={two}; trim_adapters {tmp_path} L 1 -i {two}", two.read_text()),
        (f"FROM={one}; trim_adapters {tmp_path} L 1 -i {one} -I {one}", one.read_text()),
        (f"FROM=; trim_adapters {tmp_path} L 1 --stdin < {one}", numbered),
        (f"FROM=; trim_adapters {tmp_path} L 1 --stdin --interleaved_in < {one}", one.read_text()),
    ):
        assert in_step(tmp_path, f"{fake}; {command}").stdout == expected
