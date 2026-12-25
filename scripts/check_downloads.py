#!/usr/bin/env -S uv run
"""Check that every file named in the genome profiles can still be downloaded. Only their first bytes are fetched."""

import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from just_pipelines.genomes import known_genomes, load_genome


def problem(url: str) -> str | None:
    text = None
    for attempt in range(4):
        time.sleep(3 * attempt)  # NCBI refuses more than three requests in a second
        try:
            request = urllib.request.Request(url, headers={"Range": "bytes=0-99"})
            with urllib.request.urlopen(request, timeout=60) as answer:
                if answer.read(1):
                    return None
            text = "empty"
        except OSError as error:
            text = str(error)
    return text


def main() -> None:
    users: dict[str, list[str]] = {}
    for name in known_genomes():
        genome, _ = load_genome(name)
        for source in (*genome.sources, *genome.annotation, *genome.blacklist):
            if "://" in source.url:
                users.setdefault(source.url, []).append(name)
    with ThreadPoolExecutor(4) as pool:
        problems = {url: text for url, text in zip(users, pool.map(problem, users), strict=True) if text}
    for url, text in problems.items():
        print(f"{', '.join(users[url])}: {url}: {text}")
    print(f"{len(users) - len(problems)} of {len(users)} files can be downloaded")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
