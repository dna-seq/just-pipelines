# Runs

The runner's brief, in order, written by the lead. Results go to `docs/RUN_LOG.md`. Jobs are named `jp-...` and use
`--account=cluster`: partition `test` for up to 3 hours, else `requeue`. WORK is a folder below `.cache/`, a new one for each pipeline.
Independent runs may go at the same time.

**Commit for all of them:** `8d753f6` or later on `main`; the log names the one used. **Passed** means that `test/run.sh` ends with exit 0 and
its `check.py` reports no difference from the truth, for `first` and for `inputs`.

| Run | Command | Serves | Look at as well |
|---|---|---|---|
| R1 | `pipelines/dna/test/run.sh WORK first`, then `inputs` | RM3: shared scripts changed since its last run | the MultiQC report lists the trimming of each lane |
| R2 | `pipelines/rna/test/run.sh WORK first`, then `inputs` | RM3: first run with the image and the launcher | |
| R3 | `sbatch scripts/build-image.sbatch methylation` | RM3 | passed: the `.sif` is there and its programs start |
| R4 | `sbatch scripts/build-image.sbatch chromatin` | RM3: never built with the present recipe | as R3 |
| R5 | `pipelines/nanopore/test/run.sh WORK first`, then `inputs`, then `signal` | RM3: first run as a whole | `signal` only shows the plan |
| R6 | `pipelines/methylation/test/run.sh WORK first`, then `inputs` | RM3: first run, after R3 | |
| R7 | `pipelines/chromatin/test/run.sh WORK first`, then `inputs` | RM3: first run, after R4 | |
| R8 | R1 with `--profile haumea-requeue` at the end of the command | RM2, after R1 | a step that was requeued starts again cleanly |
