"""Make a tiny genome with genes, and reads of ATAC-seq, DNase-seq, ChIP-seq, CUT&Tag and STARR-seq with peaks at known places.

ATAC-seq, and the inputs of ChIP-seq, are on two lanes, with the copies of a fragment on either of them.
Samples: two ATAC replicates, two DNase replicates of pairs and one of single reads, all of 36 bases, two of single DNase reads as they
were in 2010, with base qualities on the scale of that time: 25 bases with one name for all reads, and 20 or 21 bases with a linker and N behind them; two ChIP replicates with input, a broad mark, a single-end ChIP with its own
input, CUT&Tag without control, two STARR-seq replicates (RNA) with the DNA of their library. Traps: mitochondrial reads, PCR duplicates, adapters in short fragments,
a repeat, a blacklisted region, regions that are high in the input too, peaks in only one replicate.
"""

import argparse
import gzip
import random
from collections import Counter
from pathlib import Path

from synthetic import COMPLEMENT, DECOY, decoy, sequence, write_fasta, write_pairs, write_profile

SIZES = {"1": 1_600_000, "2": 800_000, "X": 200_000, "Y": 100_000, "MT": 16_600}
REPEAT, BLACKLIST = ("X", 100_000, 103_000), ("2", 700_000, 703_000)
IN_INPUT_TOO = [("2", 502_000, 504_000), ("2", 522_000, 524_000), ("2", 542_000, 544_000)]
DOMAINS = [("2", 400_000, 430_000), ("2", 600_000, 612_000)]
HOT_CUT = ("X", 50_000)  # many fragments begin or end at exactly this cut
ADAPTERS = {"tn5": "CTGTCTCTTATACACATCTCCGAGCCCACGAGAC", "truseq": "AGATCGGAAGAGCACACGTCTGAACTCCAGTCA"}
# Single reads of DNase-seq, with the bases of DNA in each. The oldest protocol leaves 20 or 21 and then a linker.
SINGLE_DNASE = {"dnase_single": 36, "dnase_25": 25, "dnase_linker": 20}
LINKER = "TCGTATGCCGTCTTCTGCTTG"
BACKGROUND = 40_000
LANES = ("atac_1", "input", "single_input")
# Free text in the sample sheet, treatment and age. Signs that a shell or a table could take for something else.
NOTES = {
    "starr_1": ("dexamethasone, 100 nM; 4 h & 'fresh' $HOME", "52 years"),
    "starr_2": ("dexamethasone 1 µM", ""),
    "tf_1": ("", "3 months"),
}
Fragment = tuple[str, int, int]


def slots(contig: str) -> range:
    return range(10_000, SIZES[contig] - 5_000, 10_000)


def places() -> dict[str, list[tuple[str, int, int]]]:
    """Centres of peaks with their number of fragments, and gene starts with their strand."""
    found: dict[str, list[tuple[str, int, int]]] = {
        k: [] for k in ("genes", "open", "one_replicate", "sites", "active")
    }
    for contig in ("1", "2"):
        for number, at in enumerate(slots(contig)):
            kind = number % 8
            if kind % 2 == 0:
                found["genes"].append((contig, at, 1 if number % 4 == 0 else -1))
            if contig == "1" and kind in (0, 2, 3):
                found["open"].append((contig, at, (60, 150, 400)[number % 3]))
            if contig == "1" and kind == 5 and number < 60:
                found["one_replicate"].append((contig, at, 150))
            if contig == "1" and kind == 1:
                found["active"].append((contig, at, (60, 120, 300)[number % 3]))
            if kind == 7 and number < 100 and not (contig == "2" and 390_000 < at < 620_000):
                found["sites"].append((contig, at, (50, 100, 300)[number % 3]))
    return found


def tn5_size(rng: random.Random) -> int:
    """Open DNA, one or two nucleosomes between two cuts."""
    kind = rng.random()
    if kind < 0.55:
        return min(120, int(35 + rng.expovariate(1 / 35)))
    return int(rng.gauss(200, 18) if kind < 0.85 else rng.gauss(390, 25))


def tn5(rng: random.Random, contig: str, cut: int) -> Fragment:
    """The 9 bases at each cut are copied to both sides, so a fragment reaches 9 bases further."""
    other = cut + tn5_size(rng) * rng.choice((1, -1))
    return contig, min(cut, other), max(cut, other) + 9


