# Runner notes

First seated 2026-12-25. State as of 27 December, 21:10 CET. Finished runs are in `docs/RUN_LOG.md`, not here.

## Running or pending

The host names to leave out (`--exclude`) are in `.cache/runs/BAD_NODES`, two so far: one is 20 times too slow, on the other `dysgu` crashes. The rigger knows both; the administrators are told only through Anton.

- **Genomes**, folders `.cache/runs/2026-12-26-NAME`, limit 10 h, checkout `run-genomes` (`25e41d2`); a finished one: `bash .cache/runs/check-genome.sh JOB RUN_DIR SAMPLE [CHROMOSOME]` (seconds, login node).
  - Trio HG005 to HG007: finished, compared and logged. Script for a family: `.cache/validation/trio2/mendel.sh`.
  - PGA6 is finished and logged, it looks right: so the other 22 of Genom Austria run when their download is here (it waits in the queue, another seat's job). About 8 h and 46 GB each, sheet as `data/austria/PGA6.tsv`.
  - The three cats are logged.
- **The bad node:** its name is in `BAD_NODES`; put it into every `--exclude`. 7048720 (`jp-node-hash`) reads reference and image there, here `ref.fa` begins edde2c12, `ref.fa.fai` a1dada39, `tools.sif` 6b15f9d5; different sums: tell the rigger, and Anton for the administrators.
- **KronGenome's list, order since 27 December (the lead, message 655480718): RNA-seq and PRO-cap, then eCLIP.** Anton (655482099) wants it as fast as possible on every free node without a GPU; the lead (655482350): also `compute` with `itmz`, 8 cores, low priority.
  Lists, `table.tsv` (kind, reads, GB, million fragments, strand, sample, laboratory) and `todo.txt` in `data/encode-rna` and `data/encode-procap`. Run folders `.cache/runs/2026-12-27-RNA-EXPERIMENT` and `-PROcap-EXPERIMENT`. Log entries `rna-krongenome` and `procap-krongenome`.
  - **RNA-seq:** 232 of 251 can be made (19 have no released reads, logged), checkout `run-tracks-rna` (`a279c26`). Put the strand by ENCODE beside the measured one, the builder relies on it. ENCODE's tables: `rna-theirs.py EXPERIMENT...` (needs ENCODE's JSON in `.cache/runs/encode/json`), then `compare-encode-rna.py`; two replicates that disagree: `rna-pair.py EXPERIMENT`. `log-rna1.py` shows how the rows are made. ENCODE's table may come from only one of several technical replicates: look at its `derived_from` when the counts differ.
    The brain ENCSR274JRR: use `2026-12-27-RNA-ENCSR274JRR-larger`, logged. A small job behind one of ours that does not fit: give the large one `Nice=60`.
  - **PRO-cap:** 215 of 218, checkout `run-pool` (`57c1536`). `procap-theirs.py EXPERIMENT...` fetches ENCODE's tracks, `compare-procap.sh EXPERIMENT RUN_DIR 1` compares. Left out by the lead (655512106): ENCSR149ZRX, ENCSR756TPG, and for now ENCSR796JNK (its run had begun: do not use it). ENCSR261KBX and ENCSR604EBH run with sheets of their own, `data/encode-procap/lis`. `data/encode-procap/starts.tsv`: base shares at the start of every file; many `GTGGAATTC` (ENCSR675RBN most) means empty inserts.
  - **The workers**, `.cache/runs/pool`: they take the first line of `queue.tsv` whose sheet is there and that nobody has. `claim/ID/job`, `done/ID` (million fragments, seconds, cores), `failed/ID` (not tried again until the file is removed), `logs/ID.log`; `touch STOP` ends each after its experiment. Job ids and the two kinds in `jobs.txt`: `worker.sbatch` on `test,requeue` (3 h, 24 tasks) and on `compute` (8 h, 6 tasks). **They end by themselves after their time or 10 minutes without work: submit new ones as long as the list has lines that are not done.**
    `fetch-parts.sbatch` (7052804, 40 parts of `parts.tsv`, three at once) downloads the others; each experiment gets its sheet as soon as its reads are whole. A part that hits 3 h: submit that task again.
    **A worker asks for 48 GB since 27 December, 16:48** (the largest step declares 48 GB and runs alone on 8 cores): most nodes with idle cores have no memory left, so 48 instead of 64 GB finds room more often. `scontrol update` wants megabytes, `MinMemoryNode=49152`.
    **Logging is one command:** `procap-theirs.py` or `rna-theirs.py EXPERIMENT...` for ENCODE's files, then `uv run python .cache/runs/log-pool.py` shows the rows of all that are done and not in the log, `--write` adds them; look by hand at `??` lines, then correct the numbers in the headlines and in `RUN_STATUS.md`. ENCODE published some PRO-cap reads twice (2022 and 2025, HCT116); the script then compares with each set alone. `pool/not-logged` names those left out. For an eCLIP batch: `eclip-compare-batch.sh BATCH.txt RUN_DIR`.
    Speed with 8 cores (`python pool/eta.py` counts again): RNA-seq 88 M fragments an hour, PRO-cap 220, 568 hours of one worker left on 27 December, 16:58; Anton has this number (655519371); downloads 93 MB a second, 27 h.
  - **Every run ends with the lead's verdict** (`check-run.sh`, checkout `run-check`, renewed on 27 December, 18:46, to `7c8837e` with the lead's check for DNA in RNA-seq, all 18 RNA-seq runs checked again; renew it with `git checkout --detach origin/main`): `results/checks.tsv`. Look by hand at each one that is not `use`, tell the lead where I decide differently. `unchecked/` holds runs whose check failed. For the weak DNase-seq too; the first eCLIP batch is checked too.
  - **When small jobs do not start although `test` has room, a job of ours that does not fit stands before them** and holds back all behind it (the weak DNase-seq with 120 GB: `Nice=300` on 7044607_[8-10], set it back to 0 when the workers are done). For a job sent to both partitions `squeue` shows the lower priority of `requeue`. The first tasks of a worker array start sooner after `scontrol update JobId=ID_[N] Partition=test`; at most one or two that fit, else they block the lead's tests.
