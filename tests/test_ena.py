import hashlib
import json
import threading
import urllib.error
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from just_pipelines import downloads, ena
from just_pipelines.pipelines import load_pipeline
from just_pipelines.samples import read_sheet

DATA = bytes(range(256)) * 5000
MD5 = hashlib.md5(DATA, usedforsecurity=False).hexdigest()


def record(run: str, fastq: list[str], submitted: list[str] | None = None, **more: str) -> dict[str, str]:
    """A line of ENA's table."""
    line = {
        "run_accession": run,
        "sample_accession": f"SAMEA{run[3:]}",
        "scientific_name": "Canis lupus familiaris",
    }
    for kind, names in (("fastq", fastq), ("submitted", submitted or [])):
        line |= {
            f"{kind}_ftp": ";".join(f"{ena.HOST}vol1/{run}/{name}" for name in names),
            f"{kind}_md5": ";".join(MD5 for _ in names),
            f"{kind}_bytes": ";".join(str(len(DATA)) for _ in names),
        }
    return line | more


def names(run: ena.Run) -> list[str]:
    return [file.path.name for file in run.files]


def test_pairs_are_seen_from_the_files_and_reads_without_mate_left_out() -> None:
    run = ena.parse_run(
        record("ERR1", ["ERR1.fastq.gz", "ERR1_1.fastq.gz", "ERR1_2.fastq.gz"], library_layout="SINGLE")
    )
    assert names(run) == ["ERR1_1.fastq.gz", "ERR1_2.fastq.gz"]
    assert run.left_out == ("ERR1.fastq.gz",)
    assert names(ena.parse_run(record("ERR1", ["ERR1.fastq.gz"]))) == ["ERR1.fastq.gz"]
    with pytest.raises(ena.EnaError, match="cannot tell"):
        ena.parse_run(record("ERR1", ["ERR1_1.fastq.gz", "ERR1_3.fastq.gz"]))


def test_submitted_files() -> None:
    line = record("ERR1", ["ERR1.fastq.gz"], ["my dog, 1.bam", "my dog, 1.bam.bai"])
    run = ena.parse_run(line, "submitted")
    assert names(run) == ["my_dog__1.bam"]
    assert run.is_alignment and not run.left_out
    assert "my%20dog%2C%201.bam" in run.files[0].url


def test_other_servers_are_refused() -> None:
    line = record("ERR1", ["ERR1.fastq.gz"]) | {"fastq_ftp": "example.org/ERR1.fastq.gz"}
    with pytest.raises(ena.EnaError, match="unexpected address"):
        ena.parse_run(line)


def test_wrong_accession() -> None:
    with pytest.raises(ena.EnaError, match="is no accession"):
        ena.find_runs("ERR1&x=1")


def sra_run() -> ena.Run:
    file = ena.RemoteFile(ena.NCBI_HOST + "SRR1", MD5, len(DATA), Path("SRR1/SRR1.sra"))
    return ena.Run("SRR1", "SAMN1", "dog", "Canis lupus familiaris", "WGS", "ILLUMINA", 0, (file,))


@pytest.mark.parametrize(
    ("line", "source", "expected"),
    [
        (record("SRR1", ["SRR1_1.fastq.gz", "SRR1_2.fastq.gz"], ["x.bam"]), "auto", "SRR1_1.fastq.gz"),
        (record("SRR1", [], ["x.bam"]), "auto", "x.bam"),
        (record("SRR1", [], ["x.cram"]), "auto", "SRR1.sra"),
        (record("SRR1", []), "auto", "SRR1.sra"),
        (None, "auto", "SRR1.sra"),
        (record("SRR1", []), "ebi", None),
        (None, "ebi", None),
        (record("SRR1", ["SRR1.fastq.gz"]), "ncbi", "SRR1.sra"),
    ],
)
def test_ebi_comes_before_ncbi(
    monkeypatch: pytest.MonkeyPatch, line: dict[str, str] | None, source: str, expected: str | None
) -> None:
    monkeypatch.setattr(ena, "_ena_records", lambda _: [line] if line else [])
    monkeypatch.setattr(ena, "_ncbi_runs", lambda _: [sra_run()])
    if expected is None:
        with pytest.raises(ena.EnaError):
            ena.find_runs("SRR1", source=source)
    else:
        assert names(ena.find_runs("SRR1", source=source)[0])[0] == expected


