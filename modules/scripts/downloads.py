"""Download files over connections that break: in segments, continued after a stop, and checked.

Used by the step that fetches a reference, inside its container, and by `just-pipelines fetch`. The package reaches this
file through the link src/just_pipelines/downloads.py. Standard library only.
"""

import hashlib
import http.client
import json
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path

TRIES = 5  # connections in a row that bring nothing
BLOCK = 1 << 20
SEGMENT = 16 << 20  # EBI limits each connection, so the parts of a file come over several
PATIENCE = 20  # seconds; some connections to EBI are open and bring next to nothing
SLOWEST = 20_000  # bytes in a second, for one connection


class DownloadError(ValueError):
    """A file could not be downloaded."""


class _NoRangesError(Exception):
    """The server can only send a file from its start."""


@dataclass(frozen=True)
class Remote:
    """What a server says about a file."""

    size: int | None
    changed: str  # the date of its last change, or another mark of this version, or nothing


def ask(url: str, pause: float = 10) -> Remote:
    """Ask for the first byte of a file, to learn its size."""
    for attempt in range(1, TRIES + 1):
        try:
            request = urllib.request.Request(url, headers={"Range": "bytes=0-0"})
            with urllib.request.urlopen(request, timeout=120) as answer:
                if answer.status == 206:
                    size = answer.headers.get("Content-Range", "").rpartition("/")[2]
                else:
                    size = answer.headers.get("Content-Length") or ""
                changed = answer.headers.get("Last-Modified") or answer.headers.get("ETag") or ""
                return Remote(int(size) if size.isdigit() else None, changed)
        except (OSError, http.client.HTTPException) as error:
            refused = isinstance(error, urllib.error.HTTPError) and error.code < 500 and error.code != 429
            if refused or attempt == TRIES:
                raise DownloadError(f"{url}: {error}") from error
        time.sleep(pause * attempt)
    raise AssertionError


class Part:
    """A file that arrives in segments, and beside it the list of the segments that are complete."""

    def __init__(self, url: str, size: int | None, target: Path) -> None:
        self.url, self.size, self.name = url, size, target.name
        self.path = target.with_name(target.name + ".part")
        self.list = target.with_name(target.name + ".part.json")
        self.lock = threading.Lock()
        self.done: set[int] = set()
        have = self.path.stat().st_size if self.path.is_file() else 0
        if self.list.is_file() and self.path.is_file():
            self.done = set(json.loads(self.list.read_text()))
        elif size and 0 < have <= size:  # written from the start to the end, by one connection
            self.done = set(range(have // SEGMENT)) | ({0} if have == size <= SEGMENT else set())

    @property
    def missing(self) -> list[int]:
        return [n for n in range(-(-(self.size or 0) // SEGMENT)) if n not in self.done]

    @property
    def missing_bytes(self) -> int:
        return sum(min(SEGMENT, (self.size or 0) - n * SEGMENT) for n in self.missing)

    def load(self, number: int, pause: float, stop: threading.Event) -> None:
        """Fetch one segment. Only connections in a row that bring nothing count as failures."""
        assert self.size is not None
        at, end = number * SEGMENT, min((number + 1) * SEGMENT, self.size)
        failures = 0
        with self.path.open("r+b") as out:
            while at < end:
                if stop.is_set():
                    return
                before = at
                error: Exception = ConnectionError("the server sent nothing")
                try:
                    request = urllib.request.Request(self.url, headers={"Range": f"bytes={at}-{end - 1}"})
                    with urllib.request.urlopen(request, timeout=PATIENCE) as answer:
                        if answer.status != 206 and (self.size > SEGMENT or at):
                            raise _NoRangesError
                        out.seek(at)
                        begin = time.monotonic()
                        while at < end and (block := answer.read1(min(BLOCK, end - at))):
                            out.write(block)
                            at += len(block)
                            passed = time.monotonic() - begin
                            if stop.is_set() or (passed > PATIENCE and at - before < SLOWEST * passed):
                                break  # a new connection is often faster
                except (OSError, http.client.HTTPException) as problem:
                    error = problem
                failures = 0 if at > before else failures + 1
                if failures == TRIES:
                    raise DownloadError(f"{self.name}: {error}. Repeat the command to continue") from error
                if at < end:
                    time.sleep(pause * max(failures, 0.1))
        with self.lock:
            self.done.add(number)
            self.write_list()

    def write_list(self) -> None:
        new = self.list.with_name(self.list.name + ".new")
        new.write_text(json.dumps(sorted(self.done)))
        new.replace(self.list)

    def load_whole(self, pause: float) -> None:
        """For a server without ranges: every try begins at the start."""
        for attempt in range(1, TRIES + 1):
            size, error = 0, None
            try:
                with (
                    urllib.request.urlopen(self.url, timeout=120) as answer,
                    self.path.open("wb") as out,
                ):
                    while block := answer.read(BLOCK):
                        out.write(block)
                        size += len(block)
            except (OSError, http.client.HTTPException) as problem:
                error = problem
            if size == self.size or (self.size is None and size and error is None):
                return
            if attempt == TRIES:
                reason = error or "the connection ended early"
                raise DownloadError(f"{self.name}: {reason}. Repeat the command to continue")
            time.sleep(pause * attempt)

    def load_all(self, connections: int, pause: float) -> None:
        if self.size is None:
            self.path.touch()
            self.load_whole(pause)
            return
        # Before the first byte: segments arrive in any order, and a file without a list counts as written from the start.
        self.write_list()
        self.path.touch()
        stop = threading.Event()
        try:
            with ThreadPoolExecutor(max_workers=connections) as pool:
                waiting = [pool.submit(self.load, number, pause, stop) for number in self.missing]
                try:
                    for segment in as_completed(waiting):
                        segment.result()
                except BaseException:
                    stop.set()
                    pool.shutdown(wait=False, cancel_futures=True)
                    raise
        except _NoRangesError:
            self.load_whole(pause)

    def right(self, md5: str) -> bool:
        with self.path.open("rb") as stream:
            return hashlib.file_digest(stream, _md5).hexdigest() == md5

    def remove(self) -> None:
        self.path.unlink(missing_ok=True)
        self.list.unlink(missing_ok=True)
        self.done = set()


def _md5() -> "hashlib._Hash":
    return hashlib.md5(usedforsecurity=False)


def download(
    url: str, size: int | None, md5: str | None, target: Path, pause: float = 10, connections: int = 4
) -> None:
    """Download a file, or what is missing of it. It gets its name when it is complete and its checksum is right."""
    part = Part(url, size, target)
    for _ in range(2):  # a file with a wrong checksum is thrown away and fetched once more
        part.load_all(connections, pause)
        if md5 is None or part.right(md5):
            part.path.replace(target)
            part.list.unlink(missing_ok=True)
            return
        part.remove()
    raise DownloadError(f"{target.name}: the checksum is wrong, twice")
