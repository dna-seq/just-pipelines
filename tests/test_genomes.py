import hashlib
import random
import subprocess
import sys
import threading
import tomllib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import downloads
import fetch_reference
import pytest
from pydantic import ValidationError

from just_pipelines.genomes import Genome
from just_pipelines.pipelines import load_pipeline
from just_pipelines.rundir import _genome_toml, init_reference

MINIMAL = {
    "name": "x",
    "scientific_name": "X",
    "assembly": "x1",
    "mito_contig": "MT",
    "autosome_pattern": "^[0-9]+$",
    "sources": [{"url": "x.fa"}],
}


def test_mito_mask_takes_positions_and_ranges() -> None:
    genome = Genome.model_validate(MINIMAL | {"mito_mask": [7, [3, 5], 4]})
    assert genome.mito_mask_positions == [3, 4, 5, 7]
    assert tomllib.loads(_genome_toml(genome))["mito_mask"] == [7, [3, 5], 4]


@pytest.mark.parametrize("entry", [0, [5, 3], [0, 3], [1, 2, 3]])
def test_wrong_mito_masks_are_refused(entry: object) -> None:
    with pytest.raises(ValidationError):
        Genome.model_validate(MINIMAL | {"mito_mask": [entry]})


def _profile(folder: Path, text: str) -> Path:
    (folder / "nuclear.fa").write_text(">1 first\nACGTN\n>Y\nAC\n")
    (folder / "mito.fa").write_text(">NC_1.1 mitochondrion\nACGTACGT\n")
    (folder / "old.gtf").write_text(
        '#!old release\n1\tE\texon\t1\t2\t.\t+\t.\tgene_id "OLD";\n'
        'NC_1.1\tE\texon\t1\t4\t.\t+\t.\tgene_id "MITO";\n'
    )
    (folder / "profile.toml").write_text(f'assembly = "x1"\nmito_contig = "MT"\n{text}')
    return folder / "profile.toml"