def test_ncbi_file_without_qualities_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    lite = {"type": "sralite", "md5": MD5, "size": 1, "locations": [{"link": ena.NCBI_HOST + "SRR1"}]}
    monkeypatch.setattr(ena, "get", lambda *_: json.dumps({"result": [{"files": [lite]}]}))
    with pytest.raises(ena.EnaError, match="base qualities"):
        ena._ncbi_run({"Run": "SRR1"})


def test_sheets(tmp_path: Path) -> None:
    lines = [
        record("ERR1", ["ERR1_1.fastq.gz", "ERR1_2.fastq.gz"], sample_alias="Rex (1)"),
        record("ERR2", ["ERR2_1.fastq.gz", "ERR2_2.fastq.gz"], sample_alias="Rex (1)")
        | {"sample_accession": "SAMEA1"},
        record("ERR3", ["ERR3_1.fastq.gz", "ERR3_2.fastq.gz"], sample_alias="same"),
        record("ERR4", ["ERR4_1.fastq.gz", "ERR4_2.fastq.gz"], sample_alias="same"),
        record("ERR5", ["ERR5_1.fastq.gz", "ERR5_2.fastq.gz"], sample_alias="Tom")
        | {"scientific_name": "Felis catus"},
    ]
    runs = [ena.parse_run(line) for line in lines]
    for run in runs:
        for file in run.files:
            (tmp_path / file.path).parent.mkdir(exist_ok=True)
            (tmp_path / file.path).touch()
    dogs, cats = ena.write_sheets(runs, tmp_path)
    assert dogs.name == "samples.Canis_lupus_familiaris.tsv"
    samples = read_sheet(dogs, load_pipeline("dna"))
    assert {name: len(rows) for name, rows in samples.items()} == {"Rex_1": 2, "SAMEA3": 1, "SAMEA4": 1}
    assert list(read_sheet(cats, load_pipeline("dna"))) == ["Tom"]


def _dogs(*numbers: int, **more: str) -> list[ena.Run]:
    """Runs of two dogs: odd numbers belong to one, even numbers to the other."""
    return [
        ena.parse_run(
            record(
                f"ERR{n}",
                [f"ERR{n}_1.fastq.gz", f"ERR{n}_2.fastq.gz"],
                [f"ERR{n}.bam"],
                sample_alias=f"dog{n % 2}",
            )
            | {"sample_accession": f"SAMEA{n % 2}"},
            **more,
        )
        for n in numbers
    ]


def test_what_the_user_filled_in_stays(tmp_path: Path) -> None:
    told: list[str] = []
    (sheet,) = ena.write_sheets(_dogs(1, 2), tmp_path, told.append)
    filled = (
        "# my dogs\nsample\tsex\treads1\treads2\talignment\ttissue\n"
        "Rex\tXY\tERR1/ERR1_1.fastq.gz\tERR1/ERR1_2.fastq.gz\t\tblood\n"
        f"dog0\tXX\t{tmp_path}/ERR2/ERR2_1.fastq.gz\t{tmp_path}/ERR2/ERR2_2.fastq.gz\n"
    )
    sheet.write_text(filled)
    assert ena.write_sheets(_dogs(1, 2), tmp_path, told.append) == [sheet]
    assert sheet.read_text() == filled and not told
    # A new run of a known sample gets the name and the sex that the user gave it.
    assert ena.write_sheets(_dogs(1, 2, 3), tmp_path, told.append) == [sheet]
    added = "Rex\tXY\tERR3/ERR3_1.fastq.gz\tERR3/ERR3_2.fastq.gz\t\tblood\n"
    assert sheet.read_text() == filled + added
    assert len(told) == 1 and "added ERR3" in told[0]


def test_an_old_sheet_without_the_linker_is_named(tmp_path: Path) -> None:
    (sheet,) = ena.write_sheets(_dogs(1, 2), tmp_path)
    before, told = sheet.read_text(), []
    now = [replace(run, columns={**run.columns, "adapter1": "TCGTATGCC"}) for run in _dogs(1, 2)]
    assert ena.write_sheets(now, tmp_path, told.append) == [sheet]
    assert sheet.read_text() == before
    assert len(told) == 1 and told[0].startswith("WARNING")
    assert "dog1: adapter1 = TCGTATGCC; dog0: adapter1 = TCGTATGCC" in told[0]
    # An empty cell is the same as no column; another value is the user's decision.
    lines = before.splitlines()
    sheet.write_text(f"{lines[0]}\tadapter1\n{lines[1]}\t\n{lines[2]}\tAAAA\n")
    told.clear()
    ena.write_sheets(now, tmp_path, told.append)
    assert len(told) == 1 and "dog1: adapter1" in told[0] and "dog0" not in told[0]


