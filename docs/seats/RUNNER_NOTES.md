# Runner notes

First seated 2026-12-25. State as of 18:12 CET that day.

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
- ATAC-seq with all eight runs: 7028952, waits for cores. Folder `.cache/runs/2026-12-25-atac-deep`, checkout `run-cov-main`, sheet `data/atac/gm12878-deep.tsv`.
  Then compare with ENCFF654BVB and ENCFF748UZH in `.cache/validation/encode-ENCSR637XSC`, to see whether the depth explains the peaks we lacked.
- `nanopore` on chromosome 20 of HG002 is finished and logged; reads by `.cache/runs/slice-ont.sbatch`. Folder `.cache/runs/2026-12-25-ont20`, checkout
  `run-ont20`, sheet `data/ont-hg002-chr20/samples.tsv`. Against the truth, 3 % of the SNVs are missed, nearly all as `NoCall`, because
  the depth is over about 65x (`.cache/validation/ont-nocall-test`). At half depth 29 are missed
  instead of 2,138; the lead builds a limit of 55x. The limit is on `main`: the repeat is 7029355,
  folder `.cache/runs/2026-12-25-ont20-limit`, checkout `run-ont-limit`. Then `validate.sbatch` with chromosome 20.
- `dna` on simulated data passed at `71f21d7`, as the lead asked before R13. After R13: `scripts/validate_variants.py`, whole and with `--only 20`, about 16 minutes
  on 16 cores, as two jobs at the same time with `.cache/runs/validate.sbatch CHECKOUT CALLS_VCF OUT [CHROMOSOME]` (not yet run); the true variants are the files of version 4.2.1 that just-dna-curation listed.
- R13, HG002 is finished: folder `.cache/runs/2026-12-25-hg002`, checkout `run-r13-parts`. Compared with the truth and reported: passed.
- A whole genome with `dna` takes more than 3 hours: queue three jobs in `test` with `.cache/runs/run.sbatch` (40 cores, 150 GB), the later ones `afternotok` of the one before.
  Never two at once on one folder; leave `deepvariant/*.parts` alone between them. A short time limit lets the scheduler start a job in a gap.
  For a new run: `init`, then `tmp = "/scratch"` in `main.oxoflow`; or `init-run.sbatch`, which does it all.
- HG003 7028234, stopped by its limit at 15:36, then 7028235 on `compute` with 16 cores; uk35C650 7028242 to 7028244: three jobs each, HG004 7028237 alone on `compute`, limit 8 hours; `afternotok`; cancel the rest when one succeeds, or when one fails for another
  reason than the limit. Folders `.cache/runs/2026-12-25-{hg003,hg004,uk35C650}`, checkouts `run-hg003`, `run-hg004`, `run-uk1`. The other ten UK people are in `data/pgp-uk/samples.tsv`.
- RM25, comparison with other pipelines, Anton's idea of 15:14: the precisionFDA Truth Challenge V2 (NIST, `data.nist.gov`, mds2-2336) has the same reads for all teams, their 64 call
  sets and scores. The scores and `submission_methods.txt` are in `.cache/validation/truth-challenge-v2`. The reads of HG002 (61 GB, MD5 right) are in
  `data/challenge`, by `.cache/runs/fetch-nist.sbatch`. Then `dna` on them (7030293, after HG004), and `validate-any.sbatch` (it takes the
  person: HG002, HG003 or HG004). The calls of five teams go through the same script: 7030301 W607K (DRAGEN), 7030302 KXBR8 (Sentieon), 7030303 S7K7S (Google), 7030304 60Z59 (Roche), 7030305 UYMUW
  (GATK), into `compared-ID` there. Order on `compute`: parents, their comparisons 7030299 and 7030300, `nanopore`, the teams. A job waits forever when the one before it failed: look.
- Simulated tests at main `7ac136e` (single reads), as the lead asked: `dna` 7031352, `chromatin` 7031353, `methylation` 7031354, checkout `run-single-main`.
- Simulated tests at main `9f7ded3`: `ends` 7031522, `rna` 7031523, checkout `run-ends-main`. Log them with those at `7ac136e`; there `methylation` and `chromatin` passed.
- Simulated test of `contacts` at main, as the lead asked: 7030507, checkout `run-contacts-main`, last in the line.
- EM-seq of the newborn: done, logged, the lead has the path. The comparison is `.cache/validation/GSM8031499/compare_bigwig.py`, for bigWig files without depth; `uv run --python 3.13 --no-build`.

## How runs are set up

- `.cache/runs/checkout.sh NAME COMMIT` makes the clean checkout `.worktrees/run-NAME`, one per run, since the launcher writes its image cache there.
- `.cache/runs/test.sbatch CHECKOUT PIPELINE WORK STAGE...`, `fetch.sbatch` and `reference.sbatch` beside it. Work folders `.cache/runs/DATE-NAME`, logs `logs/`.
- An image is built in the checkout `.worktrees/run-images`, then copied to `containers/`.
- A test takes 2 to 9 minutes and at most 12 GB. A DeepVariant container takes about 3 minutes to start the first time on a node.
- To give a waiting job fewer cores: `scontrol update JobId=ID NumCPUs=32 MinCPUsNode=32 CPUsPerTask=32`. Without the last one it still waits for the old number.
- DeepVariant needs about 25 minutes for each of nine parts, with 32 cores as with 40. All of `dna` takes about 5 hours for a genome.
- `requeue` has a default limit of 14 days, which keeps small jobs out of the gaps: set a limit from the steps' own values.

## Kept

- When a result changes a row of the table in the README, tell the lead, who keeps it.
- The kit retired nothing here. The watcher `jobs` misses the start of a job that is over within about 2 minutes, never its end.
