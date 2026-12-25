# Runner notes

First seated 2026-12-25.

- Running: R1 7024528, R2 7024529, R3 7024530, R4 7024531, R5 7024532, all followed by the watcher `jobs`. Logs in `logs/`.
- Set-up: `.cache/runs/test.sbatch CHECKOUT PIPELINE WORK STAGE...`; checkouts `.worktrees/run-NAME`, one per run, since the launcher
  writes its image cache below its own checkout. Work folders `.cache/runs/DATE-NAME`. A new checkout needs `uv sync --frozen`,
  `.tools/bin/oxo-flow` and links to the images.
- A finished image is in `.worktrees/run-images/containers/`: test its programs, then copy it to `containers/`.
- Kept: `scripts/build-image.sbatch` and each pipeline's `test/run.sh`; they are the repository's own work, not seat machinery.
  Nothing to retire or to move under the watchdog: there were no hooks, wakers or watchers before the kit.
- Open: check the `jobs` watcher on the first real `jp-` job, from its start to its end. Submit none only for that.
- Jobs before the seating ran from other clones and worktrees that are gone. Their logs may be gone too.
