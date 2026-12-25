"""Print the chromosomes of a genome, one per line, without its unplaced sequences and mitochondria.

main_chromosomes.py GENOME_TOML NUCLEAR_BED
"""

import re
import sys
import tomllib
from pathlib import Path


def main_chromosomes(genome: dict, contigs: list[str]) -> list[str]:
    sex = {genome.get("x_contig"), genome.get("y_contig")}
    return [name for name in contigs if name in sex or re.search(genome["autosome_pattern"], name)]


def main() -> None:
    genome = tomllib.loads(Path(sys.argv[1]).read_text())
    contigs = [line.split("\t")[0] for line in Path(sys.argv[2]).read_text().splitlines()]
    print(*main_chromosomes(genome, contigs), sep="\n")


if __name__ == "__main__":
    main()
