# Runner notes

First seated 2026-12-25. State as of 04:37 CET that day.

## Running or pending

- R8: launcher 7024581 on `itmz`. Its steps are jobs in `requeue` that the watcher does not see; the first, `align_all_twolanes` 7024582, asks for 40 cores.
- R11: the trio is 7025060 in `test` (3 hours), continued by 7025061 if the limit stops it. `fetch` gives up on a file after 5 lost connections and says so only at
  the end, so use `.cache/runs/fetch-retry.sbatch`, and compare the times of the `.part` files with the clock. The dogs
  7024662 and the cats 7024663 are in `requeue`. Into `data/trio`, `data/dogs`, `data/cats`. They continue after a stop. Then fill in the sex in the sample sheets, from RM14.
- R12: human and dog are ready. Cat 7025146 in `test`, 64 GB, checkout `run-ref-cat-2`. If a build is stopped,
  move its folder in `references/` away and submit it again.
- R15: reads 7024956 into `data/emseq`, methylation index 7024957; the reads start after the trio, the index after R16.
- R16 passed. The run of R15 waits until the branch `loop` is on `main`.
- R13 needs a new checkout at `71f21d7` or later.
- `dna` on simulated data passed at `71f21d7`, as the lead asked before R13. After R13: `scripts/validate_variants.py`, whole and with `--only 20`, about 16 minutes
  on 16 cores; the true variants are the files of version 4.2.1 that just-dna-curation listed.
- R13, HG002, as the lead asked: one job on `compute`, `itmz`, 14 cores, 120 GB, 3 days, `--nice=100`; `just-pipelines run` without `--profile`, `tmp = "/scratch"`
  in `main.oxoflow` of the run folder after `init` (which has no setting for it). Job script: `.cache/runs/run.sbatch CHECKOUT RUN_DIR`. At the time limit: the same run folder again. If R8 has started no step by then, cancel its launcher and give HG002 16 cores.
  HG003 and HG004 only after HG002 has passed.

## How runs are set up

- `.cache/runs/checkout.sh NAME COMMIT` makes the clean checkout `.worktrees/run-NAME`, one per run, since the launcher writes its image cache there.
- `.cache/runs/test.sbatch CHECKOUT PIPELINE WORK STAGE...`, `fetch.sbatch` and `reference.sbatch` beside it. Work folders `.cache/runs/DATE-NAME`, logs `logs/`.
- An image is built in the checkout `.worktrees/run-images`, then copied to `containers/`.
- A test takes 2 to 9 minutes and at most 12 GB. A DeepVariant container takes about 3 minutes to start the first time on a node.
- `requeue` has a default limit of 14 days, which keeps small jobs out of the gaps: set a limit from the steps' own values.

## Kept

- The kit retired nothing here. The watcher `jobs` misses the start of a job that is over within about 2 minutes, never its end.
