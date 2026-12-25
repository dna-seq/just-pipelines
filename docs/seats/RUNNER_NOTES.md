# Runner notes

First seated 2026-12-25.

- Running: R8, launcher job 7024581 on `itmz`; its steps are jobs in `requeue` that the watcher does not see. Logs in `logs/`.
- R9 7024655-7024657, R10 7024658, R11 7024661-7024663 (`.cache/runs/fetch.sbatch`, into `data/trio`, `data/dogs`, `data/cats`),
  R12 7024664-7024666 (`.cache/runs/reference.sbatch`). If a job of R12 is stopped, move its folder in `references/` away and submit it again.
- After R11: fill in the sex in the sample sheets, from the table of RM14.
- Set-up: `.cache/runs/test.sbatch CHECKOUT PIPELINE WORK STAGE...`; checkouts `.worktrees/run-NAME`, one per run, since the launcher
  writes its image cache below its own checkout. Work folders `.cache/runs/DATE-NAME`. A new one:
  `.cache/runs/checkout.sh NAME COMMIT`.
- A finished image is in `.worktrees/run-images/containers/`: test its programs, then copy it to `containers/`.
- Kept: `scripts/build-image.sbatch` and each pipeline's `test/run.sh`; they are the repository's own work, not seat machinery.
  Nothing to retire or to move under the watchdog: there were no hooks, wakers or watchers before the kit.
- The `jobs` watcher reported the first real job, R2, at its end. It said the start of R1, R3 and R4, not of R2, which was over in 2 minutes.
- Jobs before the seating ran from other clones and worktrees that are gone. Their logs may be gone too.