def _build(profile: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    out = profile.parent / "out"
    out.mkdir()
    monkeypatch.chdir(profile.parent)
    monkeypatch.setattr(sys, "argv", ["fetch_reference.py", str(profile), str(out)])
    fetch_reference.main()
    return out


MITO = '[[sources]]\nurl = "mito.fa"\nrename = { "NC_1.1" = "MT" }\n'


def test_only_takes_some_sequences_and_their_genes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    text = f'[[sources]]\nurl = "nuclear.fa"\nonly = ["1"]\n{MITO}'
    text += '[[annotation]]\nurl = "old.gtf"\nonly = ["NC_1.1"]\nrename = { "NC_1.1" = "MT" }\n'
    out = _build(_profile(tmp_path, text), monkeypatch)
    assert (out / "contigs.tsv").read_text() == "1\t5\t4\nMT\t8\t8\n"
    assert (out / "genes.gtf").read_text() == 'MT\tE\texon\t1\t4\t.\t+\t.\tgene_id "MITO";\n'


def test_a_sequence_named_in_only_must_exist(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    text = f'[[sources]]\nurl = "nuclear.fa"\nonly = ["1", "X"]\n{MITO}'
    with pytest.raises(SystemExit, match="does not hold X"):
        _build(_profile(tmp_path, text), monkeypatch)


def test_masked_parts_become_n(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    text = f'[[sources]]\nurl = "nuclear.fa"\nmask = [["1", 1, 3], ["Y", 0, 1]]\n{MITO}'
    out = _build(_profile(tmp_path, text), monkeypatch)
    assert (out / "ref.fa").read_text() == ">1\nANNTN\n>Y\nNC\n>MT\nACGTACGT\n"
    assert (out / "contigs.tsv").read_text() == "1\t5\t2\nY\t2\t1\nMT\t8\t8\n"


def test_no_variants_are_called_on_decoys(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    text = f'[[sources]]\nurl = "nuclear.fa"\nonly = ["1"]\n{MITO}'
    text += '[[sources]]\nurl = "nuclear.fa"\nonly = ["Y"]\nrename = { "Y" = "EBV" }\ndecoy = true\n'
    out = _build(_profile(tmp_path, text), monkeypatch)
    assert (out / "contigs.tsv").read_text() == "1\t5\t4\nMT\t8\t8\nEBV\t2\t2\n"
    assert (out / "nuclear.bed").read_text() == "1\t0\t5\n"


@pytest.mark.parametrize("part", ['["1", 3, 6]', '["Z", 0, 1]'])
def test_a_mask_outside_of_the_sequences_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, part: str
) -> None:
    text = f'[[sources]]\nurl = "nuclear.fa"\nmask = [{part}]\n{MITO}'
    with pytest.raises(SystemExit, match=r"mask: 1 has no part|does not hold Z"):
        _build(_profile(tmp_path, text), monkeypatch)


def test_a_wrong_checksum_stops_the_download(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    text = f'[[sources]]\nurl = "nuclear.fa"\nmd5 = "{"0" * 32}"\n{MITO}'
    with pytest.raises(SystemExit, match="the profile expects"):
        _build(_profile(tmp_path, text), monkeypatch)


class _Server(ThreadingHTTPServer):
    """Sends its content, but at most so many bytes for each connection, although it announces all of them."""

    content = random.Random(1).randbytes(300_000)
    most = 1 << 30
    ranges = True
    size = True
    changed = "Thu, 26 Mar 2026 14:40:54 GMT"
    asked: list[str | None]


class _Handler(BaseHTTPRequestHandler):
    server: _Server

    def do_GET(self) -> None:
        wanted = self.headers.get("Range")
        self.server.asked.append(wanted)
        if self.path != "/x":
            self.send_error(404)
            return
        content, ranges = self.server.content, wanted is not None and self.server.ranges
        first, last = map(int, wanted.removeprefix("bytes=").split("-")) if ranges else (0, len(content) - 1)
        data = content[first : last + 1]
        self.send_response(206 if ranges else 200)
        if ranges:
            self.send_header("Content-Range", f"bytes {first}-{last}/{len(content)}")
        if self.server.size:
            self.send_header("Content-Length", str(len(data)))
        self.send_header("Last-Modified", self.server.changed)
        self.end_headers()
        self.wfile.write(data[: self.server.most])

    def log_message(self, *_: object) -> None:
        pass


@pytest.fixture
def server(monkeypatch: pytest.MonkeyPatch):
    for name in ("http_proxy", "HTTP_PROXY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(downloads.time, "sleep", lambda _: None)
    with _Server(("127.0.0.1", 0), _Handler) as running:
        running.asked = []
        threading.Thread(target=running.serve_forever, daemon=True).start()
        yield running
        running.shutdown()


def _url(server: _Server, path: str = "x") -> str:
    return f"http://127.0.0.1:{server.server_port}/{path}"


def _md5(content: bytes) -> str:
    return hashlib.md5(content, usedforsecurity=False).hexdigest()


def test_many_broken_connections_are_no_reason_to_give_up(server: _Server, tmp_path: Path) -> None:
    server.most = 10_000  # 30 connections, each brings something
    file = fetch_reference.download(_url(server), tmp_path, _md5(server.content))
    assert file.read_bytes() == server.content
    assert len(server.asked) > 5 * downloads.TRIES


def test_a_new_run_goes_on_where_the_last_one_stopped(
    server: _Server, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(downloads, "SEGMENT", 100_000)
    server.most = 0
    with pytest.raises(SystemExit, match="could not be downloaded"):
        fetch_reference.download(_url(server), tmp_path)
    (part,) = tmp_path.glob("*.part")
    part.write_bytes(server.content[:200_000] + bytes(100_000))
    part.with_name(part.name + ".json").write_text("[0, 1]")
    server.most = 1 << 30
    server.asked.clear()
    file = fetch_reference.download(_url(server), tmp_path)
    assert file.read_bytes() == server.content
    assert server.asked == ["bytes=0-0", "bytes=200000-299999"]
    server.asked.clear()
    assert fetch_reference.download(_url(server), tmp_path) == file and server.asked == ["bytes=0-0"]
    # Another version of the file on the server is not joined with parts of the old one.
    server.changed, server.content = "Fri, 27 Mar 2026 00:00:00 GMT", server.content[::-1]
    assert fetch_reference.download(_url(server), tmp_path).read_bytes() == server.content


@pytest.mark.parametrize("size", [True, False])
def test_a_server_without_ranges(server: _Server, tmp_path: Path, size: bool) -> None:
    server.ranges, server.size = False, size  # as NCBI's efetch, which does not say the size either
    for _ in range(2):
        assert fetch_reference.download(_url(server), tmp_path).read_bytes() == server.content


def test_a_file_that_does_not_exist_is_named_at_once(server: _Server, tmp_path: Path) -> None:
    with pytest.raises(SystemExit, match="404"):
        fetch_reference.download(_url(server, "none"), tmp_path)
    assert len(server.asked) == 1


def test_a_wrong_checksum_of_a_download_leaves_nothing(server: _Server, tmp_path: Path) -> None:
    with pytest.raises(SystemExit, match="checksum is wrong, twice"):
        fetch_reference.download(_url(server), tmp_path, "0" * 32)
    assert not list(tmp_path.iterdir())


def test_the_step_works_as_a_script_in_the_folder_of_a_reference(server: _Server, tmp_path: Path) -> None:
    """In the container there is no package just_pipelines, only the scripts that were copied."""
    server.content = b">1\n" + b"ACGT" * 50_000 + b"\n>MT\nACGTACGT\n"
    server.most = 70_000
    source = {"url": _url(server), "md5": _md5(server.content)}
    genome = Genome.model_validate(MINIMAL | {"sources": [source]})
    folder = tmp_path / "ref"
    init_reference(genome, [load_pipeline("dna")], folder)
    command = [sys.executable, "-S", "scripts/fetch_reference.py", "genome.toml", "."]
    subprocess.run(command, cwd=folder, check=True, capture_output=True)
    assert (folder / "contigs.tsv").read_text() == "1\t200000\t200000\nMT\t8\t8\n"
    assert not (folder / "downloads").exists()


def test_files_that_are_there_already_are_not_downloaded(server: _Server, tmp_path: Path) -> None:
    """Only with the name and the MD5 of the profile; anything else is downloaded, and the log says why."""
    server.content = b">1\n" + b"ACGT" * 50 + b"\n>MT\nACGTACGT\n"
    mine = tmp_path / "my files"
    mine.mkdir()
    profile = MINIMAL | {"sources": [{"url": _url(server), "md5": _md5(server.content)}]}
    folder = tmp_path / "ref"
    init_reference(Genome.model_validate(profile), [load_pipeline("dna")], folder, files_dir=mine)
    config = tomllib.loads((folder / "main.oxoflow").read_text())["config"]
    assert config["files"] == str(mine) and str(mine) in config["binds"]

    def fetch() -> str:
        command = [
            sys.executable,
            "-S",
            "scripts/fetch_reference.py",
            "genome.toml",
            ".",
            "--files",
            str(mine),
        ]
        done = subprocess.run(command, cwd=folder, check=True, capture_output=True, text=True)
        assert (folder / "contigs.tsv").read_text() == "1\t200\t200\nMT\t8\t8\n"
        return done.stdout

    assert "Downloading" in fetch() and server.asked
    (mine / "x").write_bytes(b">1\nAC\n")
    assert "is not used: its MD5" in fetch()
    server.asked.clear()
    (mine / "x").write_bytes(server.content)
    assert "Taking" in fetch() and not server.asked
    assert (mine / "x").read_bytes() == server.content


def test_a_folder_of_files_must_exist(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="is not a folder"):
        init_reference(Genome.model_validate(MINIMAL), [], tmp_path / "ref", files_dir=tmp_path / "none")


def test_a_missing_local_file_is_named_at_once(tmp_path: Path) -> None:
    with pytest.raises(SystemExit, match="does not exist"):
        fetch_reference.download(str(tmp_path / "none.fa"), tmp_path)


def test_the_name_of_a_file_comes_from_the_address(tmp_path: Path) -> None:
    (tmp_path / "a+b.fa").write_bytes(b">1\nAC\n")
    md5 = _md5(b">1\nAC\n")
    assert fetch_reference.on_disk("https://x.org/y/a%2Bb.fa?z=1", md5, tmp_path) == tmp_path / "a+b.fa"
    assert fetch_reference.on_disk("https://x.org/y/a%2Bb.fa", None, tmp_path) is None
    assert fetch_reference.on_disk("https://x.org/", md5, tmp_path) is None
