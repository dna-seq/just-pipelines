# Runner notes

First seated 2026-12-25. State as of 07:12 CET that day.

## Running or pending

- R8 is cancelled: `requeue` started none of our jobs in over two hours. `test` has mostly an idle node, `itmz` is often at its 320 cores.
- Downloads, one after the other in `test` (3 hours each), with `.cache/runs/fetch-retry.sbatch` and the checkout `run-fetch-2`: SEQC 7025825,
  ATAC-seq 7025826, dogs 7025391, cats 7025392. If the limit stops one, submit the same command again. A `.part` file can have holes: measure with
  `du`, not by its length. Then fill in the sex in the sample sheets, from RM14.
- R12 is finished: human, dog and cat are ready for `dna`, the human one for `methylation` too.
- R15 is finished, results in `.cache/runs/2026-12-25-emseq/results`.
- **Never run `just-pipelines reference` in `references/human` while a run uses it**: at a newer commit it downloads and builds everything again. Set `REFERENCES=FOLDER`
  for `reference.sbatch`.
- R18, R19: the index for `rna` is 7026108, into `.cache/runs/references-rna`; `init rna` with `--references` of that folder. Then the sheets as `docs/RUNS.md` says: SEQC needs A, B, C and D as `sample`.
- `dna` on simulated data passed at `71f21d7`, as the lead asked before R13. After R13: `scripts/validate_variants.py`, whole and with `--only 20`, about 16 minutes
  on 16 cores; the true variants are the files of version 4.2.1 that just-dna-curation listed.
- R13, HG002: DeepVariant is 7026106 (`test`, 3 hours from 06:59, 40 cores). It cannot go on in the middle: if the limit stops it, the whole step starts again. It will not fit: about 2 h 45 min for the first of three stages. The lead was asked for parts by chromosome.
  Do not submit it to `test` again as it is. Then 7025446 on `compute` (`itmz`, 16 cores, 3 days), both on `.cache/runs/2026-12-25-hg002`, checkout `run-r13`, sheet
  `data/trio/hg002.tsv`. It continues after the last finished step. Never two jobs at once on this folder. For a new run: `init`, then `tmp = "/scratch"` in
  `main.oxoflow`, then `.cache/runs/run.sbatch CHECKOUT RUN_DIR`.
  HG003 and HG004 only after HG002 has passed.

## How runs are set up

- `.cache/runs/checkout.sh NAME COMMIT` makes the clean checkout `.worktrees/run-NAME`, one per run, since the launcher writes its image cache there.
- `.cache/runs/test.sbatch CHECKOUT PIPELINE WORK STAGE...`, `fetch.sbatch` and `reference.sbatch` beside it. Work folders `.cache/runs/DATE-NAME`, logs `logs/`.
- An image is built in the checkout `.worktrees/run-images`, then copied to `containers/`.
- A test takes 2 to 9 minutes and at most 12 GB. A DeepVariant container takes about 3 minutes to start the first time on a node.
- `requeue` has a default limit of 14 days, which keeps small jobs out of the gaps: set a limit from the steps' own values.

## Kept

- The kit retired nothing here. The watcher `jobs` misses the start of a job that is over within about 2 minutes, never its end.
