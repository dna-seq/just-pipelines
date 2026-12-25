"""Call mitochondrial variants and their share of molecules from read counts.

Input are the read counts of `bcftools mpileup` on the plain and on the rotated copy (see mito.py).
At thousandfold coverage no genotype model is needed. A variant is a non-reference allele with

- a share of at least MIN_FRACTION of the reads;
- more reads than sequencing errors explain. The error rate is measured in the same sample, for
  each kind of base change separately;
- support from both strands in similar proportion.

Everything above the share is written. The FILTER column says why a call should not be trusted:

    low_fraction     below 5 % of the reads, where short reads stop being reliable
    weak_evidence    few reads, or explained by sequencing errors
    strand_bias      nearly all of its reads come from one strand
    possible_numt    no more reads than a few nuclear copies of mitochondrial DNA would give
    homopolymer      insertion or deletion in a run of one base, in a part of the molecules
    unreliable_site  a position that is known for false calls in this genome

Sources of the thresholds: 5 % and the error rate per kind of change, doi:10.64898/2026.10.05.26364752;
smallest error rate and strand limits, mity; NuMT limit of three copies, doi:10.64898/2026.06.24.26356403;
5 reads and 2 per strand, similar to mutserve and MitoHPC.
"""

import argparse
import math
from collections import defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from pathlib import Path
from statistics import median

from fasta import fetch_contig
from mito import to_original

LOW_FRACTION = 0.05
FIXED = 0.95  # from this share on, a variant counts as present in all molecules
MIN_ALT_READS = 5
MIN_READS_PER_STRAND = 2
MIN_QUALITY = 30.0  # Phred scale: at most one such error in 1000 sites
MIN_STRAND_SHARE = 0.1  # of the variant's reads, corrected for the depth of each strand
ERROR_FLOOR = 0.002  # never assume fewer errors than this
BACKGROUND = 0.01  # alleles below this share count as errors when the error rate is measured
NUMT_COPIES = 3  # nuclear copies, each at half the depth of the genome, that a variant must exceed
HOMOPOLYMER = 5  # shortest run of one base that makes insertions and deletions unreliable

HEADER = """##fileformat=VCFv4.2
##source=just-pipelines mito_pileup
##contig=<ID={contig},length={length}>
##FILTER=<ID=PASS,Description="All filters passed">
##FILTER=<ID=low_fraction,Description="Below 5 % of the reads, where short reads stop being reliable">
##FILTER=<ID=homopolymer,Description="Insertion or deletion in a run of one base, in a part of the molecules">
##FILTER=<ID=weak_evidence,Description="Few reads, or explained by sequencing errors">
##FILTER=<ID=strand_bias,Description="Nearly all reads of the variant come from one strand">
##FILTER=<ID=possible_numt,Description="No more reads than a few nuclear copies of mitochondrial DNA would give">
##FILTER=<ID=unreliable_site,Description="Position known for false calls">
##INFO=<ID=ERR,Number=1,Type=Float,Description="Error rate measured in this sample for this kind of change">
##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotype">
##FORMAT=<ID=DP,Number=1,Type=Integer,Description="Reads at this position">
##FORMAT=<ID=AD,Number=R,Type=Integer,Description="Reads per allele">
##FORMAT=<ID=AF,Number=A,Type=Float,Description="Share of reads with the variant">
##FORMAT=<ID=ADF,Number=R,Type=Integer,Description="Forward reads per allele">
##FORMAT=<ID=ADR,Number=R,Type=Integer,Description="Reverse reads per allele">
#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\t{sample}
"""


@dataclass(frozen=True)
class Allele:
    position: int
    ref: str
    alt: str
    ref_strands: tuple[int, int]
    alt_strands: tuple[int, int]
    depth_strands: tuple[int, int]

    @property
    def reads(self) -> int:
        return sum(self.alt_strands)

    @property
    def depth(self) -> int:
        return sum(self.depth_strands)

    @property
    def fraction(self) -> float:
        return self.reads / self.depth if self.depth else 0.0

    @property
    def kind(self) -> str:
        """Kind of change: C>T on one strand is G>A on the other, so both count as one."""
        if len(self.ref) != 1 or len(self.alt) != 1:
            return "indel"
        pair = self.ref + self.alt
        return pair if self.ref in "CT" else pair.translate(str.maketrans("ACGT", "TGCA"))


@dataclass
class Settings:
    min_fraction: float
    autosomal_depth: float
    mask: set[int] = field(default_factory=set)


def read_counts(lines: Iterable[str], length: int, rotated: bool) -> Iterator[Allele]:
    """Read `bcftools mpileup -a FORMAT/ADF,FORMAT/ADR` output, one allele at a time."""
    for line in lines:
        if line.startswith("#"):
            continue
        fields = line.rstrip("\n").split("\t")
        position, ref = int(fields[1]), fields[3].upper()
        if rotated:
            position = to_original(position, length)
        if position + len(ref) - 1 > length:
            continue  # a VCF cannot describe a change that runs over the last base
        values = dict(zip(fields[8].split(":"), fields[9].split(":")))
        forward = [int(n) for n in values["ADF"].split(",")]
        reverse = [int(n) for n in values["ADR"].split(",")]
        for index, alt in enumerate(fields[4].split(","), start=1):
            if alt == "<*>" or "N" in ref:
                continue
            yield Allele(
                position,
                ref,
                alt.upper(),
                (forward[0], reverse[0]),
                (forward[index], reverse[index]),
                (sum(forward), sum(reverse)),
            )


