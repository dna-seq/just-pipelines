# Run status

Kept by the runner. As of 2026-12-25 21:20 CET, the clock of the scheduler.

## Runs now

| Run | Job | What |
|---|---|---|
| RM25, comparison with other pipelines | 7030293; 7030301 to 7030305 | the short reads of HG002 from the precisionFDA Truth Challenge V2 are complete; `dna` on them since 18:29; the calls of five teams through our script |
| Simulated tests of `ends`, `rna`, `chromatin` | 7032913, 7032914, 7032915 | at `984c8ce`, with eCLIP |
| Simulated test of `contacts` | 7030507 | at `d42a37a`, after the runs above |
| UK genomes | 7028243, 7028244 | `dna` on the first of eleven; five parts of DeepVariant are done, 7028243 waits for cores to go on |
| `nanopore`, depth limit | 7029355 | chromosome 20 of HG002 again at `202479d`, since 20:10 |

## Done

At commit `9c01ee3`; the details are in [RUN_LOG.md](RUN_LOG.md).

| Run | What | Result |
|---|---|---|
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
| `dorado` | | missing; its recipe lacks the SHA-256 of the download |

That `tools`, `rna` and `nanopore` match the present recipes was the note at adoption (`docs/next-steps.md`, now gone). The runner has not checked it.

## Next

R17, a genome of Genom Austria. The dogs and cats.

## Waits on

Nothing.
