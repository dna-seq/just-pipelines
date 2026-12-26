# Runner notes

First seated 2026-12-25. State as of 26 December, 07:35 CET. Finished runs are in `docs/RUN_LOG.md`, not here.

## Running or pending

- **UK genomes** (`dna`, 16 cores, limit 10 h, one job for each folder, never a second one on it): uk2E2AAE 7034266 and uk740176 7034267, checkout `run-uk1` (`7f8cd93`), folders `.cache/runs/2026-12-25-uk...`;
  uk0C72FF 7037027, uk174659 7037028, uk481F67 7037029, uk33D02F 7037030 run, uk1097F9 7037031, uk85AA3B 7037032, uk4CA868 7037033 wait, checkout `run-kill-2` (`f59c57a`), folders `.cache/runs/2026-12-26-uk...`.
  Check each as in the log entry of uk2DF242: sex, copies (`qc/*.copies.json`), depth, `bcftools stats` on chromosome 20. **Tell Anton the measured time of the first one** (promised, topic genomics).
- **R20, the last RNA-seq**: ENCSR527JGN 7037218, two replicates, pairs. ENCODE's gene tables are here: replicate 1 `data/encode/rna/ENCFF694UYC.tsv`, replicate 2 `ENCFF113DKW.tsv` (annotation V24).

## Waits for the lead, then to do

- **PRO-cap**, four experiments (ENCSR100LIJ, ENCSR046BCI, ENCSR799DGV, ENCSR935RNW): when the branch `umi-both` (`4104c9b`) is on main. Barcode of 6 bases in both reads, adapters TGGAATTCTCGGGTGCCAAGG and GATCGTCGGACTGTAGAACTCTGAACG,
  sheet lines in `.cache/runs/encode/theirs/samples.ends.tsv`.
- **SRSF1** (ENCSR321PWZ): when `ends` cuts the adapter of single reads in two steps (`AGATCGGAAG`, then `GATATCGA`, then the two random bases). Then run it again with `data/encode/eclip.ENCSR321PWZ.tsv` in a new folder. The two folders of 26 December are not for KronGenome.
- **TPM of single reads** in `rna`: test the mended version on ENCSR619DQO with `.cache/validation/rna-single-tpm.py`.
- **`nanopore`** repairs a damaged file only at the second repeat: when mended, repeat only `nanopore` with `kill-test.sbatch`.
- `.claude/settings.json` (kit v0.8.14) is not committed; the lead was asked. Never in my commit.

The lead has the tracks of all finished ENCODE runs.

## Comparing an ENCODE run

- Peaks: `.cache/runs/compare-encode-peaks.sh EXPERIMENT RUN_DIR` (login node, seconds); `.cache/runs/peaks-by-strength.py OURS THEIRS` shows whether the missing ones are weak, and with the two swapped whether our additional ones are.
- eCLIP: `sbatch compare-encode-eclip.sbatch EXPERIMENT RUN_DIR CONTROL MOTIF|-`; places we share of ENCODE's = (ours + theirs - all) / theirs, from the three "bases" numbers.
- RNA: `uv run --script .cache/runs/compare-encode-rna.py RUN_DIR SAMPLE ENCODE_TABLE .cache/runs/2026-12-25-seqc A`; the last two are the unrelated control. ENCODE's field for the strand can be wrong: measure it.
- When reads are missing: `.cache/validation/eclip-srsf1` traces ENCODE's reads through our run (`trace.sbatch`, `classify.py`, `tails.py`).

## Later

- A genome of Genom Austria (R17), then dogs, cats, the trio HG005 to HG007. Sheets with the sex: `data/trio/parents.tsv`, `data/dogs/dogs.tsv`, `data/cats/cats.tsv` (the Russian Blue is unknown). The references for human, dog and cat are ready.
- After a run on a genome with a truth set: `.cache/runs/validate.sbatch CHECKOUT CALLS_VCF OUT [CHROMOSOME]`, whole and chromosome 20. Trio: `.cache/validation/trio/mendel.sh CHROMOSOME...`.
- A download: `.cache/runs/fetch-retry.sbatch`, again when the limit stops it. A `.part` file can have holes: measure with `du`.

## Decided by Anton

- Never a job on the group's own GPU nodes, processors included, and do not name them in this public repository. On the small cards never disturb the jobs of the KronGenome agents (`kron-*`).
- Many genomes: processor nodes, one genome per job, 16 cores, the default mode, no card. No limit on cores but the group's 320, always with `--nice` (100 for normal work, 300 for the genomes).
- Speed of DeepVariant: no Parabricks, no long runs, short tests on one chromosome. Only open source counts as a goal: Google's DeepVariant entry, not DRAGEN, Sentieon or Roche. That gap is closed and logged: do not look further in our steps. Re-alignment stays on.

## How runs are set up

- A new run in one step: `sbatch -J jp-NAME .cache/runs/init-run.sbatch CHECKOUT RUN_DIR PIPELINE SHEET human REFERENCES` (`.cache/runs/references-rna` for `rna` and `ends`). On `test` 40 cores are mostly idle; on `compute` add `--account=itmz --partition=compute --exclude=` the GPU nodes and `--nice`.
- `just-pipelines reference` builds only what is missing since `aeee97f`; an older checkout can build `references/human` again under a run that uses it.
- `.worktrees/run-encode` (`bffb1ba`) and the checkouts of running jobs: write nothing in them.
- `.cache/runs/checkout.sh NAME COMMIT` makes the clean checkout `.worktrees/run-NAME`, one per run, since the launcher writes its image cache there.
- `.cache/runs/test.sbatch CHECKOUT PIPELINE WORK STAGE...`, `fetch.sbatch` and `reference.sbatch` beside it. Work folders `.cache/runs/DATE-NAME`, logs `logs/`.
- An image is built in the checkout `.worktrees/run-images`, then copied to `containers/`.
- A test takes 2 to 9 minutes and at most 12 GB. A DeepVariant container takes about 3 minutes to start the first time on a node.
- To give a waiting job fewer cores: `scontrol update JobId=ID NumCPUs=32 MinCPUsNode=32 CPUsPerTask=32`. Without the last one it still waits for the old number.
- `dna` at a depth of 31 with 32 cores takes 3 h 37 min: alignment 33 min, DeepVariant 160 min in nine parts (candidates 122, network 32, writing 6), the rest 24. The candidates
  keep 28 of 32 cores busy, so no setting is wrong. At a depth of 45 it takes about 5 hours. Anton asked why it is slow on 25 December, 22:50, and has this answer (topic runs).
- `scripts/validate_variants.py` needs 64 GB for a whole genome and uses two cores on average: 5 cores are enough, 16 to 25 minutes.
- `requeue` has a default limit of 14 days, which keeps small jobs out of the gaps: set a limit from the steps' own values.

## Kept

- The tests before a push: `.cache/runs/tests-in-parts.sh`, four parts side by side, all files that pytest collects (those in `pipelines/*/test` too).
- When a result changes a row of the table in the README, tell the lead, who keeps it.
- The watcher `jobs` misses the start of a job that is over within about 2 minutes, never its end.
