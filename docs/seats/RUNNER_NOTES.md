# Runner notes

First seated 2026-12-25. State as of 22:50 CET that day.

## Running or pending

- R8 is cancelled: `requeue` started none of our jobs in over two hours. `test` has mostly an idle node, `itmz` is often at its 320 cores.
- All downloads are complete. For another: `.cache/runs/fetch-retry.sbatch` with the checkout `run-fetch-2`, again when the limit stops it. A `.part` file can have holes: measure with `du`.
  The sheets with the sex, from RM14: `data/trio/parents.tsv`, `data/dogs/dogs.tsv` and `data/cats/cats.tsv` (the Russian Blue is unknown).
- R12 is finished: human, dog and cat are ready for `dna`, the human one for `methylation` too.
- R15 is finished, results in `.cache/runs/2026-12-25-emseq/results`.
- `just-pipelines reference` builds only what is missing since `aeee97f`. With an older checkout it can build `references/human` again, under a run that uses it.
- R18: `rna` on SEQC is finished, folder `.cache/runs/2026-12-25-seqc`, checkout `run-rna-seqc`, own sheet `data/seqc/seqc-abcd.tsv`, since each download writes `samples.tsv`
  anew. The check of the mixtures is `check_mixtures.py` in the run folder. Its index is in `.cache/runs/references-rna`.
- R19: `chromatin` is finished, folder `.cache/runs/2026-12-25-atac`, checkout `run-atac`, sheet `data/atac/gm12878.tsv`. Peaks are compared with `scripts/compare_peaks.py` now.
- Coverage tracks, the lead's order of 12:28, checkout `run-cov-main` (`00cacee`): simulated tests passed, SEQC is finished and checked
  (`.cache/runs/2026-12-25-seqc-tracks`). Anton allowed me 48 cores on `compute` instead of 16
  (13:28, topic human decisions); always with `--nice=100`. Tell the lead both `results/coverage` folders, for the builder of KronGenome.
- All five simulated tests passed at `92ee9a6`.
- ATAC-seq with all eight runs, HG003 and HG004: done and logged. Folders `.cache/runs/2026-12-25-atac-deep`, `-hg003`, `-hg004`.
  Whether a child fits its parents: `.cache/validation/trio/mendel.sh CHROMOSOME...`, with `SLURM_CPUS_PER_TASK=3` and `nice`, one minute for all.
- `nanopore` on chromosome 20 of HG002 is finished and logged; reads by `.cache/runs/slice-ont.sbatch`. Folder `.cache/runs/2026-12-25-ont20`, checkout
  `run-ont20`, sheet `data/ont-hg002-chr20/samples.tsv`. Against the truth, 3 % of the SNVs are missed, nearly all as `NoCall`, because
  the depth is over about 65x (`.cache/validation/ont-nocall-test`). At half depth 29 are missed
  instead of 2,138; the lead builds a limit of 55x. The limit is on `main`: the repeat is 7029355,
  folder `.cache/runs/2026-12-25-ont20-limit`, checkout `run-ont-limit`. Finished in 3 h 14 min; compared and logged, in `.cache/validation/our-HG002-ont-chr20-limit`.
- `dna` on simulated data passed at `71f21d7`, as the lead asked before R13. After R13: `scripts/validate_variants.py`, whole and with `--only 20`, about 16 minutes
  on 16 cores, as two jobs at the same time with `.cache/runs/validate.sbatch CHECKOUT CALLS_VCF OUT [CHROMOSOME]` (not yet run); the true variants are the files of version 4.2.1 that just-dna-curation listed.
- R13, HG002 is finished: folder `.cache/runs/2026-12-25-hg002`, checkout `run-r13-parts`. Compared with the truth and reported: passed.
- A whole genome with `dna` takes more than 3 hours: queue three jobs in `test` with `.cache/runs/run.sbatch` (40 cores, 150 GB), the later ones `afternotok` of the one before.
  Never two at once on one folder; leave `deepvariant/*.parts` alone between them. A short time limit lets the scheduler start a job in a gap.
  For a new run: `init`, then `tmp = "/scratch"` in `main.oxoflow`; or `init-run.sbatch`, which does it all.
