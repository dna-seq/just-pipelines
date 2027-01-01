# Run status

Kept by the runner. As of 2027-01-01 12:43 CET, the clock of the scheduler.

## Runs now

| Run | Job | What |
|---|---|---|
| the other 22 genomes of Genom Austria | array 7062767, at most three at once; 18 have finished and can be used, five of them without the translocations with few reads; tasks 19 to 21 run (PGA19, PGA20, PGA3), then only PGA1 is left | R27, `dna` at `e7e896a`, 16 cores each |
| the other 40 weak DNase-seq experiments, in four parts of ten | arrays 7044604 to 7044607; all reads are here; 27 have finished, parts 1 and 2 are complete; the last three of part 4 and all of part 3 wait for cores | R23, `chromatin` at `92477cf`, at most six at once; a run fails only for a fault that can be ours; ENCSR154OUQ, ENCSR760QZM, ENCSR362ZFC, ENCSR278SKG, ENCSR391YAV, ENCSR401ESD, ENCSR437AYW, ENCSR641ZPF, ENCSR783OCW, ENCSR944JCE and ENCSR999TSD: only the strong peaks; ENCSR978QUT: not worth using |
| the other 243 eCLIP experiments: seven of batch 1 again (TARDBP, ENCSR584TCR, has finished), 24 with single reads, 212 with paired reads | downloads 7055427 and 7055674 (the second begins after those of RNA-seq and PRO-cap); then the workers | `ends` at `505e89c`; at the end of the workers' list, but each can start as soon as nothing before it is ready. ENCSR187VEQ and ENCSR953ZOA stay as they are |
| RNA-seq (232 experiments) and PRO-cap (215) of KronGenome's list | downloads 7052803 and 7052804 (40 parts, three at once); runs 7056158 (72 short workers) and 7059058 to 7059063 (18 long ones, the last five run), then 7062383 (24 long ones, six at once), 8 cores each; 7052589, 7052590 and 7056157 have ended | `rna` at `a279c26`, `ends` at `57c1536`, at `fa77410` for 12 PRO-cap experiments and at `6a19280` for the 132 that had not begun on 28 December, 15:25. The workers take one experiment after the other from one list, on every node without a GPU that has room. All 232 RNA-seq and all 215 PRO-cap have finished; the nerve ENCSR794VAJ has run again without the reads of a lung and can be used, and the 83 oldest PRO-cap runs have been counted again, so all 215 have the same version; 215 of the 243 eCLIP have finished: 136 are compared with ENCODE and logged, 79 are being compared (7065121); the last 28 run with six new workers (7065124), about 18 hours of one worker. Nothing of ours goes to the partition `test` until Anton allows it again. All of them agree with ENCODE, seven of them are of no or limited use for reasons in the libraries (ENCSR675RBN, ENCSR353JON, ENCSR000AFM, ENCSR686JJB, ENCSR000AFK, ENCSR000AAH, ENCSR495HDM), so all are on the list since 16:11, without ENCSR796JNK, ENCSR149ZRX and ENCSR756TPG; they start as their reads arrive |

## Done

At commit `9c01ee3`; the details are in [RUN_LOG.md](RUN_LOG.md).

