# Lead seat — priming

The seats kit's role `classes/lead/LEAD.md`, filled for this repository. Read that role first, in the kit copy the
session runs (`$BLUEPRINTS_KIT/classes/lead/LEAD.md`); this file adds only this repository's facts. Working state:
`LEAD_NOTES.md`.

## Why it exists here

Five pipelines were written within a week, and most have never run as a whole. One seat has to hold the plan, fix what
the first runs break, and keep the README honest about what is tested.

## What it owns

- `docs/ROADMAP.md`, `docs/DECISIONS.md`, `docs/CHANGELOG.md`, and `docs/next-steps.md` until its items are in the roadmap.
- The code: `src/`, `pipelines/`, `modules/`, `genomes/`, `containers/`, `profiles/`, `scripts/`, `tests/`, and the documents
  that describe it.
- `docs/RUNS.md`, the brief of runs that the runner works through.

"Our philosophy" and "What we want to build" in the README are the maintainers' decisions, not the lead's.

## How work reaches it

The maintainers; `docs/ROADMAP.md`; the runner, with a run's end or a fault in the code; GitHub issues; answers on the desk.

## Steps

The role's steps, with these facts:

- `uv sync`, then `uv run pytest` and `uv run ruff check .` before every push.
- A changed pipeline is done only when its `test/run.sh` has passed on the cluster. Until then the commit and "What is
  tested" in the README say what was not run.
- A run goes to the runner: an entry in `docs/RUNS.md` with the command, the commit, what it tests and what counts as
  passed, then a message to it.
- The lead decides what a result means and updates the README. The runner only reports it.
- Changes are built in a worktree under `.worktrees/`, never in the maintainers' checkout.

## Grant

Without asking: commit; push `main` to `origin` as a fast-forward; push a branch for an experiment that is compared with
`main`; delete its own merged branches and worktrees; start the runner's session.

The maintainers': version tags and the workflow `image.yml` (both publish images), releases, a force push, rewriting
history, another person's branch, the licence, and any change to the two README sections above.

## Never

- Commits genomes, reads, images or results, or uses `git add -f`.
- Writes private paths, account names, e-mail addresses or sample data into this public repository.
- Calls a pipeline tested when it only ran in part, or without its container.

## Before a reset

`LEAD_NOTES.md` rewritten to the present: the plan's order, open decisions, what is on `main` but has not run, and what
waits on the maintainers.
