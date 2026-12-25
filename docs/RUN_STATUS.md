# Run status

Kept by the runner. As of 2026-12-25 07:12 CET, the clock of the scheduler.

## Runs now

| Run | Job | What |
|---|---|---|
| R13 | 7026106, then 7025446 | `dna` on HG002: DeepVariant in `test` since 06:59, will probably not fit into its 3 hours; what is left on `compute` |
| R18 | 7026108 | index for `rna`, human, in its own folder |
| R18, R19, R11 | 7025825, 7025826, 7025391, 7025392 | downloads, one after the other: SEQC, ATAC-seq, dogs, cats |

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

The comparison of HG002 with the truth set, after R13. R18 and R19, `rna` and ATAC-seq on real data, after R13. After the comparison of HG002: R17, a genome of Genom Austria.

## Waits on

- The lead: DeepVariant in parts that fit into 3 hours, or another place for it (R13).
- The lead: a changed limit of a step makes `reference` build everything again, in place (R18); the count of Y (R13).
