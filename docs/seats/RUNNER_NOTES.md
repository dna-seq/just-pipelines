# Runner notes

First seated 2026-12-25. State as of 26 December, 20:17 CET. Finished runs are in `docs/RUN_LOG.md`, not here.

## Running or pending

- **UK genomes**: all finished and logged. uk4CA868 has reads of 100 bases, the others 150. Check a finished genome with `bash .cache/runs/check-genome.sh JOB RUN_DIR SAMPLE [CHROMOSOME]` (seconds, login node).
- **Twelve more genomes**, folders `.cache/runs/2026-12-26-NAME`, limit 10 h. PGA6 7041451 runs with the checkout `run-kill-2` (sheet without sex; its BAM looks like XX).
  With the checkout `run-genomes` (`25e41d2`, faster DeepVariant): HG005 7041774, HG006 7044982 (7041775 failed: a slow node; nodes to leave out are in `.cache/runs/BAD_NODES`, put them into `--exclude`), HG007 7041776 (reads in `data/trio2`, all six checksums right);
  dogs COL102_WGS, Dalmatian01, E419 7041779 to 7041781 (COL102 is logged, as are COL006 and COL008; for the others compare inversions under 250 bases, translocations and `frac_chimeras`, the others go into their table: `check-genome.sh` with chromosome 1, `sv-sizes.sh`); cats wait for cores: 5165_Toothless, FcatDNA1, SAMD00621764 7041782 to 7041784.
  The trio: `validate.sbatch` with the truth of HG005 to HG007: `validate-any.sbatch CHECKOUT VCF OUT PERSON [20]`, results in `.cache/validation/trio2`; HG005 is 7045103 (whole) and 7045104 (chromosome 20). Then `mendel.sh`, whose paths and names are still those of HG002 to HG004. DeepVariant was trained on several of these people, HG003 was kept out: say so beside the scores.
- **R25, the male cat again with the border between X and Y** (`3e9ec81` or later): when FcatDNA1 (7041783) has finished, from its CRAM file, steps in `docs/RUNS.md`. SAMD00621764: look at its sex first. Low priority, after the genomes and the DNase-seq runs.
- **PRO-cap (R22)**: all four done and logged, the lead has the folders.
- **R23, weak ENCODE experiments**, first five of each kind, `data/encode-weak/KIND`, `first.tsv` there has ENCODE's complaints. The whole list: `for-just-pipelines/human-experiments-in-priority-order.tsv` in KronGenome's scratch folder, priority 2.
  Histone, CAGE and ATAC-seq are done and logged, folders `.cache/runs/2026-12-26-weak-KIND`. CAGE is not weak: ENCODE did not cut the linkers. The histone experiment is weak, also with the right length of the fragments. The other three CAGE experiments run under R24.
  Report for each whether our quality numbers show the weakness. Run each experiment of ATAC-seq in its own sheet, else the common peaks mix cell types.
- **R24, CAGE and RAMPAGE**: checkout `run-cage-linkers` (`33da3a7`). The first three are done and logged. The other 58 CAGE are done and logged, runs `.cache/runs/2026-12-26-CAGE-bN`; ENCSR000CIY shows no starts of RNA. ENCSR000CIR is cut to 26 bases and poor, not shifted. In our tracks the chromosome is called `1`, not `chr1`. When all have `linker_left` = 0: 155 RAMPAGE (priority 4 of the list).
  The list is `for-just-pipelines/human-experiments-in-priority-order.tsv` in KronGenome's scratch folder, column `assay`. For each library: share in one place, ours beside ENCODE's (`.cache/runs/encode-cage-share.py EXPERIMENT...`, from the saved JSON, fetched first). Never search with `find` or `grep -r` over `.cache/runs` or the whole disk.
