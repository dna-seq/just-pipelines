import subprocess
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "scripts" / "check_mixture.py"


def test_a_true_mixture_fits_and_the_wrong_one_does_not(tmp_path: Path) -> None:
    tpm, genes = ["gene_id\tA\tB\tC\tD"], ["gene_id\tgene_type\tcontig"]
    for i in range(1, 60):
        a, b = 10.0 * i, 6000.0 / i
        tpm.append(f"g{i}\t{a}\t{b}\t{0.75 * a + 0.25 * b}\t{0.25 * a + 0.75 * b}")
        genes.append(f"g{i}\tprotein_coding\t{'X' if i % 2 else '1'}")
    (tmp_path / "gene_tpm.tsv").write_text("\n".join(tpm) + "\n")
    (tmp_path / "genes.tsv").write_text("\n".join(genes) + "\n")
    done = subprocess.run([str(SCRIPT), str(tmp_path)], check=True, capture_output=True, text=True).stdout
    assert "C, the mixture: 100.0 %" in done and "D, the mixture: 100.0 %" in done
    assert "C, control, against D: 100.0 %" not in done
    assert "in C against D: 9.00" in done and "100.0 % are in the right order" in done
