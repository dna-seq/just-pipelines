# Run status

Kept by the runner. As of 2026-12-25 03:00 CET, the clock of the scheduler.

## Runs now

Submitted together at commit `9c01ee3`, account `cluster`, partition `test`, 16 cores each. Two nodes hold four of them at once.

| Run | Job | What |
|---|---|---|
| R1 | 7024528 | `dna` on simulated data: `first`, `inputs` |
| R2 | 7024529 | `rna` on simulated data: `first`, `inputs` |
| R3 | 7024530 | image `methylation` |
| R4 | 7024531 | image `chromatin` |
| R5 | 7024532 | `nanopore` on simulated data: `first`, `inputs`, `signal` |

## Images in `containers/`

| Image | File written (CET) | State |
|---|---|---|
| `tools` | 2026-12-25 02:05 | there |
| `rna` | 2026-12-25 01:57 | there |
| `nanopore` | 2026-12-25 02:26 | there |
| `chromatin` | | missing; R4 builds it |
| `methylation` | | missing; R3 builds it |
| `dorado` | | missing; its recipe lacks the SHA-256 of the download |

That the three images match the present recipes was the note at adoption (`docs/next-steps.md`, now gone). The runner has not checked it.

## Next

R6 after R3, R7 after R4, R8 after R1, as in [RUNS.md](RUNS.md).

## Waits on

Nobody.
