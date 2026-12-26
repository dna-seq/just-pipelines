import subprocess
from collections import Counter
from pathlib import Path

import count_ends
import ends_numbers
import input_ratio
import pair_ends
import polars as pl
import pytest

#         0123456789012345678901234567890
CONTIG = "TTTGACCATCAAAAAAAAAAGTTCATGCTTT"


def genome(folder: Path) -> count_ends.Genome:
    """Two contigs, in lines of ten bases, with an index as samtools writes it."""
    text, index = "", ""
    for name, bases in (("one", CONTIG), ("two", "ACGT")):
        text += f">{name}\n"
        index += f"{name}\t{len(bases)}\t{len(text)}\t10\t11\n"
        text += "".join(bases[at : at + 10] + "\n" for at in range(0, len(bases), 10))
    (folder / "ref.fa").write_text(text)
    (folder / "ref.fa.fai").write_text(index)
    return count_ends.Genome(folder / "ref.fa")


def line(
    flag: int, position: int, cigar: str, bases: str, hits: int = 1, name: str = "r", contig: str = "one"
) -> str:
    return (
        "\t".join(map(str, [name, flag, contig, position, 255, cigar, "*", 0, 0, bases, "*", f"NH:i:{hits}"]))
        + "\n"
    )


def counted(folder: Path, lines: list[str], cap_g: bool = True, umi: bool = False) -> tuple[dict, Counter]:
    numbers: Counter[str] = Counter()
    tracks = {}
    for contig, found in count_ends.count(lines, genome(folder), cap_g, umi, 3, numbers):
        for track, starts in found.items():
            tracks |= {(contig, track, at): number for at, number in starts.items()}
    return tracks, numbers


def test_contigs_are_read_with_the_index(tmp_path) -> None:
    assert genome(tmp_path).contig("one") == CONTIG.encode()
    assert genome(tmp_path).contig("two") == b"ACGT"


@pytest.mark.parametrize(
    ("position", "cigar", "reverse", "place"),
    [
        (5, "6M", False, (4, 0)),
        (5, "1S6M", False, (3, 1)),
        (5, "6M2S", False, (4, 0)),
        (5, "6M", True, (9, 0)),
        (5, "3M100N3M2S", True, (111, 2)),
        (5, "2S3M1D3M1I2M", True, (12, 0)),
    ],
)
def test_first_base(position: int, cigar: str, reverse: bool, place: tuple[int, int]) -> None:
    assert count_ends.first_base(position, cigar, reverse) == place


def test_extra_g_moves_the_start_by_one_base(tmp_path) -> None:
    lines = [
        line(0, 6, "1S5M", "GCCATC"),  # A in the genome, so the G is extra and the RNA starts at the C
        line(0, 5, "1S5M", "GACCAT"),  # G in the genome as well
        line(0, 5, "1S5M", "CACCAT"),  # not a G: an error of the sequencer, so the RNA starts here
        line(
            16, 21, "5M1S", "GTTCAC"
        ),  # the other strand: the first base is the last of the line, and C is G
        line(16, 21, "5M1S", "GTTCAA"),
    ]
    tracks, numbers = counted(tmp_path, lines)
    assert tracks == {
        ("one", "unique.plus", 5): 1,
        ("one", "unique.plus", 3): 2,
        ("one", "unique.minus", 24): 1,
        ("one", "unique.minus", 25): 1,
    }
    assert numbers["cap_g"] == 2
    tracks, numbers = counted(tmp_path, lines, cap_g=False)
    assert tracks[("one", "unique.plus", 4)] == 1
    assert tracks[("one", "unique.minus", 25)] == 2
    assert numbers["cap_g"] == 0


def test_places_strands_and_unclear_starts(tmp_path) -> None:
    lines = [
        line(0, 11, "5M", "AAAAA", hits=3),
        line(256 + 16, 11, "5M", "AAAAA", hits=3),
        line(0, 11, "4S5M", "CCCCAAAAA"),  # more bases that do not fit than allowed
        line(0, 1, "1S3M", "AACG", contig="two"),  # before the first base of the contig
        line(0, 1, "4M", "ACGT", contig="two"),
    ]
    tracks, numbers = counted(tmp_path, lines)
    assert tracks == {
        ("one", "multi.plus", 10): 1,
        ("one", "multi.minus", 14): 1,
        ("two", "unique.plus", 0): 1,
    }
    assert (numbers["reads"], numbers["unclear"], numbers["counted"]) == (4, 2, 2)


