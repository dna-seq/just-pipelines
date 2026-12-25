"""Print the number of CpGs of every sequence of a FASTA file: name, count."""

import sys

from fasta import read_fasta


def main() -> None:
    with open(sys.argv[1]) as stream:
        for name, sequence in read_fasta(stream):
            print(name, sequence.upper().count("CG"), sep="\t")


if __name__ == "__main__":
    main()