def test_a_name_that_the_user_gave_to_another_sample_is_not_used(tmp_path: Path) -> None:
    (sheet,) = ena.write_sheets(_dogs(1), tmp_path)
    sheet.write_text(sheet.read_text().replace("dog1", "dog0"))
    ena.write_sheets(_dogs(1, 2), tmp_path)
    assert [line.split("\t")[0] for line in sheet.read_text().splitlines()] == ["sample", "dog0", "SAMEA0"]


@pytest.mark.parametrize("case", ["other runs", "other files", "own table", "own row"])
def test_a_sheet_that_cannot_be_merged_stays(tmp_path: Path, case: str) -> None:
    (sheet,) = ena.write_sheets(_dogs(1), tmp_path)
    runs = {"other runs": _dogs(2), "other files": _dogs(1, kind="submitted")}.get(case, _dogs(1))
    if case == "own table":
        sheet.write_text("name,sex\nRex,XY\n")
    if case == "own row":
        sheet.write_text(sheet.read_text() + "Tom\tXY\t/home/tom_1.fq.gz\t/home/tom_2.fq.gz\t\n")
    before = sheet.read_text()
    told: list[str] = []
    for _ in range(2):  # the second time, the new sheet is found again
        assert ena.write_sheets(runs, tmp_path, told.append) == [tmp_path / "samples.2.tsv"]
    assert sheet.read_text() == before
    assert len(told) == 1 and "stays as it is" in told[0]
    assert len((tmp_path / "samples.2.tsv").read_text().splitlines()) == 2


class Server(ThreadingHTTPServer):
    """Sends DATA. Can break off its answers, ignore Range, or send wrong bytes at first."""

    asked: list[str | None]
    ranges = True
    broken = 0  # so many answers have wrong bytes
    short = 0  # so many answers stop halfway
    silent = False