- Nodes (Anton, 26 December): never a job on the group's own GPU nodes, processors included, and do not name them in this public repository. On the small cards never disturb the jobs of the KronGenome agents (`kron-*`). Every new script on `compute` excludes the GPU nodes, as `validate-any.sbatch` does.
- Many genomes (Anton, 26 December): on processor nodes, one genome per job with 16 cores, the default mode, no card. Cores: "on cluster you don't need it, just do", so no limit of 48 any more; the group's 320 are the limit, always `--nice=100`. The order: first the optimization, then many public human and animal genomes; the lead gives the commit and the list. The tests go before the genomes (`--nice=300` for these). 7034266 runs since 00:45, 7034267 since 01:52, then 7034268 to 7034270. Expected 7 to 8 h each, limit 10 h. Tell Anton the measured time of the first. The four UK genomes on `test` that have not begun can move to `compute` with the new version.
- R20, the lead's order of 26 December: 21 ENCODE experiments for KronGenome. Lists in `.cache/runs/encode` (`files.tsv` with replicates, controls, checksums; `json/`), reads in `data/encode/EXPERIMENT`, jobs 7036381 to 7036386 (`encode-fetch.sbatch PART 6`, repeating continues). Order: ATAC, PRO-cap, eCLIP, RNA, ChIP. Barcode: `name` for eCLIP, but SRSF1 (ENCSR321PWZ) and its control are single reads with `read1-10`. PRO-cap: adapters TGGAATTCTCGGGTGCCAAGG and GATCGTCGGACTGTAGAACTCTGAACG; first measure if the first 6 bases of each read fit the genome. Technical replicates are lanes of one sample. Tell the lead where the tracks are.
- R20, finished runs: `.cache/runs/compare-encode-peaks.sh EXPERIMENT RUN_DIR` (ATAC and ChIP, seconds), add a line to the tables of the entry "ENCODE experiments for KronGenome" in the log; done: ENCSR487QSB, ENCSR628PLS. eCLIP: `compare-encode-eclip.sbatch EXPERIMENT RUN_DIR CONTROL MOTIF`, SRSF1 waits for two cuts of the adapter in `ends` (`AGATCGGAAG`, then `GATATCGA`; the lead was told): then run it again with the sheet `eclip.ENCSR321PWZ.tsv` and compare on `test`; both folders of 26 December are not for KronGenome; places we share of ENCODE's = (ours + theirs - all) / theirs; HNRNPA1, U2AF1, HNRNPC and NCBP2 are logged (the lead has the tracks of the first two). A low correlation comes from small RNA genes, which ENCODE takes out (`.cache/validation/eclip-u2af1.*`); the lead was told on 26 December, with the tracks of U2AF1. For ChIP the script needs no change, and `.cache/runs/peaks-by-strength.py OURS THEIRS` shows whether the peaks we lack are weak ones; when all four are done, tell the lead the tracks at once: ENCODE's sets for both replicates go against our common peaks, its sets for one replicate against that replicate. All four PRO-cap have 6 bases of barcode in both reads, logged. All reads are here. The lead still has to be told where the tracks are (`results/coverage`), once for several.
- R20, RNA: `.cache/runs/compare-encode-rna.py RUN_DIR SAMPLE ENCODE_TABLE [OTHER_RUN OTHER_SAMPLE]`, ENCODE's gene tables in `data/encode/rna` (addresses in the json files). TPM of single reads is wrong (ENCSR619DQO, logged, lead told); check again after the mending with `.cache/validation/rna-single-tpm.py`.
- R20, submitted: eCLIP 7037137 to 7037141 (sheets `data/encode/eclip.EXPERIMENT.tsv`, 8 cores, references `.cache/runs/references-rna`; SRSF1 has one control sample with two lanes), total RNA ENCSR619DQO 7037142, PRO-cap barcode checks 7037143 (ENCSR799DGV) and 7037144 (ENCSR935RNW). ChIP 7037214 to 7037217 (ENCSR754DRC, ENCSR962OTG, ENCSR682BFG, ENCSR863PSM; the last two after the download 7036385: if that fails, repeat part 5 of 6 and submit them again), RNA 7037218 (ENCSR527JGN) and 7037219 (ENCSR701YIC, strandedness `auto`: compare the measured one with "unstranded" at ENCODE). Still to submit: PRO-cap, when the lead's branch `umi-both` (`4104c9b`) is on main.
- R20, sheets: ENCSR410DWV (ATAC, the fifth) is 7037068. `just-pipelines fetch ENCSR...` (`26934cf`) writes the same sheets as mine but for the control of SRSF1 (I proposed one control sample with both replicates as lanes; wait for the lead). Its sheets are in `.cache/runs/encode/theirs`; one sheet for each run in `data/encode/KIND.EXPERIMENT.tsv`, checkout `run-encode`, folders `.cache/runs/2026-12-26-atac-EXPERIMENT`. PRO-cap (ENCSR100LIJ, 7036742): a random barcode of 6 bases at the start of BOTH reads, so `umi` = `read1-6`, `trim2` = 6 and the two adapters; asked the lead for a barcode over both reads. The other three are to be checked by `procap-barcode.sbatch R1 R2` first. Compare ATAC and ChIP with ENCODE's peaks by `scripts/compare_peaks.py`. Check the strandedness of ENCSR701YIC.
- Robust against a kill: both rounds logged; R21 at `f59c57a` passed. Open: `nanopore` repairs a damaged file only at the second repeat, the lead mends it; then repeat only `nanopore` with `kill-test.sbatch`.
- Gap to Google: closed and logged. DeepVariant 1.0.0 on Google's own alignment misses 334 single bases, their entry 278, with the same depth at every place but another quality: probably another network than the released one. Do not look further in our steps.
- Re-alignment stays on (Anton and the lead told): without it 101 insertions and deletions missed instead of 68.
- UK genomes, seven of them new: 7037027 to 7037033 (uk0C72FF, uk174659, uk481F67, uk33D02F, uk1097F9, uk85AA3B, uk4CA868), checkout `run-kill-2` (`f59c57a`, BAM copy), folders `.cache/runs/2026-12-26-uk...`, 16 cores, limit 10 h; do not begin a second job on one of these folders. uk2DF242 is finished and logged. What follows is about the first ones.
- UK genomes: uk35C650 is finished and logged. The other ten, checkout `run-uk1` (`7f8cd93`), folders `.cache/runs/2026-12-25-uk...`, one sheet each in `data/pgp-uk`, by
  `.cache/runs/genome.sbatch`: 7034266 to 7034270 on `compute`; 7034271 to 7034285 on `test`, three jobs for each genome. The second and third
  go on only after a stop by the limit, else they end at once, so nothing has to be cancelled. Check each: sex, copies, depth, numbers on chromosome 20 as in the log.
