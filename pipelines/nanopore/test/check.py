"""Compare the results of a synthetic run with what was put into the reads.

Prints how much was found of everything, and ends with an error if any of it is below its limit.
"""

import argparse
import gzip
import json
import sys
from collections import Counter, defaultdict
from collections.abc import Iterator
from itertools import pairwise
from pathlib import Path
from statistics import median

from make_data import methylation
from synthetic import results_on_decoy, sites_without_call

MITO, HAPLOID = "MT", ("X", "Y")
BLOCK = 20_000  # the methylation is the same within such a block


class Checks:
    def __init__(self, sample: str) -> None:
        self.sample, self.problems = sample, 0

    def expect(self, good: bool, text: str) -> None:
        self.problems += not good
        print(f"{'ok ' if good else 'BAD'} {self.sample}: {text}")


def records(path: Path) -> Iterator[tuple[list[str], dict[str, str], dict[str, str]]]:
    """The columns of each record, its INFO and the values of the sample."""
    with gzip.open(path, "rt") as stream:
        for line in stream:
            if not line.startswith("#"):
                f = line.rstrip("\n").split("\t")
                info = dict(part.partition("=")[::2] for part in f[7].split(";"))
                yield f, info, dict(zip(f[8].split(":"), f[9].split(":"), strict=False))


def plain(genotype: str) -> str:
    return "/".join(sorted(genotype.replace("|", "/").split("/")))


def small_variants(
    checks: Checks, results: Path, truth: list[dict], fewer: bool
) -> dict[str, tuple[bool, float]]:
    """Returns for each autosome if haplotype 1 of the results is the first of the truth."""
    vcf = results / f"{checks.sample}.vcf.gz"
    with gzip.open(vcf, "rt") as stream:
        header = [line for line in stream if line.startswith("#")]
    checks.expect("##reference=synthetic_1.0.fa\n" in header, "the header names the reference")
    checks.expect(header[-1].split()[-1] == checks.sample, "the column has the name of the sample")

    calls = {
        (f[0], int(f[1]), f[3], alt): v
        for f, _, v in records(vcf)
        if f[6] == "PASS"
        for alt in f[4].split(",")
    }
    expected = {(v["contig"], v["position"], v["ref"], v["alt"]): v for v in truth if v["kind"] == "small"}
    checks.expect(all("DP" in v for v in calls.values()), "every call has its depth")

    # With fewer reads, more errors in runs of one base look like insertions and deletions: 94 % were right at 25x, 97 % at 36x.
    for kind, least_found, least_right in (("SNVs", 0.99, 0.99), ("indels", 0.95, 0.9 if fewer else 0.95)):

        def chosen(keys: object, snv: bool = kind == "SNVs") -> set:
            return {k for k in keys if k[0] != MITO and (len(k[2]) == len(k[3])) == snv}  # type: ignore[attr-defined]

        real, found = chosen(expected), chosen(calls)
        hits = real & found
        recall, precision = len(hits) / len(real), len(hits) / max(1, len(found))
        text = f"{len(real)} nuclear {kind}: {recall:.2%} found, {precision:.2%} of the calls are right"
        checks.expect(recall >= least_found and precision >= least_right, text)
        right = sum(
            calls[k]["GT"] == "1" if k[0] in HAPLOID else plain(calls[k]["GT"]) == plain(expected[k]["gt"])
            for k in hits
        )
        checks.expect(right >= 0.99 * len(hits), f"genotypes of {right} of {len(hits)} {kind} are right")

    mito = {k: v for k, v in expected.items() if k[0] == MITO}
    found = {k: v for k, v in calls.items() if k[0] == MITO}
    checks.expect(
        set(mito) == set(found),
        f"{len(set(mito) & set(found))} of {len(mito)} mitochondrial variants, "
        f"{len(set(found) - set(mito))} wrong ones",
    )
    for key in set(mito) & set(found):
        share, seen = mito[key]["fraction"], float(found[key]["AF"])
        form = {"1"} if share > 0.55 else {"0/1"} if share < 0.45 else {"1", "0/1"}
        checks.expect(
            abs(share - seen) < 0.05 and found[key]["GT"] in form,
            f"MT:{key[1]} in {seen:.0%} of the molecules, put into {share:.0%}",
        )

    # Phasing: within a block, the order of the haplotypes must not change.
    blocks: dict[tuple[str, str], list[bool]] = defaultdict(list)
    heterozygous = 0
    for key, variant in sorted(expected.items()):
        if key in calls and variant.get("gt") in ("0|1", "1|0"):
            heterozygous += 1
            genotype = calls[key]["GT"]
            if "|" in genotype and plain(genotype) == "0/1":
                blocks[key[0], calls[key]["PS"]].append(genotype == variant["gt"])
    phased = sum(map(len, blocks.values()))
    switches = sum(a != b for order in blocks.values() for a, b in pairwise(order))
    checks.expect(
        phased >= 0.97 * heterozygous and switches == 0,
        f"{phased} of {heterozygous} heterozygous variants phased in {len(blocks)} blocks, {switches} switches",
    )
    checks.expect(len(blocks) == 2, "one block for each autosome")
    return {contig: Counter(order).most_common(1)[0][0] for (contig, _), order in blocks.items()}


