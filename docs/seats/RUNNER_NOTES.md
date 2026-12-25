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
  folder `.cache/runs/2026-12-25-ont20-limit`, checkout `run-ont-limit`. Finished in 3 h 14 min; its comparison is 7034713, into `.cache/validation/our-HG002-ont-chr20-limit`.
- `dna` on simulated data passed at `71f21d7`, as the lead asked before R13. After R13: `scripts/validate_variants.py`, whole and with `--only 20`, about 16 minutes
  on 16 cores, as two jobs at the same time with `.cache/runs/validate.sbatch CHECKOUT CALLS_VCF OUT [CHROMOSOME]` (not yet run); the true variants are the files of version 4.2.1 that just-dna-curation listed.
- R13, HG002 is finished: folder `.cache/runs/2026-12-25-hg002`, checkout `run-r13-parts`. Compared with the truth and reported: passed.
- A whole genome with `dna` takes more than 3 hours: queue three jobs in `test` with `.cache/runs/run.sbatch` (40 cores, 150 GB), the later ones `afternotok` of the one before.
  Never two at once on one folder; leave `deepvariant/*.parts` alone between them. A short time limit lets the scheduler start a job in a gap.
  For a new run: `init`, then `tmp = "/scratch"` in `main.oxoflow`; or `init-run.sbatch`, which does it all.
- UK genomes: uk35C650 is finished and logged. The other ten, checkout `run-uk1` (`7f8cd93`), folders `.cache/runs/2026-12-25-uk...`, one sheet each in `data/pgp-uk`, by
  `.cache/runs/genome.sbatch`: 7034266 to 7034270 on `compute`, after the comparisons 7034059 and 7034060; 7034271 to 7034285 on `test`, three jobs for each genome. The second and third
  go on only after a stop by the limit, else they end at once, so nothing has to be cancelled. Check each: sex, copies, depth, numbers on chromosome 20 as in the log.
- Comparison with other pipelines on the reads of the precisionFDA Truth Challenge V2, in the plan as RM25: `dna` on HG002 is finished (job 7030293, 3 h 37 min, depth 31), folder
  `.cache/runs/2026-12-25-challenge-hg002`. The comparisons, by `validate-any.sbatch`, write into `.cache/validation/truth-challenge-v2/compared-*`: ours 7033645, W607K (DRAGEN) 7034059,
  KXBR8 (Sentieon) 7034060, S7K7S (Google) 7030303, 60Z59 (Roche) 7030304, UYMUW (GATK) 7030305. They need 64 GB: two were killed at 40 GB. The teams' own scores and
  methods are beside them; the reads are in `data/challenge`. Then: the table for the log, the lead and Anton.
- Simulated test of `contacts` at main, as the lead asked: 7030507, checkout `run-contacts-main`, last in the line.
- EM-seq of the newborn: done, logged, the lead has the path. The comparison is `.cache/validation/GSM8031499/compare_bigwig.py`, for bigWig files without depth; `uv run --python 3.13 --no-build`.

- Speed of DeepVariant: no Parabricks and no A100 for it, Anton decided on 25 December (topic runs), also because it has the older 1.9. The test of the fast mode of 1.10 goes on, on the
  same sample, the challenge genome, on one 2080 Ti: 7034633 (`.cache/runs/fast-deepvariant.sbatch`, on `GPUrequeue`), results in `.cache/validation/fast-mode`. Stop it if Anton says so.
  The first try, 7034363, failed in the last step: the name `c.tfrecord.gz` made DeepVariant pick up `call.ini` too. On chromosome 20 the candidates took 172 s, the network ended 2 s later.
  Chromosome 20 of the second try is done; its comparison is 7034714, into `.cache/validation/fast-mode/compared-chr20`.
  Compare with 160 min on 32 cores without a card, and with the truth by `validate-any.sbatch`; report time and F1. A pipeline option is the lead's.
  The slow stage on 1 Mb, one core: pictures 30 %, aligning again 28 %, candidates 22 %, reading 11 %, small model 8 % (`.cache/validation/deepvariant-speed/measure.sh`).
  `deepvariant-rs` is only a skeleton.
- The scoring jobs go before the UK genomes, the lead's wish: 7034266 waits for all six; 7030304 and 7030305 are on `compute`, 7033645 and 7030303 on `test`.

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

- When a result changes a row of the table in the README, tell the lead, who keeps it.
- The kit retired nothing here. The watcher `jobs` misses the start of a job that is over within about 2 minutes, never its end.