def error_rates(alleles: Iterable[Allele], sites: int) -> dict[str, float]:
    """Mean share of low-level alleles per kind of change."""
    low: dict[str, float] = defaultdict(float)
    for allele in alleles:
        if allele.fraction < BACKGROUND:
            low[allele.kind] += allele.fraction
    # A kind such as C>T can occur at roughly half of all sites, an indel at every site.
    return {
        kind: max(ERROR_FLOOR, total / (sites if kind == "indel" else sites / 2))
        for kind, total in low.items()
    }


def poisson_quality(count: int, expected: float) -> float:
    """Phred-scaled probability of at least `count` events when `expected` are expected."""
    if count <= expected:
        return 0.0
    log_term = count * math.log(expected) - expected - math.lgamma(count + 1)
    log_tail = log_term - math.log1p(-expected / (count + 1))  # bound of the geometric tail
    return min(3000.0, max(0.0, -10 * log_tail / math.log(10)))


def numt_reads(autosomal_depth: float) -> int:
    """Reads that a few nuclear copies of mitochondrial DNA would give."""
    return math.ceil(NUMT_COPIES * autosomal_depth / 2)


def in_homopolymer(allele: Allele, sequence: str) -> bool:
    """Is this an insertion or deletion next to a run of one base?"""
    if allele.kind != "indel":
        return False
    after = sequence[allele.position : allele.position + HOMOPOLYMER]  # starts behind the anchor base
    return len(after) == HOMOPOLYMER and len(set(after)) == 1


def judge(
    allele: Allele, error: float, numt_limit: int, mask: set[int], sequence: str
) -> tuple[float, list[str]]:
    quality = poisson_quality(allele.reads, max(error * allele.depth, 1e-9))
    filters = []
    if allele.fraction < LOW_FRACTION:
        filters.append("low_fraction")
    if (
        allele.reads < MIN_ALT_READS
        or min(allele.alt_strands) < MIN_READS_PER_STRAND
        or quality < MIN_QUALITY
    ):
        filters.append("weak_evidence")
    shares = [
        reads / depth if depth else 0.0 for reads, depth in zip(allele.alt_strands, allele.depth_strands)
    ]
    if min(shares) < MIN_STRAND_SHARE * sum(shares):
        filters.append("strand_bias")
    if allele.fraction < 0.5 and allele.reads <= numt_limit:
        filters.append("possible_numt")
    if allele.fraction < FIXED and in_homopolymer(allele, sequence):
        filters.append("homopolymer")
    if any(p in mask for p in range(allele.position, allele.position + len(allele.ref))):
        filters.append("unreliable_site")
    return quality, filters


def call(alleles: list[Allele], sequence: str, settings: Settings) -> Iterator[str]:
    """Yield the columns POS to the sample of a VCF."""
    errors = error_rates(alleles, len(sequence))
    limit = numt_reads(settings.autosomal_depth)
    for allele in sorted(alleles, key=lambda a: (a.position, a.ref, a.alt)):
        if allele.fraction < settings.min_fraction:
            continue
        error = errors.get(allele.kind, ERROR_FLOOR)
        quality, filters = judge(allele, error, limit, settings.mask, sequence)
        strands = [f"{r},{a}" for r, a in zip(allele.ref_strands, allele.alt_strands)]
        genotype = "0/1" if allele.fraction < 1 else "1/1"
        counts = f"{sum(allele.ref_strands)},{allele.reads}"
        sample = f"{genotype}:{allele.depth}:{counts}:{allele.fraction:.4f}:{strands[0]}:{strands[1]}"
        yield (
            f"{allele.position}\t.\t{allele.ref}\t{allele.alt}\t{quality:.0f}\t{';'.join(filters) or 'PASS'}"
            f"\tERR={error:.5f}\tGT:DP:AD:AF:ADF:ADR\t{sample}"
        )


def median_coverage(table: Path) -> float:
    header, values = (line.split("\t") for line in table.read_text().splitlines()[:2])
    return float(values[header.index("median_coverage")])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("plain", type=Path, help="counts on the plain copy (VCF)")
    parser.add_argument("rotated", type=Path, help="counts on the rotated copy (VCF)")
    parser.add_argument("output", type=Path)
    parser.add_argument("--contig", required=True)
    parser.add_argument("--fasta", type=Path, required=True, help="the plain copy")
    parser.add_argument("--sample", required=True)
    parser.add_argument("--coverage", type=Path, required=True, help="riker's table with the median coverage")
    parser.add_argument("--mask", type=Path, required=True, help="BED file, may be empty")
    parser.add_argument("--min-fraction", type=float, required=True)
    args = parser.parse_args()

    sequence = fetch_contig(args.fasta, args.contig)
    alleles: list[Allele] = []
    for path, rotated in ((args.plain, False), (args.rotated, True)):
        with path.open() as stream:
            alleles += read_counts(stream, len(sequence), rotated)
    mask = {int(line.split()[2]) for line in args.mask.read_text().splitlines()}
    depth = median_coverage(args.coverage)
    settings = Settings(args.min_fraction, depth, mask)
    rows = list(call(alleles, sequence, settings))
    with args.output.open("w") as out:
        out.write(HEADER.format(contig=args.contig, length=len(sequence), sample=args.sample))
        out.writelines(f"{args.contig}\t{row}\n" for row in rows)
    typical = median(a.depth for a in alleles) if alleles else 0
    print(
        f"mitochondrial depth {typical:.0f}, genome depth {depth:.0f}, NuMT limit {numt_reads(depth)} reads"
    )
    print(f"{len(rows)} variants, {sum('PASS' in row.split(chr(9))[5] for row in rows)} passed all filters")


if __name__ == "__main__":
    main()