- **RAMPAGE (R24)**, first five (AEI, AER, AGJ, AGK, AGL): download 7044703 into `data/encode-rampage/batch1`, checkout `run-rampage` (`c362a20`). Then check `trim1` = 9 and the linker in the sheet, and start `init-run.sbatch` with `ends` and `references-rna`, 16 cores and 64 GB as for CAGE. ENCSR000AER is in `docs/VALIDATION.md` already, a control.
- **SRSF1 and RBFOX2 again (R22)**: done and logged. The folder for KronGenome is `.cache/runs/2026-12-26-eclip-ENCSR321PWZ-cut`.
- The kit is at v0.8.19 since 26 December, 20:14; the lead commits the pin.

- **Weak DNase-seq and TF ChIP-seq (R23)**: run with the checkout `run-short-reads` (`d9446d6`), one run for each experiment, sheets by `fetch-split.sbatch` (`samples.EXPERIMENT.tsv`), folders `.cache/runs/2026-12-26-weak-DNase-EXPERIMENT` and `-TF-`. Jobs 7043616 to 7043620 (DNase) and 7043621 to 7043625 (TF).
  `fetch` keeps the rows of a sheet that is there, also when they lack a linker, though it prints that it set one: move an old sheet away before, and check `adapter1` in the new one. Written again so on 26 December, 18:15; the lead knows.
  All five DNase ones are logged. If a DNase run aligns little, look for `N` at one base in whole tiles (EJR: `N` at base 8 loses 10 % of the reads; the lead was told). The five TF ones are logged; 7044953 is APM again with the good control for both replicates (`-control2`), its result goes into APM's entry. The other 32 TF ChIP-seq have not been fetched. For each: `dnase-verdict.py`, `dnase-sets.py` (ENCODE's sets), `peaks-fifths.sh` against ENCODE's larger set. The lead already ran EJX once (`docs/VALIDATION.md`).
  Look at the column `aligned` in `quality.tsv` (under 0.5 the align log warns). FOXP2 (ENCSR000BGB) will have almost no peaks, its input is too shallow. The first DNase experiment with a linker, ENCSR000EIP, is logged. The lead said yes to the other 40 (list `data/encode-weak/dnase-40.txt`): downloads 7044600 to 7044603, arrays 7044604 to 7044607 (parts 1 to 4, `dnase-partN.txt`, folders `data/encode-weak/DNase-40-N`), checkout `run-weak-dnase` (`92477cf`), at most six at once.
  Each run ends with `dnase-verdict.py` (`verdict.txt` in the run folder); it fails when no linker is named for a linker library, when under 80 % align or under 80 % of ENCODE's strict peaks are found: then stop the rest and tell the lead. After each download look for WARNING in `logs/jp-fetch-DNase-p*.log`. One table for the lead at the end. Only ENCSR000EKK has a linker; four experiments have paired and single samples apart. With one replicate `compare-encode-peaks.sh` fails: call `scripts/compare_peaks.py OURS ENCODE_BED` for each set. `chromatin` takes the folder `references`, `ends` and `rna` take `references-rna`.

## Decided, nothing to do

- **Aligners**: decided by Anton on 26 December, we stay with bwa-mem3; the lead only posts a short table of speed. Nothing for me.
- The two SRSF1 folders of 26 December without `-cut` are not for KronGenome.

The lead has the tracks of all finished ENCODE runs.

## Comparing an ENCODE run

- Peaks: `.cache/runs/compare-encode-peaks.sh EXPERIMENT RUN_DIR` (login node, seconds); `.cache/runs/peaks-by-strength.py OURS THEIRS` shows whether the missing ones are weak, and with the two swapped whether our additional ones are.
- eCLIP: `sbatch compare-encode-eclip.sbatch EXPERIMENT RUN_DIR CONTROL MOTIF|-`; places we share of ENCODE's = (ours + theirs - all) / theirs, from the three "bases" numbers.
- CAGE: ENCODE's share of reads in one place for the 58 is in `data/encode-cage/encode-shares.tsv` (11 to 74 %, none nearly empty). Replicates: chromosome 1 of each `*.unique.*.bw` by `bigtools bigwigtobedgraph` (image `chromatin`) into one folder, then `uv run --script .cache/runs/cage-replicates.py FOLDER`; `cage-depth-alone.py` tells depth from a real difference, its pairs are written in the file.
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
