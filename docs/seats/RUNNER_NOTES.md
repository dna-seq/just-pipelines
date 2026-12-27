# Runner notes

First seated 2026-12-25. State as of 27 December, 08:07 CET. Finished runs are in `docs/RUN_LOG.md`, not here.

## Running or pending

The host names to leave out (`--exclude`) are in `.cache/runs/BAD_NODES`, two so far: one is 20 times too slow, on the other `dysgu` crashes. The rigger knows both; the administrators are told only through Anton.

- **Genomes**, folders `.cache/runs/2026-12-26-NAME`, limit 10 h, checkout `run-genomes` (`25e41d2`); a finished one: `bash .cache/runs/check-genome.sh JOB RUN_DIR SAMPLE [CHROMOSOME]` (seconds, login node).
  - Trio HG005 to HG007: finished, compared and logged. Script for a family: `.cache/validation/trio2/mendel.sh`.
  - PGA6 is finished and logged, it looks right: so the other 22 of Genom Austria run when their download is here (it waits in the queue, another seat's job). About 8 h and 46 GB each, sheet as `data/austria/PGA6.tsv`.
  - The three cats are logged.
- **The bad node:** its name is in `BAD_NODES`; put it into every `--exclude`. 7048720 (`jp-node-hash`) reads reference and image there, here `ref.fa` begins edde2c12, `ref.fa.fai` a1dada39, `tools.sif` 6b15f9d5; different sums: tell the rigger, and Anton for the administrators.
  When it has finished: on X after 7,092,000 every call must have one allele, before it two; the autosomes should be the same as in the first run; then tell the lead.
- **Order since 27 December, 12:58 (the lead, message 655480718): RNA-seq (251) and PRO-cap (218) before eCLIP.** Each first a batch of ten, compared with ENCODE, then the speed told to the lead. Then all the others, with RAMPAGE's share: three or four runs of 16 cores and 64 GB; ask the lead for more with the measured speed.
  Lists, `table.tsv` (kind, reads, GB, million fragments, strand, sample, laboratory) and `todo.txt` in `data/encode-rna` and `data/encode-procap`. Scripts: `fetch-each.sbatch CHECKOUT FOLDER PIPELINE LIST`, then `run-each.sbatch CHECKOUT FOLDER LIST PIPELINE REFERENCES PREFIX` as an array, one run for each experiment; the watcher does not tell of tasks that end well.
  - **RNA-seq:** 232 can be fetched, 6.5 TB, 41,000 M fragments. The other 19 (Costello, UCSF) have no released reads: leave them out, say so in the log. Batch 1 is downloaded, runs by the workers below, folders `.cache/runs/2026-12-27-RNA-EXPERIMENT`, checkout `run-tracks-rna`. ENCODE names a strand for every one (one `forward`, ENCSR916YUR); the builder relies on us to measure it: put measured beside named into the log. Compare with `compare-encode-rna.py`; ENCODE's gene tables have to be fetched first.
  - **PRO-cap:** 218, 2.8 TB. `data/encode-procap/starts.tsv` has the most frequent base and its share at the first 16 places of every file. In the 214 of Yu's laboratory both reads begin with six mixed bases, as `fetch` takes it, but for ENCSR796JNK, where half of read 1 begins with `ATTGGC`: the place of the start stays right, the barcode is shorter. Files with many `GTGGAATTC` starts (ENCSR675RBN is the strongest) look like empty inserts, the adapter alone: expect fewer usable reads. The four of John Lis have a fixed barcode of 7 bases in read 1. The lead decided (655512106): run ENCSR261KBX and ENCSR604EBH (download 7054449 into `data/encode-procap/lis`, then `lis-sheet.py` writes their sheets and puts them on the list), leave out ENCSR149ZRX, ENCSR756TPG and for now ENCSR796JNK (its run had begun: mark it, do not use it).
  - **The workers** (Anton, 27 December, message 655482099: use all free nodes without GPUs, as fast as possible; the lead, 655482350: also `compute` with `itmz` and low priority, 8 cores). In `.cache/runs/pool`: `queue.tsv` is the list, first line first; `later.tsv` the 426 others. They were added on 27 December at 16:11, after eight RNA-seq and two PRO-cap experiments had agreed with ENCODE. Submit workers again as in `jobs.txt`, since they end after 10 minutes without work. An experiment starts only when its sheet is there. `done/ID` (seconds, cores), `failed/ID` (never tried again until this file is removed), `logs/ID.log`, `claim/ID/job`. `touch STOP` ends every worker after its experiment. After each run `init-run.sbatch` calls `check-run.sh RUN_DIR`, the lead's `check_run.py`, for the folders with `-RNA-`, `-PROcap-`, `-eCLIP-` and `-weak-DNase-` (the lead, messages 655488637 and 655499074; the check has a checkout of its own, `run-check`, so it can be renewed while runs go on). For the weak DNase-seq tell the lead of each verdict where `verdict.txt` or I would decide differently: put the lines of `results/checks.tsv` into the run log and look by hand at each one that is not `use`. A check that itself failed leaves a file in `unchecked/`. The first eCLIP batch began before this: call it by hand. PRO-cap runs with the checkout `run-pool` (`57c1536`), which warns about random bases that are not random. A worker of 3 hours leaves experiments of more than about 280 M fragments to those of 8 hours. `fetch-parts.sbatch` takes line N of `parts.tsv`; each experiment gets its sheet as soon as its reads are whole. **When small jobs do not start although `test` has room, look for a job of ours that stands before them there and does not fit:** it holds back all behind it. On 27 December that was the weak DNase-seq (120 GB); after `scontrol update JobId=7044607_[8-10] Nice=300` two workers started within a minute. `squeue -p test` shows the lower priority of `requeue` for a job sent to both partitions, so the order there is not what it looks like. A node of 40 cores takes one DNase task and one worker by memory. When the workers are done, give these three tasks `Nice=0` again. Measured with 8 cores: RNA-seq 85 M fragments an hour (eight runs), PRO-cap 240 (two runs), so about 590 hours of one worker for all. Log both in the entries `rna-krongenome` and `procap-krongenome`; `log-rna1.py` makes the RNA rows, `procap-theirs.py EXPERIMENT...` fetches ENCODE's tracks for `compare-procap.sh`. Downloads: four jobs together 93 MB a second, so about 27 h for all 9 TB. ENCODE's gene table may come from only one of several technical replicates (ENCSR071ZMO: 28.5 of 42.6 M pairs), look at its `derived_from` when the counts differ.
- **eCLIP, 246 experiments** (the lead, 27 December, message 655480165; Anton wants KronGenome on our tracks soon): lists and `table.tsv` (protein, cells, reads, input, GB) in `data/encode-eclip`, `todo.txt` all 246, checkout `run-eclip` (`2ce7b9e`), job ids `.cache/runs/eclip-jobs.tsv`, together 850 GB. Batch 1 (`batch1.txt`): download 7052453, run 7052457 in `.cache/runs/2026-12-27-eCLIP-b1`, 16 cores and 64 GB as RAMPAGE had.
  Then: compare with ENCODE (`compare-encode-eclip.sbatch EXPERIMENT RUN_DIR CONTROL MOTIF`; ENCODE's JSON files are there), motifs TARDBP TGTGT, HNRNPK CCC, RBFOX2 GCATG, QKI ACTAA, PUM2 TGTA, PTBP1 TTCTT, HNRNPL ACACA; HNRNPU has none. Tell the lead: is it good, and how long all take. If good, the rest in batches. The log says which to leave out and why. After it RNA-seq (251) and PRO-cap (218), unless KronGenome's builder wants another order.
  Four experiments where ENCODE does not say where the random barcode is, seen in the reads: ENCSR903PRV replicate 1, ENCSR739VVT both, ENCSR693JWP replicate 2: `umi` `read2-10`, `trim1` 7; ENCSR979EWD (STAU2) both: `read2-10`, `trim1` 11. Fill these into their sheet, their other replicates stay `name`.
- **R24, RAMPAGE** (155): all finished and logged, the last on 27 December; nothing open. Runs `.cache/runs/2026-12-26-RAMPAGE-bN`, lists `data/encode-rampage/batchN.txt`, checkout `run-rampage-rest` (`0a7cd53`).
  Do not use: the prostate ENCSR655HUL (testis of the same donor), replicate 1 of ENCSR000AGK, AGX, and of the frontal cortex and the skin of batch 2 (stomach, always "probably"), replicate 2 of ENCSR765LMM (nearly empty).
  For questions: `rampage-test.py N` (agreement of pairs, fixed windows; never run `rampage-common.py`, it writes the windows anew), `rampage-gene.py . GENE...` (one gene of `organs.bed` over all libraries), `testis-share.py`. **`unique` in `quality.tsv` is per trimmed read, ENCODE's share per raw read: never compare them.** ENCSR632GYF, ENCSR880BIV and ENCSR970OWZ join two pairs of files in one replicate.
  The filter for low quality: 100 is now the default for RAMPAGE only; no library of batches 11 to 16 loses a quarter to the old one, KHH and M059J are done.
- **R23, weak ENCODE experiments** (priority 2 of the list), checkout `run-short-reads` (`d9446d6`), `data/encode-weak/KIND`, ENCODE's complaints in `first.tsv` there. Histone, CAGE, ATAC-seq and the first five each of DNase-seq and TF ChIP-seq are done and logged.
  - **The rule since 27 December, 03:27** (the lead, message 655395176): only under 80 % aligned, a linker without its name, or `top1000` under 80 % is a `STOP`: then `scontrol hold 7044604 7044605 7044606 7044607`, look, ask the lead. ENCODE's share only describes: `fine`, `CARE`, `strongest peaks only`, `poor`. `q20`: our peaks with a q-value of 20 or more, the number to give for each sample (the lead, message 655395527). Add each finished run to both tables of the entry of 27 December.
    **Tell the lead when the first deep, weak experiment with two replicates has finished** (does replicate 2 find the weak peaks again?). Both replicates have over 130 million reads in part 3: ENCSR818JGZ (task 2, the first), 373BIX, 856NXV, 318PRQ, 855FOP, 820WLP, 224IYD; in part 4: 785BDQ, 136KEL, 705CNJ (754LIN and 435NHO are done and told, both well enriched; so a weakly enriched pair is what is still wanted). Run `replicates-pairs.py EXPERIMENT...`. The lead's script is `.cache/validation/deep-weak/replicates.py`.
    Part 3 (7044606) no longer waits for part 1, and runs only on `requeue`. The largest (224IYD, 136KEL, over 500 million reads) can pass the limit of 3 h: submit such a task again, it goes on.
    The old script is `dnase-verdict-second-rule.py`, its verdicts `verdict-second-rule.txt`. At most six run at once (part 4 has a limit of 2 since 27 December, 10:36, one for each node of `test`). `peaks-by-rank.py EXPERIMENT FILE` and `peaks-gc.py EXPERIMENT FILE` look closer at one.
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
