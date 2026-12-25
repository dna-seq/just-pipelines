#!/usr/bin/env python3
"""Compare every pinned tool version with the newest stable release.

    python3 scripts/check_versions.py [REPOSITORY]

The pins are read from the files that use them, never repeated here. Only public APIs are
asked. GITHUB_TOKEN is optional and raises GitHub's limit of 60 requests an hour.

Exit code: 0 all current, 1 something is behind, withdrawn or mislabelled, 2 a check could not run.
"""

import json
import os
import re
import sys
import tomllib
import urllib.parse
import urllib.request
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

GITHUB = "https://api.github.com/repos"
HUB = "https://hub.docker.com/v2/repositories"
RELEASE_URL = re.compile(
    r"github\.com/([\w.-]+/[\w.-]+)/(?:releases/download/|archive/refs/tags/)v?(\d+(?:\.\d+)+)(?:/|\.tar)"
)
CRATE = re.compile(r"\b([a-z][\w-]*)@(\d+(?:\.\d+)+)")
BASE_IMAGE = re.compile(
    r"^(?:FROM|From:|COPY --from=)\s*([\w./-]+)(?::([\w.-]+))?(?:@(sha256:[0-9a-f]{64}))?"
)
HUB_IMAGE = re.compile(r"(?:docker\.io/)?([\w-]+/[\w.-]+)(?::([\w.-]+))?(?:@(sha256:[0-9a-f]{64}))?")
OPTIONAL = {"broadinstitute/gatk": "optional: only for mito_caller = mutect2"}
FAILURES = ("BEHIND", "YANKED", "MISMATCH")


@dataclass(frozen=True)
class Pin:
    tool: str
    version: str
    where: str
    source: str  # github, crates, pypi, hub, ensembl
    name: str  # what the source calls it
    digest: str = ""


@dataclass(frozen=True)
class Latest:
    version: str
    date: str = ""
    note: str = ""
    yanked: bool = False
    digest: str = ""  # what the pinned image tag points to now