def test_copies_with_one_barcode_count_once(tmp_path) -> None:
    lines = [line(0, 11, "5M", "AAAAA", name=name) for name in ("a:AC", "b:AC", "c:GT")]
    lines += [line(16, 7, "5M", "AAAAA", name="d:AC")]
    assert counted(tmp_path, lines, umi=True)[0] == {
        ("one", "unique.plus", 10): 2,
        ("one", "unique.minus", 10): 1,
    }
    assert counted(tmp_path, lines)[0][("one", "unique.plus", 10)] == 3


GTF = """1\tx\tgene\t101\t900\t.\t-\t.\tgene_id "A";
1\tx\texon\t701\t900\t.\t-\t.\tgene_id "A"; transcript_id "A1";
1\tx\texon\t101\t300\t.\t-\t.\tgene_id "A"; transcript_id "A1";
1\tx\texon\t2001\t2100\t.\t+\t.\tgene_id "B"; transcript_id "B1";
1\tx\texon\t2301\t2400\t.\t+\t.\tgene_id "B"; transcript_id "B1";
"""


def test_shares_near_annotated_starts(tmp_path) -> None:
    (tmp_path / "genes.gtf").write_text(GTF)
    starts = ends_numbers.transcript_starts(tmp_path / "genes.gtf")
    assert sorted(starts.rows()) == [("1", "+", 2000), ("1", "-", 899)]
    rows = [
        ("s.unique.plus.bw", "1", 2050, 6),  # near
        ("s.unique.plus.bw", "1", 2051, 2),  # one base too far
        ("s.unique.plus.bw", "1", 899, 1),  # the wrong strand
        ("s.unique.minus.bw", "1", 849, 3),
        ("s.unique.minus.bw", "2", 899, 8),
        ("s.multi.minus.bw", "1", 899, 50),
    ]
    ends = pl.DataFrame(rows, schema=["track", "contig", "at", "count"], orient="row")
    assert ends_numbers.places(ends, starts) == {"near_starts": 0.45, "right_strand": 0.9, "plus": 0.45}


def test_a_crosslink_is_the_base_before_the_read(tmp_path) -> None:
    lines = [
        line(0, 11, "5M", "AAAAA"),  # starts at 10, so the crosslink is at 9
        line(16, 11, "5M", "AAAAA"),  # starts at 14 on the other strand, so it is at 15
        line(0, 1, "4M", "ACGT", contig="two"),  # there is no base before the first one
        line(16, 1, "4M", "ACGT", contig="two"),  # nor after the last one
    ]
    numbers: Counter[str] = Counter()
    found = dict(count_ends.count(lines, genome(tmp_path), False, False, 3, numbers, crosslink=True))
    assert found["one"]["unique.plus"] == {9: 1}
    assert found["one"]["unique.minus"] == {15: 1}
    assert not any(found["two"].values())
    assert (numbers["counted"], numbers["unclear"]) == (2, 2)


@pytest.mark.parametrize(
    ("name", "found"),
    [
        ("M1:7:FC:1:1101:5:9:ACGTN", "ACGTN"),  # fasterp
        ("CCAAC:SN1001:449:FC:1:1101:1373:1964", "CCAAC"),  # files of ENCODE
        ("M1:7:FC:1:1101:5:9_ACGTACGTAC", "ACGTACGTAC"),  # umi_tools
        ("CCAAC:SN1001:449:FC:1:1101:1373:1964:GGTTA", "GGTTA"),
        ("M1:7:FC:1:1101:5:9:ACGTAC_TTGACN", "ACGTAC_TTGACN"),  # fasterp, from both reads of a pair
        ("CCAAC:SN1001:449:FC:1:1101:1373:1964:GGTTA_CCATG", "GGTTA_CCATG"),
        ("CCAAC:SN1001:449:FC:1:1101:1373:1964_GGTTA", "GGTTA"),
    ],
)
def test_random_barcodes_in_names(name: str, found: str) -> None:
    assert count_ends.barcode(name) == found


