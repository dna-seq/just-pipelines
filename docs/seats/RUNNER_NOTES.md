# Runner notes

First seated 2026-12-25. State as of 26 December, 14:10 CET. Finished runs are in `docs/RUN_LOG.md`, not here.

## Running or pending

- **UK genomes** (`dna`, 16 cores, limit 10 h, one job for each folder, never a second one on it):
  uk4CA868 7037033, the last one, runs, checkout `run-kill-2` (`f59c57a`), folders `.cache/runs/2026-12-26-uk...`.
  Check each with `.cache/runs/check-genome.sh JOB RUN_DIR SAMPLE [CHROMOSOME]` (seconds, login node), a row in the log entry "the last seven UK genomes"; uk174659, uk481F67, uk33D02F, uk0C72FF, uk1097F9 and uk85AA3B are in it. Anton has the time of uk740176 (topic genomics), the promise is kept.
- **Twelve more genomes**, folders `.cache/runs/2026-12-26-NAME`, limit 10 h. PGA6 7041451 runs with the checkout `run-kill-2` (sheet without sex; its BAM looks like XX).
  With the checkout `run-genomes` (`25e41d2`, faster DeepVariant): HG005 7041774, HG006 7041775, HG007 7041776 (reads in `data/trio2`, all six checksums right);
  dogs COL006_WGS and COL008_WGS (both run), COL102_WGS, Dalmatian01, E419 7041777 to 7041781; cats 5165_Toothless, FcatDNA1, SAMD00621764 7041782 to 7041784.
  The trio: `validate.sbatch` with the truth of HG005 to HG007, then `mendel.sh`. DeepVariant was trained on several of these people, HG003 was kept out: say so beside the scores.
- **PRO-cap (R22)**: all four done and logged, the lead has the folders.
- **R23, weak ENCODE experiments**, first five of each kind, `data/encode-weak/KIND`, `first.tsv` there has ENCODE's complaints. The whole list: `for-just-pipelines/human-experiments-in-priority-order.tsv` in KronGenome's scratch folder, priority 2.
  Histone, CAGE and ATAC-seq are done and logged, folders `.cache/runs/2026-12-26-weak-KIND`. CAGE is not weak: ENCODE did not cut the linkers. The histone experiment is weak, also with the right length of the fragments. The other three CAGE experiments run under R24.
  Report for each whether our quality numbers show the weakness. Run each experiment of ATAC-seq in its own sheet, else the common peaks mix cell types.
- **R24, CAGE and RAMPAGE**: checkout `run-cage-linkers` (`33da3a7`). First ENCSR000CKM, CLE and CLF: download 7043204 to `data/encode-weak/CAGE-2`, run 7043205 in `.cache/runs/2026-12-26-weak-CAGE-2`. Check `linker_left` = 0, then the other 58 CAGE (priority 5 and 6 of the list), then 155 RAMPAGE (priority 4).
  The list is `for-just-pipelines/human-experiments-in-priority-order.tsv` in KronGenome's scratch folder, column `assay`. For each library: share in one place, ours beside ENCODE's (`Uniquely mapped reads number` by `Number of input reads` in the JSON). Never search with `find` or `grep -r` over `.cache/runs` or the whole disk.
- **SRSF1 and RBFOX2 again (R22)**: done and logged. The folder for KronGenome is `.cache/runs/2026-12-26-eclip-ENCSR321PWZ-cut`.
- Kit v0.8.17 is held until the daily batch, 26 December 20:10 CET; then `move-to-tag.py --take` of the newest release, when the watchdog says so.

## Waits for the lead, then to do

- **DNase-seq and TF ChIP-seq, all five of each**: downloaded, not run (7042097 cancelled before its start). The lead builds a lower score limit for short reads, columns for adapters and the old quality scale in `chromatin`; until it is on `main`, start no weak experiment with reads under 40 bases. Four DNase experiments carry the linker `TCGTATGCCGTCTTCTGCTTG`. The test is in the log entry of R22. Look at the first reads of every old experiment before a run: linker, length, scale of the qualities.
- **Aligners**: decided by Anton on 26 December, we stay with bwa-mem3; the lead only posts a short table of speed. Nothing for me.
- The two SRSF1 folders of 26 December without `-cut` are not for KronGenome.

The lead has the tracks of all finished ENCODE runs.

## Comparing an ENCODE run

- Peaks: `.cache/runs/compare-encode-peaks.sh EXPERIMENT RUN_DIR` (login node, seconds); `.cache/runs/peaks-by-strength.py OURS THEIRS` shows whether the missing ones are weak, and with the two swapped whether our additional ones are.
- eCLIP: `sbatch compare-encode-eclip.sbatch EXPERIMENT RUN_DIR CONTROL MOTIF|-`; places we share of ENCODE's = (ours + theirs - all) / theirs, from the three "bases" numbers.
- RNA: `uv run --script .cache/runs/compare-encode-rna.py RUN_DIR SAMPLE ENCODE_TABLE .cache/runs/2026-12-25-seqc A`; the last two are the unrelated control. ENCODE's field for the strand can be wrong: measure it.
- When reads are missing: `.cache/validation/eclip-srsf1` traces ENCODE's reads through our run (`trace.sbatch`, `classify.py`, `tails.py`).

## Later

- The other 22 of Genom Austria (their download waits in the queue as another seat's job), more of the Personal Genome Project UK.
- After a run on a genome with a truth set: `.cache/runs/validate.sbatch CHECKOUT CALLS_VCF OUT [CHROMOSOME]`, whole and chromosome 20. Trio: `.cache/validation/trio/mendel.sh CHROMOSOME...`.
- A download: `.cache/runs/fetch-retry.sbatch`, again when the limit stops it. A `.part` file can have holes: measure with `du`.

## Decided by Anton

- 26 December: do not fight for the very small gap to Google's published numbers, which may be Google's own mistake; process many genomes for validation now. The lead was asked to write it into the decisions.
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