def structural_variants(checks: Checks, results: Path, truth: list[dict]) -> None:
    calls = [(f, i, v) for f, i, v in records(results / f"{checks.sample}.sv.vcf.gz") if f[6] == "PASS"]
    used, exact = set(), 0
    large = [v for v in truth if v["kind"] in ("DEL", "INS", "INV", "DUP")]
    for v in large:
        for number, (f, info, values) in enumerate(calls):
            near = f[0] == v["contig"] and abs(int(f[1]) - v["start"]) <= 50 and info["SVTYPE"] == v["kind"]
            if near and abs(abs(int(info["SVLEN"])) - v["size"]) <= 0.1 * v["size"]:
                used.add(number)
                exact += plain(values["GT"]) == plain(v["gt"])
                break
        else:
            checks.expect(False, f"missed {v['kind']} of {v['size']} bases at {v['contig']}:{v['start']}")
    repeats = [(v["contig"], v["start"]) for v in truth if v["kind"] == "STR"]
    extra = [
        f"{f[0]}:{f[1]} {i['SVTYPE']}"
        for n, (f, i, _) in enumerate(calls)
        if n not in used
        and i["SVTYPE"] != "BND"  # both ends of the inversions
        and not any(f[0] == c and abs(int(f[1]) - s) < 100 for c, s in repeats)
    ]
    checks.expect(
        not extra,
        f"{len(used)} of {len(large)} structural variants, wrong ones: {', '.join(extra) or 'none'}",
    )
    checks.expect(exact >= 0.85 * len(large), f"genotypes of {exact} of them are right")


def repeat_lengths(checks: Checks, results: Path, truth: list[dict]) -> None:
    calls = {(f[0], int(f[1])): v for f, _, v in records(results / f"{checks.sample}.repeats.vcf.gz")}
    known = {(v["contig"], v["start"] + 1): v for v in truth if v["kind"] == "STR"}
    for key, v in known.items():
        seen = sorted(int(n) for n in calls[key]["RB"].split(",") if n != ".") if key in calls else []
        wanted = sorted([0, v["change"]])
        good = len(seen) == 2 and all(abs(a - b) <= 2 for a, b in zip(seen, wanted, strict=True))
        checks.expect(
            good, f"repeat {v['unit']} at {key[0]}:{key[1]} changed by {seen} bases, expected {wanted}"
        )
    others = [k for k, v in calls.items() if k not in known and any(c in "123456789" for c in v["GT"])]
    checks.expect(
        len(others) <= 0.05 * len(calls), f"{len(others)} of {len(calls) - len(known)} other repeats changed"
    )


