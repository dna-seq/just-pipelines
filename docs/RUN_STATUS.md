# Run status

Kept by the runner. As of 2026-12-25 11:29 CET, the clock of the scheduler.

## Runs now

| Run | Job | What |
|---|---|---|
| after R13 | 7027692, 7027693 | HG002 against the truth set, whole and chromosome 20, since 11:24 |
| after R13 | 7028241 | X and Y of HG002 counted again |
| Trio | 7028234, 7028237 | `dna` on HG003 and HG004; wait for nodes |
| EM-seq | 7028240, then 7028245 | `methylation` on SRR27696464, the newborn |
| UK genomes | 7028242 | `dna` on the first of eleven, after the parents |
| ATAC-seq, all runs | 7027318 | waits for cores; the reads are complete |
| `nanopore`, HG002, chromosome 20 | 7027343 | runs since 10:11 |
| R11 | 7025392 | download of the cats; the dogs are complete |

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
| R13 | `dna` on HG002 | finished at `9e6da17`; the comparison with the truth set is still to come |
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

The comparison of HG002 with the truth set, after R13. After the comparison of HG002: R17, a genome of Genom Austria.

## Waits on

Nothing.
