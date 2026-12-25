# Run status

Kept by the runner. As of 2026-12-25 03:19 CET, the clock of the scheduler.

## Runs now

| Run | Job | What |
|---|---|---|
| R8 | 7024581 | `dna` on simulated data, each step as a job in `requeue` |
| R9 | 7024707 | `nanopore`, the stages `signal` and `inputs` |
| R9 | 7024706 | `chromatin` with corrected test data, at `75a0892` |
| R10 | 7024658 | `dna` again |
| R11 | 7024661, 7024662, 7024663 | download the trio, the dogs, the cats (496 GB) |
| R12 | 7024664, 7024665, 7024666 | references and indexes for `dna`: human, dog, cat |

## Done

At commit `9c01ee3`; the details are in [RUN_LOG.md](RUN_LOG.md).

| Run | What | Result |
|---|---|---|
| R1 | `dna` | passed |
| R2 | `rna` | passed |
| R3 | image `methylation` | passed |
| R4 | image `chromatin` | passed |
| R5 | `nanopore` | failed in the step `phase`; in R9 only in the positions of repeats |
| R6 | `methylation` | failed in the check of `first`; passed in R9 at `735a4f5` |
| R7 | `chromatin` | failed in the step `fragments`; in R9 only in the check of duplicates of single reads |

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

R13, `dna` on HG002, after R10, R11 and R12. The first samples do not need all downloads: HG002 only needs the trio.

## Waits on

- The lead: the positions of repeats in `nanopore`.
- The queue of `requeue`: R8, R11 and R12 have no start time yet.
