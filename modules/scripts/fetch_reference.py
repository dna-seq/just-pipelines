"""Download the files of a genome profile and join them into one reference.

Writes ref.fa, contigs.tsv (name, length, non-N bases), nuclear.bed, mito.bed, genes.gtf and
blacklist.bed (both empty if the profile names none), and sources.json: what was downloaded, with checksums.
"""

import argparse
import gzip
import hashlib
import json
import shutil
import tomllib
from pathlib import Path
from typing import TextIO
from urllib.parse import unquote, urlsplit

import downloads
from fasta import read_fasta, write_record


def download(url: str, folder: Path, md5: str | None = None, pause: float = 10) -> Path:
    """Save a URL or a local path in the folder. What an earlier, interrupted run saved there is continued."""
    if "://" not in url:
        if not Path(url).is_file():
            raise SystemExit(f"{url} does not exist")
        return Path(url)
    try:
        remote = downloads.ask(url, pause)
        # A file that changed on the server gets another name, so parts of two versions are never joined.
        version = hashlib.sha256(f"{url} {remote.size} {remote.changed}".encode()).hexdigest()[:16]
        target = folder / version
        if not target.is_file() or remote.size is None:  # without a size nobody knows if it is the same
            downloads.download(url, remote.size, md5, target, pause)
    except downloads.DownloadError as error:
        raise SystemExit(f"{url}: could not be downloaded: {error}") from error
    return target


def on_disk(url: str, md5: str | None, files: Path | None) -> Path | None:
    """The file of a URL if it lies in the folder `files` under the same name and has the MD5 of the profile."""
    if not files or "://" not in url:
        return None
    there = files / Path(unquote(urlsplit(url).path)).name
    if not there.is_file():
        return None
    if not md5:
        print(f"{there} is not used: the profile has no MD5 to check it with", flush=True)
        return None
    if (found := checksums(there)[0]) != md5:
        print(f"{there} is not used: its MD5 is {found}, the profile expects {md5}", flush=True)
        return None
    return there


def checksums(file: Path) -> tuple[str, str]:
    """MD5 and SHA-256."""
    with file.open("rb") as stream:
        md5 = hashlib.file_digest(stream, "md5").hexdigest()
        stream.seek(0)
        return md5, hashlib.file_digest(stream, "sha256").hexdigest()


def fetch(source: dict, folder: Path, record: list[dict], files: Path | None = None) -> TextIO:
    """Download one source or take it from `files`, check it, note its checksums, and open it as text."""
    raw = on_disk(source["url"], source.get("md5"), files)
    if raw:
        print(f"Taking {raw} for {source['url']}", flush=True)
    else:
        print(f"Downloading {source['url']}", flush=True)
        raw = download(source["url"], folder, source.get("md5"))
    md5, sha256 = checksums(raw)
    if source.get("md5", md5) != md5:
        if raw.parent == folder:
            raw.unlink()
        raise SystemExit(f"{source['url']}: MD5 is {md5}, the profile expects {source['md5']}")
    record.append({"url": source["url"], "md5": md5, "sha256": sha256})
    with raw.open("rb") as stream:
        packed = stream.read(2) == b"\x1f\x8b"
    return gzip.open(raw, "rt", encoding="utf-8") if packed else raw.open(encoding="utf-8")


def join_sequences(
    sources: list[dict], folder: Path, record: list[dict], out: TextIO, files: Path | None = None
) -> tuple[dict[str, tuple[int, int]], set[str]]:
    """Write all sequences to `out`; return length and number of known bases of each, and the names of decoys."""
    contigs: dict[str, tuple[int, int]] = {}
    decoys: set[str] = set()
    for source in sources:
        names, only = source.get("rename", {}), source.get("only", [])
        before = len(contigs)
        with fetch(source, folder, record, files) as text:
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
    sources: list[dict],
    folder: Path,
    record: list[dict],
    known: set[str],
    target: Path,
    files: Path | None = None,
) -> None:
    """Join GTF or BED files. Lines on sequences that are not in the reference are left out."""
    with target.open("w") as out:
        for source in sources:
            names, only = source.get("rename", {}), source.get("only", [])
            kept, left_out = 0, set()
            with fetch(source, folder, record, files) as text:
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
    parser.add_argument("--files", default="", help="folder to look in for the files before a download")
    args = parser.parse_args()

    files = Path(args.files) if args.files else None
    profile = tomllib.loads(args.profile.read_text())
    mito_contig = profile["mito_contig"]
    record: list[dict[str, str]] = []
    part = args.outdir / "ref.fa.part"
    folder = args.outdir / "downloads"  # stays if this step is stopped, to go on from there
    folder.mkdir(exist_ok=True)
    with part.open("w") as out:
        contigs, decoys = join_sequences(profile["sources"], folder, record, out, files)
    if mito_contig not in contigs:
        raise SystemExit(
            f"The reference has no mitochondrial sequence {mito_contig}. Add it as one more [[sources]], "
            "as genomes/dog.toml does."
        )
    for key, name in (("annotation", "genes.gtf"), ("blacklist", "blacklist.bed")):
        join_regions(profile.get(key, []), folder, record, set(contigs), args.outdir / name, files)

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
    shutil.rmtree(folder)
    print(f"{len(contigs)} sequences, {sum(length for length, _ in contigs.values()):,} bases")


if __name__ == "__main__":
    main()