| Run | What | Result |
|---|---|---|
| R20 | reads of all 21 ENCODE experiments and their controls | complete, checksums right |
| R20 | `chromatin` on all five ATAC-seq experiments, ENCSR487QSB, ENCSR628PLS, ENCSR814RGG, ENCSR325NFE and ENCSR410DWV | finished at `bffb1ba`: 95 %, 93 %, 90 %, 96 % and 99 % of ENCODE's default peaks |
| R20 | `ends` on eCLIP of HNRNPA1, U2AF1, HNRNPC and NCBP2, ENCSR154HRN, ENCSR862QCH, ENCSR249ROI and ENCSR484LTQ | finished at `bffb1ba`: 96 to 98 % of the places of ENCODE's crosslinks |
| R20 | `chromatin` on all four ChIP-seq experiments: H3K27ac, H3K4me3 and twice H3K4me1 | finished at `bffb1ba`: 95 to 99 % of our peaks are ENCODE's; we lack its weak ones |
| R20 | `ends` on eCLIP of SRSF1, ENCSR321PWZ, single reads | finished twice at `bffb1ba`, but short fragments are lost: 90 to 92 % of ENCODE's places, 93 to 95 % with a longer adapter; mended in R22 |
| R20 | `rna` on total RNA with pairs, ENCSR701YIC | finished at `bffb1ba`: agrees with ENCODE; the library is stranded, though ENCODE says it is not |
| R20 | `rna` on total RNA with single reads, ENCSR619DQO | finished at `bffb1ba`: the counts agree with ENCODE's; TPM was wrong for short transcripts, again at `8fc10ab`: 96.7 % of the genes within a factor of 2 |
| R20 | `rna` on polyA RNA with pairs, ENCSR527JGN | finished at `bffb1ba`: agrees with ENCODE, rank correlation of the counts 0.995 |
| R20 | barcodes of the four PRO-cap experiments | 6 bases in both reads, all four |
| comparison | why `dna` is behind Google's challenge entry | not our steps and not the version: the released DeepVariant misses as much on Google's own alignment |
| R21 | all seven pipelines and `reference` killed again and again, with the fixes | passed at `f59c57a`; `nanopore` repairs a damaged file at the first repeat since `25e41d2` |
| R22 | `ends` on eCLIP of SRSF1 again, ENCSR321PWZ | finished at `9990624`: 98 % of ENCODE's places, before 90 to 92 % |
| R23 | `chromatin` on weak DNase-seq of Ishikawa cells, ENCSR000EIP, reads with a linker | finished at `d9446d6`: 97 % of ENCODE's strict peaks and 88 % of the larger set; weak enrichment, but worth using |
| R23 | the same on GM18507, ENCSR000EJI, and GM10248, ENCSR000EJB | finished at `d9446d6`: 97 % and 88 % of the strict peaks; of GM10248 use only the strong peaks |
| R23 | the same on HPDE6-E6E7, ENCSR000EJX | finished at `d9446d6`: 97 % of ENCODE's strict peaks, the same result as the lead's earlier run; worth using |
| R23 | the same on HEK293T, ENCSR000EJR | finished at `d9446d6`: 93 % of ENCODE's strict peaks; use only the strong peaks; 10 % of the reads are lost by one unreadable base |
| R23 | `chromatin` on weak TF ChIP-seq, CTCF in myotubes, ENCSR000ANS | finished at `d9446d6`: 98 % of our common peaks are ENCODE's; worth using |
| R23 | the same on CTCF in fibroblasts of the skin, ENCSR000APM | finished at `d9446d6`: with the good control for both replicates 99 % of our common peaks are ENCODE's; worth using. With its own control, almost empty, replicate 1 had no peak |
| R23 | the same on EZH2 in fibroblasts of the lung, ENCSR000ARO | finished at `d9446d6`: weak enrichment, at ENCODE too; 94 % of our common peaks are ENCODE's, but we have only 44 % of its peaks; use only the common ones |
| R23 | the same on CTCF in B cells, ENCSR000AUV | finished at `d9446d6`: 98 % of our common peaks are ENCODE's; worth using, not weak |
| R23 | the same on FOXP2 in SK-N-MC, ENCSR000BGB | finished at `d9446d6`: 3 and 46 peaks, as in the lead's earlier run; its control is too shallow; not worth using |
| R24 | correction for RAMPAGE batches 1 to 8, no new run | per raw read, 102 of 117 libraries have fewer reads in one place than at ENCODE, because we remove reads of low base quality |
| R24 | `ends` on three RAMPAGE experiments without the filter for low base quality, ENCSR108KHH, ENCSR171YRA and ENCSR507GYW | finished at `6fb13bd`: 36 to 45 % more different ends and better agreement where the filter took half of the reads; little change in the normal case |
| R24 | `ends` on RAMPAGE batches 14 and 15, 22 experiments; all 155 have now run | finished at `0a7cd53`; the prostate ENCSR655HUL holds about a tenth to a fifth of testis: do not use it; the written test holds over all 14 pairs |
| R24 | `ends` on RAMPAGE batch 16, one experiment, ENCSR985XGK | finished at `0a7cd53`; liver cells made from stem cells; the replicates agree badly, as expected beforehand |
| R24 | `ends` on RAMPAGE batch 13, 12 experiments | finished at `0a7cd53`; no wrong organ; the replicates of the myoblasts, SK-N-DZ and Karpas-422 agree badly, as expected beforehand; replicate 2 of the myoblasts ENCSR765LMM is nearly empty: do not use it |
| R24 | `ends` on RAMPAGE batches 11 and 12, 21 experiments | finished at `0a7cd53`; the prostate ENCSR655HUL probably also holds testis, see batches 14 and 15; the replicates of Daoy agree badly, as expected beforehand |
| R24 | `ends` on RAMPAGE batches 9 and 10 | finished at `0a7cd53`; no wrong organ; five of nine pairs of replicates agree badly; over all batches this goes with few different ends and with the barcodes `AGCCTA` and `CCCTCT` |
| R24 | `ends` on RAMPAGE batches 6, 7 and 8, 31 experiments | finished at `0a7cd53`; no wrong organ; the replicates of HT-29, HT1080 (ENCSR352ANU), the heart fibroblasts and GM23338 agree badly |
| R24 | `ends` on RAMPAGE batches 4 and 5, 21 experiments | finished at `0a7cd53`; no wrong organ; the replicates of A375, RPMI7951, SJSA1 and the keratinocytes agree badly |
| R24 | `ends` on RAMPAGE batch 3, 10 experiments | finished at `0a7cd53`; replicate 1 of the temporal lobe, ENCSR000AGX, probably also holds stomach: do not use it |
| R24 | `ends` on RAMPAGE batch 2, 9 experiments | finished at `0a7cd53`; replicate 1 of the frontal cortex and of the skin probably also hold stomach, as in the cerebellum: do not use them |
| R24 | `ends` on the first five RAMPAGE experiments, ten libraries | finished at `c362a20`: no linker left; replicate 1 of the cerebellum, ENCSR000AGK, probably also holds stomach: do not use it |
| R25 | `dna` on the male cat FcatDNA1 with the border between X and Y | finished at `567de7a`, 9 h 2 min: after the border every call on X has one allele; all other small variants as before. The first try failed on one bad node, which is left out from now on |
| R11 | `dna` on three cats, FcatDNA1, 5165_Toothless and SAMD00621764 | finished at `25e41d2`; plausible, no truth set; 8 to 9 h 24 min; the border between X and Y is confirmed; for X of the male use the run R25 |
| R17 | `dna` on PGA6 of Genom Austria, from its BAM file | finished at `f59c57a`; plausible, no truth set; 7 h 49 min; 23.8 % copies, so the depth is only 17.5 |
| second trio | `dna` on HG005, HG006 and HG007 | finished at `25e41d2`: F1 0.9958, 0.9925 and 0.9939 for single bases, 0.9954, 0.9841 and 0.9874 for insertions and deletions; the parents are lower because their libraries have few reads where A and T are frequent; the child fits them at 99.44 % of the places |
| R11 | `dna` on the dog E419, the last of five | finished at `25e41d2`; depth only 7.9, and 23 % of the reads are not from the dog, probably bacteria: do not compare its variants with the others |
| R11 | `dna` on the dog Dalmatian01 | finished at `25e41d2`; plausible, no truth set; 5 h 53 min |
| R11 | `dna` on the dog COL102_WGS | finished at `25e41d2`; plausible, no truth set; its library has many chimeric reads, so thousands of false small inversions and translocations |
| R11 | `dna` on two dogs, COL006_WGS and COL008_WGS | finished at `25e41d2`; plausible, no truth set; many deletions of about 200 bases, a mobile element of the dog; COL008_WGS has 2.2 copies of Y |
| R24 | `ends` on the other 58 CAGE experiments, 103 libraries | finished at `33da3a7`: no linker left, more reads in one place than at ENCODE in all; seven single libraries are weak, and ENCSR000CIR and ENCSR000CIY are not worth using |
| R24 | `ends` on the last three weak CAGE experiments, linkers by `fetch` | finished at `33da3a7`: no linker left, 65 to 79 % of the reads in one place; the replicates of ENCSR000CKM disagree |
| R23 | `ends` on five weak CAGE experiments | finished at `9990624`: four are not weak, ENCODE had aligned under 1 % of most; one library of ENCSR000CKI is really poor |
| R23 | `chromatin` on three weak ATAC-seq experiments | finished at `9990624`: low depth as ENCODE says, but 98 to 99 % of its strict peaks; worth using |
| R23 | `chromatin` on weak histone ChIP-seq, H3K36me3 in testis, ENCSR561MYM | finished at `9990624`: no peak, also with the right length of the fragments; not worth using |
| R22 | `ends` on eCLIP of RBFOX2 again, ENCSR987FTF | finished at `9990624`: 31 of 6 million crosslinks more, nothing else changed |
| R22 | `ends` on PRO-cap, all four: ENCSR100LIJ, ENCSR046BCI, ENCSR799DGV and ENCSR935RNW | finished at `25e41d2`: correlation with ENCODE's starts 0.91 to 0.98, base by base |
| R11 | `dna` on the UK genomes uk174659, uk481F67, uk33D02F, uk0C72FF, uk1097F9, uk85AA3B and uk4CA868 | finished at `f59c57a`; plausible, no truth set; uk4CA868 has reads of 100 bases and finds fewer insertions and deletions |
| R11 | `dna` on the third and fourth UK genomes, uk740176 and uk2E2AAE | finished at `7f8cd93`; plausible, no truth set; 6 h 27 min and 8 h 36 min with 16 cores |
| R11 | `dna` on the second UK genome, uk2DF242 | finished at `7f8cd93`; plausible, no truth set |
| fast mode | DeepVariant 1.10 with one small graphics card | same calls on chromosome 20; the whole genome hung and was cancelled |
| after R14 | simulated test of `contacts` at main | passed at `d42a37a` |
| comparison | `dna` beside five teams on the reads of the Truth Challenge V2 | F1 0.9964 for single bases, 0.9957 for insertions and deletions: fifth and fourth of six, ahead of GATK in both |
| after R14 | `nanopore` on chromosome 20 with the depth limit | passed at `202479d`: misses 31 single bases instead of 2,138 |
| R1 | `dna` | passed |
| R2 | `rna` | passed |
| R3 | image `methylation` | passed |
| R4 | image `chromatin` | passed |
| R5 | `nanopore` | failed in the step `phase`; passed in R14 at `ce73db0` |
| R6 | `methylation` | failed in the check of `first`; passed in R9 at `735a4f5` |
| R7 | `chromatin` | failed in the step `fragments`; passed in R9 at `75a0892` |
| R16 | all five simulated tests with a decoy, on the branch `loop` | passed at `0cd5008`; both counter-checks failed, as they must |
| R12 | references for `dna`: human, from Ensembl 116, dog and cat | ready, built at `71f21d7` |
| R19 | `chromatin` on ATAC-seq of GM12878 | finished at `9e6da17`: agrees with the peaks of ENCODE |
| R11 | `dna` on HG003 and HG004 | passed at `7f8cd93`: F1 0.9970 and 0.9971 for single bases, 0.9968 and 0.9974 for insertions and deletions; the child fits the parents at 99.85 % of the places |
| after R19 | `chromatin` on ATAC-seq with all eight runs | finished at `00cacee`: finds 98 % of ENCODE's strict peaks |
| after R15 | `methylation` on EM-seq of a newborn | finished at `7f8cd93`: agrees with the authors' levels |
| R11 | `dna` on the first UK genome | finished at `7f8cd93`; plausible, no truth set |
| R13 | `dna` on HG002 | passed at `9e6da17`: F1 0.9972 for single bases, 0.9976 for insertions and deletions |
| after R19 | simulated tests of `rna` and `chromatin` with the coverage tracks | passed at `00cacee` |
| after R19 | `rna` on SEQC with the coverage tracks | finished at `00cacee`: the tracks agree with the reads |
| after R19 | all five simulated tests at main | passed at `92ee9a6` |
| R11 | download of the dogs and the cats | complete |
| after R14 | `nanopore` on chromosome 20 of HG002 | finished at `6f984ab`; misses 3 % of the single bases at 97x, 0.04 % at 48x; the limit is being built |
| R18 | `rna` on SEQC A, B, C and D | finished at `5218a9a`: the known mixtures are found again |
| R15 | `methylation` on human EM-seq | passed at `65e3de4`: agrees with the counts of entropy-age |
| R15 | methylation index, human | ready, built at `71f21d7` |
| R8 | `dna` with each step as a job in `requeue` | cancelled, no step ever began; not tested |
| R10 | `dna` again | passed at `735a4f5` |
| R14 | `nanopore` again, all three stages | passed at `ce73db0` |
| before R13 | `dna` once more, both stages | passed at `71f21d7` |

