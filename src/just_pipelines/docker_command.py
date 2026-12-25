"""The command `docker` that oxo-flow calls, for Docker and for rootless Podman.

Try it: python3 docker_command.py FOLDER_FOR_THE_COMMAND [BIND...], with BIND as in APPTAINER_BIND.
"""

import shlex
import shutil
import subprocess
import sys
from pathlib import Path

PODMAN_INFO = """\
case "${1:-} ${3:-}" in
    # oxo-flow asks for Docker's field names, which Podman does not have.
    'info {{.ServerVersion}}') exec "$engine" version --format '{{.Client.Version}}' ;;
    'info {{.NCPU}}') exec nproc ;;
esac
"""


def find_engine() -> tuple[str, bool]:
    """Path of Docker or else Podman, and whether it is Podman (podman-docker also calls itself docker)."""
    for name in ("docker", "podman"):
        path = shutil.which(name)
        if path:
            version = subprocess.run([path, "--version"], capture_output=True, text=True, check=False).stdout
            return path, "podman" in version.lower() or "podman" in Path(path).resolve().name
    raise ValueError("neither docker nor podman is on the PATH")


def docker_command(engine: str, podman: bool, binds: list[str]) -> str:
    # keep-id: the user has the same id inside; without it --user $(id -u) cannot write to the run folder.
    # label=disable: with SELinux, Podman could not read the mounted folders.
    options = " --userns=keep-id --security-opt label=disable" if podman else ""
    return f"""#!/bin/sh
# Written by just-pipelines. oxo-flow only knows the command `docker`, and mounts only paths that it finds
# in the command of a rule: not the index files next to them, and no temporary folder.
set -eu
engine={shlex.quote(engine)}
{PODMAN_INFO if podman else ""}if [ "${{1:-}}" = run ]; then
    shift
    for bind in {shlex.join(binds)}; do
        folder="${{bind%%:*}}" mounted=no left=$#
        while [ "$left" -gt 0 ]; do
            argument="$1" left=$((left - 1))
            shift
            # The same folder twice is an error, so ours replaces the one of oxo-flow.
            [ "$argument" != "$folder:$folder:ro" ] || {{ argument="$bind"; mounted=yes; }}
            set -- "$@" "$argument"
        done
        [ "$mounted" = yes ] || set -- -v "$bind" "$@"
    done
    exec "$engine" run{options} "$@"
fi
exec "$engine" "$@"
"""


if __name__ == "__main__":
    target = Path(sys.argv[1]) / "docker"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(docker_command(*find_engine(), sys.argv[2:]))
    target.chmod(0o755)
    print(target)