def dnase(rng: random.Random, contig: str, cut: int) -> Fragment:
    """DNase I cuts before the base `cut` and copies nothing: what lies left of it ends there. The shortest
    fragments are shorter than a read, so that it runs into the adapter."""
    other = cut + min(180, int(32 + rng.expovariate(1 / 35))) * rng.choice((1, -1))
    return contig, min(cut, other), max(cut, other)


def sheared(rng: random.Random, contig: str, site: int, average: int = 200) -> Fragment:
    size = max(100, int(rng.gauss(average, 30)))
    start = site - rng.randrange(size)
    return contig, start, start + size


def longer(rng: random.Random, contig: str, site: int) -> Fragment:
    return sheared(rng, contig, site, 260)


def cloned(rng: random.Random, contig: str, site: int) -> Fragment:
    """A fragment of a STARR-seq library that holds the site."""
    return sheared(rng, contig, site, 400)


def background(rng: random.Random, number: int, make) -> list[Fragment]:
    contigs = [c for c in SIZES if c != "MT"]
    chosen = rng.choices(contigs, weights=[SIZES[c] for c in contigs], k=number)
    return [make(rng, c, rng.randrange(1_000, SIZES[c] - 1_000)) for c in chosen]


def within(rng: random.Random, regions: list[Fragment], per_base: float, make) -> list[Fragment]:
    return [make(rng, c, rng.randrange(s, e)) for c, s, e in regions for _ in range(int((e - s) * per_base))]


def read_pair(
    rng: random.Random, genome: dict[str, str], fragment: Fragment, turned: bool, length: int, adapter: str
):
    contig, start, end = fragment
    molecule = genome[contig][start:end]
    pair = []
    for strand in (molecule, molecule.translate(COMPLEMENT)[::-1]):
        read = (strand + adapter + "A" * length)[:length]
        if rng.random() < 0.15:
            at = rng.randrange(length)
            read = read[:at] + rng.choice("ACGT") + read[at + 1 :]
        pair.append(read)
    if turned:
        pair.reverse()
    return pair


def with_linker(rng: random.Random, fragment: str) -> str:
    """50 bases: DNA, linker, and what the machine wrote behind the 35th base: mostly N."""
    read = (fragment[: 20 + rng.randrange(2)] + LINKER + "A" * 50)[:50]
    return read[:35] + "".join(base if rng.random() < 0.3 else "N" for base in read[35:])


def old_qualities(rng: random.Random, read: str) -> str:
    """Values of 2 to 40, written with 64 added as Illumina did until 2011."""
    return "".join("B" if base == "N" else chr(64 + rng.randrange(28, 41)) for base in read)


def first_cut(fragment: Fragment, turned: bool) -> tuple[str, int, str]:
    """The first base of the first read of a fragment, and its strand."""
    contig, start, end = fragment
    return (contig, end - 1, "-") if turned else (contig, start, "+")


