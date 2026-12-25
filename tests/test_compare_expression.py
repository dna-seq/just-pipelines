import csv
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "scripts" / "compare_expression.py"


def test_differences_agree_after_a_shift(tmp_path: Path) -> None:
    genes = {"g1": (10, 20, 25, 24), "g2": (10, 40, 25, 23), "g3": (40, 10, 22, 24), "g4": (0, 0, 25, 25)}
    # Twice measured, and too weak in the PCR, no signal: all are left out.
    ours = [f"{gene}\t{a}\t{b}" for gene, (a, b, _, _) in genes.items()] + [
        "g5\t5\t5",
        "g6\t5\t5",
        "g7\t5\t5",
    ]
    pcr = [f"{gene}\t{a + 3}\t{b}" for gene, (_, _, a, b) in genes.items()]
    pcr += ["g5\t20\t20", "g5\t20\t28", "g6\t34\t34", "g7\t0\t25"]
    (tmp_path / "tpm.tsv").write_text("\n".join(["gene_id\tA\tB", *ours]) + "\n")
    (tmp_path / "pcr.tsv").write_text("\n".join(["ensembl_gene\tcq_A\tcq_B", *pcr]) + "\n")
    command = [str(SCRIPT), "tpm.tsv", "pcr.tsv", "out.tsv", "--prefix", "cq_"]
    done = subprocess.run(command, cwd=tmp_path, check=True, capture_output=True, text=True)
    assert "4 found by PCR in all samples; 1 of them have no reads in ours" in done.stdout
    with (tmp_path / "out.tsv").open() as stream:
        (row,) = csv.DictReader(stream, delimiter="\t")
    assert (row["genes"], row["correlation"], row["median_difference"]) == ("3", "1.0", "0.0")
