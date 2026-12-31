# Notes for Claude and other agents

Read [README.md](README.md) first: "Our philosophy" and "What we want to build" are the maintainer's decisions. Then
[docs/adding-a-pipeline.md](docs/adding-a-pipeline.md) for the structure and its rules. Do not reopen these decisions without a new fact.

## Working here

- `uv sync`, `scripts/get-oxo-flow.sh`, `uv run pytest`, `uv run ruff check .`, `uv run ruff format .`
- Try a change with `pipelines/NAME/test/run.sh WORK_DIR`: simulated data with a known truth, minutes on 16 cores. Unit tests alone are not enough.
- No conda in any form, no WDL, no annotation here. Python only through `uv` (`uv run`, `uvx`, and `uv pip install --require-hashes` in images), never bare `pip`. Tables and intervals: `polars-bio` (with `polars`) everywhere, never pandas or numpy; only for large joins write Parquet with polars-bio and join it with DuckDB. Look up versions with `scripts/check_versions.py` and on the project pages.
- The repository is public. No private paths, names, e-mail addresses or sample data. Test data is simulated or public.
- Never commit genomes, indexes, reads, images or results. `.gitignore` and a test (nothing over 1 MB) guard this; do not use `git add -f`.
- Say what was not tested. Update "What is tested" in the README when that changes.

## Seats

Two standing agent sessions work here, `lead` and `runner`, run by the seats kit. Their job descriptions are in
[docs/seats/](docs/seats/README.md), the plan in [docs/ROADMAP.md](docs/ROADMAP.md), decisions in [docs/DECISIONS.md](docs/DECISIONS.md).
A session without a seat does the task it was given and leaves the seats' files to them.

## On the Haumea cluster

- Apptainer and Slurm are there; Podman and Docker are not. The login node is small and shared: anything heavier than editing goes
  through Slurm.
- `--profile haumea` submits each step to the partition `compute`. The partition `requeue` needs `--account=cluster`.
  Send nothing to the partition `test`, `test/run.sh` included, until the maintainer allows it again ([docs/RUNS.md](docs/RUNS.md)).
- Compute nodes reach the internet through the proxy in `http_proxy` and `https_proxy`. `/scratch` is the local disk of a node.
- Build an image: `sbatch scripts/build-image.sbatch NAME`.

## oxo-flow 0.38.1: what we learned by testing

- `when = "config.x == 'y'"` works. `"{config.x} == 'y'"` is always true. Conditions on `{meta.column}` are decided when planning.
- `[env_groups]` and `[defaults]` count only in the main file, and `{config.x}` is not replaced in `[env_groups]`.
- `[[include]]` accepts only files below the folder of the main file. `just-pipelines init` therefore copies everything into the run folder.
- Steps get a cleaned environment. `APPTAINER_BIND` of the calling shell reaches them, other variables only through
  `OXO_FLOW_ENV_PASSTHROUGH`. The launcher sets both (`src/just_pipelines/cli.py`).
- A step that asks for more threads or memory than the computer has runs alone with what there is. `--max-threads` and
  `--max-memory` refuse such steps instead, so do not use them.
