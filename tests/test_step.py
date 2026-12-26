"""The shared start of every step: what it does with folders that killed steps left behind."""

import platform
import subprocess
from pathlib import Path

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