def test_both_parts_of_a_barcode_tell_molecules_apart(tmp_path) -> None:
    names = ("a:AAC_GGT", "b:AAC_GGT", "c:AAC_GGA", "d:AAG_GGT")
    lines = [line(0, 11, "5M", "AAAAA", name=name) for name in names]
    tracks, numbers = counted(tmp_path, lines, umi=True)
    assert tracks == {("one", "unique.plus", 10): 3}
    assert numbers["copies"] == 1


def test_a_clipped_end_does_not_make_a_copy_a_molecule(tmp_path) -> None:
    def pair(name: str, position: int, cigar: str, mate: int, length: int, mate_cigar: str) -> str:
        cells = [
            name,
            0x1 | 0x20 | 0x80,
            "one",
            position,
            255,
            cigar,
            "=",
            mate,
            length,
            "AAAAAA",
            "*",
            "NH:i:1",
        ]
        return "\t".join(map(str, [*cells, f"MC:Z:{mate_cigar}"])) + "\n"

    lines = [
        pair("a:AC_GT", 5, "6M", 15, 16, "6M"),
        pair("b:AC_GT", 5, "6M", 15, 14, "4M2S"),  # an error near the start of the mate
        pair("c:AC_GT", 7, "2S4M", 15, 14, "6M"),  # an error near the start of this read
        pair("d:AC_GT", 5, "6M", 15, 14, "4M"),  # another fragment, two bases shorter
    ]
    tracks, numbers = counted(tmp_path, lines, umi=True)
    assert tracks == {("one", "unique.plus", 4): 2}
    assert numbers["copies"] == 2


def align(folder: Path, umi: str, reads2: str) -> str:
    """What the step that aligns says before it would start a tool: its scripts lie in one folder in a run."""
    root = Path(__file__).parents[3]
    for script in (
        "pipelines/ends/scripts/ends_align.sh",
        "modules/scripts/rna_align.sh",
        "modules/scripts/step.sh",
    ):
        (folder / Path(script).name).write_text((root / script).read_text())
    (folder / "lanes.tsv").write_text(f"fastq\tL1\treads_1.fq\t{reads2}\n")
    command = ["bash", folder / "ends_align.sh", "procap", "auto", "auto", umi, "-", "-", "one"]
    command += [
        folder / "lanes.tsv",
        folder,
        "1",
        folder / "tmp",
        folder / "x.cram",
        folder / "x.tab",
        folder / "x",
    ]
    answer = subprocess.run(command, check=False, capture_output=True, text=True)
    assert answer.returncode != 0
    return answer.stdout + answer.stderr


@pytest.mark.parametrize("umi", ["both-6", "read2-10"])
def test_a_barcode_in_read_2_needs_pairs(tmp_path, umi: str) -> None:
    assert f"one has single reads, but umi {umi} needs pairs" in align(tmp_path, umi, "-")


@pytest.mark.parametrize("umi", ["both", "both-0", "per_read-6", "read3-6"])
def test_other_words_for_a_barcode_are_refused(tmp_path, umi: str) -> None:
    assert f"umi must look like read1-6 or both-6, or be name, not {umi}" in align(tmp_path, umi, "-")


def test_a_name_without_barcode_stops_the_step() -> None:
    with pytest.raises(SystemExit, match="no random barcode"):
        count_ends.barcode("SN1001:449:FC:1:1101:1373:1964")


