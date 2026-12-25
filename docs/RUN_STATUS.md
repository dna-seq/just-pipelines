# Run status

Kept by the runner. As of 2026-12-25 03:06 CET, the clock of the scheduler.

## Runs now

| Run | Job | What |
|---|---|---|
| R8 | 7024581 | `dna` on simulated data, each step as a job in `requeue` |

## Done

At commit `9c01ee3`; the details are in [RUN_LOG.md](RUN_LOG.md).

| Run | What | Result |
|---|---|---|
| R1 | `dna` | passed |
| R2 | `rna` | passed |
| R3 | image `methylation` | passed |
| R4 | image `chromatin` | passed |
| R5 | `nanopore` | failed in the step `phase` |
| R6 | `methylation` | failed in the check of `first` |
| R7 | `chromatin` | failed in the step `fragments` |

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

R5, R6 and R7 again, once their faults are fixed.

## Waits on

The lead: the faults of R5, R6 and R7.