def modified_bases(checks: Checks, results: Path, first: dict[str, bool]) -> None:
    for number in (1, 2):
        counts: dict[tuple, list[int]] = defaultdict(lambda: [0, 0])
        with gzip.open(results / f"{checks.sample}.methylation.haplotype{number}.bed.gz", "rt") as stream:
            for line in stream:
                f = line.split("\t")
                if f[0] in first:
                    pair = counts[f[0], int(f[1]) // BLOCK, f[3]]
                    pair[0] += int(f[11])
                    pair[1] += int(f[9])
        errors = []
        for (contig, block, code), (modified, valid) in counts.items():
            haplotype = (number - 1) if first[contig] else 2 - number
            share = methylation(contig, block * BLOCK, haplotype)["mh".index(code)]
            errors.append(abs(modified / valid - share))
        mean, worst = sum(errors) / max(1, len(errors)), max(errors, default=1.0)
        text = f"methylation of haplotype {number}: {mean:.3f} from the truth on average, {worst:.3f} at most"
        checks.expect(mean < 0.03 and worst < 0.15, text)


def numbers(checks: Checks, run: Path, depth: float, mito: float) -> None:
    copies = json.loads((run / "qc" / f"{checks.sample}.copies.json").read_text())
    checks.expect(copies["sex_chromosomes"] == "XY", f"sex chromosomes {copies['sex_chromosomes']}")
    seen = copies["mitochondrial_copies_per_cell"]
    checks.expect(
        abs(seen - 2 * mito / depth) < 6, f"{seen} mitochondrial copies, put in {2 * mito / depth:.0f}"
    )
    segments = (run / "results" / f"{checks.sample}.copy_number.bed").read_text().splitlines()[1:]
    checks.expect(not segments, f"{len(segments)} segments with another copy number, there are none")
    log = (run / "logs" / f"{checks.sample}.long_align.log").read_text()
    if "Kept" in log and checks.sample != "hifi":
        kept, total = (int(w) for w in log.split("Kept ")[1].split("\n")[0].split() if w.isdigit())
        checks.expect(total - kept in (0, 100), f"{total - kept} reads filtered out of {total}")


def reads_used(checks: Checks, run: Path, depth: float, limit: float) -> None:
    """The caller of small variants got no more reads than the limit allows, and the report says so."""
    share = min(1.0, limit / depth) if limit else 1.0
    table = run / "results" / "quality_report_data" / "multiqc_long_reads_table.txt"
    header, *rows = [line.split("\t") for line in table.read_text().splitlines()]
    shown = next(float(row[header.index("share")]) for row in rows if row[0] == checks.sample) / 100
    checks.expect(abs(shown - share) < 0.02, f"the report names a share of {shown:.1%}, expected {share:.1%}")
    calls = records(run / "deepvariant" / f"{checks.sample}.vcf.gz")
    seen = median(int(v["DP"]) for f, _, v in calls if f[0] in "12" and f[6] == "PASS")
    wanted = share * depth
    checks.expect(
        abs(seen - wanted) < 0.1 * wanted, f"median depth of the calls {seen}, expected {wanted:.0f}"
    )
    without, counted, kept = sites_without_call(run, checks.sample)
    checks.expect(without == counted, f"{without} sites without a call, {counted} in the report")
    checks.expect(kept, "the final VCF has the sites without a call, with the filter NoCall")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("truth", type=Path)
    parser.add_argument("run", type=Path, help="run folder")
    parser.add_argument("samples", nargs="+", help="NAME, or NAME:plain if its reads carry no modified bases")
    parser.add_argument("--limit", type=float, default=0, help="small_variants_max_depth of the run")
    args = parser.parse_args()
    truth = json.loads(args.truth.read_text())
    problems = 0
    for text in args.samples:
        name, _, plain_reads = text.partition(":")
        checks = Checks(name)
        results = args.run / "results"
        first = small_variants(checks, results, truth, fewer=bool(args.limit))
        structural_variants(checks, results, truth)
        repeat_lengths(checks, results, truth)
        if plain_reads:
            packed = (results / f"{name}.methylation.all.bed.gz").read_bytes()
            checks.expect(not gzip.decompress(packed), "no modified bases without their tags")
        else:
            modified_bases(checks, results, first)
        numbers(checks, args.run, depth=36, mito=1000)
        reads_used(checks, args.run, depth=36, limit=args.limit)
        problems += checks.problems
    for name in results_on_decoy(args.run / "results"):
        print(f"BAD {name} has results on the decoy")
        problems += 1
    report = args.run / "results" / "quality_report.html"
    print(f"{problems} problems, report {'written' if report.is_file() else 'MISSING'}")
    sys.exit(bool(problems) or not report.is_file())


if __name__ == "__main__":
    main()
