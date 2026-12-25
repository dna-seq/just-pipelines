"""Find where a restriction enzyme cuts, for the filter in contacts_pairs.sh.

    restriction.py ENZYME REFERENCE_FASTA CONTIGS OUT_DIR

CONTIGS is a table whose first column names the contigs. Each gets a file OUT_DIR/CONTIG with one line per site, in
order: the first base of the site (from 0), and where the first of this and all later sites ends. Contigs without a
site get an empty file.
"""

import argparse
import re
from pathlib import Path

from fasta import fetch_contig

# Recognition sites. All of them read the same on both strands. Arima's kit cuts with two enzymes.
ENZYMES = {
    "DpnII": ("GATC",),
    "MboI": ("GATC",),
    "HindIII": ("AAGCTT",),
    "NcoI": ("CCATGG",),
    "Arima": ("GATC", "GANTC"),
    "DpnII+DdeI": ("GATC", "CTNAG"),
}


def find_sites(bases: str, patterns: tuple[str, ...]) -> list[tuple[int, int]]:
    """First base and end of every site, also of sites that overlap. The end is the smallest from here on, because
    of two overlapping sites the later one can end first."""
    found = sorted(
        (match.start(), match.start() + len(pattern))
        for pattern in patterns
        for match in re.finditer(f"(?={pattern.replace('N', '[ACGT]')})", bases)
    )
    end = len(bases) + 1
    for number in range(len(found) - 1, -1, -1):
        end = min(end, found[number][1])
        found[number] = (found[number][0], end)
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("enzyme", choices=ENZYMES)
    parser.add_argument("fasta", type=Path)
    parser.add_argument("contigs", type=Path)
    parser.add_argument("outdir", type=Path)
    args = parser.parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)
    total = 0
    for line in args.contigs.read_text().splitlines():
        contig = line.split("\t")[0]
        sites = find_sites(fetch_contig(args.fasta, contig), ENZYMES[args.enzyme])
        total += len(sites)
        with (args.outdir / contig).open("w") as out:
            out.writelines(f"{start}\t{end}\n" for start, end in sites)
    print(f"{args.enzyme}: {total} sites")


if __name__ == "__main__":
    main()
