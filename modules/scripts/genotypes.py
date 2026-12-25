"""Rewrite genotypes on standard input so that just-dna-lite reads them correctly.

mito     one allele where the variant is the majority (allele fraction of 0.5 or more), otherwise
         0/1, so that a minor heteroplasmy is not read as the sample's sequence. AF and AD stay.
haploid  one allele for X and Y calls outside the PAR of a sample with one X and one Y.
"""

import argparse
import sys
from collections.abc import Iterable, Iterator
from pathlib import Path

MAJORITY = 0.5


def mito_genotypes(lines: Iterable[str]) -> Iterator[str]:
    """Expects one ALT allele per record (bcftools norm -m -any)."""
    for line in lines:
        if line.startswith("#"):
            yield line
            continue
        fields = line.rstrip("\n").split("\t")
        values = dict(zip(fields[8].split(":"), fields[9].split(":"), strict=False))
        values["GT"] = "1" if float(values["AF"]) >= MAJORITY else "0/1"
        fields[9] = ":".join(values[k] for k in fields[8].split(":") if k in values)
        yield "\t".join(fields) + "\n"


def one_copy(gt: str, pl: str | None) -> tuple[str, str | None]:
    """Turn a homozygous diploid genotype and its likelihoods into the one-copy form."""
    alleles = gt.replace("|", "/").split("/")
    if len(alleles) != 2 or alleles[0] != alleles[1]:
        return gt, pl
    if pl and "," in pl:
        diploid = pl.split(",")
        homozygous = []
        allele = 0
        while (index := allele * (allele + 3) // 2) < len(diploid):
            homozygous.append(diploid[index])
            allele += 1
        pl = ",".join(homozygous)
    return alleles[0], pl


def haploid_genotypes(
    lines: Iterable[str], contigs: set[str], par: list[tuple[str, int, int]]
) -> Iterator[str]:
    for line in lines:
        fields = line.rstrip("\n").split("\t")
        if line.startswith("#") or fields[0] not in contigs:
            yield line
            continue
        position = int(fields[1])
        if any(c == fields[0] and start < position <= end for c, start, end in par):
            yield line
            continue
        keys = fields[8].split(":")
        values = dict(zip(keys, fields[9].split(":"), strict=False))
        values["GT"], pl = one_copy(values["GT"], values.get("PL"))
        if pl is not None:
            values["PL"] = pl
        fields[9] = ":".join(values[k] for k in keys if k in values)
        yield "\t".join(fields) + "\n"


def read_bed(path: Path) -> list[tuple[str, int, int]]:
    rows = (line.split() for line in path.read_text().splitlines() if line.strip())
    return [(r[0], int(r[1]), int(r[2])) for r in rows]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("mito")
    h = commands.add_parser("haploid")
    h.add_argument("contigs", help="comma-separated")
    h.add_argument("par", type=Path)
    args = parser.parse_args()
    if args.command == "mito":
        sys.stdout.writelines(mito_genotypes(sys.stdin))
    else:
        sys.stdout.writelines(haploid_genotypes(sys.stdin, set(args.contigs.split(",")), read_bed(args.par)))


if __name__ == "__main__":
    main()