## Images in `containers/`

| Image | File written (CET) | State |
|---|---|---|
| `tools` | 2026-12-25 02:05 | there |
| `rna` | 2026-12-25 01:57 | there |
| `nanopore` | 2026-12-25 02:26 | there |
| `chromatin` | 2026-12-25 02:56 | there, built by R4 at `9c01ee3` |
| `methylation` | 2026-12-25 03:01 | there, built by R3 at `9c01ee3` |
| `dorado` | 2026-12-26 20:30 | there, built by the lead in job 7045102; its recipe is on `main` since `74736ca`. The runner has not tried it |

That `tools`, `rna` and `nanopore` match the present recipes was the note at adoption (`docs/next-steps.md`, now gone). The runner has not checked it.

## Next

When the PRO-cap list is through: count the finished PRO-cap runs again from their alignments, so that all have the version `6a19280`.

PRO-cap (218 experiments), the other RNA-seq (222) and then the other eCLIP (236) of KronGenome's list; this order was asked for by the lead on 27 December. Left out: 19 RNA-seq experiments of one laboratory, for which ENCODE has no released reads. More of the Personal Genome Project UK. The other 22 of Genom Austria are submitted (7062767, `dna` at `e7e896a`, three at once, the smallest first, on cores that the group leaves free).

## Waits on

Nobody.
