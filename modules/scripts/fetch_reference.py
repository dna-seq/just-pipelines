"""Download the files of a genome profile and join them into one reference.

Writes ref.fa, contigs.tsv (name, length, non-N bases), nuclear.bed, mito.bed, genes.gtf and
blacklist.bed (both empty if the profile names none), and sources.json: what was downloaded, with checksums.
"""

import argparse
import gzip
import hashlib
import http.client
import json
import shutil
import tempfile
import time
import tomllib
import urllib.error
import urllib.request
from pathlib import Path
from typing import TextIO

from fasta import read_fasta, write_record


def download(url: str, target: Path, attempts: int = 5) -> tuple[str, str]:
    """Save a URL or a local path and return its MD5 and SHA-256. A broken transfer is continued."""
    if "://" not in url and not Path(url).is_file():
        raise SystemExit(f"{url} does not exist")
    source = url if "://" in url else Path(url).resolve().as_uri()
    target.write_bytes(b"")
    for attempt in range(1, attempts + 1):
        have = target.stat().st_size
        request = urllib.request.Request(source, headers={"Range": f"bytes={have}-"} if have else {})
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                if have and response.status != 206:  # the server sends the whole file again
                    have = 0
                size = response.headers.get("Content-Length")
                with target.open("ab" if have else "wb") as out:
                    shutil.copyfileobj(response, out, 1 << 20)
            # Python reports a connection that closes too early as the normal end of the file.
            if size is None or target.stat().st_size == have + int(size):
                break
            problem = f"{target.stat().st_size:,} of {have + int(size):,} bytes"
        except urllib.error.HTTPError as error:
            if error.code < 500 and error.code != 429:
                raise SystemExit(f"{url}: {error}") from error
            problem = str(error)
        except (OSError, http.client.HTTPException) as error:
            problem = str(error)
        print(f"Transfer broke off ({problem}), attempt {attempt} of {attempts}", flush=True)
        if attempt == attempts:
            raise SystemExit(f"{url}: could not be downloaded")
        time.sleep(5 * attempt)
    with target.open("rb") as stream:
        md5 = hashlib.file_digest(stream, "md5").hexdigest()
        stream.seek(0)
        return md5, hashlib.file_digest(stream, "sha256").hexdigest()


def fetch(source: dict, folder: Path, record: list[dict]) -> TextIO:
    """Download one source, check it, note its checksums, and open it as text."""
    raw = folder / str(len(record))
    print(f"Downloading {source['url']}", flush=True)
    md5, sha256 = download(source["url"], raw)
    if source.get("md5", md5) != md5:
        raise SystemExit(f"{source['url']}: MD5 is {md5}, the profile expects {source['md5']}")
    record.append({"url": source["url"], "md5": md5, "sha256": sha256})
    with raw.open("rb") as stream:
        packed = stream.read(2) == b"\x1f\x8b"
    return gzip.open(raw, "rt", encoding="utf-8") if packed else raw.open(encoding="utf-8")


def join_sequences(
    sources: list[dict], folder: Path, record: list[dict], out: TextIO
) -> tuple[dict[str, tuple[int, int]], set[str]]:
    """Write all sequences to `out`; return length and number of known bases of each, and the names of decoys."""
    contigs: dict[str, tuple[int, int]] = {}
    decoys: set[str] = set()
    for source in sources:
        names, only = source.get("rename", {}), source.get("only", [])
        before = len(contigs)
        with fetch(source, folder, record) as text:
            for original, sequence in read_fasta(text):
                if only and original not in only:
                    continue
                name = names.get(original, original)
                if name in contigs:
                    raise SystemExit(f"Two sequences are called {name}")
                if source.get("length", len(sequence)) != len(sequence):
                    raise SystemExit(f"{name} has {len(sequence)} bases, not {source['length']}")
                for _, start, end in [part for part in source.get("mask", []) if part[0] == name]:
                    if not 0 <= start < end <= len(sequence):
                        raise SystemExit(f"mask: {name} has no part {start}-{end}")
                    sequence = sequence[:start] + "N" * (end - start) + sequence[end:]
                unknown = sequence.count("N") + sequence.count("n")
                contigs[name] = (len(sequence), len(sequence) - unknown)
                if source.get("decoy"):
                    decoys.add(name)
                write_record(out, name, sequence)
        missing = {names.get(name, name) for name in only} - set(contigs)
        missing |= {name for name, *_ in source.get("mask", [])} - set(contigs)
        if missing or len(contigs) == before:
            raise SystemExit(f"{source['url']} does not hold {', '.join(sorted(missing)) or 'any sequence'}")
    return contigs, decoys


def join_regions(
    sources: list[dict], folder: Path, record: list[dict], known: set[str], target: Path
) -> None:
    """Join GTF or BED files. Lines on sequences that are not in the reference are left out."""
    with target.open("w") as out:
        for source in sources:
            names, only = source.get("rename", {}), source.get("only", [])
            kept, left_out = 0, set()
            with fetch(source, folder, record) as text:
                for line in text:
                    if line.startswith("#") or not line.strip():
                        continue
                    original, tab, rest = line.partition("\t")
                    if only and original not in only:
                        continue
                    name = names.get(original, original)
                    if name not in known:
                        left_out.add(original)
                        continue
                    kept += 1
                    out.write(name + tab + rest)
            if not kept:
                raise SystemExit(f"{source['url']}: its sequence names do not occur in the reference")
            if left_out:
                print(
                    f"Not in the reference, left out: {', '.join(sorted(left_out)[:10])} ({len(left_out)} names)"
                )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("profile", type=Path, help="genome profile (TOML)")
    parser.add_argument("outdir", type=Path)
    args = parser.parse_args()

    profile = tomllib.loads(args.profile.read_text())
    mito_contig = profile["mito_contig"]
    record: list[dict[str, str]] = []
    part = args.outdir / "ref.fa.part"
    with tempfile.TemporaryDirectory(dir=args.outdir) as tmp:
        folder = Path(tmp)
        with part.open("w") as out:
            contigs, decoys = join_sequences(profile["sources"], folder, record, out)
        if mito_contig not in contigs:
            raise SystemExit(
                f"The reference has no mitochondrial sequence {mito_contig}. Add it as one more [[sources]], "
                "as genomes/dog.toml does."
            )
        for key, name in (("annotation", "genes.gtf"), ("blacklist", "blacklist.bed")):
            join_regions(profile.get(key, []), folder, record, set(contigs), args.outdir / name)

    left_out = {mito_contig, *decoys}
    rows = [f"{name}\t{length}\t{known}\n" for name, (length, known) in contigs.items()]
    (args.outdir / "contigs.tsv").write_text("".join(rows))
    beds = {name: f"{name}\t0\t{length}\n" for name, (length, _) in contigs.items()}
    (args.outdir / "nuclear.bed").write_text("".join(b for name, b in beds.items() if name not in left_out))
    (args.outdir / "mito.bed").write_text(beds[mito_contig])
    (args.outdir / "sources.json").write_text(
        json.dumps({"assembly": profile["assembly"], "sources": record}, indent=2) + "\n"
    )
    part.rename(args.outdir / "ref.fa")
    print(f"{len(contigs)} sequences, {sum(length for length, _ in contigs.values()):,} bases")


if __name__ == "__main__":
    main()