def fetch(url: str) -> bytes:
    headers = {"User-Agent": "check-versions-script"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
        return response.read()


def get(url: str):
    return json.loads(fetch(url))


def key(version: str) -> tuple[int, ...]:
    """Numbers of a version for sorting. 4.7 and 4.7.0.0 are the same."""
    numbers = [int(part) for part in re.findall(r"\d+", version)]
    while numbers and numbers[-1] == 0:
        numbers.pop()
    return tuple(numbers)


def is_stable(version: str) -> bool:
    return re.fullmatch(r"\d+(?:\.\d+)*", version) is not None


# ---------------------------------------------------------------------------- where the pins are


def container_pins(path: Path) -> list[Pin]:
    """Downloads, crates and base images of a Containerfile."""
    where = f"{path.parent.name}/{path.name}"
    text = path.read_text()
    pins = [Pin(repo.split("/")[1], v, where, "github", repo) for repo, v in RELEASE_URL.findall(text)]
    comment = ""
    for line in text.splitlines():
        if "cargo install" in line:
            pins += [Pin(name, v, where, "crates", name) for name, v in CRATE.findall(line)]
        image = BASE_IMAGE.match(line)
        if image and "/" in image[1]:
            # A digest says nothing to a reader, so the line above it names the tag.
            named = re.fullmatch(r"#\s*[\w./-]+:([\w.-]+)", comment)
            tag = image[2] or (named[1] if named else "")
            name = image[1].removeprefix("docker.io/")
            source, name = (
                ("github", name.removeprefix("ghcr.io/")) if name.startswith("ghcr.io/") else ("hub", name)
            )
            digest = (image[3] or "") if source == "hub" else ""
            pins.append(Pin(f"{name.split('/')[-1]} image", tag, where, source, name, digest))
        comment = line.strip()
    return pins


def pipeline_pins(path: Path) -> tuple[list[Pin], list[str]]:
    """Ready-made images in the [containers] table of a pipeline.toml."""
    where = f"{path.parent.name}/{path.name}"
    pins, notes = [], []
    for tool, container in tomllib.loads(path.read_text()).get("containers", {}).items():
        if "image" not in container:
            continue  # built from containers/, see container_pins
        image = HUB_IMAGE.fullmatch(container["image"])
        if image:
            version = container.get("version") or image[2] or ""
            pins.append(Pin(f"{tool} image", version, where, "hub", image[1], image[3] or ""))
        else:
            notes.append(f"{where}: {tool} is not a Docker Hub image, skipped")
    return pins, notes


def read_pins(repo: Path) -> tuple[list[Pin], list[str]]:
    pins: list[Pin] = []
    notes: list[str] = []

    recipes = sorted((repo / "containers").glob("*/Containerfile"))
    for recipe in recipes:
        pins += container_pins(recipe)
    if not recipes:
        notes.append("containers/: no NAME/Containerfile found, skipped")

    runner = repo / "scripts" / "get-oxo-flow.sh"
    if runner.is_file():
        text = runner.read_text()
        version = re.search(r"^VERSION=([\d.]+)", text, re.MULTILINE)
        source = re.search(r"github\.com/([\w.-]+/[\w.-]+)/releases/", text)
        if version and source:
            pins.append(Pin(source[1].split("/")[1], version[1], runner.name, "github", source[1]))
        else:
            notes.append(f"{runner.name}: no VERSION= or GitHub address found, skipped")
    else:
        notes.append("scripts/get-oxo-flow.sh not found, skipped")

    for listed in sorted((repo / "containers").glob("*/requirements.in")):
        where = f"{listed.parent.name}/{listed.name}"
        for line in listed.read_text().splitlines():
            requirement = line.split("#")[0].strip()
            if not requirement:
                continue
            exact = re.fullmatch(r"([\w.-]+)(?:\[[\w,.-]+\])?==([\w.]+)", requirement)
            if exact:
                pins.append(Pin(exact[1], exact[2], where, "pypi", exact[1]))
            else:
                notes.append(f"{where}: {requirement!r} is not pinned with ==, skipped")

    for genome in sorted((repo / "genomes").glob("*.toml")):
        for release in sorted(set(re.findall(r"ensembl\.org/pub/release-(\d+)/", genome.read_text()))):
            pins.append(Pin(f"Ensembl ({genome.stem})", release, genome.name, "ensembl", "ensembl"))

    for pipeline in sorted((repo / "pipelines").glob("*/pipeline.toml")):
        found, problems = pipeline_pins(pipeline)
        pins += found
        notes += problems
    if "google/deepvariant" not in {pin.name for pin in pins}:
        notes.append("google/deepvariant: no image in pipelines/*/pipeline.toml, skipped")
    return list(dict.fromkeys(pins)), notes


# ------------------------------------------------------------------------ what the newest one is


def latest_github(pin: Pin) -> Latest:
    releases = {
        release["tag_name"].removeprefix("v"): release["published_at"][:10]
        for release in get(f"{GITHUB}/{pin.name}/releases?per_page=100")
        if not release["draft"] and not release["prerelease"]
    }
    # Not GitHub's "latest": projects also publish fixes of older series on the same day.
    newest = max(filter(is_stable, releases), key=key)
    archived = get(f"{GITHUB}/{pin.name}")["archived"]
    return Latest(newest, releases[newest], "repository is archived" if archived else "")


def latest_crate(pin: Pin) -> Latest:
    found = get(f"https://crates.io/api/v1/crates/{pin.name}")
    versions = {version["num"]: version for version in found["versions"]}
    newest = max((v for v, d in versions.items() if is_stable(v) and not d["yanked"]), key=key)
    return Latest(newest, versions[newest]["created_at"][:10], yanked=versions[pin.version]["yanked"])


def latest_pypi(pin: Pin) -> Latest:
    files = {
        version: f for version, f in get(f"https://pypi.org/pypi/{pin.name}/json")["releases"].items() if f
    }
    usable = [v for v, f in files.items() if is_stable(v) and not all(file["yanked"] for file in f)]
    newest = max(usable, key=key)
    withdrawn = all(file["yanked"] for file in files[pin.version])
    return Latest(newest, files[newest][0]["upload_time"][:10], yanked=withdrawn)


def latest_image(pin: Pin) -> Latest:
    """Newest tag of the same kind: 1.100-trixie is compared with 1.101-trixie, not with 1.101."""
    number = re.match(r"\d+(?:\.\d+)*", pin.version)
    if not number:
        raise ValueError(f"tag {pin.version!r} does not start with a number")
    suffix = pin.version[number.end() :]
    kind = re.compile(r"\d+" + r"\.\d+" * number[0].count(".") + re.escape(suffix))
    query = urllib.parse.urlencode({"page_size": 100, "ordering": "last_updated", "name": suffix.strip("-")})
    tags = {tag["name"]: tag for tag in get(f"{HUB}/{pin.name}/tags?{query}")["results"]}
    pinned = tags.get(pin.version) or get(f"{HUB}/{pin.name}/tags/{pin.version}")
    newest = max([tag for tag in tags if kind.fullmatch(tag)] + [pin.version], key=key)
    pushed = (tags.get(newest) or pinned)["last_updated"][:10]
    return Latest(newest, pushed, digest=pinned["digest"])


def latest_ensembl(_: Pin) -> Latest:
    release = max(get("https://rest.ensembl.org/info/data?content-type=application/json")["releases"])
    return Latest(str(release), note="116 is the last release of this site; new data: beta.ensembl.org")


SOURCES: dict[str, Callable[[Pin], Latest]] = {
    "github": latest_github,
    "crates": latest_crate,
    "pypi": latest_pypi,
    "hub": latest_image,
    "ensembl": latest_ensembl,
}


def compare(pin: Pin) -> tuple[Pin, str, Latest]:
    if not pin.version:
        return pin, "UNKNOWN", Latest("?", note="the line names no version")
    try:
        latest = SOURCES[pin.source](pin)
    except (OSError, ValueError, KeyError) as error:  # OSError covers every network failure
        limited = getattr(error, "code", 0) in (403, 429) and pin.source == "github"
        hint = "GitHub's limit is used up: wait an hour or set GITHUB_TOKEN"
        return pin, "UNKNOWN", Latest("?", note=hint if limited else f"{type(error).__name__}: {error}")
    if latest.yanked:
        return pin, "YANKED", latest
    # The Python series is chosen in pyproject.toml, so a newer one is worth a note, not a failure.
    if pin.name == "library/python" and key(latest.version) > key(pin.version):
        latest = Latest(pin.version, "", f"newest series: {latest.version}", digest=latest.digest)
    if key(latest.version) > key(pin.version):
        return pin, "BEHIND", latest
    if pin.digest and latest.digest and pin.digest != latest.digest:
        # Base images are rebuilt under the same tag. A release of a tool should never change.
        if pin.name.startswith("library/"):
            return pin, "ok", Latest(latest.version, latest.date, "rebuilt since: take the new digest")
        return pin, "MISMATCH", Latest(latest.version, latest.date, "the digest is not that of this version")
    return pin, "ok", latest


def main() -> int:
    repo = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    pins, notes = read_pins(repo)
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(compare, pins))

    rows = [("TOOL", "PINNED", "NEWEST", "RELEASED", "STATUS", "PINNED IN", "NOTE")]
    for pin, status, new in results:
        note = "; ".join(filter(None, (new.note, OPTIONAL.get(pin.name))))
        rows.append((pin.tool, pin.version or "?", new.version, new.date, status, pin.where, note))
    widths = [max(len(row[i]) for row in rows) for i in range(len(rows[0]))]
    for row in rows:
        print("  ".join(cell.ljust(width) for cell, width in zip(row, widths, strict=True)).rstrip())
    for note in notes:
        print(f"note: {note}")

    states = [status for _, status, _ in results]
    if any(status in FAILURES for status in states):
        return 1
    return 2 if "UNKNOWN" in states or not pins else 0


if __name__ == "__main__":
    sys.exit(main())
