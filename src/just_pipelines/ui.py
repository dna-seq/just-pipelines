"""Show a run in the web page of oxo-flow, on this computer only.

The page works on its own copy of the run folder, so the results are in .cache/ui, not in RUN_DIR.
"""

import hashlib
import io
import json
import signal
import subprocess
import tarfile
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

from just_pipelines.genomes import REPO

VERSION = "0.38.1"
PACKAGE = (
    f"https://github.com/Traitome/oxo-flow/releases/download/v{VERSION}/oxo-flow-v{VERSION}-desktop-amd64.deb"
)
SHA256 = "b79be6704bf73013c97334445384587c99c115307a1e1366ca268b7e704adf32"
LICENCE = f"""The graphical interface of oxo-flow {VERSION} is free for academic research, teaching, evaluation and personal
non-commercial use. Use by or for a company needs a paid licence:
https://github.com/Traitome/oxo-flow/blob/v{VERSION}/LICENSE-ACADEMIC
"""
AR_MAGIC = b"!<arch>\n"
FOLDER = REPO / ".tools" / "ui"
SERVER = FOLDER / "usr" / "bin" / "oxo-flow"
COPIED = (
    "*.oxoflow",
    "*.tsv",
    "*.toml",
    "*.bed",
    "rules/*",
    "lanes/*",
    "scripts/*",
    "profiles/*",
    "results/samples.tsv",
)


def install() -> None:
    """Download the package with the web page and unpack it. Nothing is installed in the system."""
    FOLDER.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(PACKAGE, timeout=120) as response:
        package = response.read()
    found = hashlib.sha256(package).hexdigest()
    if found != SHA256:
        raise ValueError(f"{PACKAGE} has the checksum {found}, expected {SHA256}")
    unpack(package, FOLDER)


def unpack(package: bytes, folder: Path) -> None:
    """Write the files of a Debian package. It is an `ar` archive, and one of its members, data.tar, holds them."""
    place = len(AR_MAGIC)
    while package.startswith(AR_MAGIC) and place < len(package):
        header = package[place : place + 60]
        name, size = header[:16].decode().strip().rstrip("/"), int(header[48:58])
        place += 60
        if name.startswith("data.tar"):
            with tarfile.open(fileobj=io.BytesIO(package[place : place + size])) as files:
                files.extractall(folder, filter="data")
            return
        place += size + size % 2
    raise ValueError("This is not a Debian package")


def run_as_message(run_dir: Path, jobs: int) -> dict:
    """The whole run folder as the server wants it: the main file and all others by name."""
    files = {
        str(file.relative_to(run_dir)): file.read_text()
        for pattern in COPIED
        for file in sorted(run_dir.glob(pattern))
        if file.is_file()
    }
    # The server works on a copy of the folder, where the links to the images are missing.
    main = files.pop("main.oxoflow").replace('singularity = "images/', f'singularity = "{run_dir}/images/')
    return {"toml_content": main, "include_files": files, "max_jobs": jobs}


def _ask(url: str, message: dict | None = None, method: str | None = None) -> dict:
    data = None if message is None else json.dumps(message).encode()
    request = urllib.request.Request(url, data, {"Content-Type": "application/json"}, method=method)
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.loads(response.read() or b"{}")
    except urllib.error.HTTPError as error:
        if error.code in (400, 404, 409):
            raise
        raise ValueError(
            f"The server refused {url}: {error.read().decode(errors='replace')[:500]}"
        ) from error


# The server adds up the threads and the memory of all steps, as if they ran at the same time, and allows 64 threads.
# Our dna pipeline alone names 138. The page is ours alone, so the limit is lifted; -j and the computer still limit.
NO_QUOTA = {
    "max_concurrent_runs": 10,
    "max_total_threads": 1_000_000,
    "max_total_memory_mb": 1_000_000_000,
    "max_runs_per_day": 1000,
}


def show(run_dir: Path, environment: dict[str, str], port: int, jobs: int, browser: bool) -> None:
    """Start the server, send it the run, and open the page. Ctrl-C ends both."""
    home = REPO / ".cache" / "ui"
    home.mkdir(parents=True, exist_ok=True, mode=0o700)
    address = f"http://127.0.0.1:{port}"
    passed = [environment.get("OXO_FLOW_ENV_PASSTHROUGH", ""), "APPTAINER_BIND", "APPTAINER_CACHEDIR"]
    environment = environment | {"OXO_FLOW_ENV_PASSTHROUGH": ",".join(filter(None, passed))}
    environment.pop("OXO_FLOW_DEV_MODE", None)
    with (home / "server.log").open("w") as log:
        server = subprocess.Popen(
            [str(SERVER), "serve", "--host", "127.0.0.1", "-p", str(port)],
            cwd=home,
            env=environment,
            stdout=log,
            stderr=log,
            start_new_session=True,  # so that Ctrl-C reaches us first and the run can be cancelled
        )
    run_id = None
    # A closed terminal or a stopped process ends the run in the same way as Ctrl-C.
    for number in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(number, signal.default_int_handler)
    try:
        for _ in range(60):
            if server.poll() is not None:
                raise ValueError(f"The server did not start, see {home / 'server.log'}")
            try:
                _ask(f"{address}/api/health")
                break
            except (urllib.error.URLError, ConnectionError):
                time.sleep(0.5)
        _ask(f"{address}/api/quota", NO_QUOTA, "PUT")
        run_id = _ask(f"{address}/api/runs", run_as_message(run_dir, jobs))["run_id"]
        results = home / "workspace/users/default/runs" / run_id / "results"
        print(f"Open {address}/runs/{run_id}\nResults: {results}")
        print("Leave this running. Ctrl-C stops the run and the page.", flush=True)
        if browser:
            webbrowser.open(f"{address}/runs/{run_id}")
        server.wait()
    except KeyboardInterrupt:
        print("\nStopping")
        if run_id is not None:
            try:
                _ask(f"{address}/api/runs/{run_id}/cancel", {})
            except urllib.error.HTTPError as error:
                if error.code not in (400, 404, 409):  # it has ended already
                    raise
    finally:
        server.terminate()
        server.wait(timeout=30)
