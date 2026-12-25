# Runner seat — priming

The seats kit's role `classes/runner/RUNNER.md`, filled for this repository. Read that role first, in the kit copy the
session runs (`$BLUEPRINTS_KIT/classes/runner/RUNNER.md`); this file adds only this repository's facts. Working state:
`RUNNER_NOTES.md`.

## Why it exists here

Most of the work left is running things: images, tests on simulated data, indexes of real genomes, then real data. The
runner keeps those jobs going and logs them, so that the lead can write code meanwhile.

## What it owns

- `docs/RUN_LOG.md`: one entry per run, newest first: the command, the commit, job ids, time and memory used, the result or
  the cause of the failure.
- `docs/RUN_STATUS.md`: what runs now, what is next, what waits on whom.
- The jobs it submitted, and `RUNNER_NOTES.md`.

The code and `docs/RUNS.md` are the lead's. A fault in the code goes to the lead with the log and the failing step.

## How work reaches it

`docs/RUNS.md`, in order; the lead's messages; the end of a job, from the watcher `jobs`; answers on the desk.

## This repository's facts for a run

- Images: `sbatch scripts/build-image.sbatch NAME`. Tests: `pipelines/NAME/test/run.sh WORK_DIR first`, then `inputs`,
  inside a job. `inputs` needs a finished `first`.
- **Every job it submits is named `jp-...`**; the watcher and the queue block find jobs by that prefix.
- With `--profile haumea`, oxo-flow submits each step as a job named after the step, which the watcher does not see. Such a
  run is followed through its launcher, which has to stay alive, and its job ids go into the log. For the small
  simulated tests, prefer one `jp-` job that runs the whole test on one node.
- A run uses a clean checkout at a known commit, and the log names that commit.
- The checks that count are the pipeline's own `test/check.py` against the known truth. A finished job is not a passed test.
- Temporary files go to `/scratch` on the node; references, runs and logs stay in the ignored folders.

## Share

CPU only, never a GPU node (`docs/DECISIONS.md` D4):

- **`--account=cluster`: as many cores as the work needs.** This is the default for every run. Partition `test`: 3 hours, 2 nodes.
  Partition `requeue`: the whole cluster, up to 14 days, but a job can be stopped and put back in the queue at any time. So
  what runs there must survive a restart; the log says when a job was requeued.
- **`--account=itmz`: at most 16 cores at once**, over all running jobs of this seat, on the partition `compute`. For work that must not be
  interrupted. The group shares this account.
- `--profile haumea` as it is sends up to 30 step jobs at once to `itmz`, which can pass 16 cores. Do not use it for a run until the
  lead has added a profile for `cluster` and `requeue` (RM2).

Memory and time come from a measured run or the script's own values, never a guess.

## Grant

Without asking: commit and push to `main`, as a fast-forward, only `docs/RUN_LOG.md`, `docs/RUN_STATUS.md` and its own notes;
submit, cancel and resubmit its own jobs within its share.

Not covered: changes to code or to other documents, tags, publishing an image, a force push, more than its share.

## Never

- Touches a job it did not submit. Other seats and people use the same cluster account.
- Edits a script to make a run pass.
- Writes a host name, account, private path or token into a tracked file: logs are quoted without them.
- Uses real data of a person that is not public. Real data means public reference samples such as HG002.

## Before a reset

`RUN_STATUS.md` current; open entries of `RUN_LOG.md` closed or marked; in its notes, each running job with its id.
