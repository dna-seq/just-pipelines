import hashlib
import sys
import threading
import tomllib
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import ClassVar

import fetch_reference
import pytest
from pydantic import ValidationError

from just_pipelines.genomes import Genome
from just_pipelines.rundir import _genome_toml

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


class _Unreliable(BaseHTTPRequestHandler):
    """Sends at most 1000 bytes per connection, but announces the whole rest."""

    content = bytes(range(256)) * 10
    ranges: ClassVar[list[str | None]] = []

    def do_GET(self) -> None:
        wanted = self.headers.get("Range")
        self.ranges.append(wanted)
        rest = self.content[int(wanted.removeprefix("bytes=").rstrip("-")) :] if wanted else self.content
        self.send_response(206 if wanted else 200)
        self.send_header("Content-Length", str(len(rest)))
        self.end_headers()
        self.wfile.write(rest[:1000])

    def log_message(self, *_: object) -> None:
        pass


def test_broken_transfers_are_continued(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(fetch_reference.time, "sleep", lambda _: None)
    server = HTTPServer(("127.0.0.1", 0), _Unreliable)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        md5, _ = fetch_reference.download(f"http://127.0.0.1:{server.server_port}/x", tmp_path / "x")
        assert (tmp_path / "x").read_bytes() == _Unreliable.content
        assert md5 == hashlib.md5(_Unreliable.content).hexdigest()
        assert _Unreliable.ranges == [None, "bytes=1000-", "bytes=2000-"]
        with pytest.raises(SystemExit, match="could not be downloaded"):
            fetch_reference.download(f"http://127.0.0.1:{server.server_port}/x", tmp_path / "x", attempts=2)
    finally:
        server.shutdown()
        server.server_close()


def test_a_missing_local_file_is_named_at_once(tmp_path: Path) -> None:
    with pytest.raises(SystemExit, match="does not exist"):
        fetch_reference.download(str(tmp_path / "none.fa"), tmp_path / "x")
