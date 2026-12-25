# Seats

Standing jobs that agent sessions hold in this repository, run by the seats kit (agent-seat-blueprints; `docs/DECISIONS.md`
D1). The seat table is `.blueprints.toml` at the root. A session takes a seat with `/seats:seat NAME`, one session per seat.

| Seat | Owns | Priming | Notes |
|---|---|---|---|
| `lead` | the plan, the code, the documents | [LEAD.md](LEAD.md) | [LEAD_NOTES.md](LEAD_NOTES.md) |
| `runner` | the cluster runs and their log | [RUNNER.md](RUNNER.md) | [RUNNER_NOTES.md](RUNNER_NOTES.md) |

Both seats run on the login node of the Haumea cluster. Heavy work goes through Slurm.
