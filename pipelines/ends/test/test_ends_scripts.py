from collections import Counter
from pathlib import Path

import count_ends
import ends_numbers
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
