"""How much is lost when the mates of pairs are used as single reads? Same molecules, same reads, called both ways.

make    a made-up genome with many repeats, where a read alone often cannot tell its place, and reads of 100 bases
score   recall and precision of the small variants of both samples on the chromosomes 1 and 2
"""

import random
from pathlib import Path

import synthetic
import typer
from check import read_vcf
from synthetic import (
    COMPLEMENT,
    Variant,
    apply,
    deletion,
    sequence,
    snv,
    write_fasta,
    write_pairs,
    write_single,
)

SIZES = {"1": 1_600_000, "2": 600_000, "X": 200_000, "Y": 100_000, "MT": 16_600}
CALLED = ("1", "2")
FAMILIES = [(300, 60), (300, 60), (1_000, 40), (1_000, 40), (6_000, 12), (6_000, 12)]  # length, copies
MOST_DIFFERENT = 0.10  # share of bases in which a copy differs from its family
DEPTH, READ, FRAGMENT, SPREAD = 32, 100, 300, 40

app = typer.Typer()


def insertion(rng: random.Random, contig: str, reference: str, position: int, size: int) -> Variant:
    """Shifted to the left as far as it goes, as callers write it."""
    bases = sequence(rng, size)
    while reference[position - 1] == bases[-1]:
        bases = bases[-1] + bases[:-1]
        position -= 1
    before = reference[position - 1]
    return Variant(contig, position, before, before + bases, 0.5)


def with_repeats(rng: random.Random, genome: dict[str, str]) -> None:
    contigs = {name: list(genome[name]) for name in CALLED}
    for length, copies in FAMILIES:
        family = sequence(rng, length)
        for _ in range(copies):
            different = rng.uniform(0, MOST_DIFFERENT)
            copy = "".join(
                rng.choice("ACGT") if rng.random() < different * 4 / 3 else base for base in family
            )
            if rng.random() < 0.5:
                copy = copy.translate(COMPLEMENT)[::-1]
            name = rng.choices(CALLED, weights=[SIZES[n] for n in CALLED])[0]
            start = rng.randrange(SIZES[name] - length)
            contigs[name][start : start + length] = copy
    genome.update({name: "".join(bases) for name, bases in contigs.items()})


@app.command()
def make(outdir: Path, seed: int = 11) -> None:
    rng = random.Random(seed)
    synthetic.READ, synthetic.FRAGMENT, synthetic.SPREAD = READ, FRAGMENT, SPREAD
    outdir.mkdir(parents=True, exist_ok=True)
    genome = {name: sequence(rng, size) for name, size in SIZES.items()}
    with_repeats(rng, genome)
    write_fasta(outdir / "genome.fa", genome)

    truth: list[Variant] = []
    for name in CALLED:
        for place in range(1_000, SIZES[name] - 1_000, 500):
            position = place + rng.randrange(300)
            kind = rng.random()
            if kind < 0.88:
                truth.append(snv(rng, name, genome[name], position, rng.choice((0.5, 0.5, 1.0))))
            elif kind < 0.94:
                truth.append(deletion(name, genome[name], position, rng.randint(1, 15), 0.5))
            else:
                truth.append(insertion(rng, name, genome[name], position, rng.randint(1, 15)))
    on = {v: rng.randrange(2) for v in truth}  # the copy that carries a variant of half of the molecules
    pairs = []
    for name, bases in genome.items():
        for copy in range({"MT": 40, "X": 1, "Y": 1}.get(name, 2)):
            here = [v for v in truth if v.contig == name and (v.fraction == 1.0 or on[v] == copy)]
            pairs += synthetic.reads(rng, apply(bases, here), name == "MT", DEPTH / 2, f"{name}{copy}")
    rng.shuffle(pairs)
    write_pairs(outdir / "pairs", pairs)
    ends = [pair[mate] for mate in (1, 2) for pair in pairs]
    write_single(outdir / "single", [(f"S000001.{n}", end) for n, end in enumerate(ends, start=1)])
    synthetic.write_profile(outdir)
    rows = [f"{v.contig}\t{v.position}\t{v.ref}\t{v.alt}\t{v.fraction}\n" for v in truth]
    (outdir / "truth.tsv").write_text("contig\tposition\tref\talt\tfraction\n" + "".join(rows))
    (outdir / "samples.tsv").write_text(
        "sample\treads1\treads2\npairs\tpairs_R1.fastq.gz\tpairs_R2.fastq.gz\nsingle\tsingle.fastq.gz\t\n"
    )
    print(f"{len(pairs)} read pairs, {len(truth)} variants")


@app.command()
def score(data: Path, results: Path) -> None:
    truth: dict[bool, set[tuple[str, int, str, str, bool]]] = {True: set(), False: set()}
    for line in (data / "truth.tsv").read_text().splitlines()[1:]:
        contig, position, ref, alt, fraction = line.split("\t")
        truth[len(ref) == len(alt)].add((contig, int(position), ref, alt, fraction == "1.0"))
    print("reads\tkind\tin the truth\tmissed\tfalse\trecall\tprecision")
    for sample in ("pairs", "single"):
        calls = {
            (*key, set(call["GT"]) <= set("1/|"))
            for key, call in read_vcf(results / "results" / f"{sample}.vcf.gz").items()
            if key[0] in CALLED and call["FILTER"] in ("PASS", ".")
        }
        for single_base, kind in ((True, "single bases"), (False, "insertions and deletions")):
            called = {c for c in calls if (len(c[2]) == len(c[3])) == single_base}
            right = len(called & truth[single_base])
            missed, false = len(truth[single_base]) - right, len(called) - right
            if not right:
                raise SystemExit(f"{sample}: no {kind} found")
            print(
                f"{sample}\t{kind}\t{len(truth[single_base])}\t{missed}\t{false}"
                f"\t{right / (right + missed):.4f}\t{right / (right + false):.4f}"
            )


if __name__ == "__main__":
    app()