def overlaps(fragment: Fragment, region: Fragment) -> bool:
    return fragment[0] == region[0] and fragment[1] < region[2] and fragment[2] > region[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outdir", type=Path)
    parser.add_argument("--seed", type=int, default=11)
    args = parser.parse_args()
    rng, out = random.Random(args.seed), args.outdir
    (out / "truth").mkdir(parents=True, exist_ok=True)

    genome = {name: sequence(rng, size) for name, size in SIZES.items()}
    genome["Y"] = genome["Y"][:40_000] + genome["X"][100_000:103_000] + genome["Y"][43_000:]
    write_fasta(out / "genome.fa", genome)
    genome[DECOY] = decoy()
    known = places()
    with (out / "genes.gtf").open("w") as gtf:
        for number, (contig, at, strand) in enumerate(known["genes"]):
            first, last = (at, at + 4_000) if strand > 0 else (at - 4_000, at)
            note = f'gene_id "G{number}"; gene_biotype "protein_coding";'
            gtf.write(f"{contig}\ttest\tgene\t{first + 1}\t{last + 1}\t.\t{'+-'[strand < 0]}\t.\t{note}\n")
    (out / "blacklist.bed").write_text("\t".join(map(str, BLACKLIST)) + "\n")
    write_profile(out, "genes.gtf")
    with (out / "synthetic.toml").open("a") as profile:
        profile.write('\n[[blacklist]]\nurl = "blacklist.bed"\n')

    def opened(centres, make=tn5) -> list[Fragment]:
        return [
            make(rng, c, at + rng.randrange(-125, 125))
            for c, at, n in centres
            for _ in range(int(n * rng.uniform(0.9, 1.1)))
        ]

    def bound(centres, make, scale: float = 1) -> list[Fragment]:
        return [
            make(rng, c, at) for c, at, n in centres for _ in range(int(n * scale * rng.uniform(0.9, 1.1)))
        ]

    everywhere = [*IN_INPUT_TOO, BLACKLIST]
    hot = [tn5(rng, *HOT_CUT) for _ in range(150)]
    samples: dict[str, list[Fragment]] = {}
    for name in ("atac_1", "atac_2"):
        samples[name] = background(rng, BACKGROUND, tn5) + opened(known["open"]) + hot
        samples[name] += within(rng, [BLACKLIST], 0.5, tn5)
    samples["atac_1"] += opened(known["one_replicate"])
    for name in ("dnase_1", "dnase_2", *SINGLE_DNASE):
        samples[name] = background(rng, BACKGROUND, dnase) + opened(known["open"], dnase)
        samples[name] += [dnase(rng, *HOT_CUT) for _ in range(150)] + within(rng, [BLACKLIST], 0.5, dnase)
    samples["dnase_1"] += opened(known["one_replicate"], dnase)
    for name in ("tf_1", "tf_2", "single", "mark", "input", "single_input"):
        make = longer if name.startswith("single") else sheared
        samples[name] = background(rng, BACKGROUND, make) + within(rng, everywhere, 0.15, make)
        if name in ("tf_1", "tf_2", "single"):
            samples[name] += bound(known["sites"], make)
    samples["mark"] += within(rng, DOMAINS, 0.08, sheared)
    near = lambda r, c, at: tn5(r, c, at + r.randrange(-60, 60))
    samples["tag"] = background(rng, 8_000, tn5) + bound(known["sites"], near)
    # The library holds more of some regions. More RNA comes from them as well, but they are not active.
    for name in ("starr_1", "starr_2", "starr_input"):
        samples[name] = background(rng, BACKGROUND, cloned) + within(rng, everywhere, 0.15, cloned)
        if name != "starr_input":
            samples[name] += bound(known["active"], cloned)

    for name, fragments in samples.items():
        transposase = name.startswith(("atac", "tag"))
        single = name.startswith("single") or name in SINGLE_DNASE
        length = SINGLE_DNASE.get(name, 36) if name.startswith("dnase") else 50 if single else 75
        unique = list(dict.fromkeys(fragments))
        move = 4 if transposase else 0
        lost = (BLACKLIST, REPEAT, ("Y", 40_000, 43_000))
        kept = [f for f in unique if not any(overlaps(f, region) for region in lost)]
        molecules = list(unique)
        if transposase or name.startswith("dnase"):
            mito = SIZES["MT"]
            molecules += [tn5(rng, "MT", rng.randrange(600, mito - 600)) for _ in range(len(unique) // 3)]
        molecules += [(DECOY, at, at + 180) for at in range(5_000, 5_300)]  # would be a peak
        # Which end is read first belongs to the molecule: its copies begin at the same end.
        turned = {molecule: rng.random() < 0.5 for molecule in molecules}
        copied = rng.sample(molecules, len(molecules) // (3 if name.startswith("starr") else 7))  # duplicates
        molecules += copied
        with gzip.open(out / "truth" / f"{name}.bed.gz", "wt") as truth:
            if name in SINGLE_DNASE:  # one read shows one cut; the strand tells which end of the read it is
                cuts = Counter(first_cut(m, turned[m]) for m in molecules if m[0] in SIZES and m[0] != "MT")
                for (contig, at, strand), copies in sorted(cuts.items()):
                    read = (contig, at, at + length) if strand == "+" else (contig, at + 1 - length, at + 1)
                    if not any(overlaps(read, region) for region in lost):
                        truth.write(f"{contig}\t{at}\t{at + 1}\t.\t{copies}\t{strand}\n")
            elif name.startswith(("starr", "dnase")):  # with the number of copies: only DNase-seq counts them
                copies = Counter(copied)
                truth.writelines(f"{c}\t{s}\t{e}\t.\t{1 + copies[c, s, e]}\t.\n" for c, s, e in sorted(kept))
            else:
                truth.writelines(f"{c}\t{s + move}\t{e - move}\n" for c, s, e in sorted(kept))
        rng.shuffle(molecules)
        adapter = ADAPTERS["tn5" if transposase else "truseq"]
        pairs = []
        for number, fragment in enumerate(molecules):
            bases = 21 if name == "dnase_linker" else length
            first, second = read_pair(rng, genome, fragment, turned[fragment], bases, adapter)
            pairs.append((f"SIM:1:{name}:1:{1101 + number % 78}:{number % 30000}:{number}", first, second))
        half = len(pairs) // 2
        lanes = {f"{name}_L1": pairs[:half], f"{name}_L2": pairs[half:]} if name in LANES else {name: pairs}
        for file, part in lanes.items():
            if name in ("dnase_25", "dnase_linker"):
                with gzip.open(out / f"{file}.fastq.gz", "wt", compresslevel=1) as fastq:
                    for n, r, _ in part:
                        read = with_linker(rng, r) if name == "dnase_linker" else r
                        title = "0:0:0:0" if name == "dnase_25" else f"{n} 1:N:0:ACGT"
                        fastq.write(f"@{title}\n{read}\n+\n{old_qualities(rng, read)}\n")
            elif single:
                with gzip.open(out / f"{file}.fastq.gz", "wt", compresslevel=1) as fastq:
                    fastq.writelines(f"@{n} 1:N:0:ACGT\n{r}\n+\n{'I' * len(r)}\n" for n, r, _ in part)
            else:
                write_pairs(out / file, part)
        print(f"{name}: {len(molecules)} fragments, {len(kept)} different ones should be found")

    with (out / "truth" / "peaks.tsv").open("w") as table:
        table.write("kind\tcontig\tstart\tend\tfragments\n")
        for kind, half in (("open", 125), ("one_replicate", 125), ("sites", 1), ("active", 1)):
            table.writelines(f"{kind}\t{c}\t{at - half}\t{at + half}\t{n}\n" for c, at, n in known[kind])
        table.write(f"open\t{HOT_CUT[0]}\t{HOT_CUT[1]}\t{HOT_CUT[1] + 9}\t{len(hot)}\n")
        table.writelines(f"domain\t{c}\t{s}\t{e}\t0\n" for c, s, e in DOMAINS)
        table.writelines(f"in_input_too\t{c}\t{s}\t{e}\t0\n" for c, s, e in IN_INPUT_TOO)

    sheet = [
        "sample\tassay\ttarget\tgroup\tcontrol\tpeaks\treads1\treads2\tnote_treatment\tnote_age\tadapter1"
    ]
    for lane in ("L1", "L2"):
        sheet.append(f"atac_1\tatac\t\tcells\t\t\tatac_1_{lane}_R1.fastq.gz\tatac_1_{lane}_R2.fastq.gz\t\t")
        sheet.append(f"input\tcontrol\t\t\t\t\tinput_{lane}_R1.fastq.gz\tinput_{lane}_R2.fastq.gz\t\t")
        sheet.append(f"single_input\tcontrol\t\t\t\t\tsingle_input_{lane}.fastq.gz\t\t\t")
    for name, design in {
        "atac_2": "atac\t\tcells\t\t",
        "dnase_1": "dnase\t\tcells\t\t",
        "dnase_2": "dnase\t\tcells\t\t",
        "tf_1": "chip\tTF\tcells\tinput\t",
        "tf_2": "chip\tTF\tcells\tinput\t",
        "mark": "chip\tMARK\t\tinput\tbroad",
        "tag": "cuttag\tTF\t\t\t",
        "starr_1": "starr\t\tcells\tstarr_input\t",
        "starr_2": "starr\t\tcells\tstarr_input\t",
        "starr_input": "control\t\t\t\t",
    }.items():
        notes = "\t".join(NOTES.get(name, ("", "")))
        sheet.append(f"{name}\t{design}\t{name}_R1.fastq.gz\t{name}_R2.fastq.gz\t{notes}")
    sheet.append("single\tchip\tTF\tother\tsingle_input\t\tsingle.fastq.gz\t\t\t")
    sheet.append("dnase_single\tdnase\t\tsingle\t\t\tdnase_single.fastq.gz\t\t\t")
    sheet.append("dnase_25\tdnase\t\told\t\t\tdnase_25.fastq.gz\t\t\t")
    sheet = [sheet[0], *(f"{line}\t" for line in sheet[1:])]
    sheet.append(f"dnase_linker\tdnase\t\tlinker\t\t\tdnase_linker.fastq.gz\t\t\t\t{LINKER}")
    (out / "first.tsv").write_text("\n".join(sheet) + "\n")


if __name__ == "__main__":
    main()