- Comparison with five teams of the Truth Challenge V2: done and logged. Anton, 26 December: only open source counts, so the goal is Google's DeepVariant entry (0.9968 for both kinds), not DRAGEN, Sentieon or Roche; results in `.cache/validation/truth-challenge-v2/compared-*`. Open: why `dna` is behind Google's own older entry (71 single bases on chromosome 20, 31 of them `NoCall`).
  The lead's plan, 26 December (its message 655143658): then the small model off, 7035793 and 7035794 (`.cache/validation/no-small-model`); then Google's own alignment of these reads through our DeepVariant: 7035800 and 7035801 (`.cache/validation/google-alignment`, its address in `.cache/runs/google-alignment.sbatch`); no duplicates marked. Its reference has the same sequences as ours, so no test of decoys. At the 71 places both alignments are nearly the same, so the caller's version is the suspect. At the 31 withheld places the big network decided, quality 3 to 15, median 18 % of the reads with the variant.
  Without re-alignment DeepVariant takes 412 s instead of 611 s on HG003 at nearly the same accuracy (the lead's test, reads of 250 bases). The same on the challenge genome, 150 bases: 7035878, 7035879, in `.cache/validation/no-realign`, against 322 and 44, 68 and 23. Promised to Anton in the topic genomics.
  mako against samtools sort: 76 s against 176 s, answered and logged.
  At these 71 places our reads are thin (24 against 40 at a control sample) and 11 places are mostly ambiguous. First test, no trimming: 7034938, then 7034939 (`.cache/runs/untrimmed.sbatch`, results in `.cache/validation/untrimmed`); ours to beat on chromosome 20: 322 missed, 44 false; Google's 278, 31. Next, the version of DeepVariant.
- EM-seq of the newborn: done, logged, the lead has the path. The comparison is `.cache/validation/GSM8031499/compare_bigwig.py`, for bigWig files without depth; `uv run --python 3.13 --no-build`.

- Speed of DeepVariant: no Parabricks and none of the large graphics cards (Anton, 25 December). Anton, 26 December: no long runs, short tests on one chromosome. The fast mode is closed and logged: no gain without a card,
  Read in the code, 26 December: `make_gvcfs` in `variant_caller.py` is Python for every base, 16 % of the candidate stage (526 s without gVCF, 611 s with it); proposed to the lead as a small Rust piece.
  and the whole genome hung (7034633, cancelled). The lead's agent measures the settings, in `.cache/validation/faster-dv`. A job that runs long: check after minutes that its log still grows.
  The slow stage on 1 Mb, one core: pictures 30 %, aligning again 28 %, candidates 22 %, reading 11 %, small model 8 % (`.cache/validation/deepvariant-speed/measure.sh`).
  `deepvariant-rs` is only a skeleton.

## How runs are set up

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
- The kit retired nothing here. The watcher `jobs` misses the start of a job that is over within about 2 minutes, never its end.