class Handler(BaseHTTPRequestHandler):
    server: Server

    def do_GET(self) -> None:
        wanted = self.headers.get("Range")
        self.server.asked.append(wanted)
        number = len(self.server.asked)
        ranges = wanted is not None and self.server.ranges
        first, last = map(int, wanted.removeprefix("bytes=").split("-")) if ranges else (0, len(DATA) - 1)
        data = DATA[first : last + 1]
        if number <= self.server.broken:
            data = b"x" * len(data)
        self.send_response(206 if ranges else 200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if not self.server.silent:
            self.wfile.write(data[: len(data) // 2] if number <= self.server.short else data)

    def log_message(self, *_: object) -> None:
        pass


@pytest.fixture
def server(monkeypatch: pytest.MonkeyPatch):
    for name in ("http_proxy", "HTTP_PROXY"):
        monkeypatch.delenv(name, raising=False)
    with Server(("127.0.0.1", 0), Handler) as running:
        running.asked = []
        threading.Thread(target=running.serve_forever, daemon=True).start()
        yield running
        running.shutdown()


def remote(server: Server, md5: str = MD5) -> ena.RemoteFile:
    return ena.RemoteFile(f"http://127.0.0.1:{server.server_port}/x", md5, len(DATA), Path("ERR1/x.fastq.gz"))


@pytest.mark.parametrize("ranges", [True, False])
@pytest.mark.parametrize("segment", [100_000, 10_000_000])
def test_download_in_segments(
    server: Server, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, ranges: bool, segment: int
) -> None:
    monkeypatch.setattr(downloads, "SEGMENT", segment)
    server.ranges, server.short = ranges, 2
    assert ena.download(remote(server), tmp_path, pause=0)
    assert (tmp_path / "ERR1/x.fastq.gz").read_bytes() == DATA
    assert not ena.download(remote(server), tmp_path)
    assert [p.name for p in (tmp_path / "ERR1").iterdir()] == ["x.fastq.gz"]


def test_many_lost_connections_are_no_reason_to_give_up(server: Server, tmp_path: Path) -> None:
    server.short = 3 * downloads.TRIES  # each brings half of what is missing
    assert ena.download(remote(server), tmp_path, pause=0)


def test_a_server_that_sends_nothing(server: Server, tmp_path: Path) -> None:
    server.silent = True
    told: list[str] = []
    run = ena.parse_run(record("ERR1", ["ERR1.fastq.gz"]))
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(downloads.time, "sleep", lambda _: None)
        object.__setattr__(run, "files", (remote(server),))
        with pytest.raises(ena.EnaError, match="Repeat the command"):
            ena.fetch([run], tmp_path, 1, told.append)
    assert told[0].startswith("GIVEN UP: x.fastq.gz")


@pytest.mark.parametrize("listed", [True, False])
def test_finished_segments_are_not_fetched_again(
    server: Server, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, listed: bool
) -> None:
    """Also what an older version left, which has no list: there everything up to the end is right."""
    monkeypatch.setattr(downloads, "SEGMENT", 500_000)
    (tmp_path / "ERR1").mkdir()
    part = tmp_path / "ERR1/x.fastq.gz.part"
    if listed:
        part.write_bytes(bytes(500_000) + DATA[500_000:])
        part.with_name(part.name + ".json").write_text("[1, 2]")
    else:
        part.write_bytes(DATA[:1_200_000])
    assert ena.missing_bytes([remote(server)], tmp_path) == (500_000 if listed else len(DATA) - 1_000_000)
    assert ena.download(remote(server), tmp_path, pause=0)
    assert server.asked == (["bytes=0-499999"] if listed else [f"bytes=1000000-{len(DATA) - 1}"])


def test_a_stop_before_the_first_segment_is_complete(
    server: Server, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Killed after bytes of a later segment arrived: the file is long, but has a hole before them."""
    monkeypatch.setattr(downloads, "SEGMENT", 500_000)
    target = tmp_path / "x.fastq.gz"
    part = downloads.Part(remote(server).url, len(DATA), target)

    def killed(number: int, *_: object) -> None:
        with part.path.open("r+b") as out:
            out.seek(1_000_000)
            out.write(DATA[1_000_000:1_100_000])
        raise KeyboardInterrupt

    monkeypatch.setattr(part, "load", killed)
    with pytest.raises(KeyboardInterrupt):
        part.load_all(1, 0)
    again = downloads.Part(remote(server).url, len(DATA), target)
    assert part.path.stat().st_size == 1_100_000 and again.missing_bytes == len(DATA)
    downloads.download(remote(server).url, len(DATA), MD5, target, pause=0)
    assert target.read_bytes() == DATA
    assert sum(b - a + 1 for a, b in (map(int, r[6:].split("-")) for r in server.asked if r)) == len(DATA)


def test_a_list_without_its_file_counts_for_nothing(server: Server, tmp_path: Path) -> None:
    (tmp_path / "x.fastq.gz.part.json").write_text("[0]")
    assert downloads.Part(remote(server).url, len(DATA), tmp_path / "x.fastq.gz").missing_bytes == len(DATA)


def test_wrong_checksum(server: Server, tmp_path: Path) -> None:
    server.broken = 1
    assert ena.download(remote(server), tmp_path, pause=0)
    assert len(server.asked) == 2  # the bad file was thrown away, not continued
    with pytest.raises(ena.EnaError, match="checksum"):
        ena.download(remote(server, "0" * 32), tmp_path / "other", pause=0)
    assert not list((tmp_path / "other/ERR1").iterdir())


def test_full_disk(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(ena.shutil, "disk_usage", lambda _: type("Usage", (), {"free": 10})())
    with pytest.raises(ena.EnaError, match="GB are needed"):
        ena.fetch([ena.parse_run(record("ERR1", ["ERR1.fastq.gz"]))], tmp_path, 1, print)


@pytest.mark.parametrize(("code", "asked"), [(503, 3), (404, 1)])
def test_a_question_is_repeated_unless_it_was_refused(
    monkeypatch: pytest.MonkeyPatch, code: int, asked: int
) -> None:
    questions = []

    def urlopen(address: str, timeout: int) -> None:
        questions.append(address)
        raise urllib.error.HTTPError(address, code, "no", None, None)  # type: ignore[arg-type]

    monkeypatch.setattr(ena.urllib.request, "urlopen", urlopen)
    with pytest.raises(ena.EnaError, match="does not answer"):
        ena.get("https://example.org/x", {}, pause=0)
    assert len(questions) == asked
