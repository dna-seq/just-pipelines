# Runner notes

First seated 2026-12-25. State as of 27 December, 08:07 CET. Finished runs are in `docs/RUN_LOG.md`, not here.

## Running or pending

The host names to leave out (`--exclude`) are in `.cache/runs/BAD_NODES`, two so far: one is 20 times too slow, on the other `dysgu` crashes. The rigger knows both; the administrators are told only through Anton.

- **Genomes**, folders `.cache/runs/2026-12-26-NAME`, limit 10 h, checkout `run-genomes` (`25e41d2`); a finished one: `bash .cache/runs/check-genome.sh JOB RUN_DIR SAMPLE [CHROMOSOME]` (seconds, login node).
  - Trio HG005 to HG007: finished, compared and logged. Script for a family: `.cache/validation/trio2/mendel.sh`.
  - PGA6 is finished and logged, it looks right: so the other 22 of Genom Austria run when their download is here (it waits in the queue, another seat's job). About 8 h and 46 GB each, sheet as `data/austria/PGA6.tsv`.
  - The three cats are logged.
- **R25, the male cat with the border between X and Y**: 7049095 (`.cache/runs/2026-12-27-FcatDNA1-border`, checkout `run-cat-border`, `567de7a`) runs since 05:40 on another node, about 9 h. The node of 7048529 is in `BAD_NODES`; put its name into every `--exclude`. 7048720 (`jp-node-hash`) reads reference and image there, here `ref.fa` begins edde2c12, `ref.fa.fai` a1dada39, `tools.sif` 6b15f9d5; different sums: tell the rigger, and Anton for the administrators.
  When it has finished: on X after 7,092,000 every call must have one allele, before it two; the autosomes should be the same as in the first run; then tell the lead.
- **R24, RAMPAGE** (155): the first five are logged. The other 150 in batches 2 to 16, checkout `run-rampage-rest` (`0a7cd53`), job ids in `.cache/runs/rampage-jobs.tsv` (batch, download, run), lists `data/encode-rampage/batchN.txt`, runs `.cache/runs/2026-12-26-RAMPAGE-bN`. A run that hits 3 h goes on when submitted again.
  For each batch: `quality.tsv` (`linker_left` must be 0), ENCODE's shares in `data/encode-rampage/encode-shares.tsv`, replicates: `bigtools bigwigtobedgraph --chrom 1` of `*.unique.*.bw` into one folder, then `cage-replicates.py`.
  After a download: `check-rampage-reads.sh BATCH`; all are checked. After a run: `rampage-batch.sh BATCH` (quality, ENCODE's share, replicates, genes of wrong organs), output kept as `batch-check.txt` in the run folder; `rampage-barcodes.sh BATCH...` for barcode and lane. **`unique` in `quality.tsv` is per trimmed read, ENCODE's share per raw read: never compare them.** From batch 9 on the table shows both per raw read. Stomach is in every library with barcode AGCCTA on flowcell D2H2TACXX (four so far): look for more in the later batches, none in 4 to 12.
  Batches 11, 12, 13 and 16 are logged (`log-b1112.py`, `log-b13.py`, `log-b16-d20.py`), all nine pairs as the test expects, on the fixed windows all but Karpas-422. After 14 and 15: the result over all pairs, and that no library lost a quarter to the filter so far, to the lead. **The prostate ENCSR655HUL (C8PV9ACXX lane 4) holds a little testis:** PRM1 1,435 per million, also DDX4, DAZL, SYCP3, INSL3; no other library of batches 3 to 11 has it (`testis.bed`). The two testes are in batch 14: compare how much, and their lane and barcode. A lung in that lane leaves 0.02 to 0.07 % of its level in its three neighbours; more testis than that is no spill of single reads. One gene over all libraries: `uv run --no-sync python .cache/runs/rampage-gene.py . SFTPC SFTPB` (genes of `organs.bed` only). The neural cells ENCSR612EAO lose 21 % to the filter. The aorta ENCSR632GYF has two files with two barcodes in one replicate, about twice ENCODE's reads: leave it out of the comparison per raw read. The test for each batch: `uv run --quiet --script .cache/runs/rampage-test.py N` after `rampage-batch.sh` and `rampage-barcodes.sh`; it also lists the reads lost to the filter.
  Batches 9 and 10 are logged (`log-b910.py` makes the entry). **Test written down in that entry for batches 11 to 16:** pairs with under 2 M different ends in one replicate, and pairs with `AGCCTA` and `CCCTCT`, should mostly agree under 0.6. `rampage-test.py` applies it. The batch's own agreement depends on the batch, so it also uses the fixed windows in `rampage-common-windows.csv` (from batches 1 to 10; `rampage-common.py` writes them anew, so do not run it), lower half up to 0.69. Per raw read: `python .cache/runs/rampage-raw-share-b9.py 11,12`; call the scripts with `bash`.
  **Without the filter for low quality:** done and logged (`quality-compare.py`); M059J too: all three expectations of the lead came true, so 100 becomes the default for RAMPAGE only; batches 11 to 16 go on with 40. After batch 16: a list for the lead of all libraries that lose a quarter of their reads or more, only they are made again. Its folder `.cache/runs/2026-12-27-RAMPAGE-quality-100`, checkout `run-rampage-quality`; `init-run.sbatch` hands further options to `init`.
  Stomach is always "probably"; `stomach-count.sh` counts it again in several ways.
  Where replicates disagree (under about 0.6), look at marker genes of tissues, as for ENCSR000AGK, whose replicate 1 also holds stomach. How much stomach is in AGK cannot be told well, the two stomachs of ENCSR000AGW differ too much.
- **R23, weak ENCODE experiments** (priority 2 of the list), checkout `run-short-reads` (`d9446d6`), `data/encode-weak/KIND`, ENCODE's complaints in `first.tsv` there. Histone, CAGE, ATAC-seq and the first five each of DNase-seq and TF ChIP-seq are done and logged.
  - **The rule since 27 December, 03:27** (the lead, message 655395176): only under 80 % aligned, a linker without its name, or `top1000` under 80 % is a `STOP`: then `scontrol hold 7044604 7044605 7044606 7044607`, look, ask the lead. ENCODE's share only describes: `fine`, `CARE`, `strongest peaks only`, `poor`. `q20`: our peaks with a q-value of 20 or more, the number to give for each sample (the lead, message 655395527). Add each finished run to both tables of the entry of 27 December.
    **Tell the lead when the first deep, weak experiment with two replicates has finished** (does replicate 2 find the weak peaks again?). Both replicates have over 130 million reads in part 3: ENCSR818JGZ (task 2, the first), 373BIX, 856NXV, 318PRQ, 855FOP, 820WLP, 224IYD; in part 4: 754LIN, 435NHO, 785BDQ, 136KEL, 705CNJ. The lead's script is `.cache/validation/deep-weak/replicates.py`.
    Part 3 (7044606) no longer waits for part 1, and runs only on `requeue`. The largest (224IYD, 136KEL, over 500 million reads) can pass the limit of 3 h: submit such a task again, it goes on.
    The old script is `dnase-verdict-second-rule.py`, its verdicts `verdict-second-rule.txt`. At most six run at once (limits 2, 2, 1, 1). `peaks-by-rank.py EXPERIMENT FILE` and `peaks-gc.py EXPERIMENT FILE` look closer at one.
  - The other 40 DNase-seq (the lead said yes; list `data/encode-weak/dnase-40.txt`): downloads 7044600 to 7044603, arrays 7044604 to 7044607 (`dnase-partN.txt`, folders `data/encode-weak/DNase-40-N`), checkout `run-weak-dnase` (`92477cf`), at most six at once.
    All downloads are checked. Parts 1 and 2 are complete, part 4 runs. Limit 3 h (longest so far 65 min); keep the 120 GB, one run used 89. `dnase-verdict.py` writes `verdict.txt` in the run folder. The watcher does not tell of tasks that end well: count the verdicts.
    Little aligned: look first for `N` at one base in whole tiles, as in ENCSR000EJR; if a second experiment has it, tell the lead, who then looks for a way to save such reads. Only ENCSR000EKK has a linker; four experiments have paired and single samples apart. One table for the lead at the end.
  - The other 32 TF ChIP-seq have not been fetched. Sheets by `fetch-split.sbatch`, one run for each experiment.
- `fetch` never changes the rows of a sheet that is there: move an old one away first, and check `adapter1` in the new one. `chromatin` takes the folder `references`, `ends` and `rna` take `references-rna`. Never search with `find` or `grep -r` over `.cache/runs` or the whole disk.

## Decided, nothing to do

- **The lead, 26 December:** the filter for low base quality stays, but since 27 December not for RAMPAGE; the sorter waits 30 minutes since `74736ca`: every new run starts from a checkout of `main` at that commit or later, those running or submitted stay as they are; KronGenome was told to leave out ENCSR000CIR and ENCSR000CIY.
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
- Reported to the tooling seat on 27 December (agent-chat, topic "kit defects"): `watchdog.py edit` refuses every edit because one line in the message ledger of 26 December begins with NUL bytes. Until it is mended, an error in a post needs a new post.
