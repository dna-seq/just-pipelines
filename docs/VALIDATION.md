# Validation: how reliable are the results?

Each pipeline is measured in two ways. **Simulated data** show that the parts fit together, because we made the data and know the truth.
**Real data** with a trusted result show how accurate the pipeline is. Only the second says something about real samples.

A number goes in here only with the sample, the commit of the pipeline and the way to repeat it. Bad results go in too.

## All kinds of validation in one table

One row for each result a user gets. **Simulated** means a made-up genome where we know the truth, so every wrong answer shows. **Real data** means a public
human sample, compared with a result from outside this project where one exists. Follow a result to its sample, commit, command and limits.

| What you get | Pipeline | Checked against | Result | Simulated | Real data |
|---|---|---|---|:-:|:-:|
| **Small variants**, short reads | `dna` | Genome in a Bottle, six people of two families | [**F1 0.993 to 0.997** single bases, **0.984 to 0.998** insertions and deletions, the lowest from uneven libraries; 0.15 to 0.56 % of the child's variants do not fit the parents](#dna-small-variants) | ✅ | ✅ |
| **Small variants**, the same reads as other pipelines | `dna` | precisionFDA Truth Challenge V2, HG002 at 35x | [**fifth of six:** F1 0.9964 and 0.9957, behind DRAGEN, Sentieon, Roche and Google's entry of 2020, ahead of GATK](#dna-beside-other-pipelines-on-the-same-reads) | ✅ | 🟡 |
| **Small variants**, long reads | `nanopore` | Genome in a Bottle, HG002, chromosome 20 | [**F1 0.9995** single bases, 0.93 insertions and deletions](#nanopore-hg002-chromosome-20) | ✅ | ✅ |
| **Gene expression** | `rna` | known mixtures and PCR of 10,192 genes (SEQC) | [**94 %** of genes fit the mixture; **97 %** change in the direction PCR sees](#rna-results-on-seqc) | ✅ | ✅ |
| **Methylation per CpG** | `methylation` | Bismark, run by two other groups, two samples | [**correlation 0.994** and **0.984** over 16.8 and 26.7 million CpGs](#methylation-one-human-em-seq-sample) | ✅ | ✅ |
| **Open chromatin**, ATAC-seq | `chromatin` | ENCODE, GM12878 | [**98 %** of ENCODE's strict peaks found; 96 % of ours are in ENCODE's default set](#chromatin-results-on-atac-seq-of-gm12878) | ✅ | ✅ |
| **Histone marks**, ChIP-seq | `chromatin` | ENCODE, four experiments, two cell types | [**95 to 99 %** of our peaks are in ENCODE's default set; 64 to 93 % of ENCODE's found, its weak ones are missing](#21-experiments-of-encode-from-the-raw-reads) | ✅ | ✅ |
| **Open chromatin**, DNase-seq | `chromatin` | ENCODE, K562 | [**83 to 87 %** of ENCODE's peaks found; 96 % of cuts at the same base](#chromatin-results-on-dnase-seq-of-k562) | ✅ | ✅ |
| **Contact maps**, Hi-C | `contacts` | 4DN, GM12878 | [**correlation 0.98** at 1 Mb with 4DN's map of the same reads](#contacts-results-on-hi-c-of-gm12878) | ✅ | ✅ |
| **5' ends of RNA**, PRO-cap | `ends` | ENCODE, K562 and four more cell lines | [**correlation 0.91 to 0.98** per base with ENCODE's tracks of the same reads](#ends-results-on-pro-cap-of-k562) | ✅ | ✅ |
| **5' ends of RNA**, CAGE and RAMPAGE | `ends` | ENCODE, K562 | [**correlation 0.87 to 0.97** per base with ENCODE's tracks of the same reads](#ends-results-on-cage-and-rampage-of-k562); most of the rest is a linker that ENCODE leaves | ✅ | ✅ |
| **Crosslinks of a protein to RNA**, eCLIP | `ends` | ENCODE, RBFOX2 in HepG2 | [**96 to 99 %** of ENCODE's crosslinks at the same base; the known motif is 30 times more often exactly there than in the input](#ends-results-on-eclip-of-rbfox2) | ✅ | ✅ |
| **Enhancer activity**, STARR-seq | `chromatin` | published fly data | [activity **correlates 0.88 to 0.90**; under half of the published peaks found](#chromatin-results-on-starr-seq-of-fly-cells) | ✅ | 🟡 |
| **Signal tracks** per base, RNA-seq | `rna` | the reads themselves, SEQC | sums over one chromosome agree for two samples; stranded libraries not run | ✅ | 🟡 |
| Structural variants, mitochondria, X and Y | `dna` | nothing yet | [ran on HG002; one X and one Y found](#numbers-of-x-and-y-hg002) | ✅ | 🟡 |
| Phasing, repeats, methylation of long reads | `nanopore` | nothing yet | ran on chromosome 20 of HG002 | ✅ | 🟡 |
| Small variants from **single reads** | `dna` | the simulated truth | 99.1 % of single bases found, against 100 % with pairs | ✅ | ⬜ |
| **Transcription factors**, ChIP-seq | `chromatin` | ENCODE, CTCF in K562 | [**95 to 99 %** of ENCODE's peaks found in each replicate](#chromatin-results-on-short-reads) | ✅ | ✅ |
| CUT&RUN, CUT&Tag | `chromatin` | | | ✅ | ⬜ |

✅ passed or compared with an outside result · 🟡 ran on real data, comparison partial or missing · ⬜ not yet

Read it with care: each row rests on **one** data set, mostly one person or one cell line. Agreement with another pipeline (ENCODE, Bismark) shows that two
methods see the same, not that both are right. What is not measured is listed in every section below. The table changes with every new result.

## `dna`: small variants

**Truth:** Genome in a Bottle, version 4.2.1, on GRCh38, chromosomes 1 to 22. Its trusted regions leave out the hardest parts of the genome, and
X, Y and mitochondria. So the numbers are better than those over the whole genome.

**Samples:** HG002 first, then its parents HG003 and HG004, then the second trio, HG005 to HG007. DeepVariant was trained on several of these
people. Its chromosome 20 was kept out of the training, so we report that chromosome on its own as well.

**Comparison:** [scripts/validate_variants.py](../scripts/validate_variants.py) runs hap.py with vcfeval:

```bash
scripts/validate_variants.py results/HG002.vcf.gz TRUTH.vcf.gz TRUTH.bed references/human/ref.fa OUT
scripts/validate_variants.py ... OUT20 --only 20   # one chromosome
```

- **Recall:** the share of the true variants that were found.
- **Precision:** the share of the reported variants that are true.
- **F1:** both in one number.

**Results of our pipeline, HG002.** Reads SRR11321732 (2 x 250 bases, mean depth 44.7), human reference from Ensembl 116, 2026-12-25. Alignment at commit `65e3de4`,
small variants at `9e6da17`. About 5 hours on 40 cores.

| Where | Variants | In the truth | Missed | False | Recall | Precision | F1 |
|---|---|---|---|---|---|---|---|
| Chromosomes 1 to 22 | Single bases | 3,365,127 | 16,323 | 2,320 | 0.9951 | 0.9993 | 0.9972 |
| Chromosomes 1 to 22 | Insertions and deletions | 525,469 | 1,961 | 617 | 0.9963 | 0.9989 | 0.9976 |
| Chromosome 20 alone | Single bases | 71,333 | 293 | 15 | 0.9959 | 0.9998 | 0.9978 |
| Chromosome 20 alone | Insertions and deletions | 11,256 | 33 | 13 | 0.9971 | 0.9989 | 0.9980 |

**The parents, HG003 and HG004.** Same pipeline at commit `7f8cd93`, 2026-12-25, chromosomes 1 to 22, each against its own truth set of Genome in a Bottle 4.2.1.

| Person | Depth | Variants | In the truth | Missed | False | Recall | Precision | F1 |
|---|---|---|---|---|---|---|---|---|
| HG003, father | 33.6 | Single bases | 3,327,496 | 15,715 | 4,280 | 0.9953 | 0.9987 | 0.9970 |
| HG003, father | 33.6 | Insertions and deletions | 504,501 | 2,142 | 1,089 | 0.9958 | 0.9979 | 0.9968 |
| HG004, mother | 38.2 | Single bases | 3,346,610 | 15,686 | 3,366 | 0.9953 | 0.9990 | 0.9971 |
| HG004, mother | 38.2 | Insertions and deletions | 510,519 | 1,846 | 824 | 0.9964 | 0.9985 | 0.9974 |

The sex was found rightly from the reads: one X and one Y for the father (0.98 and 0.97 copies), two X for the mother (1.89). So the result of HG002 holds
for two more people at a lower depth. All three are one family, and DeepVariant was trained on some of their data.

**A second family, HG005 to HG007.** Google's public reads without PCR, 151 bases, at a depth of 26.9 to 27.4. Pipeline at commit `25e41d2`, 2026-12-26 and 27, chromosomes 1 to 22, the same truth set and comparison.

| Person | Reads lost where A and T are frequent | Variants | In the truth | Missed | False | Recall | Precision | F1 |
|---|---|---|---|---|---|---|---|---|
| HG005, son | 1.9 % | Single bases | 3,275,631 | 22,155 | 5,078 | 0.9932 | 0.9984 | 0.9958 |
| HG005, son | 1.9 % | Insertions and deletions | 416,776 | 2,884 | 998 | 0.9931 | 0.9977 | 0.9954 |
| HG007, mother | 8.6 % | Single bases | 3,284,462 | 32,078 | 7,573 | 0.9902 | 0.9977 | 0.9939 |
| HG007, mother | 8.6 % | Insertions and deletions | 430,326 | 8,540 | 2,265 | 0.9802 | 0.9948 | 0.9874 |
| HG006, father | 11.0 % | Single bases | 3,269,860 | 39,314 | 9,556 | 0.9880 | 0.9970 | 0.9925 |
| HG006, father | 11.0 % | Insertions and deletions | 428,237 | 10,741 | 2,852 | 0.9749 | 0.9933 | 0.9841 |

- **HG007 misses three times as many insertions and deletions as HG005, because its library has few reads where the DNA is rich in A and T.** Where a quarter of the bases are G or C, it has half of its mean depth, HG005 has 0.95 of it.
  At insertions and deletions that we missed in HG007 the depth is 5 in the middle, at those that we found 26 (sample of chromosome 4).
- **Chromosome 20 alone hides this:** there HG007 reaches 0.9940 for insertions and deletions.
- Both are below the first family, which has a higher depth and reads of 250 bases. Which of the two matters more was not measured.
- **The quality report now warns of such libraries.** At its limits it is silent for 21 of 27 libraries of people, dogs and cats. It names HG006 and HG007, two dogs with few reads in DNA rich in A and T, one of which also has 3.7 % of its
  reads joined from two places, a dog with a depth of 7.9, and uk4CA868, which has few reads in DNA rich in G and C. The limits were set on these same genomes, except that HG006 was not yet compared with its truth set.
- **HG006 was the first real test, and the warning was right.** From its reads alone we expected about 2 % of the insertions and deletions to be missed; it is 2.5 %.
- **The child fits its parents at 99.44 % of the places**, in the first family at 99.85 %. Most misfits are variants that we missed in a parent: on chromosome 4 this explains 1,104 of the 1,179 places where only the child has a variant.

**Do the child's variants fit the parents?** A check without a truth set, on chromosomes 1 to 22 in the regions that all three trust (2026-12-25).
A person without a record at a place counts as having the reference there.

| Variants | Places | Do not fit the parents | Control: father and child swapped |
|---|---|---|---|
| Single bases | 4,372,452 | 0.15 % | 23.0 % |
| All others, mostly insertions and deletions | 572,044 | 0.17 % | 25.7 % |

An error that happens to fit the parents is not seen this way. The same check will be used for families without a truth set.

- **Chromosome 20** was kept out of the training of DeepVariant, and it is as good as the rest. So the result does not rest on the model knowing this person.
- **Most errors are missed variants:** seven of eight errors at single bases. Some of them are [places where DeepVariant could not decide](#dna-places-where-deepvariant-could-not-decide).
- **Not measured:** X, Y and mitochondria (the truth set has none), the regions outside the trusted ones, structural variants, other depths and read lengths,
  and other people. One sample is one sample.

**For comparison:** calls that Google published for HG002, made with DeepVariant 1.0 from about 30x of NovaSeq reads. We only compared them, to test the
script (2026-12-25, chromosomes 1 to 22, 16 minutes on 16 cores).

| Variants | In the truth | Missed | False | Recall | Precision | F1 |
|---|---|---|---|---|---|---|
| Single bases | 3,365,127 | 20,926 | 4,998 | 0.9938 | 0.9985 | 0.9961 |
| Insertions and deletions | 525,469 | 4,085 | 1,688 | 0.9922 | 0.9969 | 0.9946 |

Our reads of HG002 are deeper and longer (45x, 2 x 250 bases), and DeepVariant is newer (1.10), so our better result is not only due to the pipeline.

## `dna`: places where DeepVariant could not decide

2027-01-02, asked by a seat of just-dna-lite, which found a variant of PGA1 in an older file but not in ours. At such a place DeepVariant gives the filter `NoCall` and the genotype `./.`, and our final file had no line.
We compared these places with the truth of Genome in a Bottle 4.2.1, chromosomes 1 to 22, trusted regions only, in the runs of the six people above. Both files went through `bcftools norm -m -any`; a place counts as a true variant if position and alleles are the same.

| Person | Undecided, single bases | True variants among them | Undecided, insertions and deletions | True variants among them |
|---|---|---|---|---|
| HG002 | 21,244 | 22.5 % | 4,491 | 12.5 % |
| HG003 | 22,565 | 15.6 % | 5,421 | 7.1 % |
| HG004 | 20,989 | 17.6 % | 4,253 | 9.2 % |
| HG005 | 20,897 | 11.6 % | 3,385 | 9.1 % |
| HG006 | 35,390 | 10.7 % | 4,766 | 13.6 % |
| HG007 | 29,992 | 10.9 % | 4,457 | 13.2 % |

- **Do not turn them into variants:** most are none. Even where DeepVariant was least sure (genotype quality up to 3), only 43 to 64 % are true.
- **Do not read them as "no variant" either.** So the final VCF now keeps them, as `./.` with the filter `NoCall`. In older files a missing line can mean "the reference" or "not known"; there only `deepvariant/SAMPLE.vcf.gz` or the g.VCF tells which.
- **Tried in just-dna-lite by its own seat, PGA1 with and without these lines:** the 4,271,338 calls it keeps are the same. 7:50123527, where it had inferred two reference copies, is now listed as not read. The file takes 60 s to read instead of 54 s.
- **The new last step on two finished genomes, PGA1 and HG002** (jobs 7066385, 7066383, 7066384; 47 and 50 s each): 587,359 and 549,627 places are added, and every older line is unchanged and in the same order. On chromosome 20 of HG002 hap.py gives the same numbers for both files (F1 0.99798 for indels, 0.99784 for single bases). On X and Y of a man the genotype is `.`, not `./.`: 13,029 places in PGA1. The simulated tests of `dna` and `nanopore` passed (stage `first`).
- **All 23 genomes of Genom Austria** (job 7066677, `final_vcf.sh` at `ee62fe1` on the finished runs): 533,574 to 604,610 places added per genome, every older line unchanged. The same for HG002 to HG007 (job 7066850): 470,426 to 564,249 places. just-dna-lite reads both forms, `./.` and `.`, as not read (checked by its own seat on the first 60,000 lines of X of PGA1).
- **They are part of what we miss:** in HG002 4,785 true single bases are undecided, beside 16,323 that hap.py counts as missed.
- **Not measured:** the regions outside the trusted ones, where most undecided places lie (PGA1 has about 530,000 on chromosomes 1 to 22, without that limit). The same variant written in another way is counted as not true, so the shares can be a little too low.

## `dna` beside other pipelines, on the same reads

The numbers above come from our own reads of HG002, which are deeper and longer than usual. A fair comparison gives every pipeline the same reads. The
precisionFDA Truth Challenge V2 did that in 2020: Illumina reads of HG002 at 35x, and the calls of all teams are public. We ran our pipeline on those reads
(2026-12-25, commit `7ac136e`) and put the teams' calls through the same script and the same truth set, 4.2.1, chromosomes 1 to 22. Their scores came out as
they were published.

| Calls for HG002 | F1, single bases | F1, insertions and deletions |
|---|---|---|
| DRAGEN | 0.9974 | 0.9973 |
| Roche | 0.9972 | 0.9936 |
| Sentieon | 0.9972 | 0.9968 |
| Google, DeepVariant 1.0 | 0.9968 | 0.9968 |
| **Ours, DeepVariant 1.10** | **0.9964** | **0.9957** |
| GATK, the best entry we found | 0.9914 | 0.9907 |

- **We do not lead.** Four of five teams are ahead of us on single bases, and three on insertions and deletions. We are well ahead of GATK.
- **Not explained yet:** Google's entry used an older DeepVariant and is still ahead of ours. On chromosome 20 we miss 71 single bases that it finds; at 31 of
  them our DeepVariant looked at the place and withheld a call. The cause is being looked for in our steps before DeepVariant first, then in its version.
- **Limits:** one person; the teams' entries are from 2020, and their newer versions may be better.

## `dna`: how fast DeepVariant can be made

Chromosome 20 of HG003 (the aligned reads of our own run of HG003, 250 bases, 34x), DeepVariant 1.10.0 with 16 cores of one node without a graphics card, on
2026-12-25 and 26. Each row is one run; the default was run six times (605 to 611 s on one node, 666 and 677 s on a slower one, where the row says so).
Accuracy by `scripts/validate_variants.py` against the truth set of Genome in a Bottle, as everywhere here. The default misses 186 single bases and
38 insertions or deletions, and calls 37 and 16 false ones.

| Setting | Seconds | Against the default | Calls |
|---|---|---|---|
| default, from CRAM | 608 | | |
| reads from a BAM copy of the part (taken, commit `ffa6494`) | 551 | −9 % | the same |
| another memory allocator, jemalloc (slower node: 606 against 670) | 606 | −10 % | the same |
| BAM copy and jemalloc (slower node: 555 against 670) | 555 | −17 % | the same |
| Google's `fast_pipeline`, the three stages at once | 607 | 0 % | the same; 23 GB of memory instead of 12 |
| `fast_pipeline` with BAM copy and jemalloc | 511 | −16 % | the same; 26 GB of memory |
| g.VCF with wider bins of quality (20) | 607 | 0 % | the same |
| no g.VCF | 526 | −13 % | the same, but the g.VCF is what joint calling needs |
| smaller pieces of the genome per task (5,000 bases) | 532 | −13 % | 1 more single base missed, 1 more false insertion or deletion |
| no re-alignment of the reads | 412 | −32 % | 6 more false insertions or deletions, 2 fewer single bases missed |
| small model decides more (quality 15 and 23) | 581 | −4 % | 4 more single bases missed |
| small model decides more (5 and 13) | 503 | −17 % | 62 more single bases missed |
| small model decides everything | 457 | −25 % | 107 more single bases and 64 more insertions or deletions missed |

"The same" means that VCF and g.VCF have the same lines below the header, by checksum. What we take from it: the BAM copy is on `main`, and
`test/run.sh` of `dna` and `nanopore` passed with it on simulated data (all stages, 2026-12-26). Re-alignment stays on: with reads of 150 bases it matters much more than
with the 250 bases of this table. On chromosome 20 of the challenge reads of HG002 (150 bases), DeepVariant 1.10.0 missed 68 insertions or deletions
and called 23 false ones with re-alignment, and 101 and 37 without; single bases 322 missed and 44 false with it, 338 and 61 without (the runner's
test of 2026-12-26, details in `docs/RUN_LOG.md`). The small model's limits stay as Google set them. Not measured: a whole genome, long reads,
the BAM copy with reads of 150 bases, and
a graphics card for the second stage (the runner measured 209 s for chromosome 20 with one small card, see `docs/RUN_LOG.md`). The scripts and logs are
in `.cache/validation/faster-dv/` of the clone that ran them, not in git.

jemalloc is in our image `containers/deepvariant` now, loaded for the first stage only. The step `small_variants` of `dna` on the same reads, 8 cores, two runs each in turns on one node (2026-12-26):

| BAM copy in all runs | First run | Second run | Its first stage |
|---|---|---|---|
| without jemalloc | 1,141 s | 1,201 s | 852 and 905 s |
| with jemalloc | 1,052 s | 1,093 s | 758 and 793 s |

That is 8 % less for the step. All four VCF files have the same lines, and so have the g.VCF files; Google's unchanged image gives them too. All took 12 GB of memory. Compared with the runs of the table above, which used 16
processes and other nodes, 3 of 221,314 lines differ in the last digit of a likelihood or quality. Reads of 150 bases, long reads and a whole genome were not compared.

Where the first stage spends its time in the default run: re-aligning reads about 43 %, finding candidates 28 %, reading the CRAM 17 %, drawing the
pictures 6 %. What exists elsewhere, read but not run by us on 2026-12-26: Google's branch for 1.11 has jemalloc in its image;
[a Rust rewrite](https://github.com/madhavajay/deepvariant-rs) says itself that it misses insertions and deletions;
[a C++ port for Macs](https://github.com/google/deepvariant/pull/1085) claims equal accuracy; Parabricks is closed and follows 1.9.0. We found no open
caller of 2026 that beats the released DeepVariant on short reads. `fast_pipeline` stops when `--shm_prefix` has 16 characters or more.

The gap to Google's entry was then followed step by step on chromosome 20 (2026-12-26, details in `docs/RUN_LOG.md`). Trimming, the small model, our alignment
and the version of DeepVariant are not the cause: the released DeepVariant 1.0.0, on Google's own alignment, misses 334 single bases, we miss 322, the entry 278. The
entry used the same reads in the same alignment, so probably another network than the released one; that is not proven. We stopped here: the numbers are small.

## `dna`: false translocations

Found by the runner in PGA16 of Genom Austria (2026-12-30, `dna` at `e7e896a`). We counted the translocations that pass dysgu's own filter in 30 short-read libraries of people, dogs and cats:
`bcftools view -H -i 'FILTER="PASS" && INFO/SVTYPE="TRA" && INFO/SU<=5' SAMPLE.sv.vcf.gz | wc -l`, and the same with `SU>=12`. No truth set holds translocations, so "false" is inferred, not measured.

| Genome | Translocations that pass | With 5 reads or fewer | With 12 or more | Reads joined from two places |
|---|---|---|---|---|
| PGA16 | 26,771 | 25,594 | 45 | 1.9 % |
| COL102_WGS, a dog | 3,821 | 3,684 | 47 | 3.7 % |
| HG006 | 2,946 | 2,831 | 36 | 1.1 % |
| HG007 | 1,538 | 1,449 | 43 | 1.1 % |
| PGA6 | 896 | 858 | 26 | 1.3 % |
| the other 18 libraries of people | 8 to 233 | 0 to 174 | 8 to 54 | PGA21: 0.8 % |

- **The number with 12 or more reads hardly differs between good and bad libraries**, while the number with 5 or fewer goes from none to 25,594. So the weak ones come from the library, from pairs joined by chance, and not from the person.
- **The old warning, from 2 % of reads joined from two places, misses four of these five.** The share does not separate them well either: HG007 has 1.1 % and 1,449 weak translocations, PGA21 0.8 % and 77. The report now also warns from 500 weak translocations on; the next lower one has 174.
- We do not remove them from the file: with low depth, or in a part of the cells, a true one can have few reads. Use the field `SU` to choose. The limits of 5, 12 and 500 come from these genomes and were not tested on known translocations.
- **Two genomes measured after the limit was set** (31 December, the runner): PGA15 of Genom Austria has 796 that pass and 740 with 5 reads or fewer, so the warning would fire; PGA4 has 148 and 123, so it would not. Both ran before the warning existed.
- **Three more of the 22 new genomes of Genom Austria would get the warning** (2 January, the runner): PGA7 has 1,432 that pass and 1,376 with 5 reads or fewer, PGA5 1,074 and 1,036, PGA22 808 and 760. All 22 can be used otherwise ([log](RUN_LOG.md)); there is no truth set for them.
- **Foreign reads come from people prepared in the same library** (1 January, the runner). Explained by the genotypes of the other genomes, the largest shares, 0.1 to 0.4 %, always belong to people of the same library: PGA12 with PGA13, PGA14 with PGA15, and PGA16, PGA17, PGA22 and PGA23 among each other. With the genotypes moved by 500 places the pattern is gone. This does no harm to the calls.

## Aligners of short reads: bwa-mem3 beside bwa-mem4 and minibwa

9.85 million trimmed read pairs from the middle of HG002 (NovaSeq, without PCR, 35x), our human reference, 16 threads, index and reads already in memory. Three rounds
on one node of each kind, 2026-12-30; the rounds differ by less than 2 %. Control: `bwa-mem3` with the options of `dna`. Nothing else of weight ran on the nodes.

| Aligner | Seconds, Xeon Gold 6248 | Seconds, Xeon Platinum 8360Y | Peak memory | Primary records equal to `bwa-mem3` (place, CIGAR, MAPQ) |
|---|---|---|---|---|
| `bwa-mem3` (ours) | 57.7 | 45.2 | 14.3 GB | control |
| `bwa-mem4` 4.5.0 | 68.1 | 54.2 | 9.7 GB | all |
| `minibwa` 0.7 | 105.6 | 82.9 | 9.1 GB | 88.7 % |

- **`bwa-mem4` gives the same alignments but takes 18 to 20 % longer here**; its authors' gain of 6 to 15 % is for AMD servers. With `--compat=bwa-mem2` the records of
  `bwa-mem3` are byte for byte those of `bwa-mem4`.
- **`minibwa` takes 1.8 times as long** and leaves 35,019 reads unmapped that `bwa-mem3` maps (28 the other way). 804,388 of 19.7 million reads (4.1 %) lie at another place,
  but only 61,726 of them (0.3 %) have a mapping quality of 20 or more in either program. Which place is right was not tested.
- Not tested: AMD processors, variants called from either program, whole genomes.

## `dna`: dogs and cats

There is no truth set. The cat FcatDNA1 (ERR14064517) has published calls on the same reference. How far both agree is not accuracy, but
large differences would show a fault.

**First dog, COL006_WGS** (SRR5190663, depth 22; `dna` at commit `25e41d2`, 2026-12-26). The numbers look plausible: 99.8 % of the reads align, there are two copies of X and none of Y, and the ratio of transitions to transversions is 2.06.

- **The many deletions are mostly real in kind, not noise.** There are 27,008, three times as many as in a person, and half of them have 150 to 249 bases. Of these, **94 % hold the same short sequence**, which marks one repeated
  element. By its length and its words (such as `AGAAGCAGGCTCCATG`) it is SINEC, a mobile element that some dogs carry at a place and others do not. It was not compared with a library of such elements.
- How this was measured: the 60 commonest words of 14 bases were taken from one half of these deletions, and an element counts when it holds at least five of them. The other half gave 94 %, deletions of 300 to 999 bases gave 23 %, and
  the same places moved by 20,000 bases gave 7 %. Script: `.cache/validation/dog/sinec.py`, not in git.
- **The border between the shared and the own part of X is right.** In the male dog COL008_WGS (SRR5190662) the depth on X falls from 21 to 26 before base 6,590,000 to 8 to 15 after it, in windows of 2,000 bases; in the female
  COL006_WGS it stays the same. The profile has the border at 6,589,345. Measured with `samtools bedcov`.
- **Variants on Y of a male dog are not usable with this reference.** Reads of two copies that differ in about 0.4 % of their bases lie on one place, so the male shows 2.2 copies of Y. The sex is found correctly.
- **The border of the cat is new, and measured by us.** In the male FcatDNA1 (ERR14064517) the depth on X is 58 on average from 6.7 million bases to 7,092,000, and 22 from there to 7.4 million. The female 5165_Toothless has 41 on both sides.
  The border lies just behind the gene SHROOM2, as in the dog. Beside it, at 7,093,000 to 7,093,100, about 75 reads of the male break off at one base and none of the female: the place where X and Y part. Two limits: it is one male,
  and from 6.8 million bases to the border he has more than two copies. Until now X of male cats was called with two copies.
- **Three more males confirm the border of the cat** (2026-12-29; `bwa-mem3` on the profile's reference, `samtools depth`; the expected halving was written down before). They are from three other samples, with only 2 to 5 reads per base; the downloads of the first two ended early:

| Male | Reads | Chromosome A2, 50 to 60 million | X, 6.0 to 6.8 million | X, 6.9 to 7.0 million | X, 7.0 to 7.1 million | X, 7.1 to 7.6 million |
|---|---|---|---|---|---|---|
| DRR488555 | 35 M | 2.1 | 2.0 to 2.2 | 3.6 | 3.9 | 1.0 to 1.2 |
| SRR18908372 | 48 M | 3.0 | 2.7 to 3.1 | 5.3 | 5.7 | 1.4 to 1.6 |
| SRR32067038 | 81 M | 5.1 | 4.8 to 5.1 | 8.9 | 9.2 | 2.6 to 2.8 |

  In steps of 2,000 bases the depth falls between 7,092,000 and 7,096,000 in all three. In the last one, the deepest, 9 reads break off at 7,093,112, close to the place found in the first male; the other two have too few reads to show it. The extra copies before the border, from about 6.8 million, are in all four males, so variants there are doubtful in males.
- **The alleles confirm this border** (2026-12-27, `dna` at commit `25e41d2`, jobs of the [run log](RUN_LOG.md)). Of the male's variants on X, 64 % have two different alleles in the last million bases before the border and 2.9 % just after it; in the female SAMD00621764 (DRR488561) it is 67 % on both sides.
- **Three cats are finished and look plausible:** depth 27 to 43, 99.8 to 99.9 % of the reads aligned, the right sex, 2.20 to 2.22 transitions per transversion. This run did not know the border yet, so its genotypes of the male on X are not usable; the next point has the new run.
- **With the border, X of the male cat is called as it should be** (`dna` at commit `567de7a`, 2026-12-27). After the border the first run had 165,755 calls with two alleles, 6,678 of them with two different ones; now there are 162,764 calls, all with one allele. Before the border nothing changed, and all 12,547,772 other small variants are the same line by line. This was written down as the expectation before the run ended. It shows that the border works, not that each call is right.
- **All five dogs are finished, four of them plausible** (the others: COL008_WGS, COL102_WGS, Dalmatian01, E419). E419 has a depth of only 7.9, and 23 % of its reads are not from the dog, probably from bacteria. Do not take its count of variants as typical.
- **COL102_WGS has thousands of false structural variants.** 3.7 % of its reads are joined from two places, in the other dogs at most 1.0 %. It has 2,654 small inversions and 3,821 translocations; COL006_WGS and COL008_WGS have at most 114 and 69. The quality report now warns of such a library.
- Not known: how many single calls are wrong. DeepVariant and the filter for structural variants were made for human genomes.

## `methylation`

| Sample | Reads | Compare with | Note |
|---|---|---|---|
| Human fibroblasts, EM-seq, GSE253985 | SRR27696463 | counts per CpG made with Bismark 3.6.0 | those counts did not mask the biased read ends, so about 1.3 % of them are wrong |
| Mouse cortex, RRBS, GSM3426754 | SRR8032927, SRR8032928 | the authors' counts | on GRCm38, our mouse is GRCm39; unclear if the counts hold one run or both |

We compare the level at CpGs with at least 10 reads in both. The other counts are no truth either: agreement shows that two methods see the same.

## `nanopore`: HG002, chromosome 20

**Reads:** two public flow cells of HG002 from Oxford Nanopore (R10.4.1, basecalled with the model sup 5.0.0), only the reads that the makers had placed on
chromosome 20, 97x together. Pipeline at commit `6f984ab`, 2026-12-25. **Truth:** as for `dna`, chromosome 20.

| Reads given to DeepVariant | Variants | In the truth | Missed | False | F1 |
|---|---|---|---|---|---|
| All, 97x | Single bases | 71,333 | 2,138 | 67 | 0.9843 |
| A random half, 48x | Single bases | 71,333 | 29 | 49 | 0.9995 |
| All, 97x | Insertions and deletions | 11,256 | 1,176 | 506 | 0.9236 |
| A random half, 48x | Insertions and deletions | 11,256 | 1,003 | 648 | 0.9262 |
| The pipeline's limit of 55x | Single bases | 71,333 | 31 | 46 | 0.9995 |
| The pipeline's limit of 55x | Insertions and deletions | 11,256 | 866 | 611 | 0.9343 |

- **A fault that this run found:** at 97x DeepVariant leaves 3 % of the true single-base variants without a call, although about half of the reads show them.
  On 2 Mb the loss began between 57x and 66x. The row with half of the reads was called with DeepVariant alone, outside the pipeline.
- **The fix:** the pipeline now gives DeepVariant a random share of the reads when a sample is deeper than 55x (`small_variants_max_depth`); all other steps
  keep all reads. The last two rows are that step alone on the same reads. The whole pipeline with the limit gave the same numbers on 2026-12-25: 31 single bases missed, and F1 0.934 for
  insertions and deletions.
- **Insertions and deletions** are far behind short reads (0.998). Most of the missed ones are 1 to 5 bases long, the known weakness of these reads.
- **Tandem repeats:** 8,831 of 8,860 on chromosome 20 got a genotype; their lengths were not compared with a truth. The step took 64 minutes.
  Two faults of our list of repeats were the cause, found on 2026-12-30:
  - *Satellites:* fifty pieces of one array of GGAAT, 20:31,166,375-31,187,069 beside the centromere, took 1,228 of the 1,460 seconds of computing for the 8,860 repeats of the chromosome. The depth there is ordinary (115 to 180);
    a read fits at many places of the array. The human list had 4,158 such pieces, 3,373 of them of GGAAT.
  - *Runs of a single base:* they were meant to be left out, but pytrf calls them AA, CC, GG or TT when its search for single bases is off: 171,040 of 381,934 entries.
  - Since recipe 2 of `modules/reference/repeats.oxoflow` both are left out ([repeats.py](../modules/scripts/repeats.py)), and 206,736 repeats remain. On the same reads and 16 cores chromosome 20 alone takes 134 seconds instead of 1,288, the whole list 41 minutes.
    Of the 83 disease repeats of STRchive 56 were on the old list, and all are on the new one. The 4,507 repeats of the chromosome that remain have the same line in the result as before.
    A whole genome was not measured; at the rate of chromosome 20 it would be 1.7 hours at 97x.
- **Not measured:** structural variants against their truth set, phasing, methylation, a whole genome, PacBio HiFi, other chemistries, raw signal.

## `rna`: samples chosen

Four samples of the public project SEQC (GSE47774): two reference RNAs, **A** and **B**, and two mixtures of them. **C** is three parts A and one part B,
**D** is one part A and three parts B. This gives a truth without another program:

- Each gene in C and D must lie between A and B, at the place that the mixture predicts, after a correction for the different amounts of mRNA in A and B.
- The differences between the samples are compared with PCR measurements of 20,801 genes, which SEQC published for the same four (GSE56457).

## `chromatin`: ATAC-seq sample chosen

Two replicates of the cell line GM12878 from [ENCODE](https://www.encodeproject.org/experiments/ENCSR637XSC/). We compare our peaks with the peaks that ENCODE
published for GRCh38. That shows agreement with another pipeline, not truth: ENCODE used all twelve runs, we use two. The cells carry the virus EBV,
so the run also shows on real data that nothing of it gets into the results.

## `methylation`: one human EM-seq sample

**Sample:** SRR27696463, 220 million read pairs of enzymatic methyl sequencing, public (GSE253985). Pipeline at commit `65e3de4`, human reference from Ensembl 116.
The run took 41 minutes on 36 cores, 2026-12-25.

**Compared with** the counts that the project entropy-age had made from the same reads with Bismark 3.6.0, on NCBI's reference. No truth is known for this sample:
the table shows that two independent pipelines agree, not that both are right.

```bash
scripts/compare_methylation.py results/SAMPLE.CpG.bedmethyl.gz BISMARK.CpG_report.txt.gz comparison.tsv --places promoters.bed
```

| CpGs with 10 reads or more in both | Autosomes, X and Y | Gene promoters |
|---|---|---|
| CpGs compared | 16,779,672 | 461,702 |
| Correlation of the levels | 0.9941 | 0.9974 |
| Mean level, ours and Bismark's | 69.33 % and 68.60 % | 22.42 % and 22.37 % |
| Mean difference of a CpG, in percentage points | 2.07 | 1.09 |
| CpGs within 10 points | 97.9 % | 99.1 % |
| CpGs more than 30 points apart | 0.015 % | 0.002 % |
| Reads per CpG, ours and Bismark's | 17.6 and 16.5 | 21.5 and 19.9 |
| 10 reads or more only in ours | 3,600 | 37 |
| 10 reads or more only in Bismark's | 249,298 | 2,920 |

- **Quality of the library:** 99.4 % of the cytosines outside CpGs were converted, 14.4 % of the reads are duplicates, 94 % of the CpGs of the genome are covered.
- **Biased read ends:** the pipeline masked the first three bases of read 2. entropy-age had found the same three on their own. The Bismark counts
  in this table still contain them, which may explain a part of the difference.
- **CpGs only in Bismark's result:** we leave out 352,672 positions where the reads show a variant instead of a conversion. That is the likely reason,
  not checked one by one.
- **Not measured:** bisulfite, RRBS and TAPS on real data, single reads, and accuracy against another method.

**A second sample, 2026-12-25:** SRR27696464 (GSM8031499), EM-seq of the newborn's cell line of the same series, pipeline at commit `7f8cd93` or later, compared
with the levels per CpG that the authors published for this sample (they also used Bismark).

| Compared with the authors' levels | Correlation | Mean difference of a CpG, points |
|---|---|---|
| This sample, 26.7 million CpGs | 0.984 | 3.5 |
| Counter-check: our other EM-seq sample | 0.850 | 13.1 |

The authors' file gives no depth, and the two strands were averaged without weights, which lowers the correlation a little. The list of CpGs left out as
variants has 615,913 entries for this sample.

## Numbers of X and Y: HG002

HG002 is a man with one X and one Y. The first real run (commit `65e3de4`, 45x) counted **2.20 copies of Y**, which is wrong: one million bases of repeats held
2.1 million reads. The count now uses the median over windows of 10 kb. On the same alignment, 2026-12-25:

| Chromosome | Expected | Before | Now |
|---|---|---|---|
| X | 1 | 0.97 | 0.98 |
| Y | 1 | 2.20 | 0.96 |

The variants of that run are not affected: the sex was found rightly before, too. Counting takes 2 minutes on 8 cores. The same change in `nanopore` has only been tried on simulated reads.

## `rna`: the first fifteen samples of dogs

2026-12-28, `rna` at `58b4680`, `just-pipelines fetch SRR...`, then `init` with `--genome dog` (ROS_Cfam_1.0) and `run`, 8 cores, 2 hours each. Both are of the project PRJNA1376953.

| | Fat of the armpit, SRR36422667 | Adrenal gland, SRR36422787 |
|---|---|---|
| Pairs sequenced | 57.6 M | 69.2 M |
| One place | 93.6 % | 93.0 % |
| Splices in the annotation | 96.8 % | 96.7 % |
| Copies | 42.0 % | 37.7 % |
| Ribosomal | 0.3 % | 0.1 % |
| Strandedness found | unstranded (50.0 % forward) | unstranded (50.0 % forward) |
| Genes detected | 15,800 | 17,123 |

- **The tissues, by their genes (TPM).** Fat: FABP4 11,890, CIDEC 7,750, ADIPOQ 4,730. Adrenal gland: DBH 4,404 and TH 1,514, the genes of the medulla.
- **The adrenal sample is named "cortex and medulla", but is mostly medulla:** the genes of the cortex are weak, STAR 33 and CYP17A1 29. It also has some fat (ADIPOQ 368, against 4,730 in the fat).
- **New junctions:** the adrenal sample has 285,330 junctions, of them 117,184 not in the annotation. These carry 3 % of the junction reads, and 13,411 of them have 10 or more.

Thirteen more libraries of the same project, run the same way:

| Tissue | Pairs sequenced | One place | Several places | Copies | Forward | Genes that fit the tissue (TPM) |
|---|---|---|---|---|---|---|
| Aorta, SRR36422931 | 59.7 M | 91.3 % | 6.2 % | 51.7 % | 50.0 % | ACTA2 10,784, MYH11 5,084, ELN 1,724 |
| Bone marrow, SRR36422745 | 70.1 M | 82.7 % | 14.5 % | 45.3 % | 50.1 % | MPO 974 |
| Cerebellum, SRR36423023 | 55.0 M | 94.8 % | 3.6 % | 24.7 % | 50.0 % | PCP2 622, CBLN1 486 |
| Frontal cortex, SRR36422413 | 61.0 M | 94.1 % | 4.0 % | 25.8 % | 50.0 % | SNAP25 3,309, NEUROD6 91, SATB2 29 |
| Hippocampus, SRR36422405 | 72.8 M | 93.9 % | 3.4 % | 31.9 % | 50.0 % | NEUROD6 207, PROX1 22 |
| Hypothalamus, SRR36422398 | 78.0 M | 93.5 % | 3.5 % | 38.6 % | 50.0 % | PMCH 19, AVP 18 |
| Striatum, SRR36422994 | 54.1 M | 93.5 % | 4.6 % | 29.8 % | 50.0 % | PPP1R1B 3,130, DRD2 57 |
| Cervix, SRR36422714 | 51.0 M | 93.7 % | 3.5 % | 40.7 % | **43.0 %** | ACTA2 1,449, ESR1 93, PGR 18 |
| Lining of the esophagus, SRR36422689 | 72.4 M | 92.8 % | 3.8 % | 47.0 % | 50.0 % | S100A2 9,570, TGM3 858 |
| Head of the epididymis, SRR36422955 | 63.4 M | 94.1 % | 3.7 % | 45.3 % | 50.1 % | LCN8 46,340, GPX5 42,132 |
| Cornea, SRR36422937 | 65.9 M | 92.0 % | 5.8 % | 46.2 % | 50.0 % | ALDH3A1 52,755, KRT12 38,410 |
| Retina, SRR36422390 | 73.1 M | 92.2 % | 2.2 % | 44.8 % | 50.0 % | RHO 24,108, GNAT1 9,965 |
| Gallbladder, SRR36422478 | 64.8 M | 92.4 % | 5.4 % | 44.8 % | 50.0 % | TFF3 21,344, MUC1 765 |

- **The cervix leans to one strand.** On chromosome 5 the share is 43 % in the typical gene, and between 39 and 49 % in nine of ten genes; in the hippocampus it is 50 %. So it belongs to the library and not to a few genes. It would fit a library with about one
  stranded read in seven, but the cause is not known. The pipeline calls it unstranded, which is right for the tracks: neither strand can be read alone.
- **Sex by genes of the Y chromosome:** the frontal cortex, the cervix and the cornea have no DDX3Y or EIF1AY, so they are of females; the other twelve are of males. The sheets give no sex.
- **Not tested:** there is no independent result for these samples to compare with, and no cat has finished yet.

## `rna`: results on SEQC

Pipeline at commit `5218a9a`, 2026-12-25, one library of each sample, 16 to 31 million read pairs, human reference from Ensembl 116. The run took 39 minutes on 20 cores.

**1. The mixtures.** A and B were fitted as two amounts that are the same for all 13,027 protein-coding genes with 5 TPM or more:

```bash
scripts/check_mixture.py results
```

| Check | C | D | Control: the mixture of the other sample |
|---|---|---|---|
| Genes within a factor of 1.25 of the mixture | 93.9 % | 94.1 % | 34 % |

The odds of A to B in C are 9.17 times those in D; 9 was planned. Of the 3,708 genes that differ more than fourfold between A and B, 96.6 % are in the right order
in all four samples. This shows that the values are proportional, not that each gene is right.

**2. PCR.** It is an independent method. We compare how much more of a gene there is in one sample than in another, for 10,192 genes that both methods
measured well (30 cycles at most, 1 TPM or more, in all samples):

```bash
scripts/compare_expression.py results/gene_tpm.tsv GSE56457_SEQC_qPCR_GEOSub.txt.gz pcr.tsv --prefix SEQC_RTPCR_
```

| Samples | Correlation of the log2 differences | Genes within a factor of 2 | Genes that PCR sees changed twofold or more | Of these, same direction in ours |
|---|---|---|---|---|
| B against A | 0.901 | 89.9 % | 5,385 | 97.1 % |
| D against A | 0.870 | 93.1 % | 3,639 | 96.1 % |
| C against B | 0.843 | 92.7 % | 4,190 | 96.9 % |
| D against C | 0.744 | 96.7 % | 1,850 | 95.7 % |
| D against B | 0.708 | 96.6 % | 1,195 | 94.1 % |
| C against A | 0.681 | 95.5 % | 951 | 86.8 % |

- **Weaker correlations** belong to samples that are more alike: there is less to see, and the noise stays the same.
- **Errors of the PCR** are in these numbers, too. Three of the genes that disagree most have 4 cycles in B and 15 or more in the other samples, which cannot be right.
- **Levels within one sample** agree less, with a rank correlation of 0.66 to 0.71. That is expected in part, as each pair of primers works with its own strength.
- **Genes that we miss:** 87 of 12,615 genes that PCR found in all samples have no reads in ours. The table is from 2014. The two that we looked up, STRADA and NDUFA7,
  have reads under the id they have today. We did not look up the others.
- **Not measured:** replicates, stranded libraries, single reads, degraded RNA, single transcripts, and other pipelines on the same reads.

## `chromatin`: results on ATAC-seq of GM12878

Pipeline at commit `9e6da17`, 2026-12-25, two replicates with 26.2 and 22.6 million fragments. The run took 13 minutes on 36 cores.

```bash
scripts/compare_peaks.py results/consensus/atac.narrow.bed ENCFF654BVB.bed.gz
```

| Our peaks | Peaks of ENCODE | Ours that ENCODE has (by chance) | ENCODE's that we have (by chance) |
|---|---|---|---|
| In both replicates | strict set, ENCFF654BVB | 92.3 % (7.3 %) | 83.9 % (6.9 %) |
| In both replicates | default set, ENCFF748UZH | 99.2 % (10.0 %) | 54.5 % (5.9 %) |
| Replicate 1 | replicate 1, ENCFF764XLY | 96.9 % (7.9 %) | 71.6 % (6.3 %) |
| Replicate 2 | replicate 2, ENCFF078VWH | 98.1 % (8.0 %) | 67.5 % (5.9 %) |

- **Fewer peaks than ENCODE:** probably because it had more reads, four runs for each replicate and a third replicate. This was not tested with all runs.
- **Not independent:** our reads are a part of ENCODE's.
- **Quality:** 46 % of the fragments lie in peaks, the enrichment at gene starts is about 12, and the replicates correlate with 0.98 over the common peaks.
- **The virus EBV** in these cells got about 95,000 reads in each replicate. No result names it.
- **Not measured:** ChIP-seq, CUT&RUN, CUT&Tag, and which of the peaks that only one side has are real.

**With all reads, 2026-12-25.** The same two replicates with all four runs each (100 and 85 million fragments), pipeline at commit `00cacee`, 45 minutes on
32 cores. It tests the guess above, and the guess was right: the depth explains the peaks that we had missed.

| Our peaks | Peaks of ENCODE | Ours that ENCODE has (by chance) | ENCODE's that we have (by chance) |
|---|---|---|---|
| In both replicates | strict set, ENCFF654BVB | 68.3 % (7.2 %) | 98.1 % (10.1 %) |
| In both replicates | default set, ENCFF748UZH | 96.0 % (10.0 %) | 83.5 % (8.9 %) |
| Replicate 1 | replicate 1, ENCFF764XLY | 86.1 % (8.1 %) | 97.6 % (9.2 %) |
| Replicate 2 | replicate 2, ENCFF078VWH | 89.5 % (8.1 %) | 96.6 % (9.0 %) |

We now call more peaks than the strict set has (151,244 in both replicates), so fewer of ours are in it; 96 % are in ENCODE's default set. The replicates
correlate with 0.992 over the common peaks, and 50 % of the fragments lie in peaks.

## `chromatin`: results on DNase-seq of K562

Pipeline at commit `095b7f2`, 2026-12-25, human reference from Ensembl 116. Two public libraries of ENCODE with reads of 36 bases: single reads
(ENCSR000EOT, replicate 2: SRR14304989 to SRR14304991, 46.1 million) and pairs (ENCSR828ZUY: SRR37410509 to SRR37410511, 65.9 million pairs). The run took 12 minutes on 16 cores.

**1. Peaks.** ENCODE called them with Hotspot2 (single reads) and Hotspot3 (pairs).

```bash
scripts/compare_peaks.py results/peaks/SAMPLE.narrowPeak ENCFF784DIM.bed.gz
```

| Our peaks | Peaks of ENCODE | Ours that ENCODE has (by chance) | ENCODE's that we have (by chance) |
|---|---|---|---|
| Single, 76,747 | same reads, 5 % false, ENCFF784DIM | 70.8 % (2.0 %) | 86.7 % (2.4 %) |
| Single, 76,747 | same reads, 0.1 % false, ENCFF807ICZ | 52.3 % (1.5 %) | 95.0 % (2.5 %) |
| Pairs, 130,853 | same reads, 1 % false, ENCFF007GBG | 86.0 % (4.5 %) | 82.8 % (4.4 %) |
| Pairs, 130,853 | same reads, 0.1 % false, ENCFF923DYD | 76.3 % (3.7 %) | 89.8 % (4.4 %) |
| Single, 76,747 | the other library, 1 % false, ENCFF007GBG | 89.6 % (5.0 %) | 51.7 % (2.8 %) |

- **More peaks than ENCODE in the single reads:** 29 % of ours are not in its set for these reads. But 90 % of ours are in its set for the other, deeper library, so
  most of them are probably real.

**2. The exact base.** ENCODE's alignment of the same single reads (ENCFF425WDA, made with BWA) shows where each read begins:

```bash
scripts/compare_cuts.py fragments/SAMPLE.bed.gz ENCFF425WDA.bam
```

| Our cuts moved by | -4 | -1 | 0 | 1 | 4 |
|---|---|---|---|---|---|
| Found at the same base and strand in ENCODE's alignment | 8.0 % | 7.5 % | 96.4 % | 7.5 % | 8.0 % |

ENCODE's alignment has 92.3 % of its places in ours; 97.7 % of those with a mapping quality of 30 or more.

**Duplicates.** On 2026-12-26 we changed the raw track: it now [counts copies, as ENCODE's signal does](../pipelines/chromatin/README.md#duplicates-of-dnase-seq). The same fragments, counted in both ways, against
the 17,849,478 cuts in ENCODE's alignment:

| | Each once (before) | With copies (now) |
|---|---|---|
| Our cuts | 14,433,815 | 17,026,582 |
| Of ENCODE's cuts, we have at the same base and strand | 78.0 % | 91.5 % |
| Of our cuts, ENCODE has | 96.4 % | 95.9 % |
| Correlation of the counts per base and strand | -0.01 | 0.15 |
| The same without the 276 places with more than 100 reads | 0.01 | 0.85 |
| Correlation with ENCODE's signal file (ENCFF338LXW), chromosome 20, both in windows of 150 bases | 0.953 | 0.993 |

- **The 276 places** hold 1.1 % of ENCODE's cuts. The highest ones, on chromosomes 1, 2 and 11, lie in the blacklist, which we leave out and ENCODE's alignment does not.
- **ENCODE's file does contain the copies:** its own alignment, counted with them, gives its signal on chromosome 20 (99.8 % of the bins equal, correlation 0.999). Without them 13 % of the signal is missing (0.960).

**3. Quality.**

| | Single | Pairs |
|---|---|---|
| Reads kept by the trimming | 97.5 % | 84.1 % |
| Of these, mapped | 95.0 % | 87.5 % |
| Mapped reads on mitochondria | 39 % | 30 % |
| Nuclear reads that are duplicates | 28 % | 18 % |
| Nuclear reads with a mapping quality below 30 | 34 % | 20 % |
| Cuts in the raw track without copies | 14,440,598 | 43,996,482 |
| Share of the cuts in our peaks | 0.32 | 0.33 |
| Enrichment at gene starts | 14.7 | 15.7 |

- **Short reads cost much:** about a third of the nuclear single reads fit almost as well somewhere else. Of the pairs, 16 % of the reads were left out for low quality before the alignment.
- **Duplicates of single reads** are only a guess: two cells cut at the same base look like copies. We did not measure how many of them are.
- **Not independent:** the reads are ENCODE's own.
- **Not measured:** other widths of the window, other read lengths, biological replicates, footprints, the exact base of the cuts of pairs, and which of the peaks that only one side has are real.

## `chromatin`: how far down our DNase-seq peaks can be trusted

Fifteen samples of weak DNase-seq experiments of ENCODE, 14 to 219 million fragments (2026-12-27, runs of the [run log](RUN_LOG.md)). Share of our peaks that lie in it,
by the q-value that MACS3 gives them (column 9 of the peak file, as -log10):

| Our q-value | Peaks in ENCODE's default set, lowest to highest sample | Good and deep: ENCSR000EIP | Poor: testis ENCSR978QUT |
|---|---|---|---|
| 2 to 3 | 1 to 13 % | 2 % | 6 % |
| 3 to 5 | 4 to 18 % | 9 % | 6 % |
| 5 to 10 | 6 to 50 % | 40 % | 6 % |
| 10 to 20 | 20 to 88 % | 87 % | 20 % |
| 20 to 50 | 85 to 100 % | 100 % | 85 % |
| 50 or more | 98 to 100 % | 100 % | 98 % |

- **Peaks with a q-value of 20 or more agree with ENCODE in every sample, also in the poor one.** Peaks under 5 rarely do, also in good samples. We report from 2 on (`max_qvalue` 0.01).
- **Deep and weak samples have the most peaks that ENCODE does not have:** the right atrium ENCSR278SKG has 521,000 peaks, and 425,000 of them are under 10.
- The strength over the surroundings (column 7) is no common measure: at 4 to 5 times, 95 % agree in the deepest sample and 10 % in a shallow one.
- **ENCODE is no truth, and the second replicate speaks for our weak peaks.** Share of the peaks of one replicate that overlap a peak of the other, and in brackets the same peaks moved by 100,000 bases:

| Our q-value | ENCSR000EMA, DNase-seq | ENCSR000EOM, DNase-seq | GM12878, ATAC-seq |
|---|---|---|---|
| 3 to 5 | 45 and 48 % (3 to 4 %) | 37 and 51 % (2 %) | 28 and 49 % (3 to 4 %) |
| 5 to 10 | 63 and 67 % (3 %) | 54 and 72 % (3 %) | 47 and 68 % (4 %) |
| 10 to 20 | 90 and 93 % (3 %) | 85 and 94 % (3 %) | 78 and 90 % (4 to 5 %) |
| 20 to 50 | 100 % (4 %) | 99 and 100 % (3 to 4 %) | 98 and 99 % (5 %) |

- **So the limit stays at 0.01.** In these samples even peaks of 3 to 5 come back about ten times as often as by chance. Taking 20 as the limit would lose many real ones.
- **Limits of this:** a bias that both replicates share, such as DNA rich in G and C, would also come back. All these samples are of normal depth.
- **Two pairs with more reads look the same, a little weaker** (ENCSR754LIN, H9 cells, and ENCSR435NHO, the face of two embryos). Of the peaks of 3 to 5, 23 to 35 % come back in the other replicate, against 3 to 5 % by chance; of those of 20 to 50, 92 to 96 %.
  Both are well enriched, so for the weakly enriched tissues, such as the right atrium, the question stays open.
- **It is not so in every pair.** Of the samples of normal depth seven pairs were compared; these three are examples, and two more are like them. In the other two, ENCSR019XCN and ENCSR165FYY (ATAC-seq), only 7 and 10 % of the peaks of 3 to 5 of replicate 2 come back in replicate 1, and 47 and 61 % the other way round.
- How it was measured: a peak agrees if it overlaps one of ENCODE's by one base. Scripts: `bins.py` and `replicates.py` in `.cache/validation/deep-weak/`, not in git.

## 21 experiments of ENCODE from the raw reads

Processed on 2026-12-26 at commit `bffb1ba` for the project KronGenome, with reads from ENCODE and the sample sheets of `just-pipelines fetch`. Each result is compared with
ENCODE's own for the same experiment. All numbers, jobs and files are in `docs/RUN_LOG.md`. The table shows agreement between two pipelines, not which one is right.

| Kind | Experiments | What of ENCODE's result we find | What of ours ENCODE has |
|---|---|---|---|
| ATAC-seq | ENCSR487QSB, ENCSR628PLS, ENCSR814RGG, ENCSR325NFE, ENCSR410DWV | 90 to 99 % of the default peaks, 99 % of the strict ones | 59 to 88 % |
| ChIP-seq, H3K4me3 | ENCSR962OTG | 90 % of the default peaks | 99 % |
| ChIP-seq, H3K27ac | ENCSR754DRC | **64 %** of the default peaks | 99 % |
| ChIP-seq, H3K4me1 | ENCSR682BFG, ENCSR863PSM | 93 %, 91 % of the default peaks | 95 %, 95 % |
| eCLIP, paired reads | ENCSR154HRN, ENCSR862QCH, ENCSR249ROI, ENCSR484LTQ | 96 to 98 % of the crosslinked bases on chromosome 1 | |
| eCLIP, single reads | ENCSR321PWZ | 98 % of the crosslinked bases on chromosome 1 (commit `9990624`; before the second adapter was cut, 90 to 92 %) | |
| RNA-seq, pairs | ENCSR527JGN, ENCSR701YIC | rank correlation of gene counts 0.995 and 0.976 | |
| RNA-seq for KronGenome, `rna` at `a279c26`, 2026-12-27 | the first eight of 232, from seven laboratories ([run log](RUN_LOG.md#rna-krongenome)) | 95 to 98 % of the expressed genes within a factor of 2 in TPM; an unrelated RNA gives 23 to 58 %. The strand is as ENCODE says in all eight | |
| PRO-cap for KronGenome, `ends` at `57c1536`, 2026-12-27 | ENCSR657RPS, ENCSR926PFT ([run log](RUN_LOG.md#procap-krongenome)) | correlation of the starts at each base 0.95 to 0.99, chromosome 1; at most 0.23 after a move by 1 or 2 bases | |
| RNA-seq, single reads | ENCSR619DQO | rank correlation of gene counts 0.992 | |
| PRO-cap | ENCSR046BCI, ENCSR100LIJ, ENCSR799DGV, ENCSR935RNW | correlation of the starts at each base 0.91 to 0.98, chromosome 1 | |

- **PRO-cap** (commit `25e41d2`): moved by one or two bases, our starts correlate with ENCODE's by 0.54 at most, so they lie on the same bases. The barcode of six bases in each read is not in ENCODE's metadata. In replicate 2 of
  ENCSR046BCI 39 % of the read pairs do not align; the reason is not known, and its starts still agree.
- **Peaks:** what we lack are ENCODE's weak ones. We keep a false discovery rate of 1 %, ENCODE keeps weaker peaks that its replicates agree on. Of the strongest fifth for H3K27ac we have all, of the weakest 6 %.
- **Deep ATAC-seq:** we call 1.6 to 1.8 times as many peaks as ENCODE. The additional ones are weaker; in the experiment with two replicates each is there in both.
- **eCLIP:** our tracks have signal at small RNA genes, mostly U1, that ENCODE's lack. ENCODE probably removes these reads as repeats; that was not tested.
- **eCLIP copies:** RBFOX2 (ENCSR987FTF) was run again when copies began to be compared by both ends of the fragment: 31 crosslinks more among 6 million, chromosome 1 unchanged.
- **H3K36me3 in testis** (ENCSR561MYM) is a weak library, and our numbers show it: no peak in 94 million fragments, and an RSC of 0.13, where 0.8 is good. ENCODE's own file has 828 peaks with 0.04 % of its reads.
  The first run had taken 66 bases as the length of the fragments, a fault of ours that is mended; with 200 bases there is no peak either (job 7043069).
- **RNA-seq:** ENCODE calls ENCSR701YIC unstranded. Its reads are stranded: 5 to 6 % lie on the strand of the gene, where half would be expected.
- **Not compared:** the coverage tracks of ATAC-seq, ChIP-seq and RNA-seq.
- **Old reads under 40 bases** could not be run then, or only with losses. Now they can: [results](#chromatin-results-on-short-reads).

**TPM of single reads was wrong and is mended.** Single reads do not show how long the fragments are. salmon assumes 250 bases, so transcripts shorter than that got an effective length of
a few bases and a TPM far too high. The tables now calculate TPM of single reads from salmon's reads with an effective length of at least half the transcript. Counts and tracks were right
before. ENCSR619DQO, protein-coding genes with a TPM of 1 or more in either, beside ENCODE's table ENCFF392DSX; and the simulated library of single reads, where the truth is known:

| Length that TPM divides by | Genes within a factor of 2 of ENCODE | Within 1.25 | Rank correlation | EEF2 (ENCODE: 2,164) | Simulated: TPM given to a wrong gene |
|---|---|---|---|---|---|
| effective length, as before | 91.6 % | 25.3 % | 0.964 | 10,605 | 0.9 % |
| **effective, at least half the transcript (taken)** | 96.7 % | 68.5 % | 0.979 | 2,893 | 0.9 % |
| whole length | 97.4 % | 79.1 % | 0.983 | 2,571 | 3.9 % |

The whole length agrees best with ENCODE, but ENCODE divides by the whole length itself, so this says little about the truth, and on simulated reads it is worse. salmon's own option for the whole length was tried
too and left out: it also changed how reads are shared among the transcripts of a gene, and 12 % of the simulated counts went to a wrong transcript instead of under 3 %. Limits: one real library, and the
simulation has no transcript under 520 bases, so nothing with a known truth shows how good the TPM of short transcripts is. Script: `.cache/validation/combined/tpm_ways.py`, not in git.

**Experiments that ENCODE marks as weak** (2026-12-26, commit `9990624`, numbers in `docs/RUN_LOG.md`). The question is whether our quality numbers show the weakness too.

| Kind | Experiments | What we see |
|---|---|---|
| CAGE | ENCSR000CKF, CKG, CKI, CKJ, CKL | **Four of five are not weak.** ENCODE placed less than 1 % of the raw reads of six of the nine libraries at one place, we place 66 to 81 %: the reads begin with nine bases of linker, which has to be cut. One library is really poor, CKI replicate 2 |
| ATAC-seq | ENCSR019XCN, ENCSR165FYY, ENCSR946MAI | few fragments, as ENCODE says, but good signal: 98 to 99 % of ENCODE's strict peaks found |

Replicates of one cell type agree best with each other in CAGE (rank correlation 0.77 to 0.79 in windows of 100 bases on chromosome 1, other cell types 0.44 to 0.75). Our CAGE starts could not be compared with
ENCODE's tracks, which rest on too few reads. That ENCODE left linkers on the reads is the likely reason, not a proven one.

**The other human CAGE experiments of ENCODE** (2026-12-26, `ends` at commit `33da3a7`, sheets by `just-pipelines fetch`; every library is in `docs/RUN_LOG.md`): 61 experiments with 109 libraries.

- In every library more reads have one place than at ENCODE, and no library has a linker left. The gain is largest in 49 libraries of 26 experiments, where ENCODE places less than a third of the reads. There we place 60 to 85 %,
  except in one weak library.
- **These shares are of the raw reads, on both sides.** In all 118 libraries of the 66 experiments the FASTQ files, ENCODE's aligner and our run started from the same number of reads. The column `unique` of our `quality.tsv`, which the run log shows, counts from the
  reads left after trimming and is higher by up to 7.5 points: replicate 2 of ENCSR000CKI has 678,103 of 2,520,971 raw reads at one place (26.9 %), or of 1,973,688 trimmed ones (34.4 %); ENCODE has 89,452 (3.5 %). Corrected on 2026-12-27
  after [a review](https://github.com/dna-seq/just-pipelines/issues/2). More reads at one place do not prove that the places are right.
- Replicates agree with a rank correlation of 0.72 to 0.95 in windows of 100 bases on chromosome 1, except in two experiments: 0.59 in ENCSR000CLF, and 0.39 in ENCSR000CKM, whose two libraries really differ.
- **Two experiments are not worth using.** The reads of ENCSR000CIR were cut before they were uploaded. ENCSR000CIY does not show where RNA starts: 3 % of its ends lie near known starts, against 62 and 69 % in another experiment on the same nuclei.
- **Five more are weak with our pipeline too:** ENCSR000CIT, CIV, CIW, CIZ and CJA. Each has one library, and few of its reads begin with the G of the cap. For all but CIT, which is from the nucleolus, ENCODE has a better experiment on the same cells.
- Not compared: the starts of these libraries base by base with ENCODE's tracks.

## `chromatin`: results on short reads

Three experiments of ENCODE from the raw reads, 2026-12-26, human reference from Ensembl 116. Why the limits are as they are, with simulated reads: [README of `chromatin`](../pipelines/chromatin/README.md#short-reads).

| Experiment | Reads | Aligned before | Aligned now | Different fragments, ENCODE's in brackets |
|---|---|---|---|---|
| FOXP2 in SK-N-MC, ENCSR000BGB | 25 bases | none | 78.8 %, 91.0 % | 8.61 and 8.52 million (8.95 and 8.78) |
| DNase-seq of HPDE6-E6E7, ENCSR000EJX | 20 or 21 bases and a linker | 0.8 % of the first million | 95.3 % | 88.3 million |
| CTCF in K562, ENCSR000DWE | 36 bases | 89.8 %, 63.7 % | 95.8 %, 65.4 % | 13.2 and 5.6 million |

- **DNase-seq with a linker agrees as well as clean reads.** 138,817 peaks. ENCODE has 77.8 % of them in its larger set (ENCFF283RCF, chance 3.4 %), and we have 87.7 % of that set and 97.3 % of the smaller one (ENCFF062RTM). For
  K562 with clean reads of 36 bases these were [86.7 and 95.0 %](#chromatin-results-on-dnase-seq-of-k562). ENCODE itself aligned
  these reads with their linker in 2017 and found 88 peaks; in 2020 it cut them to 20 bases.
- **FOXP2: the reads are right, but we call almost no peaks**, 3 and 46, where ENCODE has 9,497. 94 % of our places are in ENCODE's alignments, and at ENCODE's peaks our fragments are 18 and 19 times as dense as 100 kb beside them. But the input is 9 times as dense there too, and it has only
  4.5 million reads; ENCODE's own check calls it "extremely low". MACS3 finds as little in ENCODE's own alignments: 7 and 82 peaks. ENCODE's peaks come from another program, SPP, which keeps weak places that the replicates agree on. So such a sample needs a second look, whatever its reads.
- **36 bases were not the problem.** CTCF has fewer peaks than before, 44,645 instead of 48,563 in replicate 1, because the threshold of MACS3 moved. Of the strongest 36,000 ENCODE has 94.0 % (before 94.2 %), of the strongest 20,000 99.5 % both times.
  About a third of the reads of replicate 1 are adapters joined to each other; they are left out before the alignment, as before.

### Ten experiments that ENCODE itself marks as weak

`chromatin` at commit `d9446d6`, 2026-12-26, sheets by `just-pipelines fetch`, one run for each experiment. Every number is in [RUN_LOG.md](RUN_LOG.md). "Strict" is ENCODE's smaller set of peaks for DNase-seq; for ChIP-seq we compare the peaks in both replicates with ENCODE's default set.

| Experiment | ENCODE's peaks that we have | Our peaks that ENCODE has | Worth using |
|---|---|---|---|
| CTCF in myotubes, ENCSR000ANS | 82.1 % | 98.4 % | yes |
| CTCF in skin fibroblasts, ENCSR000APM | 72.8 % | 99.0 % | yes, with the good control for both replicates |
| CTCF in B cells, ENCSR000AUV | 85.3 % | 98.5 % | yes |
| EZH2 in lung fibroblasts, ENCSR000ARO | 43.7 % | 93.6 % | only peaks in both replicates |
| FOXP2 in SK-N-MC, ENCSR000BGB | none in both replicates | | no, see above |
| DNase-seq, Ishikawa, ENCSR000EIP | 96.9 % of the strict ones | 73.4 % | yes |
| DNase-seq, GM18507, ENCSR000EJI | 97.0 % of the strict ones | not in the log | yes |
| DNase-seq, HPDE6-E6E7, ENCSR000EJX | 97.3 % of the strict ones | 77.8 % | yes |
| DNase-seq, GM10248, ENCSR000EJB | 88.3 % of the strict ones | see below | only strong peaks |
| DNase-seq, HEK293T, ENCSR000EJR | 93.1 % of the strict ones | see below | only strong peaks |

- **Weak libraries give weak peaks that nobody else finds.** In GM10248 and HEK293T, ENCODE has 100 % and over 92 % of our strongest two fifths, about half of the middle fifth, and 4 to 6 % of the weakest, where 2 to 7 % is chance.
- **An empty control takes away all peaks.** In ENCSR000APM, 98 % of the reads of one control from 2008 have base qualities too low for our filter. With it, replicate 1 had no peak; with the other control of the same cells it has 47,744, among them 98.8 % of ENCODE's.
- **One unreadable base can cost a short read its place.** In HEK293T, base 8 is `N` in seven tiles of the flow cell, and almost none of these reads of 20 or 21 bases aligns, as the aligner needs 19 bases in a row. That is 10 % of the sample. ENCODE's aligner places them. This is not solved.

Not tested: pairs under 36 bases, reads of 26 to 35 bases on real data, other species, and the tracks beside those of ENCODE.

## `chromatin`: results on STARR-seq of fly cells

Pipeline at commit `5f53abb`, 2026-12-25. The first whole-genome STARR-seq (GSE40739, [Arnold 2013](https://doi.org/10.1126/science.1232542)): RNA of two replicates of S2 cells (SRR569901 and
SRR569902, 15.8 and 38.6 million pairs) and the DNA of their library (SRR569905, 23.2 million), 36 bases per read, on the assembly dm3 of UCSC without unplaced sequences. The run took 13 minutes
on 8 cores. The human whole-genome libraries of ENCODE that we looked up have 60 GB of reads or more with their input, so none was run.

We compare with the peaks that the authors published for the same reads. They give the summit and the enrichment of RNA over DNA. "By chance" is the same after moving the summits by 20 kb.

| | Replicate 1 | Replicate 2 |
|---|---|---|
| Our peaks, published peaks | 1,560 and 3,966 | 1,845 and 4,418 |
| Ours with a published summit (by chance) | 99.6 % (4.2 %) | 99.7 % (5.1 %) |
| Published summits in ours (by chance) | 44.9 % (1.7 %) | 47.6 % (2.2 %) |
| The same for the stronger half of the published ones | 75.8 % | 80.6 % |
| Correlation of log2 RNA over DNA at the published summits, ours and theirs | 0.90 | 0.88 |
| Reads of the RNA that are copies | 96 % | 97 % |
| Different fragments of the RNA in the track | 336,949 | 380,730 |

- **RNA over DNA** was worked out from the two raw tracks, as the mean of 100 bases around each published summit, each divided by its library size. Summits without a fragment in one of them (5 and 19) were left out.
- **Our values are higher,** by 1.3 in log2. The authors report a cautious value, corrected for the number of fragments, which may explain it. We did not check.
- **We report fewer peaks.** Why was not looked into. The authors used a test of their own, and also counted copies apart if their strands differ; we do not.
- **Copies:** a fragment of the RNA was read 34 times on average in replicate 1, one of the DNA 1.5 times. These reads cannot tell PCR from several RNA molecules of one plasmid. Counting
  each fragment once is what the authors did too.
- **Not independent:** the reads are the same.
- **Not measured:** mammals, whether the peaks that only the authors have are real, and what other limits or keeping the copies would change.

## `contacts`: results on Hi-C of GM12878

Pipeline at commit `a9343f3`, 2026-12-25, human reference from Ensembl 116. One public library of in situ Hi-C, cut with MboI (SRR1658606, 99 million read pairs of 101 bases).
On 8 cores the alignment took 20 minutes, the contacts 6 and the map 8. The step for `.hic` files was still running after 65 minutes.

**The `.hic` file** (2026-12-26, hictk 2.2.0, 8 cores, local disk). hictk writes the index of the file again after each pair of sequences and each bin size, so the number of pairs decides, not the disk:
with all sequences each of these steps took 0.13 seconds on the shared disk of one computer and 0.24 on the local disk of another. Times are from the contacts to the finished file, without waiting for `.mcool`:

| Sequences | Bin sizes | Minutes | Memory |
|---|---|---|---|
| All 193 | 11, from 1 kb | stopped after 29, with 7,190 matrices written | 1.9 GB |
| 24 chromosomes | 11, from 1 kb | 38 | 1.9 GB |
| 24 chromosomes | 9, from 5 kb | 11 | 1.7 GB |
| 24 chromosomes | **6, the default** | **8** | 1.5 GB |
| 24 chromosomes | 5, 10 and 100 kb | 6 | 1.3 GB |

The file with 9 sizes holds the same counts between chromosomes as our `.mcool`: 53,348,567 contacts, equal in every pair of bins at 5 and at 100 kb. Its header says version 9. It was read with hictk, not with Juicer or Juicebox.

**Compared with** the results of 4DN on GRCh38: its contacts of the same reads (4DNFIUVGBN25), which we binned with the same program, and its published map (4DNFIW9WZRGA),
which also holds a second, poorer library of the same experiment. Of that map we read only the bins of 1 Mb and 250 kb.

```bash
scripts/compare_contacts.py results/maps/SAMPLE.mcool 4DNFIW9WZRGA.mcool --resolution 1000000
```

**1. The maps.** Each count is divided by the average at its distance. The table has the median over chromosomes 1 to 22 and X.

| Compared with | Bins | Correlation (Pearson) | By rank (Spearman) | Control: another chromosome |
|---|---|---|---|---|
| 4DN, same reads | 1 Mb | 0.984 | 0.981 | 0.03 |
| 4DN, same reads | 250 kb | 0.935 | 0.928 | 0.01 |
| 4DN, published map | 1 Mb | 0.970 | 0.968 | 0.03 |
| 4DN, published map | 250 kb | 0.879 | 0.876 | 0.01 |

At 1 Mb and with the same reads, every chromosome but one has 0.966 or more. **Chromosome 16** has 0.75, by rank 0.96. The cause is one pair of bins beside the centromere, where 4DN counts 12,170 contacts
and we 584. Without the five most different of its 3,486 pairs of bins it has 0.954.

**2. The contacts.**

| | Ours | 4DN, same reads | 4DN, only mapping quality 30 or more |
|---|---|---|---|
| Contacts | 53,382,272 | 60,354,822 | 55,016,148 |
| Within one chromosome | 75.0 % | 78.2 % | 79.0 % |
| Within one chromosome, 20 kb or more apart | 57.6 % | 49.0 % | 49.3 % |
| Between two chromosomes | 25.0 % | 21.8 % | 21.0 % |
| Less than 1 kb apart | 5.7 % | 19.2 % | 19.6 % |
| Slope of the frequency from 100 kb to 1 Mb | -0.992 | -0.992 | -0.992 |

- **Why the shares differ:** we leave out 7.8 million pairs that lie within one piece between two sites of the enzyme, 12.8 % of the different pairs. 4DN keeps them.
  Before this filter 50.2 % of our contacts were 20 kb or more apart and 21.8 % between chromosomes, close to 4DN.
- **kira-pairs against pairtools 1.1.2** on the first 10 million alignments of this run: the same 2,586,481 contacts, line by line, in 11 seconds instead of 133.
- **The virus EBV** is in these cells. About 55,000 read pairs had an end on it, and no result names it.
- **A trap in the published file:** in this map of 2018 the bins are not sorted. hictk then reads only a part of a chromosome, without a warning. Our script reads the whole map at once.
- **Not independent:** the reads are the same. Agreement shows that two pipelines see the same, not that both are right.
- **Not measured:** Micro-C, domains and loops, maps finer than 250 kb, the balancing weights, deeper libraries.

## `ends`: results on PRO-cap of K562

Two libraries of the CoPRO experiments of ENCODE, 2026-12-25, human reference from Ensembl 116, scripts as in commit `e5c6b0d`. The run took 17 minutes on 20 cores, with 45 GB of memory.

- **ENCSR261KBX**, replicate 2 (ENCFF888KHD, ENCFF271IZL): RNA **with** a cap.
- **ENCSR114HGS**, replicate 1 (ENCFF067GQB, ENCFF565NGO): by ENCODE's description, RNA **without** a cap.

Sheet: `assay` procap, `trim1` 7 for the barcode, and the adapters that ENCODE names. Comparison on chromosome 1, one strand at a time, with ENCODE's signal of unique reads:

```bash
bigtools bigwigtobedgraph --chrom 1 results/coverage/SAMPLE.unique.plus.bw ours.txt
bigtools bigwigtobedgraph --chrom chr1 ENCFF580QEK.bigWig theirs.txt
scripts/compare_ends.py ours.txt theirs.txt
```

| Library | Strand | Our ends | ENCODE's | Same count, of all bases | Correlation per base | After a move by one base |
|---|---|---|---|---|---|---|
| With a cap | plus | 979,079 | 1,020,469 | 78.6 % | 0.966 | 0.14 and 0.16 |
| With a cap | minus | 971,885 | 1,021,038 | 78.4 % | 0.979 | 0.07 and 0.05 |
| Without a cap | plus | 672,510 | 700,641 | 92.3 % | 0.949 | -0.05 and -0.04 |
| Without a cap | minus | 699,415 | 729,422 | 92.0 % | 0.976 | -0.04 and -0.05 |

| Library | Pairs sequenced | After trimming | One place | 2 to 20 places | Ends counted | Within 50 bases of an annotated start | On the right strand there | Plus strand | Ribosomal |
|---|---|---|---|---|---|---|---|---|---|
| With a cap | 24,040,621 | 21,141,789 | 79.2 % | 7.8 % | 17,926,622 | 48.8 % | 85.4 % | 50.1 % | 0.2 % |
| Without a cap | 31,350,692 | 18,563,372 | 70.5 % | 16.4 % | 15,756,527 | 4.4 % | 80.5 % | 52.1 % | 2.1 % |

- **The starts lie on the exact base:** the agreement is gone after a move by one base.
- **Read 2 is the right one:** with read 1 of the library with a cap, 5.2 % of the ends lie near an annotated start instead of 48.8 %, and 12 % of those on the right strand instead of 85 %.
- **Not independent:** the reads are the same. This tests our processing, not the assay.
- **3 to 5 % fewer ends than ENCODE.** We leave out reads of low quality and starts with more than three bases that do not fit; ENCODE names no such filters. We did not measure how much each of them
  explains.
- **ENCSR114HGS hardly shows starts of genes:** 4 % of its ends lie near one, against 49 % in the library with a cap. This fits its description. For a signal of starts, ENCSR261KBX is the better choice.
- **Not measured:** other chromosomes, the tracks with several places and other cells.

## `ends`: pairs without RNA in PRO-cap

2026-12-28. In many PRO-cap libraries adapters are joined to each other with only a part of the six random bases. The cut of these bases takes the
start of the adapter, so the trimmer does not find the rest, and until `fa77410` such pairs went to the aligner. Now they are left out before it.

The sigmoid colon ENCSR179FHG, replicate 1, `just-pipelines run` with the sheet of `fetch` (`umi` both-6 and both adapters), human reference from Ensembl 116:

| | Before | Now |
|---|---|---|
| Pairs that go to the aligner | 60,311,988 | 31,523,795 |
| Pairs with one place | 26,749,527 | 26,749,527 |
| Their share | 44.4 % | 84.9 % |
| Pairs with several places | 2,162,199 | 2,162,199 |
| Reads with the same "random" bases | 22.1 % | 2.7 % |
| Verdict of `scripts/check_run.py` | with care | use |

- **All four tracks are the same, byte for byte** (`cmp`).
- **How common it is:** we looked at up to 100,000 unplaced reads 1 of each of about 80 finished PRO-cap samples of ENCODE. In about half of them, half or more begin with the adapter; the most is 98 %, in ENCSR675RBN.
- **No false starts before either, as far as we looked:** in the first 120 million bases of chromosome 1 and in chromosome 21 of four such samples (ENCSR179FHG, ENCSR675RBN, ENCSR273ORE replicate 2, ENCSR353JON), 61 of 4.1 million placed reads 1 begin with the adapter.
- **The simulated test** (`pipelines/ends/test/run.sh`) passes. It has no such pairs; a unit test has.
- **Not tested:** other experiments with the new version, and libraries with `trim1` or `trim2`, where the filter is off.

## `ends`: starts just before a variant

2026-12-28. If one base near the start of a read differs from the genome, the aligner can leave out all bases before it. Until now `ends` did not count a read that lost more than three
bases (`max_clip`). ENCODE's signal lies where the aligned part begins, so some of its starts are several bases too far in. Now such a read counts at its first base if all lost bases but one are those of the genome.

**Found in** HCT116 without MED14, ENCSR718AQM: ENCODE has 6,571 and 6,686 ends at base 16,727,288 of chromosome 1, we had 2 and 1. The reads begin nine bases before it, in a gene of a transfer RNA, and differ from the genome at place 9.

**Which base is right?** Chromosome 19; the judges are the reads of the same sample that fit from their first base on. How many of the places with a recovered read also have the start of such an ordinary read:

| Sample | Places | At our base | Where the aligned part begins | Five bases before ours, for comparison |
|---|---|---|---|---|
| HCT116 without MED14, ENCSR718AQM replicate 1 | 4,332 | 29 % | 12 % | 10 % |
| A549, ENCSR219IHS replicate 1 | 4,600 | 50 % | 20 % | 20 % |
| A549, ENCSR219IHS replicate 2 | 5,706 | 51 % | 21 % | 21 % |
| Breast epithelium, ENCSR393PGX replicate 1 | 2,045 | 47 % | 35 % | 27 % |
| Sigmoid colon, ENCSR179FHG replicate 1 | 469 | 39 % | 28 % | 16 % |

**What it changes,** counted again from the same alignments:

| Sample | Counted before | Now | Correlation with ENCODE before, plus and minus | Now |
|---|---|---|---|---|
| ENCSR718AQM replicate 1 | 7,257,848 | 7,485,252 (+3.1 %) | 0.62, 0.95 | 0.48, 0.94 |
| ENCSR718AQM replicate 2 | 9,148,988 | 9,405,642 (+2.8 %) | 0.67, 0.94 | 0.55, 0.93 |
| ENCSR219IHS replicate 1 | 4,043,501 | 4,191,014 (+3.6 %) | 0.782, 0.697 | 0.781, 0.695 |
| ENCSR219IHS replicate 2 | 5,810,408 | 6,007,613 (+3.4 %) | 0.797, 0.709 | 0.796, 0.708 |
| ENCSR393PGX replicate 1 | 15,150,045 | 15,317,402 (+1.1 %) | 0.986, 0.987 | 0.986, 0.987 |

- **The agreement with ENCODE falls a little, as it must:** the recovered reads now count at a base where ENCODE does not have them. In ENCSR718AQM the transfer RNA from above makes the whole difference on the plus strand: without it the correlation is 0.98 before and now, in both replicates.
- **Not explained by this:** in A549 many of our starts lie one base from ENCODE's.
- **Simulated reads:** `pipelines/ends/test/run.sh` passes.
- **Not tested on real data:** CAGE and RAMPAGE, which use the same rule. eCLIP reads align in full length, so nothing changes there.

## `ends`: how many molecules PRO-cap needs

2026-12-27. Four pairs of replicates of ENCODE with 11 to 46 million different molecules at one place, from our runs at commit `bffb1ba`. Molecules were drawn at random from both replicates until each had the number in the first column.
Rank correlation of the two replicates in windows of 100 bases on chromosome 1, where one of them has 10 or more per million; `windows` and `rank_agreement` of `scripts/check_run.py`.

| Molecules left in each | ENCSR046BCI, A673 | ENCSR100LIJ | ENCSR799DGV | ENCSR935RNW |
|---|---|---|---|---|
| 0.25 million | 0.39 | 0.47 | 0.51 | 0.49 |
| 0.5 million | 0.54 | 0.64 | 0.64 | 0.65 |
| 1 million | 0.61 | 0.76 | 0.74 | 0.75 |
| 2 million | 0.66 | 0.85 | 0.77 | 0.83 |
| 4 million | 0.68 | 0.89 | 0.79 | 0.87 |
| all | 0.69 | 0.94 | 0.82 | 0.91 |

- **Under 2 million the agreement falls quickly,** so `ends` and `check_run.py` now warn there, as for RAMPAGE. The case that showed the gap: omental fat (ENCSR926PFT) with 0.73 million, as 92 % of its reads are copies.
- **Under 0.3 million `check_run.py` says "do not use" for PRO-cap,** as no pair reached 0.6 with 0.25 million. The case: cerebral cortex (ENCSR675RBN), 0.24 million of 111 million read pairs.
- **What this does not show:** a library that is poor from the start can have other faults than few molecules. One draw for each number, no repeats. The limit is a round number on a smooth curve, not a border in the data.
- **CAGE has no such number:** its copies cannot be told from strong starts. `check_run.py` warns only if even the counted ends are under 2 million.

## `ends`: results on CAGE and RAMPAGE of K562

2026-12-26, human reference from Ensembl 116, 16 cores, 8 to 10 minutes.

- **CAGE**, ENCSR000CJN, both replicates (ENCFF000UNX, ENCFF000UNU), 36 bases. `just-pipelines fetch` set `trim1` = 9 and `adapter1`.
- **RAMPAGE**, ENCSR000AER, replicate 1 (ENCFF001RET, ENCFF001RES), with the default cut of 9 and 15 bases.

Compared with ENCODE's signal of unique reads as for PRO-cap, on chromosome 1. ENCODE's numbers are per million reads, so only the correlation says something:

| Library | Strand | Correlation per base | Highest after a move by one or two bases |
|---|---|---|---|
| CAGE, replicate 1 | plus | 0.865 | 0.22 |
| | minus | 0.932 | 0.13 |
| CAGE, replicate 2 | plus | 0.891 | 0.14 |
| | minus | 0.957 | 0.10 |
| RAMPAGE, replicate 1 | plus | 0.905 | 0.07 |
| | minus | 0.971 | 0.31 |

| Library | Reads or pairs after trimming | One place | 2 to 20 places | Ends counted | Extra G taken off | Within 50 bases of an annotated start | On the right strand there | Ribosomal |
|---|---|---|---|---|---|---|---|---|
| CAGE, replicate 1 | 20,496,737 | 73.2 % | 17.5 % | 17,635,445 | 52.9 % | 74.2 % | 93.6 % | 0.1 % |
| CAGE, replicate 2 | 24,250,309 | 73.7 % | 16.7 % | 20,627,576 | 56.6 % | 77.2 % | 93.2 % | 0.1 % |
| RAMPAGE, replicate 1 | 25,206,220 | 87.8 % | 10.2 % | 24,588,187 | 65.7 % | 93.9 % | 93.5 % | 0.0 % |

- **Where the two differ, ENCODE's starts lie 1 to 3 bases before ours.** ENCODE's pipeline cuts 6 bases. The last three of the linker, `CAG` or `GGG`, stay on the reads, and the aligner leaves them out only where they do not fit the genome. Where they do fit, as before a start with a G in front, the start
  is counted too early.
- **We tried this:** with 6 bases cut and the first aligned base counted, our reads give 0.975 and 0.989 for CAGE (replicate 1) and 0.995 and 0.999 for RAMPAGE. So the reads lie at the same places, and what is left is how the start is read. We take the whole linker off.
- **27 bases are enough to align:** 90 to 91 % of the CAGE reads find a place, 17 % several.
- **With only 6 bases cut from RAMPAGE**, the default before, our pipeline counted 11.2 instead of 24.6 million ends, and the correlation was 0.32 and 0.23. The new warning names the `GGG`.
- **The base qualities of these CAGE files are on the old scale** (64 instead of 33), so they are 31 too high in our files, and reads of low quality were not left out. The same holds for 203 of ENCODE's 210 CAGE files.
- **Not measured:** other chromosomes and cells, reads of 51 bases, the fly, the tracks with several places. The reads are the same as ENCODE's, so this tests our processing, not the assay.

## `ends`: the first five RAMPAGE experiments, and one library with two tissues

GM12878, K562, urinary bladder, cerebellum and diencephalon, two replicates each (ENCSR000AEI, ENCSR000AER, ENCSR000AGJ, ENCSR000AGK, ENCSR000AGL). Pipeline at commit `c362a20`, 2026-12-26; all numbers are in the [run log](RUN_LOG.md).

- **Nine of ten libraries are good.** In all ten, no linker is left.
- **We place fewer reads at one place than ENCODE, not more** (corrected on 2026-12-27; this page said the opposite, because our share was counted after trimming). Counted from the raw reads it is so in 102 of the 117 libraries of batches 1 to 8, by 5.8 points in the median. Our filter for low quality
  leaves out 10 % of the reads in the median library and half of them in ENCSR108KHH; ENCODE aligns them.
- **Replicate 1 of the cerebellum probably also holds stomach; do not use it.** It has as much signal at the gene NEUROD1 as replicate 2, but also a strong signal at the stomach genes TFF2, GKN1 and LIPF, where replicate 2 has none.
- **ENCODE's own tracks show the same.** Its files of replicate 1 (ENCFF984CPA, ENCFF596GKR) have signal at all three stomach genes, its files of replicate 2 (ENCFF456RQJ, ENCFF238GKV) have none. So the mixture is in the reads, not from our steps. How large the part of the stomach is was not measured.
- **Three more libraries show the same signal of stomach** (2026-12-27, batches 2 and 3, commit `0a7cd53`): replicate 1 of the frontal cortex (ENCSR000AGM), the skin (ENCSR000AGU) and the temporal lobe (ENCSR000AGX). All four share one barcode and one flowcell; libraries with only one
  of the two have no stomach. The temporal lobe was predicted from this before its result. ENCODE's own tracks of the three show the same signal at the three genes, 2,200 to 4,700 per million, as in replicate 2 of its stomach (ENCSR000AGW, 3,500 to 5,400).
  **The stomach probably came in as RNA, before the libraries were made, in about the same amount each time** (2026-12-29, same runs). At 15 stomach genes the four hold 23,046 to 25,745 different fragments, although they have between 292,000 and 764,000 reads there. The fragments themselves differ: at the nine weaker genes, of those that the skin has at least five times, only 30 to 32 % are in each of the other three, against 8 % after moving the end by 1 to 5 bases. Copies of one finished library would share nearly all of them. RNA in something that was used only with the barcode `AGCCTA` in that round of work would explain this; that is a guess. The verdict stays: do not use these four, replicate 2 of each is not affected.
- **Three other libraries hold muscle**, perhaps cut out with the organ: replicate 2 of the metanephros (ENCSR000AGO), the skin and the thyroid gland (ENCSR000AGY).
  **The "thyroid gland" ENCSR000AGY holds no thyroid at all** (corrected on 2026-12-29; this page named only the muscle). TG, the main gene of the thyroid, has under 5 counted ends per million in both replicates and 28,400 in the thyroid ENCSR700YLA. The RNA-seq of the same two samples, ENCSR000AFK, has TG at 0.2 and 0.1 TPM, in ENCODE's own tables too. By their genes replicate 1 is probably lymph node and replicate 2 salivary gland with muscle. Do not use either experiment as thyroid.
  **Two of them are confirmed by RNA-seq** (`rna`, 2026-12-29; runs in [RUN_LOG.md](RUN_LOG.md)): in ENCSR000AFA (metanephros) and ENCSR000AFG (skin) replicate 2 has ACTA1, MYH3 and CKM at 50 to 210 TPM and replicate 1 under 2, as in RAMPAGE and in ENCODE's own tables. So the muscle is in the tissue or its RNA, not in one library. Use replicate 1 of these.
- **All 155 RAMPAGE experiments of ENCODE have run** (`ends` at `0a7cd53`, batches 1 to 16, 2026-12-26 and 27). Batches 4 to 16 have one library with a wrong organ in a large amount: the prostate gland ENCSR655HUL probably holds a tenth to a fifth of testis. A testis of the same donor has the same barcode on the same flowcell.
  **The testis was probably in the tissue or its RNA, not mixed in with the finished library** (2026-12-29; `rna`, runs in [RUN_LOG.md](RUN_LOG.md)). The RNA-seq of the same prostate, ENCSR495HDM, holds testis too, and it also shares index and flowcell with the testis of this donor, ENCSR029KNZ. So we asked whether the prostate library has the very same fragments, with the same start and end, as the testis library. We took 43 genes that have 10 TPM or more in the testis and under 2 TPM in 131 other RNA-seq runs, and only reads with one place.

  | Level of the gene in the testis | Prostate fragments found in the testis library | The same after moving the end by 1 to 5 bases (chance) | Testis library, one flowcell found in its other one |
  |---|---|---|---|
  | 10 to 40 TPM | 6.0 % of 2,168 | 3.2 % | 54.0 % of 12,097 |
  | 40 to 100 TPM | 15.9 % of 1,017 | 7.9 % | 53.2 % of 3,497 |

  Copies of the testis library would be found about as often as in the last column. Above 100 TPM chance alone gives 20 %, so those genes do not tell. A small part, up to about a sixth, could still have come in as copies. **All that was made from this piece of tissue, ENCBS656EUB, is therefore suspect, also the small RNA-seq ENCSR227FNZ, which we have not looked at.** ENCODE made the histone marks, the DNase-seq and CTCF of this donor's prostate from other pieces. In the peaks of H3K4me3 (ENCSR153NDQ), H3K27ac (ENCSR841AJO) and DNase (ENCSR564FZH) only 2 of 20 testis genes have a peak at their start, SOX30 and TSSK6, the same two as in the prostate of another donor; the testis has 9, 3 and 9. Peaks may miss a tenth of testis, so this is a good sign and no proof.
- **Without this filter RAMPAGE gets better or stays the same** (`ends` at commit `6fb13bd`, `--set max_low_quality=100`, two experiments with two replicates each, [all numbers](RUN_LOG.md#rampage-quality)):

| | SJSA1, ENCSR108KHH, where the filter took half of the reads | Endometrial cells, ENCSR171YRA, where it took 10 % |
|---|---|---|
| Different ends | 42 to 45 % more | 6 % more |
| Agreement of the replicates, on the same windows | 0.64, without the filter 0.67 | 0.750, without the filter 0.755 |
| Near annotated starts | 83 to 84 %, without the filter 86 % | 87 %, the same |
| Ends without a clear start, left out | 0.7 to 0.8 %, without the filter 3 % | 0.6 %, without the filter 0.7 % |

  The number of different ends can be a little too high, because a read with errors can be placed a few bases off.
- **A third experiment decided it: RAMPAGE now keeps these reads by default.** M059J (ENCSR507GYW), where the filter took half of the reads: 42 and 36 % more different ends, agreement 0.54 instead of 0.51, and two and three points more ends near annotated starts. What to expect was written down before.
  M059J stays a poor experiment, since 96 and 98 % of its ends are copies. CAGE, PRO-cap and eCLIP keep the filter; nothing was tested there.
- **RAMPAGE libraries with few different molecules are not repeatable.** Different ends are the counted ends without copies. In 45 pairs of replicates (batches 2 to 10), 18 of the 19 with under 2 million different ends in one replicate agree badly (rank correlation under 0.6), and 6 of the 26 others.
  Those agreements were measured on other windows in each batch. On one fixed set of windows the pattern is weaker but holds: the rank correlation of agreement and different ends is 0.69 instead of 0.82.
  The limit was found in these same results; batches 11 to 16 were its test, written down before they ran: all 14 pairs came out as expected, on the fixed windows 13 of 14. Seven of the 14 share two barcodes and few different ends, so which of the two is the cause is not known. A bad agreement does not mean that the strong starts are wrong. All pairs are in the [run log](RUN_LOG.md#rampage-replicates).
- In tissues only 50 to 69 % of the starts lie near known starts, in the two cell lines 92 to 94 %. Why was not looked into.

## `ends`: linkers left in paired eCLIP

2026-12-27. The runner traced why we lack 7 % of the places that ENCODE has in HNRNPK of 2015 (ENCSR268ETU, replicate 1), and found pairs that do not align because read 1 begins with `GATCTATGACC`. This is the end of an adapter and the linker A03 of the protocol, which goes on with four random bases and a T.
Counted with the rule of `pair_ends.py` in the first 400,000 pairs of one file pair of each of 25 libraries, as ENCODE gives them:

| Libraries | Linkers | Pairs with a linker left | With at least 18 bases of RNA behind it | Read 2 shows the same linker |
|---|---|---|---|---|
| HNRNPK, ENCSR268ETU, 1 and 2 | A03, G07; A04, F05 | 12.8, 7.7 % | 5.6, 3.3 % | 85, 86 % |
| HNRNPU, ENCSR368GER | A04, F05; A03, G07 | 6.8, 14.1 % | 3.0, 5.6 % | 99, 99 % |
| HNRNPL, ENCSR724RDN | X1A, X1B; X2A, X2B | 10.5, 13.7 % | 6.7, 9.6 % | 99, 99 % |
| PUM2, ENCSR661ICQ | A03, G07; A04, F05 | 12.3, 6.4 % | 7.7, 4.2 % | 99, 99 % |
| TARDBP, ENCSR584TCR | A01, B06; C01, D8f | 8.4, 9.9 % | 6.5, 7.5 % | 95, 93 % |
| QKI, ENCSR366YOG | A01, B06; C01, D8f | 8.4, 7.8 % | 8.2, 7.6 % | 98, 98 % |
| RBFOX2, ENCSR756CKJ | A04, F05; A03, G07 | 5.5, 10.8 % | 4.6, 8.5 % | 100, 99 % |
| PTBP1, ENCSR981WKN | A01, B06; C01, D8f | 5.8, 6.7 % | 4.5, 5.2 % | 99, 98 % |
| nine inputs | none | 0.02 to 0.07 % | 0.02 to 0.07 % | |

- **The last column is the test:** where read 2 goes on beyond the RNA by 4 bases or more, its next bases are those of the linker that read 1 has.
- **The loss was on one side only,** since inputs have no linker. A ratio of sample to input was too low by the pairs lost.
- **Now `ends` cuts them.** In the simulated test 10 % of the pairs of the sample have such a piece. The test passes with the cut; without it 5 % of the RNAs are missing in the sample's tracks and it fails.

**What the cut and the filter for base quality do in real libraries** (both replicates, chromosome 1; the runner, [log](RUN_LOG.md#eclip-2015)). Each run changes one thing against the first batch:

| Experiment | Run | Places of ENCODE that we find | Raw reads with one place, replicates 1 and 2 |
|---|---|---|---|
| HNRNPK, ENCSR268ETU | before | 93.1 % | 41.0, 43.7 % |
| | linkers cut, `f036c25` | 94.1 % | 41.7, 44.2 % |
| | `max_low_quality=100` | 95.6 % | 43.3, 46.5 % |
| | **both, `505e89c`** | **96.5 %** | 44.1, 47.0 % |
| TARDBP, ENCSR584TCR | before | 92.1 % | 36.8, 40.1 % |
| | `max_low_quality=100` | 94.8 % | 39.1, 42.7 % |

- **The places won without the filter look real:** near the motif of HNRNPK lie 49 and 45 % of them, of the others 47 and 44 %, of the input 20 %. For TARDBP it is 14 and 15 % against 17 and 18 %, input 5 %.
- **So `auto` no longer filters by base quality in eCLIP.** It matters for libraries of 2015, which lost 16 to 18 % of their reads; those of 2016 lost about 1 %, those of 2022 0.1 %.
- **Both together add up** and bring a library of 2015 to the level of later ones, 96 to 98 %. The price: we have more places that ENCODE lacks, 14.4 % of ours instead of 11.6 %. By the motif they are as good as the others.
- **Not tested:** later libraries without the filter.

## `ends`: ENCODE leaves the sample barcode in some eCLIP reads

2026-12-30, scripts as in commit `505e89c`; compared with ENCODE's BAM files on chromosome 1 (the runner, [log with all numbers](RUN_LOG.md#eclip-krongenome-rest)).

- **26 more eCLIP experiments of the 243:** in 24 of them we have 94 to 99 % of ENCODE's crosslinked places. The two with fewer are DDX43 (ENCSR008MQM, 86 to 95 %) and ELAVL1 (ENCSR090LNQ, 92 to 96 %).
- **Most of the missing places are ENCODE's mistake.** Between the RNA and the adapter these single reads carry a barcode of the sample. We cut it off, ENCODE did not. So pieces of RNA that are too short to be placed were aligned together with the barcode.

| Experiment | ENCODE's reads that still end with the barcode, at places we lack | At places both have |
|---|---|---|
| DDX43, ENCSR008MQM | 80 % | 39 % |
| ELAVL1, ENCSR090LNQ | 68 % | 42 % |
| FXR1, ENCSR248TXP | 73 % | 58 % |
| GARS, ENCSR448GXJ | 63 % | 34 % |

- In DDX43, 68 % of the reads at the places we lack have fewer than 18 bases without the barcode; at the shared places it is 0.2 %.
- **Not known:** where the remaining reads come from. The table holds one replicate of each experiment. The correlation of single strands is low in some experiments (0.06 at the lowest) although 98 % of the places agree; the cause was not looked for here.

## `ends`: the strand check of eCLIP

2026-12-31. `check_run.py` said "do not use" for NSUN2 in K562, ENCSR081JYH, because only 80 and 77 % of its crosslinks in genes lie on the strand of the gene. That was wrong, as the runner found ([log](RUN_LOG.md#eclip-krongenome-rest)): the protein binds transfer RNA, and one very strong place lies opposite another gene.

`gene_strand` now counts each base once, however many crosslinks begin there. The old and the new way on finished runs, human annotation of Ensembl 116, replicates 1 and 2:

| Experiment | Each crosslink counted, before | Each base counted once, now | The same with the strands swapped on purpose |
|---|---|---|---|
| NSUN2, K562, ENCSR081JYH | 80 %, 77 % | 96 %, 93 % | 18 %, 22 % |
| SRSF9, K562, ENCSR381VNR | 92 %, 88 % | 94 %, 92 % | 24 %, 26 % |
| APEX1, K562, ENCSR256NCI | 90 %, 95 % | 96 %, 97 % | 21 %, 19 % |
| DKC1, HepG2, ENCSR301TFY | 99 %, 99 % | 97 %, 98 % | 18 %, 17 % |
| AQR, HepG2, ENCSR018WPY | 99 %, 99 % | 98 %, 98 % | 18 %, 17 % |
| SF3B1, K562, ENCSR133QEA | 98 %, 97 % | 97 %, 97 % | 17 %, 18 % |

- The limit stays at 80 %. A run that counts the wrong read would still be found: it would have about 20 %.
- **Proteins that work in the mitochondria pass too** (2027-01-01, job 7065390, `in_genes()` of `70cf8b9` on the finished runs). The runner proposed to leave out the mitochondrial genome, since the old way rejected GRSF1 although it is good. It changes the new number by one point at most, because that genome has few bases, so the check stays as it is:

| Experiment | Crosslinks on the mitochondrial genome | Each crosslink counted, before | Each base counted once, now | Now, without the mitochondrial genome |
|---|---|---|---|---|
| GRSF1, HepG2, ENCSR668MJX | 57 %, 59 % | 57 %, 58 % | 97 %, 97 % | 98 %, 98 % |
| FASTKD2, K562, ENCSR887FHF | 38 %, 21 % | 85 %, 89 % | 97 %, 96 % | 97 %, 97 % |
| HLTF, K562, ENCSR589YHM | 7 %, 7 % | 94 %, 94 % | 96 %, 97 % | 96 %, 97 % |
| control ENCSR502NKG | 4 % | 79 % | 85 % | 85 % |

- The control ENCSR502NKG was "do not use" by the old way and passes now, with the lowest share we have seen. The reason was not looked for.
- **Not tested:** the other experiments. Runs made before this change keep the old number in `quality.tsv`, and `check_run.py` still judges them by it.

## Mistakes found in ENCODE's data, counted

2026-12-31. We ran 880 human experiments of ENCODE from the raw reads: RNA-seq, PRO-cap, RAMPAGE, CAGE, eCLIP and a few of DNase-seq, ATAC-seq and ChIP-seq. This list was collected afterwards from this file and the [run log](RUN_LOG.md); nobody kept one from the start.
**Confirmed** means that a second source shows it too: ENCODE's own processed files or records, or a second assay of the same sample. ENCODE itself has confirmed none, and we have not reported them yet. **Suspected** means that only our one run shows it, or that another explanation is open.

| Mistake | Confirmed | Suspected | Does a new run from the raw reads repair it? |
|---|---|---|---|
| Reads of another tissue in one of the files | 1 | 0 | yes, without that file |
| Most reads lost in ENCODE's processing | 3 | 0 | yes |
| Barcode of the sample left on the reads, so that some are placed wrongly | 5 | 0 | yes |
| The sample is another tissue or cell than its name | 5 | 5 | no, only a new name or leaving it out |
| Sex of the reads does not fit the donor | 13 | 6 | no, only a corrected record |
| A second tissue mixed into a sample | 0 | 15 | no |
| **Experiments, each counted once** | **27** | **26** | **9 of the 27** |

- **Reads of another tissue:** ENCSR794VAJ.
- **Most reads lost:** CAGE ENCSR000CKC, ENCSR000CKY and ENCSR000CKZ. ENCODE placed 11 to 29 % of the reads of six libraries, we 79 to 86 %. ENCODE's own numbers say so; the reason is not known.
- **Barcode left:** eCLIP ENCSR008MQM, ENCSR090LNQ, ENCSR248TXP, ENCSR448GXJ and ENCSR521GON, seen in ENCODE's BAM files, one replicate of each. Only experiments that lacked many of ENCODE's places were looked at, so there can be more.
- **Only a part of the reads published** (found on 2027-01-01, not in the table): eCLIP of STAU2 in HepG2, ENCSR979EWD. We have 59 to 61 % of ENCODE's crosslinked places. Of ENCODE's reads at the places we lack, 2 and 3 % are in its FASTQ files, at the shared places 87 and 91 %
  (chromosome 1, one read in ten; [how measured](RUN_LOG.md)). A run from the raw reads cannot repair it; it is usable, with that smaller depth.
- **Another tissue or cell, confirmed:** ENCSR964OON, ENCSR000AFK and ENCSR000AGY (one sample), ENCSR897KTO and ENCSR376IXU (one pair of samples). **Suspected:** ENCSR000AAT, ENCSR000AAH, ENCSR233IJT, ENCSR516KII and ENCSR813CRU; cells can also change in culture.
- **Sex, confirmed:** ENCSR000CKK, ENCSR000CKF, ENCSR000CKQ, ENCSR000CUF, ENCSR000CUJ, ENCSR000CUM, ENCSR419VNG, ENCSR469ZUS, ENCSR362HMX, ENCSR878EUT, ENCSR000AEY, ENCSR000AFD and ENCSR384HWB. **Suspected:** ENCSR000CPM, ENCSR000CUL, ENCSR179FHG, ENCSR347PQY, ENCSR407CCJ and ENCSR673CJC. Several experiments share a sample, so there are fewer wrong samples than experiments.
- **Second tissue, suspected from its genes:** RAMPAGE ENCSR000AGJ, ENCSR000AGK, ENCSR000AGM, ENCSR000AGO, ENCSR000AGT, ENCSR000AGU, ENCSR000AGX and ENCSR655HUL; RNA-seq ENCSR000AEV, ENCSR000AFA, ENCSR000AFF, ENCSR000AFG, ENCSR000AFN, ENCSR495HDM and ENCSR686JJB. A neighbouring tissue cut out together with the sample would look the same.
- **Not counted:** poor libraries, with few molecules, weak signal or replicates that differ. They are no mistakes.
- **Not the same check for all 880:** the sex was compared in the assays that show active genes, not in eCLIP, and the tissue only where we know its genes. So these are lowest numbers and no rate for ENCODE.

## ENCODE names the wrong sex for some donors

2026-12-27, 377 human libraries of CAGE, RAMPAGE, PRO-cap and RNA-seq from our runs. `scripts/check_run.py` now compares RPS4Y1 (chromosome Y) and XIST (cells with two X) with the sex of ENCODE's donor.
For the CAGE cells the last columns are a test that does not depend on us: ENCODE's own total RNA-seq of the same cells, by another laboratory, in TPM.

| Library | Cells | Donor by ENCODE | RPS4Y1, XIST in ours, per million | RPS4Y1, XIST in ENCODE's RNA-seq | The reads say |
|---|---|---|---|---|---|
| ENCSR000CKK, 1 | osteoblast, ENCBS464ENC | female, 56 | 1,045 and 0.02 | 5.93 and 0.00 | male |
| ENCSR000CKK, 2 | osteoblast, ENCBS463ENC | male, 62 | 0.15 and 16 | 0.00 and 3.99 | female |
| ENCSR000CKF, 1 | aortic fibroblast, ENCBS487ENC | female, 24 | 1,403 and 0.13 | 19.44 and 0.22 | male |
| ENCSR000CKF, 2 | aortic fibroblast, ENCBS486ENC | male, 47 | 0.06 and 15 | 0.02 and 11.76 | female |
| ENCSR000CKQ, 2 | preadipocyte, ENCBS473ENC | male, 65 | 4.9 and 18 | 0.00 and 1.95 | female |
| ENCSR419VNG, 1 | pericardium fibroblast, ENCBS824CUM | female, 20 weeks | 669 and 0 | not looked up | male |
| ENCSR469ZUS, 1 | glomerular endothelium, ENCBS574ALN | male, 22 weeks | 0.03 and 54 | not looked up | female |

- **An eighth, found by the script in a new run** (RNA-seq ENCSR000CPM, lung fibroblasts, `rna`, 2026-12-27): ENCODE names one man of 45 years, ENCDO269AAA, for both replicates. Replicate 1 (ENCBS612ENC) has XIST at 57 TPM and RPS4Y1 at 0.07, replicate 2 (ENCBS613ENC) 0.04 and 979.
  So at least two people stand behind this donor. It is named in 22 experiments, most of them ChIP-seq; which of the two their cells came from was not looked into.
- **Probably two exchanged pairs of replicates in ENCODE's RNA-seq** (`rna`, 2026-12-28; runs in [RUN_LOG.md](RUN_LOG.md)): frontal cortex ENCSR000AEY and occipital lobe ENCSR000AFD. In both, ENCODE names a woman for replicate 1 and a man for replicate 2, and the reads say the opposite:
  ENCSR000AEY has RPS4Y1 8.0 and XIST 0.0 TPM in replicate 1, 0.0 and 8.7 in replicate 2; ENCSR000AFD has 20.6 and 0.1, then 0.0 and 27.2. ENCODE's own tables show the same. The RAMPAGE libraries of the same RNA samples, ENCSR000AGM and ENCSR000AGR, fit the named donors,
  so the RNA-seq libraries were probably exchanged, not the donors. Joined tracks are not affected. Whoever pairs this RNA-seq with RAMPAGE by replicate has to exchange 1 and 2.
- **Two of them confirmed by a second assay of the same sample** (`rna`, 2026-12-30): ENCODE's RNA-seq ENCSR878EUT uses the glomerular endothelium ENCBS574ALN of the RAMPAGE library ENCSR469ZUS, and ENCSR362HMX the pericardium fibroblasts ENCBS824CUM of ENCSR419VNG.
  The RNA-seq says the same as RAMPAGE: ENCBS574ALN, named male, is female (XIST 12.5 TPM, RPS4Y1 0.0), and ENCBS824CUM, named female, is male. So the record of the sample is wrong, not one library.
- **Five more in PRO-cap, all named as women's and all with male reads** (`ends` at `57c1536` and `6a19280`, 2026-12-30). The runner saw the aorta and the cerebellum; the new rule below found the other three.

  | PRO-cap | Sample | Donor by ENCODE | RPS4Y1, DDX3Y, UTY, KDM5D, USP9Y, EIF1AY per million | XIST |
  |---|---|---|---|---|
  | ENCSR384HWB | ascending aorta, ENCBS774BZL | ENCDO793LXB, 53 | 1.5, 33, 67, 5, 17, 7 | 0.1 |
  | ENCSR179FHG | sigmoid colon, ENCBS877ZRX | ENCDO793LXB, 53 | 2.1, 31, 70, 7, 13, 7 | 0.2 |
  | ENCSR347PQY | upper lobe of the left lung, ENCBS821TCB | ENCDO793LXB, 53 | 1.6, 40, 78, 4, 5, 25 | 0.2 |
  | ENCSR407CCJ | cerebellum, ENCBS708XJP | ENCDO280XSA, 51 | 3.7, 27, 34, 14, 9, 5 | 0.3 |
  | ENCSR673CJC | metastasis of a lung tumour in the adrenal gland, ENCBS432AFP | ENCDO505BSB, 54 | 3.7, 10, 47, 7, 11, 14 | 0.1 |

  The donor ENCDO793LXB is a woman: her other PRO-cap and RAMPAGE libraries that we ran are female, among them the RAMPAGE of her sigmoid colon (ENCSR321NPB) and of the same lobe of the lung (ENCSR790PBX); only her peritoneum (PRO-cap ENCSR624CVP) may hold a little of a man (UTY 2.9, XIST 18). Female, too, is ENCODE's RNA-seq of her aorta (ENCSR719PXC). So three PRO-cap samples are of another person, or of several.
  Of the other two donors ENCODE has nothing else to compare with. Whose samples they are is not known.
- **The rule for the sex now looks at six genes of chromosome Y** and not at RPS4Y1 alone, which is weak in PRO-cap: its median in samples named male is 2 per million there, 186 in RAMPAGE and 277 in CAGE; DDX3Y has 14 and UTY 31 in PRO-cap. On 938 human libraries (103 CAGE, 219 RAMPAGE, 241 PRO-cap, 375 RNA-seq) it says all that the old rule said, 18 libraries, and these five.
- **The tracks are right, the donors are not.** So the verdict stays, with a note not to trust sex, age and donor. In the osteoblasts and aortic fibroblasts the two donors look exchanged; that is a guess, as sex alone does not name a donor.
- **The same cells are in ENCODE's RNA-seq** ENCSR000CUF, ENCSR000CUJ and ENCSR000CUM, and in the small RNA-seq ENCSR000CUW, ENCSR000CUV and ENCSR000CVJ.
- **Fibroblasts of the placenta, ENCSR000CKP replicate 1,** named male, are probably mostly cells of the mother: 72 and 16 per million, in ENCODE's RNA-seq 0.57 and 2.05 TPM. The script says nothing about such mixtures.
- **No false alarm** in the male tumour lines without a Y chromosome (PC-3, Caco-2, Calu3). A library where neither gene is seen is not judged.
- **Not a swap: the melanocytes ENCSR000CKY and ENCSR000CKZ.** Each library is most like one of the other experiment (rank correlation 0.95 and 0.91, with its own replicate 0.88 and 0.86). But the sexes fit in all four, and the like ones were made together: two in the pool CThi10102, two with neighbouring numbers. So the difference between the replicates is probably one of batches.

## `check_run.py`: verdicts for experiments of ENCODE

2026-12-27, on 41 finished runs of `ends` and `rna` with 238 experiments: CAGE, RAMPAGE, PRO-cap, eCLIP and three of RNA-seq. `scripts/check_run.py RUN_DIR`, about a minute for ten libraries on 4 cores.
For 233 of them we had a verdict made by hand before, from the same tables and from single comparisons.

| Verdict | Experiments |
|---|---|
| use | 173 |
| with care | 55 |
| only one of the replicates | 7 |
| do not use | 3 |

- **Replicates of eCLIP** (added 2026-12-27; the runner's idea) are now compared by their strong sites: windows of 100 bases with 10 or more counts per million, and the share of them with at least a quarter of that level in the other replicate, whole genome.
  In 15 experiments it is 0.82 to 1.00, between libraries of different proteins 0.79 at most. The same protein in two cell lines (HNRNPK, ENCSR268ETU and ENCSR953ZOA) also comes out high. With half the level instead of a quarter, HNRNPL (ENCSR724RDN) had only 0.48, because its replicate 1 is more concentrated, and other proteins up to 0.62.
  The limit is 0.8, from these same data, so it is not tested yet. The rank correlation used before gave HNRNPL 0.17 and says little here.
  **A strong window needs at least 10 crosslinks since 2026-12-31** (the runner's finding). In a small library 10 per million are only two, and whether two are seen again is chance. Measured on all 141 finished eCLIP experiments with two replicates:

| | Before | With at least 10 crosslinks |
|---|---|---|
| Replicates under the limit of 0.8 | 7 of 141 | 4 of 141 |
| SLBP, ENCSR483NOP | 0.25 | 0.91 |
| SERBP1, ENCSR121GQH | 0.66 | 0.97 |
| ZC3H8, ENCSR181NRW | 0.69 | 0.88 |
| SF3B1, ENCSR133QEA, 94 % copies | 0.19 | 0.36 |
| Pairs of different experiments that reach 0.8 | 10 of 987 | 10 of 987 |

  FXR2 (ENCSR224QWC, 0.78), RPS10 (ENCSR937RSF, 0.78) and DKC1 (ENCSR301TFY, 0.79) stay just under the limit; there the number of reads is not the reason.
  At 20 crosslinks SF3B1 would pass too, with only 336 strong windows, so we took 10; it was chosen on 12 of these experiments.
  One of the 10 pairs is the same protein twice (FMR1); the others were not looked at. So a value above 0.8 does not prove that two libraries are of the same protein.
- **The brain ENCSR274JRR with its larger library only** (`rna`, 2026-12-27): 97.7 % of the expressed genes within a factor of 2 of ENCODE, with both libraries 86.9 %. Verdict: use.
- **Tumours have genes of the organ they come from.** The script refused PRO-cap of a colon carcinoma in the brain (ENCSR074XYR) for genes of the intestine at 8 % of their level there; the runner saw that it was wrong. Now organs in the name of a tumour are its own, and others give "with care" at most.
- **RNA-seq that is mostly DNA** (added 2026-12-27): umbilical cord ENCSR000AFM, replicate 2, with 42 % of the reads in genes on the wrong strand and 26 % between genes. The other 25 libraries have 6 and 5 % at most.
- **Two unlike libraries in one replicate** (added 2026-12-27): brain RNA-seq ENCSR274JRR joins two whose tables at ENCODE have only 35 % of the expressed genes within a factor of 2 ([run log](RUN_LOG.md#rna-krongenome)). The script now says "with care" where a replicate of RNA-seq joins several libraries and ENCODE warns of low concordance.
- **The same verdict as by hand in 205 of 233.** This is no independent test: most limits were found in these results, and some were changed after a first try, which agreed in 195.
- **Found again:** genes of the stomach in one replicate of cerebellum, frontal cortex and temporal lobe, genes of the testis in a prostate (ENCSR655HUL), genes of muscle in a thyroid and a kidney, and CAGE without any signal at starts (ENCSR000CIY).
- **Reads that fit nowhere, added on 2026-12-29 after the runner found them by hand:** in the astrocytes ENCSR233IJT 47 and 68 % of the trimmed reads fit nowhere in the human genome and are probably of bacteria ([run log](RUN_LOG.md#rna-krongenome)). The script said "with care" for other reasons and did not name this. The highest share in 150 other RNA-seq experiments of ENCODE is 30 % (ENCSR255NYQ, replicate 1), the middle one 3 %; the limit is 40 %. It was set after looking.
  **Not checked:** whether cells called astrocytes are astrocytes. These have almost no GFAP, S100B or AQP4 and much COL1A1, but we have no cultured astrocytes that are surely right to test such a rule with.
- **Badly broken RNA, added on 2026-12-30** after the runner found the ascending aorta ENCSR719PXC to be a poor library that the script called "use". Of 319 libraries of RNA-seq, 4 have a transcript integrity below 55:

| Library | Transcript integrity | Genes within a factor of 2 of ENCODE |
|---|---|---|
| Ascending aorta ENCSR719PXC | 50 | 85.9 %, the lowest of all |
| Umbilical cord ENCSR000AFM, replicate 1 | 51 | 89.2 % |
| Fibroblasts of the aorta's outer layer ENCSR000CUJ, replicate 1 | 49 | 89.9 % |
| Muscle cells of the coronary artery ENCSR000AAG, replicate 1 | 55 | 91.5 % |

  Over all libraries the two numbers go together (rank correlation 0.62). The limit was set after looking at these libraries. It finds broken RNA, not every poor library: the tongue ENCSR000AFL, replicate 1, agrees in only 87.2 % and has 63. A high share of copies was tried too and does not separate them.
- **Found in RNA-seq, in a run that had no part in finding the limits** (2026-12-28, `rna` at `a279c26`, `scripts/check_run.py`): the fat ENCSR686JJB also holds stomach. All 8 stomach genes are there, at 23 % of their level in the stomach; GKN1 has 1,578 TPM,
  in a heart and a spleen 0.3 or less. ENCODE's own table shows the same (GKN1 1,435), without a warning, so the stomach is in the reads. The genes of fat are strong too. Verdict: do not use it as fat. Details are in the [run log](RUN_LOG.md#rna-krongenome).
- **Not taken for a mixture:** subcutaneous fat (ENCSR419MZM), which has pancreas genes at 0.2 % of their level in the pancreas. A pancreas was sequenced in the same lane, so these are probably reads given to the wrong library.
- **New, then confirmed gene by gene:** urinary bladder (ENCSR000AGJ) holds muscle of a fetus. The gene MYH3 has 1,578 ends per million in replicate 2 and 424 in replicate 1, against 11,508 in fetal muscle and 6 in an adult one; the script named only replicate 2.
  Replicate 1 of fetal skeletal muscle (ENCSR000AGT) has eight of eight genes of the placenta, such as CSH1 with 289; replicate 2 has none. This may be why the two agree badly. Whether the tissue was cut with its neighbour or the RNA was mixed later cannot be seen here.
- **Milder than by hand in 9:** four weak CAGE libraries for which ENCODE has a better one, a file whose reads were cut before the upload, a RAMPAGE library made mostly of copies (ENCSR507GYW), one poor replicate, reads without a linker in a part of a library, and one pair that agrees at 0.59 on other windows.
- **Stricter in 19,** mostly tissues where under 40 % of the ends lie near known starts or over 30 % of the reads are ribosomal RNA, and CAGE replicates that agree at 0.39 to 0.60. By hand these numbers had not led to a remark.
- **Limits of the look for other organs:** 15 organs, only those with genes of their own, human only. The levels come from one to four RAMPAGE experiments for each organ, none for placenta. In cultured cells such genes can be their own, so the verdict there is at most "with care".
- **Not tested:** runs that had no part in finding the limits, and RNA-seq beyond three experiments. eCLIP has no limit for the agreement of replicates.

**`chromatin`:** the same day on 49 finished runs of DNase-seq, ATAC-seq and ChIP-seq, 25 seconds for all of them. For 45 experiments we had a verdict made by hand.

- **The same verdict in 42 of 45,** again no independent test, since the limits were set on these samples. In a 43rd, ENCSR000ARO, both say to take only peaks found in both replicates.
- **What separates the deep but weakly enriched DNase-seq samples from the good ones:** more than 200,000 peaks, and under a quarter of them with a q-value of 20 or more. This names the eleven that we had found by hand and no other one. For them the check says how many peaks to take.
- **Milder than by hand in two:** ENCSR000EJB and ENCSR000EJR (DNase-seq), of which we use only the strong peaks.
- **The agreement of replicates hardly tells good from very good:** of the 20,000 strongest peaks, 96 to 100 % are in the other replicate in all pairs where both have peaks, except ENCSR000ARO with 56 %. A lower limit of 80 % finds failures only.
- **Not looked at:** ENCODE's own peaks, mixtures of organs, and marks with very broad regions.

**Genes of the named organ that are missing** (2026-12-29). Where ENCODE names a whole organ of which we have marker genes, the script says "do not use" if at most one of these genes is there.
Over 105 finished RAMPAGE and RNA-seq runs this changes two verdicts, both of a "thyroid gland" without thyroid, ENCSR000AGY and ENCSR000AFK. In 28 other RAMPAGE libraries named as such an organ, five or more of the genes are there.
The first version also asked this of parts of organs. It was wrong there: "sigmoid colon", "gastroesophageal sphincter" and "esophagus muscularis mucosa" can be the muscle of the wall alone. So parts of organs are not checked, nor is the testis, whose genes in our table come with puberty, nor organs without genes in the table, such as the uterus.

**Heart muscle cells that are none** (2026-12-29). The script sees this since the same day, see below.

- **RNA-seq of "regular cardiac myocyte", ENCSR000AAH** (cells from PromoCell): TNNT2, TNNI3, MYH6, MYH7 and RYR2 are under 0.03 TPM in both replicates, COL1A2 is at 411 and 292 TPM. Do not use it as heart muscle.
- **"Cardiac muscle cell" from the company ScienCell** (DNase-seq ENCSR000ENJ, H3K4me3 ENCSR000DTK, CTCF ENCSR000DTI and others) is probably no heart muscle either. We compared the strongest DNase-seq peak of ENCODE within 1,000 bases of the start of a gene. The values are signal values of ENCODE's peak files; compare them within a column only:

| Gene | ScienCell, ENCSR000ENJ | cardiac fibroblast, ENCSR000ENH | cardiac muscle cell, ENCSR842KCP |
|---|---|---|---|
| NKX2-5 (heart muscle) | 39 | 282 | 1,482 |
| MYH6 (heart muscle) | none | none | 1,455 |
| TNNI3 (heart muscle) | 133 | 170 | 657 |
| COL1A2 (connective tissue) | 4,536 | 4,340 | 220 |
| COL3A1 (connective tissue) | 1,964 | 2,334 | 54 |
| GAPDH (all cells) | 3,073 | 3,699 | 1,540 |

  In H3K4me3 the same cells have no peak at NKX2-5 and TNNI3, and the left ventricle ENCSR359HLC has strong ones. We did not look at the CTCF data themselves, which cannot show the type of a cell well.
- **Good:** the "cardiac muscle cell" of RAMPAGE, ENCSR613JNT, has 8,856 and 6,227 ends per million at TNNT2, and 21 and 13 at COL1A2.
- **Not checked:** why the genes of muscle are missing. Such cells may lose them in culture.

**Genes of the named kind of cell** (2026-12-29). For eleven kinds of cells, `scripts/cell_markers.tsv` holds five to eight genes each. The script says "do not use" if at most a quarter of the genes
of the named kind are there (5 TPM, or 5 ends per million), and "with care" if at least three quarters of the genes of heart muscle, endothelial, B, liver or pigment cells are there (10) and the name does not say so.
In our finished RNA-seq and RAMPAGE runs, 60 experiments are of primary cells or of cells differentiated in culture, and for 38 of them we have genes of the named kind. Four get a new verdict. We looked at all four by hand:

- **"Epithelial cell of umbilical artery" ENCSR000AAT** (RNA-seq) are endothelial cells: PECAM1, CDH5, VWF and TIE1 at 16 to 156 TPM, EPCAM and CDH1 at 0.1 or less, in ENCODE's tables too. The record of ENCODE itself links to the supplier's page of the endothelial cells. The data are good under the right name.
- **"Epithelial cell of alveolus of lung" ENCSR376IXU** (RAMPAGE, cells of ScienCell): none and two of eight epithelial genes, and COL1A1 at 6,333 and 5,583 ends per million, as in fibroblasts. The RNA-seq ENCSR897KTO is of the same two samples, ENCBS542LAX and ENCBS916BSF, and says the same (2026-12-30):
  COL1A1 2,098 and 2,834, COL3A1 2,255 and 1,677 TPM among the protein coding genes, SFTPC 0.0 in both, EPCAM 0.7 and 3.3. TBX5, TBX4 and FOXF1 are on (88, 62 and 87 in replicate 1; 11, 2 and 48 in replicate 2), so these are fibroblasts of the lung.
  The script says "do not use" for the RNA-seq; by hand it is "with care" under the right name, each replicate alone: 66 % of the expressed genes are within a factor of 2 between them (counted as in the run log), and replicate 2 has more KRT7, KRT19 and genes of inflammation (CXCL8, IL1B).
- **"Natural killer cell" ENCSR357XTU** (RNA-seq): the genes of natural killer cells are there, and those of B cells too: MS4A1 297 TPM, CD79A 132, CD19 36. That is 9 to 22 % of their level in the B cells ENCSR000CTV; ENCODE's table has the same genes. Probably about a tenth to a fifth of the RNA is of B cells.
- **"Regular cardiac myocyte" ENCSR000AAH,** as above.

The limits and the epithelial genes were chosen on these same samples, so this is no independent test. With "fewer than half" two good epithelial samples got a false alarm, at three of eight genes. **Smooth muscle cells are not checked:** in culture their genes are hardly
different from those of fibroblasts. Cell lines and tissues are not checked for kinds of cells, nor are T cells, bone and cartilage as mixtures.

**Small RNA genes hid the others** (corrected on 2026-12-29). In total RNA a few genes of small RNA (RN7SL1, RN7SL2, RN7SK, RMRP, RPPH1) can hold most of a library. In the embryonic temporal lobe ENCSR000AFJ, replicate 1, they have 72 % of the counted reads,
and all protein-coding genes together have 1 % of all TPM. So every other gene looked weak, and genes fell under the limits. For RNA-seq the script now measures levels among the protein-coding genes only, and says when small RNA genes have 25 % of the counted reads or more (26 of 101 experiments).

Nine of the 101 finished RNA-seq experiments get another verdict:

- **"With care" becomes "use" in six:** their replicates agree with 0.90 to 0.95, not 0.86 to 0.89: ENCSR000AAB, ENCSR000AAD, ENCSR000AAL, ENCSR000AAP, ENCSR000AFJ and ENCSR314LXG (Karpas-422). Their low agreement came mostly from different shares of small RNA.
- **"With care" becomes "only replicate 1" in three:** replicate 2 holds muscle, at 6 to 7 % of the level in muscle: metanephros ENCSR000AFA and skin ENCSR000AFG, known from RAMPAGE, and urinary bladder ENCSR000AEV, which is new.
- **For whoever uses the tracks:** these libraries have the depth of their name only on paper. Scale them by the reads outside the small RNA genes, not by the library size.
- **Checked again on all runs by the runner** (`512dd5b`): a tenth verdict changes, the tracheal epithelial cells ENCSR000AAR, from "with care" to "use". One new hint was false: the umbilical cord ENCSR000AFM, replicate 2, "probably holds brain". It is mostly DNA, which gives every gene a few reads. Such a library is no longer searched for other organs or cells.
- **Not found by the script:** the smooth muscle cells made from H9, ENCSR052FJA, also hold epithelium in both replicates (KRT14 131 and 93 TPM, KRT5 93 and 68, EPCAM 11 and 11 among the protein-coding genes). The runner saw it. The genes of smooth muscle are there too (ACTA2 929 and 940).

**The filter for low base quality in `rna` stays at 40 %** (2026-12-29). Two experiments were made with it and with all reads (`--set max_low_quality=100`; [run log](RUN_LOG.md)). Without it the tongue ENCSR000AFL comes 2 to 3 points nearer to ENCODE's table and the fibroblasts AG04450 ENCSR000COO do not.
But ENCODE does not filter either, so that shows likeness of method, not truth. The agreement of our own replicates, which does not depend on ENCODE, gets no better: 0.981 and 0.979 in AG04450, where the genes within a factor of 1.25 fall from 54.5 to 51.6 %.
The tongue decides little: small RNA genes have 58 % of the counted reads of its replicate 1. Without the filter, genes of ribosomal proteins and histones are higher; which of the two levels is right is not known.

## `ends`: results on eCLIP of RBFOX2

The example of the [eCLIP paper](https://doi.org/10.1038/nmeth.3810), 2026-12-25, human reference from Ensembl 116, scripts as in commit `b91d488`. The run took 27 minutes on 8 cores, with 52 GB of memory.

- **ENCSR987FTF**, replicate 1 (ENCFF172GUS, ENCFF647KDW): RBFOX2 in HepG2 cells.
- **ENCSR799EKA** (ENCFF264UQQ, ENCFF648TWD): its size-matched input, by the entry of ENCODE.

Sheet: `assay` eclip and eclip_input, `control`, and `umi` name, because ENCODE has moved the random barcode to the names of the reads.

| Library | Pairs sequenced | After trimming | With a random barcode | One place | 2 to 20 places | Copies left out | Crosslinks counted | Of these with one place | On the strand of the gene | Ribosomal |
|---|---|---|---|---|---|---|---|---|---|---|
| RBFOX2 | 10,038,858 | 9,727,657 | all | 57.2 % | 23.3 % | 22.3 % | 6,082,092 | 4,406,505 | 97.3 % | 1.0 % |
| Input | 15,882,317 | 15,278,342 | all | 30.3 % | 56.8 % | 19.4 % | 10,732,082 | 4,293,751 | 97.3 % | 3.7 % |

**Is it the right base? The motif says so.** RBFOX2 binds GCAUG, and the paper found that reverse transcription stops at its two Gs. On chromosome 1, each base with a crosslink counted once:

| Crosslinks with one place | Bases | Motif within 10 bases | On the first G | One base before | One base after | On the second G |
|---|---|---|---|---|---|---|
| RBFOX2 | 244,317 | 7.3 % | 1.31 % | 0.37 % | 0.30 % | 0.94 % |
| Input | 250,884 | 2.4 % | 0.04 % | 0.08 % | 0.13 % | 0.10 % |
| RBFOX2, 3 reads or more | 7,041 | 20.9 % | 7.40 % | 0.74 % | 0.67 % | 4.16 % |
| Input, 3 reads or more | 2,756 | 3.4 % | 0.07 % | 0.11 % | 0.11 % | 0.15 % |

So the crosslinks are 30 times more often on the first G than those of the input, and a count that is one base off would show at once. A shuffled motif, GTACG, is as rare beside both (0.32 and 0.24 %).

**Compared with ENCODE's alignments** of the same reads, from which ENCODE has removed the copies (ENCFF239CML, ENCFF515BTB): the base before each read 2, on chromosome 1.

| Library | Strand | Our crosslinks | ENCODE's | ENCODE's that we have at the same base | Same count, of all bases | Correlation per base | After a move by one base |
|---|---|---|---|---|---|---|---|
| RBFOX2 | plus | 151,979 | 147,089 | 96.0 % | 88.1 % | 0.965 | 0.35 and 0.34 |
| RBFOX2 | minus | 140,654 | 135,440 | 96.1 % | 88.0 % | 0.884 | -0.22 and -0.22 |
| Input | plus | 160,714 | 127,655 | 98.8 % | 90.2 % | **0.366** | 0.35 and 0.14 |
| Input | minus | 148,584 | 133,446 | 98.8 % | 90.5 % | **0.702** | 0.24 and 0.24 |

**Compared with ENCODE's signal files** (ENCFF240NTF, ENCFF752HWB, ENCFF139QQP, ENCFF582MIQ). They hold the coverage by the whole read 2, not crosslinks, so we made the same from our reads: correlation 0.991 and 0.979 for RBFOX2, 0.512 and 0.704 for the
input. Coverage changes little from base to base, so this does not test the exact base (0.991 after a move by one).

- **Why the input correlates badly:** we have nearly all crosslinks of ENCODE and 11 to 26 % more. The surplus lies in a few places with thousands of reads, mostly genes of small RNAs such as SNORA73A and SNORA73B. ENCODE removes most of these
  reads beforehand, because they fit its library of repeats. Without the five windows of 500 bases with the largest surplus, chosen after looking, the correlation is 0.989 and 0.977. **Who trains on the tracks should limit very high counts
  or mask the genes of small RNAs.**
- **An error found here:** at first a third of the input's reads were lost, because read 1 kept the random barcode in short fragments. `pair_ends.py` cuts it now; the simulated input has such reads since then.
- **Not independent:** the reads are the same as ENCODE's. Only the motif tests the exact base without ENCODE.
- **Not measured:** the second replicate, other proteins and chromosomes, single-end eCLIP, the tracks with several places, and the table of ratios.

To repeat it: `bigtools bigwigtobedgraph --chrom 1` for our tracks, `samtools faidx ref.fa 1 > 1.fa`, then

```bash
scripts/compare_ends.py ours.txt theirs.txt
scripts/motif_at_crosslinks.py 1.fa ip.plus.txt ip.minus.txt input.plus.txt input.minus.txt --motif GCATG
```

with `theirs.txt` as bedGraph lines of the base before the first base of each read 2 of ENCODE's BAM file.

## The mitochondrial mask of the mouse

2026-12-29. Two questions: does the reference mitochondrion of the mouse (NC_005089.1, the same record as AY172335.1, C57BL/6J) have errors, and where can the length of a repeat not be read? **Not tested:** the `dna` pipeline itself on a mouse.

- **No sign of errors.** We aligned 150 other complete mouse mitochondria from ENA. At no position do 80 % or more of them have another base. The cat's reference, in contrast, has dozens of such places.
- **Repeats of one base, in raw reads.** The first 1.0 to 2.4 million reads of one run each from five studies, mice given as C57BL/6J. Counted are reads with 14 fitting bases on both sides:

| Run, tissue | Eleven A at 5172-5182: reads | Other length | Eight A at 9821-9828: reads | Most common length | Reads with it |
|---|---|---|---|---|---|
| SRR10338063, liver | 64 | 4.7 % | 84 | 8 | 100 % |
| SRR32914375, liver | 16 | 50 % | 49 | 9 | 96 % |
| SRR32111965, forebrain | 41 | 2.4 % | 59 | 8 | 100 % |
| SRR33811100, brain | 32 | 47 % | 81 | 9 | 96 % |
| DRR412405, tail | 5 | 20 % | 2 | 8 | too few |

- **Masked: 5171 to 5182.** Whether the lengths there vary in the mouse or arise while the library is made or read cannot be told from this; either way a call there is not safe. 5171 is included because insertions and deletions are written at the base before the repeat.
- **Not masked: 9821 to 9828.** The two runs with nine A agree in nearly all reads, and among the 150 mitochondria 76 have nine and 35 have ten. It is a real difference between mice. It also shows that a mouse called C57BL/6J may differ from the reference.
- The 13 other repeats (seven A or more, six or more of another base) had another length in at most 2.7 % of the reads.
