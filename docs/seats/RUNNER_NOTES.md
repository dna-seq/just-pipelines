# Runner notes

First seated 2026-12-25. State as of 03:28 CET that day.

## Running or pending

- R9: 7024707, `nanopore`, `signal` (passed) and `inputs`. It will fail in the positions of repeats, a fault the lead knows. Look for other faults only.
  When the fix is on main: all three stages again, new checkout and new work folder.
- R8: launcher 7024581 on `itmz`. Its steps are jobs in `requeue` that the watcher does not see; the first, `align_all_twolanes` 7024582, asks for 40 cores.
- R11: 7024661 to 7024663, into `data/trio`, `data/dogs`, `data/cats`. They continue after a stop. Then fill in the sex in the sample sheets, from RM14.
- R12: 7024664 human, 7024665 dog, 7024666 cat. If one is stopped, move its folder in `references/` away and submit it again.
- Then R13, HG002: needs the trio and the human reference only.

## How runs are set up

- `.cache/runs/checkout.sh NAME COMMIT` makes the clean checkout `.worktrees/run-NAME`, one per run, since the launcher writes its image cache there.
- `.cache/runs/test.sbatch CHECKOUT PIPELINE WORK STAGE...`, `fetch.sbatch` and `reference.sbatch` beside it. Work folders `.cache/runs/DATE-NAME`, logs `logs/`.
- An image is built in the checkout `.worktrees/run-images`, then copied to `containers/`.
- A test takes 2 to 9 minutes and at most 12 GB. A DeepVariant container takes about 3 minutes to start the first time on a node.
- `requeue` has a default limit of 14 days, which keeps small jobs out of the gaps: set a limit from the steps' own values.

## Kept

- The kit retired nothing here. The watcher `jobs` misses the start of a job that is over within about 2 minutes, never its end.