- **eCLIP, 246 experiments** (the lead, 27 December, message 655480165; Anton wants KronGenome on our tracks soon): lists and `table.tsv` (protein, cells, reads, input, GB) in `data/encode-eclip`, `todo.txt` all 246, checkout `run-eclip` (`2ce7b9e`), job ids `.cache/runs/eclip-jobs.tsv`, together 850 GB. Batch 1 (`batch1.txt`): download 7052453, run 7052457 reached 3 h with all alignments done and goes on as 7054276, `.cache/runs/2026-12-27-eCLIP-b1`.
  Then: compare with ENCODE (`compare-encode-eclip.sbatch EXPERIMENT RUN_DIR CONTROL MOTIF`; ENCODE's JSON files are there), motifs TARDBP TGTGT, HNRNPK CCC, RBFOX2 GCATG, QKI ACTAA, PUM2 TGTA, PTBP1 TTCTT, HNRNPL ACACA; HNRNPU has none. Tell the lead: is it good, and how long all take. If good, the rest in batches. The log says which to leave out and why. The other 236 come after RNA-seq and PRO-cap, by the same workers.
  **Libraries of 2015 (74 of 246) find only 92 to 93 % of ENCODE's places; suspect: the filter for low base quality, which takes 16 to 18 % of their reads.** The trace of ENCSR268ETU replicate 1 (7055102; its last table failed, `eclip-trace-reads.py` and `eclip-un-show.py` replace it) shows more than one cause: of the missing reads 31 % low quality, 11 % over 5 `N`, 47 % not aligned; a fifth of those keep a linker (`GATCTATGACC` at the start of read 1, its reverse at the end of read 2). **The cut is there since `f036c25`, checkout `run-eclip-linker` (the lead, 655541572).** Tested and logged (`eclip-2015`): ENCODE's places 93.1 %, linkers cut 94.1 %, without the filter 95.6 %; **both changes are on `main` since `505e89c`, checkout `run-eclip-both`.** With both ENCSR268ETU has 96.5 % and ENCSR584TCR 96.1 % (logged, `eclip-2015`). **All other 243 are in the workers' list** (`pool/eclip.tsv`, the last lines of `queue.tsv`; run folders `2026-12-27-eCLIP-ID`): seven of batch 1 again, 24 single, 212 paired (download 7055674 after 7052804, folders and lists `paired-part1` to `18`). Four experiments without a known barcode, below, probably become `look.ID.tsv`: fill the sheet in and name it `samples.ID.tsv`. ENCSR187VEQ and ENCSR953ZOA stay from batch 1; the old filter took only 0.12 % of their reads.
  New workers since 27 December, 20:50: 7056158 (72 short) and 7056157 (24 long, six at once since 22:50), enough for about 30 December.
  Time for all eCLIP: Anton and the lead were told 30 or 31 December (27 December, 20:50): 485 worker hours for RNA-seq and PRO-cap, 140 to 220 for eCLIP, 11 workers.
  **The other 24 with single reads** (`single.txt`, folder `single`): download 7055427 by `fetch-eclip.sbatch` (keeps an experiment and its input in one sheet, which `split-each.py` would not; a sheet it refuses is `look.ID.tsv`), Run folders `2026-12-27-eCLIP-ID`. **Logging all eCLIP of the workers' list is one command:** `uv run python .cache/runs/eclip-new.py` fetches ENCODE's JSON and submits the comparison of each finished one once (`eclip-rest-compare.tsv`); called again it shows the rows, `--write` adds them to the entry `eclip-krongenome-rest`, which must be written first, with the table's head as in `eclip-krongenome`. Batch 1 has finished (4 h 40 min with 16 cores) and is logged whole (`eclip-krongenome`; the last column of its table is from `eclip-replicates.py`). The lead's linker test passed with the change (7055279) and failed without it, as it must (7055280).
  **`replicates_agree` says little for eCLIP** (rank correlation over 37 to 994 windows). Use `eclip-replicates.py RUN_DIR EXPERIMENT OTHER_SAMPLE` from the checkout `run-check` (seconds; the control is an unrelated protein); `check_run.py` has this measure since `b242851`. `eclip-extra-places.py RUN_A RUN_B EXPERIMENT INPUT MOTIF` tells whether places that only one run has carry the motif.
  Four experiments where ENCODE does not say where the random barcode is, seen in the reads: ENCSR903PRV replicate 1, ENCSR739VVT both, ENCSR693JWP replicate 2: `umi` `read2-10`, `trim1` 7; ENCSR979EWD (STAU2) both: `read2-10`, `trim1` 11. Fill these into their sheet, their other replicates stay `name`.
- **R24, RAMPAGE** (155): all finished and logged, the last on 27 December; nothing open. Runs `.cache/runs/2026-12-26-RAMPAGE-bN`, lists `data/encode-rampage/batchN.txt`, checkout `run-rampage-rest` (`0a7cd53`).
  Do not use: the prostate ENCSR655HUL (testis of the same donor), replicate 1 of ENCSR000AGK, AGX, and of the frontal cortex and the skin of batch 2 (stomach, always "probably"), replicate 2 of ENCSR765LMM (nearly empty).
  For questions: `rampage-test.py N` (agreement of pairs, fixed windows; never run `rampage-common.py`, it writes the windows anew), `rampage-gene.py . GENE...` (one gene of `organs.bed` over all libraries), `testis-share.py`. **`unique` in `quality.tsv` is per trimmed read, ENCODE's share per raw read: never compare them.** ENCSR632GYF, ENCSR880BIV and ENCSR970OWZ join two pairs of files in one replicate.
  The filter for low quality: 100 is now the default for RAMPAGE only; no library of batches 11 to 16 loses a quarter to the old one, KHH and M059J are done.
- **R23, weak ENCODE experiments** (priority 2 of the list), checkout `run-short-reads` (`d9446d6`), `data/encode-weak/KIND`, ENCODE's complaints in `first.tsv` there. Histone, CAGE, ATAC-seq and the first five each of DNase-seq and TF ChIP-seq are done and logged.
  - **The rule since 27 December, 03:27** (the lead, message 655395176): only under 80 % aligned, a linker without its name, or `top1000` under 80 % is a `STOP`: then `scontrol hold 7044604 7044605 7044606 7044607`, look, ask the lead. ENCODE's share only describes: `fine`, `CARE`, `strongest peaks only`, `poor`. `q20`: our peaks with a q-value of 20 or more, the number to give for each sample (the lead, message 655395527). Add each finished run to both tables of the entry of 27 December.
    **Tell the lead when the first deep, weak experiment with two replicates has finished** (does replicate 2 find the weak peaks again?). Both replicates have over 130 million reads in part 3: ENCSR818JGZ (task 2, the first), 373BIX, 856NXV, 318PRQ, 855FOP, 820WLP, 224IYD; in part 4: 136KEL, 705CNJ (754LIN, 435NHO and 785BDQ are done, all well enriched; so a weakly enriched pair is what is still wanted). Run `replicates-pairs.py EXPERIMENT...`. The lead's script is `.cache/validation/deep-weak/replicates.py`.
    Part 3 (7044606) no longer waits for part 1, and runs only on `requeue`. The largest (224IYD, 136KEL, over 500 million reads) can pass the limit of 3 h: submit such a task again, it goes on.
    The old script is `dnase-verdict-second-rule.py`, its verdicts `verdict-second-rule.txt`. At most six run at once (part 4 has a limit of 2 since 27 December, 10:36, one for each node of `test`). `peaks-by-rank.py EXPERIMENT FILE` and `peaks-gc.py EXPERIMENT FILE` look closer at one.
  - The other 40 DNase-seq (the lead said yes; list `data/encode-weak/dnase-40.txt`): downloads 7044600 to 7044603, arrays 7044604 to 7044607 (`dnase-partN.txt`, folders `data/encode-weak/DNase-40-N`), checkout `run-weak-dnase` (`92477cf`), at most six at once.
    All downloads are checked. Parts 1 and 2 are complete, part 4 runs. Limit 3 h (longest so far 1 h 40 min); keep the 120 GB, one run used 89. `dnase-verdict.py` writes `verdict.txt` in the run folder. The watcher does not tell of tasks that end well: count the verdicts.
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
