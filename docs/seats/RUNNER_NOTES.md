# Runner notes

First seated 2026-12-25. State as of 03:34 CET that day.

## Running or pending

- R9: `nanopore` waits for the lead's fix of the positions of repeats (`modules/reference/repeats.oxoflow`); 7024707 found no other fault. When it is on main: all three stages again, new checkout and new work folder.
- R8: launcher 7024581 on `itmz`. Its steps are jobs in `requeue` that the watcher does not see; the first, `align_all_twolanes` 7024582, asks for 40 cores.
- R11: the trio is 7024760 in `test` (3 hours), continued by 7024761 if the limit stops it; if both are stopped, submit the same command again. The dogs
  7024662 and the cats 7024663 are in `requeue`. Into `data/trio`, `data/dogs`, `data/cats`. They continue after a stop. Then fill in the sex in the sample sheets, from RM14.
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
