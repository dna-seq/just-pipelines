# Run status

Kept by the runner. As of 2026-12-25 02:45 CET, the clock of the scheduler.

## Runs now

Nothing: no `jp-` job and no other job of this repository is running or pending.

## Images in `containers/`

| Image | File written (CET) | State |
|---|---|---|
| `tools` | 2026-12-25 02:05 | there |
| `rna` | 2026-12-25 01:57 | there |
| `nanopore` | 2026-12-25 02:26 | there |
| `chromatin` | | missing; no build has finished |
| `methylation` | | missing; the last build was cancelled after 4 minutes |
| `dorado` | | missing; its recipe lacks the SHA-256 of the download |

That the three images match the present recipes is what [next-steps.md](next-steps.md) says. The runner has not checked it.

## Next

Nothing is queued in [RUNS.md](RUNS.md).

## Waits on

- The lead: the first entries in `RUNS.md` (RM1), and a profile for `cluster` and `requeue` (RM2).
- The first real `jp-` job: it shows whether the job watcher reports a start and an end.
