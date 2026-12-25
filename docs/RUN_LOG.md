# Run log

One entry per run, newest first. Kept by the runner.

## 2026-12-25 — R1 to R5, running

Commit `9c01ee3`, one clean checkout for each test and one for both image builds. Account `cluster`, partition `test`, 16 cores.
40 GB of memory for a test, 48 GB for an image.

- R1, job 7024528: `pipelines/dna/test/run.sh WORK first`, then `inputs`
- R2, job 7024529: `pipelines/rna/test/run.sh WORK first`, then `inputs`
- R3, job 7024530: `scripts/build-image.sbatch methylation`
- R4, job 7024531: `scripts/build-image.sbatch chromatin`
- R5, job 7024532: `pipelines/nanopore/test/run.sh WORK first`, then `inputs`, then `signal`

The tests use the images `tools`, `rna` and `nanopore` that were there already. Temporary files are in the run folder, not on `/scratch`,
because the test scripts have no option for it.
