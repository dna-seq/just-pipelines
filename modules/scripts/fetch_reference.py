"""Download the files of a genome profile and join them into one reference.

Writes ref.fa, contigs.tsv (name, length, non-N bases), nuclear.bed, mito.bed, genes.gtf and
blacklist.bed (both empty if the profile names none), and sources.json: what was downloaded, with checksums.
"""

import argparse
import gzip
import hashlib
import json
import tempfile
import tomllib
import urllib.request
from pathlib import Path
from typing import TextIO

from fasta import read_fasta, write_record


def download(url: str, target: Path) -> tuple[str, str]:
    """Save a URL or a local path and return its MD5 and SHA-256."""
    source = url if "://" in url else Path(url).resolve().as_uri()
    md5, sha256 = hashlib.md5(), hashlib.sha256()
    with urllib.request.urlopen(source, timeout=120) as response, target.open("wb") as out:
        while chunk := response.read(1 << 20):
            md5.update(chunk)
            sha256.update(chunk)
            out.write(chunk)
    return md5.hexdigest(), sha256.hexdigest()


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
) -> dict[str, tuple[int, int]]:
    """Write all sequences to `out`; return length and number of known bases of each."""
    contigs: dict[str, tuple[int, int]] = {}
    for source in sources:
        names = source.get("rename", {})
        before = len(contigs)
        with fetch(source, folder, record) as text:
            for original, sequence in read_fasta(text):
                name = names.get(original, original)
                if name in contigs:
                    raise SystemExit(f"Two sequences are called {name}")
                if source.get("length", len(sequence)) != len(sequence):
                    raise SystemExit(f"{name} has {len(sequence)} bases, not {source['length']}")
                unknown = sequence.count("N") + sequence.count("n")
                contigs[name] = (len(sequence), len(sequence) - unknown)
                write_record(out, name, sequence)
        if len(contigs) == before:
            raise SystemExit(f"{source['url']} holds no sequences")
    return contigs


def join_regions(
    sources: list[dict], folder: Path, record: list[dict], known: set[str], target: Path
) -> None:
    """Join GTF or BED files. Lines on sequences that are not in the reference are left out."""
    with target.open("w") as out:
        for source in sources:
            names = source.get("rename", {})
            kept, left_out = 0, set()
            with fetch(source, folder, record) as text:
                for line in text:
                    if line.startswith("#") or not line.strip():
                        continue
                    original, tab, rest = line.partition("\t")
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
            contigs = join_sequences(profile["sources"], folder, record, out)
        if mito_contig not in contigs:
            raise SystemExit(
                f"The reference has no mitochondrial sequence {mito_contig}. Add it as one more [[sources]], "
                "as genomes/dog.toml does."
            )
        for key, name in (("annotation", "genes.gtf"), ("blacklist", "blacklist.bed")):
            join_regions(profile.get(key, []), folder, record, set(contigs), args.outdir / name)

    rows = [f"{name}\t{length}\t{known}\n" for name, (length, known) in contigs.items()]
    (args.outdir / "contigs.tsv").write_text("".join(rows))
    beds = {name: f"{name}\t0\t{length}\n" for name, (length, _) in contigs.items()}
    (args.outdir / "nuclear.bed").write_text("".join(b for name, b in beds.items() if name != mito_contig))
    (args.outdir / "mito.bed").write_text(beds[mito_contig])
    (args.outdir / "sources.json").write_text(
        json.dumps({"assembly": profile["assembly"], "sources": record}, indent=2) + "\n"
    )
    part.rename(args.outdir / "ref.fa")
    print(f"{len(contigs)} sequences, {sum(length for length, _ in contigs.values()):,} bases")


if __name__ == "__main__":
    main()
