# contacts: Hi-C and Micro-C

Reads in; the pairs of places that touch in the nucleus, contact maps at many bin sizes, and a quality report out. For any
genome with a profile.

For research use. Loops, domains and compartments are not called here: the maps go into the tools made for that, such as
[cooltools](https://github.com/open2c/cooltools) or [Juicer](https://github.com/aidenlab/juicer).

## Input

```bash
just-pipelines reference human contacts
just-pipelines init contacts runs/nuclei --samples samples.tsv --genome human
just-pipelines run runs/nuclei
```

Read pairs as FASTQ files, in one or several lanes, or BAM and CRAM files. The pipeline needs the same index as `dna`, so there is
nothing to build if you have that one. Reads from BAM and CRAM files are always aligned again: we cannot see in a file whether
its two ends were aligned on their own. Besides the [usual columns](../../README.md#sample-sheet):

| Column | Meaning |
|---|---|
| `enzyme` | `DpnII`, `MboI`, `HindIII`, `NcoI`, `Arima` (two enzymes, GATC and GANTC) or `DpnII+DdeI` (Hi-C 3.0). Leave it empty for Micro-C and for any library that was not cut with one of these. |

```text
sample	enzyme	reads1	reads2
liver	DpnII	liver_R1.fastq.gz	liver_R2.fastq.gz
nuclei		microc_R1.fastq.gz	microc_R2.fastq.gz
```

All lanes of a sample count as one library: copies are searched across them. Give each library its own sample name, and join the maps
afterwards with `hictk merge`.

**Relatives.** Omni-C and DNase Hi-C (leave `enzyme` empty) make the same kind of reads and should work unchanged. So should HiChIP and PLAC-seq
up to the raw maps, but do not use the balancing weights there: they remove the enrichment that the antibody makes. None of these was
tested. Not for Pore-C (long reads), ChIA-PET with linkers, or capture methods that need their list of baits.

## Results

| File | Content |
|---|---|
| `results/pairs/SAMPLE.pairs.gz` | One line per contact, in the [.pairs format](https://github.com/4dn-dcic/pairix/blob/master/pairs_format_specification.md) of 4DN; `.px2` is the index of pairix |
| `results/maps/SAMPLE.mcool` | Map at all bin sizes, for cooler, cooltools, HiGlass |
| `results/maps/SAMPLE.hic` | The map between chromosomes for Juicebox and Juicer, format version 9, with [fewer bin sizes](#the-hic-file). `--set hic=no` leaves it out |
| `results/quality.tsv` | One line per sample, explained [below](#quality) |
| `results/decay.tsv` | How often two bases touch, by their distance: the P(s) curve |
| `results/quality_report.html` | All of this as plots, with the trimming |
| `aligned/SAMPLE.cram` | All alignments, in the order of the reads |

- **A position** is the first base of the read, that is the outer end of the ligated molecule, counted from 1.
- **The maps hold raw counts**, one for each line of the file of contacts. Use these if you normalise yourself.
- **Weights** that balance the map (ICE, over the whole genome) lie beside the counts at every bin size: `weight` and `ICE` in `.mcool`, `ICE` in `.hic`.
  Cooler uses them with `balance=True`. Bins with too few contacts have none. The two diagonals nearest to the middle were left out to find them.
- **Left out** of pairs and maps: mitochondria, and decoys such as the virus in the human reference. The mitochondrial share is in the quality table.
- **Not left out**: regions of a blacklist. Balancing removes most of them, the raw counts keep them.
- Chromosomes have the names of our reference, `1` and not `chr1`.

Bin sizes: 1, 2, 5, 10, 25, 50, 100, 250 and 500 kb, 1 and 2.5 Mb. Change them with `--set resolutions=5000,10000`; all must be multiples of the smallest.

### The .hic file

- **Bin sizes:** 5, 10, 25, 100 and 250 kb, 1 Mb. Change them with `--set hic_resolutions=5000,100000`; all must be multiples of the smallest.
- **Without unplaced sequences**, only the numbered chromosomes, X and Y. Between these the counts are the same as in `.mcool`. In our human library 0.06 % of the contacts had an end on an unplaced sequence.
- **The weights** (`ICE`) are worked out without the unplaced sequences, so they can differ a little from those in `.mcool`.

### Quality

| Column | Meaning |
|---|---|
| `read_pairs` | After trimming |
| `placed` | Share whose two ends both have one sure place on the chromosomes |
| `mitochondrial` | Share with an end in the mitochondria |
| `duplicates` | Share of the placed pairs that are copies |
| `same_fragment` | Share of the different pairs that were left out because both ends lie on one piece between two sites of the enzyme |
| `contacts` | Different pairs that are left |
| `cis`, `trans` | Share within one chromosome, and between two. Many contacts between chromosomes mean many random ligations |
| `cis_1kb`, `cis_20kb` | Share within one chromosome and at least so far apart. `cis_20kb` tells best how much a library is worth |
| `inward_below_1kb` | Share less than 1 kb apart with reads that point at each other. In Micro-C this is mostly DNA that was never ligated |
| `decay_slope` | Slope of the P(s) curve between 100 kb and 1 Mb, both on a logarithmic scale |

## Steps

1. **Align.** Trim adapters, then align with bwa-mem3 `--hic` (the same as `-5SP`): the two reads of a pair are aligned on their own.
2. **Contacts.** Pair up the places, sort, remove duplicates, remove pairs within one piece of the enzyme, index.
3. **Map.** Count at the smallest bin size, add up for the larger ones, balance each.
4. **Report.**

### Decisions

- **No pairing in the alignment.** An aligner for whole genomes expects both reads close together. If one read fits in two places, it takes the one
  near its mate, which invents short contacts. Our test shows this.
- **Junctions inside a read.** Such a read has two places. The outer one counts, as it is the end of the molecule. If it is not sure, the
  pair is left out (`--walks-policy 5any`). The default of pairtools, `5unique`, takes the next sure place instead. In short molecules that is the other end once more:
  on our simulated Micro-C it added 97 false contacts below 1 kb to 391,146 right ones and found no more right ones. Molecules of three or more pieces give one contact, not all.
- **Mapping quality 30** on both ends (`min_mapq`), as in our other pipelines. 4DN takes 1 and therefore has more contacts in repeats.
- **Duplicates**: both ends within 3 bases of each other and on the same strands, the default of pairtools.
- **The enzyme is only a filter.** The aligner finds the junctions by itself, so the enzyme is not needed to cut the reads. It only serves to remove pairs
  within one piece, which were never ligated or are circles. They are at most a few kb apart. Without `enzyme` they stay in, near the diagonal.
- **Raw counts and weights, never balanced counts**, so that users can choose their own scale.
- **A smaller `.hic`.** hictk writes the index of the whole file again after each pair of sequences and each bin size. The 170 unplaced sequences of the human reference
  make 2,174 pairs out of 300, and with all of them and 11 bin sizes it was stopped unfinished after 65 minutes. Without them it takes [38 minutes with 11 bin sizes and 8 with our six](../../docs/VALIDATION.md#contacts-results-on-hi-c-of-gm12878).
- **5 kb and 100 kb** are among the bin sizes because our models of DNA learn from maps at these two.

### Tools and why

| Step | Tool | Reason |
|---|---|---|
| Align | [bwa-mem3](https://github.com/fg-labs/bwa-mem3) 0.19.0 | As in our other pipelines; has a mode for Hi-C |
| Contacts | [kira-pairs](https://github.com/ARyaskov/kira-pairs) 0.2.0 (December 2026, MIT) | Rust. Does the work of pairtools in parallel and in one stream. Very young, by one author, so we compared it, see below |
| Maps | [hictk](https://github.com/paulsengroup/hictk) 2.2.0 (November 2025, MIT) | C++. One program for `.mcool` and `.hic`, from the pairs to balanced maps. Taken from the image of its makers. It reports its use to its authors by default; we switch that off |
| Index of the pairs | [pairix](https://github.com/4dn-dcic/pairix) 0.3.9 (January 2025, MIT) | C, old, but its index is part of the format |
| Report | [MultiQC](https://github.com/MultiQC/MultiQC) 1.35 | Has plots for the statistics of pairtools, which kira-pairs writes as well |

Looked at and not taken, December 2026:

| Tool | Why not |
|---|---|
| [pairtools](https://github.com/open2c/pairtools) 1.1.3 | The standard, and the reference for our comparison. Python; the newest version on PyPI, 1.1.2, does not start with Python 3.13 |
| [cooler](https://github.com/open2c/cooler) 0.12.1 | The standard for `.mcool`, also actively developed. Python, and cannot write `.hic` |
| [rust-hic](https://github.com/shaojunyu/rust-hic) 0.5.0 | The whole way from reads to maps in Rust, but its licence is not a free one: it shuts out some users |
| [drongo](https://github.com/rustgenomics/drongo) 0.5.2 | Rust, with an aligner of its own; first published this month |
| [Rustpair](https://github.com/AI4S-YB/Rustpair) | Rust copy of pairtools without a release or a licence file |

## What is tested

The whole test, from reads to results, passed on a cluster with our images, on simulated data where we know every contact: a genome of 3.6 million bases,
one Hi-C library cut with DpnII on two lanes, one Micro-C library, about 300,000 contacts in each. The reads contain junctions, copies, adapters, DNA that was never
ligated, circles, mitochondria, a decoy, and contacts next to a repeat. `test/check.py` works out every expected number itself. In December 2026:

- **Contacts:** none at a wrong place, none counted twice, 0.01 % missed. In a quarter to a third of them a junction inside a read had to be resolved.
- **Numbers:** the shares of duplicates, of pairs within one piece, within and between chromosomes and above 1 and 20 kb agree with the truth to 0.1 percentage points.
- **Maps:** the counts per pair of 10 kb bins differ from the simulated ones by 0.01 %. The contacts fall with the distance to the power of -1.11 (simulated: -1.1), the
  boundary lies in its bin, the loop stands out, and the balanced rows have equal sums. `.hic` holds the same counts as `.mcool`, has version 9 in its header, and leaves out a sequence that the genome profile does not call a chromosome.
- **Inputs:** the same reads from a CRAM and a BAM file give the same contacts.
- **Decoy:** no result names it.
- **Counter-checks** (`run.sh WORK_DIR broken`): the comparison fails, as it must, if the reads are aligned as ordinary pairs (265 contacts at the wrong copy of
  the repeat instead of none), if duplicates stay in, and if the filter by enzyme is left out.
- **kira-pairs against pairtools 1.1.2** on the alignments of the simulated Hi-C library: the same output, line by line, after each of the three steps
  (parsing, sorting, removing duplicates).

On **real data**, one public Hi-C library of 99 million read pairs, the map agrees with the one that 4DN made from the same reads: a correlation of 0.98 at 1 Mb after
dividing by the average at each distance, and the same slope of the P(s) curve. Its `.hic` file holds the same counts between chromosomes as `.mcool` at 5 and 100 kb. See [the numbers](../../docs/VALIDATION.md#contacts-results-on-hi-c-of-gm12878).

Not tested: Micro-C on real data; all enzymes but DpnII on simulated data; species other than human; more than 100 million read pairs, and
the memory they need; the relatives named above; bin sizes below 1 kb; the maps in Juicebox and HiGlass. Balancing is compared with equal sums of rows and read
with cooler, not compared with the weights of another program.
