import io
import subprocess
import sys
from pathlib import Path

import polars as pl
import quality_table
import rna_genes
import rna_matrix
import rna_numbers
import split_pairs

GTF = """#!genome-build made up
1\tx\tgene\t101\t900\t.\t-\t.\tgene_id "A.1"; gene_type "protein_coding"; gene_name "Alpha"; level 2;
1\tx\texon\t701\t900\t.\t-\t.\tgene_id "A.1"; transcript_id "A.1.1"; gene_type "protein_coding"; gene_name "Alpha";
1\tx\texon\t101\t300\t.\t-\t.\tgene_id "A.1"; transcript_id "A.1.1"; gene_type "protein_coding"; gene_name "Alpha";
2\ty\texon\t5\t50\t.\t+\t.\tgene_id "E"; transcript_id "E1"; exon_number "1"; gene_biotype "rRNA";
X\tz\tgene\t10\t90\t.\t+\t.\tgene_id "R"; transcript_id ""; db_xref "GeneID:1"; gene "R"; gene_biotype "lncRNA";
X\tz\texon\t10\t90\t.\t+\t.\tgene_id "R"; transcript_id "NR_1.1"; gene "R"; transcript_biotype "lnc_RNA";
Y\tz\texon\t70\t95\t.\t+\t.\tgene_id "R"; transcript_id "NR_1.1_1"; gene "R";
"""


def test_annotations_of_gencode_ensembl_and_refseq(tmp_path) -> None:
    (tmp_path / "genes.gtf").write_text(GTF)
    genes, transcripts = rna_genes.read_annotation(tmp_path / "genes.gtf")
    assert genes.rows() == [
        ("A.1", "Alpha", "protein_coding", "1", 101, 900, "-"),
        ("E", "E", "rRNA", "2", 5, 50, "+"),
        ("R", "R", "lncRNA", "X", 10, 90, "+"),
    ]
    assert transcripts.rows() == [("A.1.1", "A.1"), ("E1", "E"), ("NR_1.1", "R"), ("NR_1.1_1", "R")]


def write_quant(folder: Path, sample: str, rows: dict[str, tuple[float, float]]) -> None:
    (folder / sample).mkdir()
    lines = [f"{name}\t1000\t800.0\t{tpm}\t{reads}\n" for name, (reads, tpm) in rows.items()]
    (folder / sample / "quant.sf").write_text(
        "Name\tLength\tEffectiveLength\tTPM\tNumReads\n" + "".join(lines)
    )
    (folder / sample / "lib_format_counts.json").write_text('{"expected_format": "ISR"}')


def test_matrix_keeps_samples_and_genes_apart(tmp_path, monkeypatch) -> None:
    (tmp_path / "transcripts.tsv").write_text("transcript_id\tgene_id\nt1\tg1\nt2\tg1\nt3\tg2\n")
    (tmp_path / "genes.tsv").write_text("gene_id\tgene_name\ng1\tOne\ng2\tTwo\ng3\tNo transcripts\n")
    write_quant(tmp_path, "b", {"t3": (7, 1.5), "t2": (2.4, 3), "t1": (1.4, 4)})
    write_quant(tmp_path, "a", {"t1": (10, 1), "t2": (0, 0)})
    arguments = [tmp_path / "transcripts.tsv", tmp_path / "genes.tsv", tmp_path, tmp_path, "b", "a"]
    monkeypatch.setattr(sys, "argv", ["rna_matrix.py", *map(str, arguments)])
    rna_matrix.main()
    assert (tmp_path / "gene_counts.tsv").read_text() == "gene_id\tb\ta\ng1\t4\t10\ng2\t7\t0\ng3\t0\t0\n"
    assert (
        tmp_path / "transcript_counts.tsv"
    ).read_text() == "transcript_id\tb\ta\nt1\t1\t10\nt2\t2\t0\nt3\t7\t0\n"
    tpm = pl.read_csv(tmp_path / "gene_tpm.tsv", separator="\t")
    assert tpm.rows() == [("g1", 7.0, 1.0), ("g2", 1.5, 0.0), ("g3", 0.0, 0.0)]
    assert rna_numbers.detected(tmp_path / "gene_counts.tsv") == {"b": 0, "a": 1}


def test_tpm_of_single_reads_and_short_transcripts(tmp_path) -> None:
    transcripts = pl.DataFrame({"transcript_id": ["long", "short"], "gene_id": ["g1", "g2"]})
    header = "Name\tLength\tEffectiveLength\tTPM\tNumReads\n"
    for sample, kind in (("pairs", "IU"), ("single", "SR"), ("empty", "U")):
        reads = 0 if sample == "empty" else 90
        (tmp_path / sample).mkdir()
        (tmp_path / sample / "lib_format_counts.json").write_text(f'{{"expected_format": "{kind}"}}')
        (tmp_path / sample / "quant.sf").write_text(
            f"{header}long\t1150\t900.0\t10000.0\t{reads}\nshort\t200\t10.0\t990000.0\t{reads}\n"
        )
    tpm = rna_matrix.collect(transcripts, tmp_path, ["pairs", "single", "empty"], "TPM")
    assert tpm["pairs"].to_list() == [10000, 990000]
    # 90 reads on 900 bases and 90 on half of 200, not on 10
    assert tpm["single"].round().to_list() == [100000, 900000]
    assert tpm["empty"].to_list() == [0, 0]


def test_numbers_from_reports() -> None:
    log = "  Number of input reads |\t1000\n  UNIQUE READS:\n  Uniquely mapped reads % |\t91.50%\n  Started |\tDec 25\n"
    assert quality_table.star_log(log) == {"Number of input reads": 1000, "Uniquely mapped reads %": 0.915}
    assert rna_numbers.percent("    exonic =  406,394 (96.96%)\n", "exonic") == 0.9696
    strands = (
        'Fraction explained by "1++,1--,2+-,2-+": 0.0100\nFraction explained by "1+-,1-+,2++,2--": 0.9700\n'
    )
    assert rna_numbers.forward_share(strands) == 0.0102


def test_pairs_are_split_at_any_block_border(tmp_path) -> None:
    pairs = [(f"@r{n}/1\nACGT\n+\nIIII\n", f"@r{n}/2\nTTGCA\n+\nIIIII\n") for n in range(50)]
    text = "".join(a + b for a, b in pairs).encode()
    first, second, rest = b"", b"", b""
    stream = io.BytesIO(text)
    while block := stream.read(37):
        one, two, rest = split_pairs.split(rest + block)
        first, second = first + one, second + two
    assert (first, second) == tuple("".join(side).encode() for side in zip(*pairs, strict=True))
    assert rest == b""


def test_half_a_pair_is_an_error(tmp_path) -> None:
    command = [sys.executable, split_pairs.__file__, str(tmp_path / "1.fq"), str(tmp_path / "2.fq")]
    done = subprocess.run(command, check=False, input=b"@r/1\nACGT\n+\nIIII\n", capture_output=True)
    assert done.returncode == 1
    assert b"incomplete" in done.stderr
