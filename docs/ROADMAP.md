# Roadmap

Open work only, in order. Each item is a section `## RMn — name` with a line saying its state and its
owner. A done item leaves this file; `docs/CHANGELOG.md` says what landed.

The work known at adoption is in [next-steps.md](next-steps.md); RM1 moves it here.

## RM1 — move the open work from next-steps.md into this plan

State: unattended. Owner: lead.

Each open point becomes an item with a state and an owner; the image builds and simulated tests become entries in `docs/RUNS.md`.
Then `docs/next-steps.md` goes, and the README links here.

## RM2 — a cluster profile that keeps to the runner's share

State: unattended. Owner: lead.

`profiles/haumea.toml` submits up to 30 step jobs at once to `itmz`; the runner may use 16 cores there (D4). Add a profile for the account
`cluster` and the partition `requeue`, and check that a step that was requeued starts again cleanly.
