# Run status

Kept by the runner. As of 2026-12-25 04:12 CET, the clock of the scheduler.

## Runs now

| Run | Job | What |
|---|---|---|
| R8 | 7024581 | `dna` on simulated data, each step as a job in `requeue` |
| R11 | 7024760, then 7024761 if needed | download the trio (100.5 GB), in `test`; ready about 07:00 |
| R11 | 7024662, 7024663 | download the dogs and the cats (396 GB) |
| R15 | 7024956, 7024957 | human EM-seq reads, after the trio; methylation index, after R16 |
| R16 | 7024998 to 7025004 | all five simulated tests on the branch `loop`, and two counter-checks that must fail |
| R12 | 7025008, 7024666 | references and indexes for `dna`: dog, in `test` after R16; cat, in `requeue` |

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
| R12 | human reference for `dna`, from Ensembl 116 | ready, built at `71f21d7` |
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

R13, `dna` on HG002, as one job on `compute`, as soon as the trio is there. Then the run of R15, `methylation` with `library` = `emseq`.

## Waits on

- The queue of `requeue`: the steps of R8, the dogs and the cats of R11, and R12 have no start time yet.
