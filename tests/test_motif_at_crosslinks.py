import subprocess
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "scripts" / "motif_at_crosslinks.py"


def test_places_are_counted_in_the_direction_of_the_rna(tmp_path: Path) -> None:
    #           0         1         2
    #           0123456789012345678901234
    sequence = (
        "TTTTTGCATGTTTTTTCATGCTTTTTTTT"  # GCATG at 5 to 9; on the other strand it begins at 20 and ends at 16
    )
    (tmp_path / "chr.fa").write_text(f">1\n{sequence[:10]}\n{sequence[10:]}\n")
    files = {
        "plus": "1\t4\t6\t3\n1\t27\t28\t9\n",  # 4 is one base before the motif, 5 its first base
        "minus": "1\t21\t22\t3\n1\t28\t29\t3\n1\t0\t1\t1\n",  # 21 is one base before it, too; 0 has too few reads
        "input_plus": "1\t5\t6\t3\n1\t25\t29\t3\n",
        "input_minus": "1\t0\t1\t3\n",
    }
    for name, text in files.items():
        (tmp_path / name).write_text(text)
    command = [str(SCRIPT), "chr.fa", *files, "--window", "2", "--least", "3"]
    done = subprocess.run(command, cwd=tmp_path, check=True, capture_output=True, text=True)
    assert done.stdout.splitlines() == [
        "sample: 5 bases with 3 or more, 60.00% within 2 bases of GCATG",
        "input: 6 bases with 3 or more, 16.67% within 2 bases of GCATG",
        "place\tsample\tinput\ttimes",
        "-2\t0.0000%\t0.0000%\t-",
        "-1\t40.0000%\t0.0000%\t-",
        "0\t20.0000%\t16.6667%\t1.20",
        "1\t0.0000%\t0.0000%\t-",
        "2\t0.0000%\t0.0000%\t-",
    ]
