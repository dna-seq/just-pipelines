# Runner notes

First seated 2026-12-25. State as of 05:19 CET that day.

## Running or pending

- R8: launcher 7024581 on `itmz`. Its steps are jobs in `requeue` that the watcher does not see; the first, `align_all_twolanes` 7024582, asks for 40 cores.
- R11 and R15, downloads one after the other in `test` (3 hours each) with `.cache/runs/fetch-retry.sbatch` and the checkout `run-fetch-2`: HG002 7025388, EM-seq
  7025389, HG003 and HG004 7025390, dogs 7025391, cats 7025392. If the limit stops one, submit the same command again. A `.part` file can have holes: measure with
  `du`, not by its length. Then fill in the sex in the sample sheets, from RM14.
- R12 is finished: human, dog and cat are ready for `dna`, the human one for `methylation` too.
- R15: the index is ready, the fix of the decoy is on `main`; it only needs the reads. Checkout at `decf891` or later.
- R13: the checkout `run-r13` at `decf891` is ready.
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
