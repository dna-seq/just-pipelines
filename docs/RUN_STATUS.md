# Run status

Kept by the runner. As of 2026-12-25 02:57 CET, the clock of the scheduler.

## Runs now

All at commit `9c01ee3`, account `cluster`, partition `test`, 16 cores each.

| Run | Job | What |
|---|---|---|
| R1 | 7024528 | `dna` on simulated data: `first`, `inputs` |
| R3 | 7024530 | image `methylation` |
| R5 | 7024532 | `nanopore` on simulated data: `first`, `inputs`, `signal` |
| R7 | 7024546 | `chromatin` on simulated data: `first`, `inputs` |

Passed: R2 and R4, see [RUN_LOG.md](RUN_LOG.md).

## Images in `containers/`

| Image | File written (CET) | State |
|---|---|---|
| `tools` | 2026-12-25 02:05 | there |
| `rna` | 2026-12-25 01:57 | there |
| `nanopore` | 2026-12-25 02:26 | there |
| `chromatin` | 2026-12-25 02:56 | there, built by R4 at `9c01ee3` |
| `methylation` | | missing; R3 builds it |
| `dorado` | | missing; its recipe lacks the SHA-256 of the download |

That the three images match the present recipes was the note at adoption (`docs/next-steps.md`, now gone). The runner has not checked it.

## Next

R6 after R3, R8 after R1, as in [RUNS.md](RUNS.md).

## Waits on

Nobody.
