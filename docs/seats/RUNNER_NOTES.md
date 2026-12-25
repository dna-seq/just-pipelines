# Runner notes

First seated 2026-12-25.

- Running: R8, launcher job 7024581 on `itmz`; its steps are jobs in `requeue` that the watcher does not see. Logs in `logs/`.
- R5, R6 and R7 wait for fixes by the lead. Run them again from a new checkout and a new work folder.
- Set-up: `.cache/runs/test.sbatch CHECKOUT PIPELINE WORK STAGE...`; checkouts `.worktrees/run-NAME`, one per run, since the launcher
  writes its image cache below its own checkout. Work folders `.cache/runs/DATE-NAME`. A new one:
  `.cache/runs/checkout.sh NAME COMMIT`.
- A finished image is in `.worktrees/run-images/containers/`: test its programs, then copy it to `containers/`.
- Kept: `scripts/build-image.sbatch` and each pipeline's `test/run.sh`; they are the repository's own work, not seat machinery.
  Nothing to retire or to move under the watchdog: there were no hooks, wakers or watchers before the kit.
- The `jobs` watcher reported the first real job, R2, at its end. It said the start of R1, R3 and R4, not of R2, which was over in 2 minutes.
- Jobs before the seating ran from other clones and worktrees that are gone. Their logs may be gone too.