def test_share_on_the_strand_of_the_gene(tmp_path) -> None:
    rows = [
        ("1", "gene", 101, 200, "+"),
        ("1", "gene", 151, 160, "+"),  # inside the first one, which goes on after it
        ("1", "gene", 181, 300, "-"),
        ("1", "exon", 401, 500, "+"),
    ]
    text = "".join(f'{c}\tx\t{k}\t{a}\t{b}\t.\t{s}\t.\tgene_id "A";\n' for c, k, a, b, s in rows)
    (tmp_path / "genes.gtf").write_text(text)
    genes = ends_numbers.gene_places(tmp_path / "genes.gtf")
    assert sorted(genes.rows()) == [("1", "+", 100, 200), ("1", "-", 180, 300)]
    ends = pl.DataFrame(
        [
            ("s.ip.unique.plus.bw", "1", 170, 5),  # right
            ("s.ip.unique.plus.bw", "1", 190, 2),  # genes on both strands: right
            ("s.ip.unique.plus.bw", "1", 250, 2),  # wrong
            ("s.ip.unique.plus.bw", "1", 450, 9),  # no gene
            ("s.ip.unique.minus.bw", "1", 120, 1),  # wrong
            ("s.ip.unique.minus.bw", "2", 120, 7),
        ],
        schema=["track", "contig", "at", "count"],
        orient="row",
    )
    assert ends_numbers.in_genes(ends, genes) == 0.7


def test_windows_of_sample_and_input_are_compared(tmp_path) -> None:
    for name, rows in {
        "a": [("a.ip.unique.plus.bw", 40, 3), ("a.ip.unique.plus.bw", 49, 4), ("a.ip.multi.plus.bw", 40, 90)],
        "b": [("b.input.unique.plus.bw", 41, 1), ("b.input.unique.minus.bw", 50, 2)],
    }.items():
        table = pl.DataFrame([(t, "1", at, at + 1, n) for t, at, n in rows], orient="row")
        table.write_csv(tmp_path / f"{name}.tsv", separator="\t", include_header=False)
    sample = input_ratio.windows(tmp_path / "a.tsv", 50, "ip_count")
    control = input_ratio.windows(tmp_path / "b.tsv", 50, "input_count")
    assert input_ratio.compare(sample, control, 50).rows() == [
        ("1", 0, 50, "plus", 7, 1, 0.778),  # (8 / 7) / (2 / 3)
        ("1", 50, 100, "minus", 0, 2, -2.807),  # (1 / 7) / (3 / 3)
    ]


CDNA = b"TGCATACTCCCGAGTGCGCGGTGGGGAAGCCAACCTTGGAGAGCT"


def other_strand(bases: bytes) -> bytes:
    return bases.translate(pair_ends.COMPLEMENT)[::-1]


@pytest.mark.parametrize(
    ("read1", "read2", "kept"),
    [
        (other_strand(CDNA) + b"GACTG", CDNA, (0, 45, 45)),  # read 1 goes on into the random barcode
        (other_strand(CDNA)[:30], CDNA + b"AGATC", (0, 30, 45)),  # read 2 goes on into the adapter
        (b"GCTCTTCCGATCT" + other_strand(CDNA), CDNA + b"AG", (13, 58, 45)),  # an adapter twice
        (other_strand(CDNA)[:25], CDNA[:20], (0, 25, 20)),  # they do not reach each other
        (other_strand(CDNA) + b"GACTG", b"A" + CDNA[1:], (0, 45, 45)),  # an error in the first bases
    ],
)
def test_only_the_cdna_of_a_pair_is_kept(read1: bytes, read2: bytes, kept: tuple[int, int, int]) -> None:
    assert pair_ends.trim(read1, read2) == kept


def test_pairs_stay_pairs() -> None:
    lines = []
    for name, one, two in (
        (b"a", other_strand(CDNA) + b"GACTG", CDNA),
        (b"b", other_strand(CDNA[:14]) + b"GACTG", CDNA[:14] + b"AGATCGG"),  # 14 bases are too few
        (b"c", CDNA, CDNA),
    ):
        for read in (one, two):
            lines += [b"@" + name + b"\n", read + b"\n", b"+\n", bytes(range(40, 40 + len(read))) + b"\n"]
    numbers = {"pairs": 0, "cut": 0, "too short": 0}
    found = b"".join(pair_ends.trimmed(lines, numbers)).splitlines()
    assert found[::4] == [b"@a", b"@a", b"@c", b"@c"]
    assert found[1:4] == [other_strand(CDNA), b"+", bytes(range(40, 85))]
    assert found[5] == CDNA
    assert numbers == {"pairs": 3, "cut": 1, "too short": 1}
