# Runner notes

First seated 2026-12-25. State as of 10:32 CET that day.

## Running or pending

- R8 is cancelled: `requeue` started none of our jobs in over two hours. `test` has mostly an idle node, `itmz` is often at its 320 cores.
- Downloads, one after the other in `test` (3 hours each), with `.cache/runs/fetch-retry.sbatch` and the checkout `run-fetch-2`: cats 7025392. If the limit stops one, submit the same command again. A `.part` file can have holes: measure with
  `du`, not by its length. The sheets with the sex, from RM14: `data/trio/parents.tsv` and `data/dogs/dogs.tsv`; the cats still need one (FcatDNA1 XY, Toothless XX, the Russian Blue unknown).
- R12 is finished: human, dog and cat are ready for `dna`, the human one for `methylation` too.
- R15 is finished, results in `.cache/runs/2026-12-25-emseq/results`.
- `just-pipelines reference` builds only what is missing since `aeee97f`. With an older checkout it can build `references/human` again, under a run that uses it.
- R18: `rna` on SEQC is finished, folder `.cache/runs/2026-12-25-seqc`, checkout `run-rna-seqc`, own sheet `data/seqc/seqc-abcd.tsv`, since each download writes `samples.tsv`
  anew. The check of the mixtures is `check_mixtures.py` in the run folder. Its index is in `.cache/runs/references-rna`.
- R19: `chromatin` is finished, folder `.cache/runs/2026-12-25-atac`, checkout `run-atac`, sheet `data/atac/gm12878.tsv`. Peaks are compared with `scripts/compare_peaks.py` now.
- ATAC-seq with all eight runs: 7027318, waits for cores. Folder `.cache/runs/2026-12-25-atac-deep`, checkout `run-atac-deep`, sheet `data/atac/gm12878-deep.tsv`.
  Then compare with ENCFF654BVB and ENCFF748UZH in `.cache/validation/encode-ENCSR637XSC`, to see whether the depth explains the peaks we lacked.
- `nanopore` on chromosome 20 of HG002: 7027343; reads by `.cache/runs/slice-ont.sbatch`. Folder `.cache/runs/2026-12-25-ont20`, checkout
  `run-ont20`, sheet `data/ont-hg002-chr20/samples.tsv`. Then `validate.sbatch` with chromosome 20.
- `dna` on simulated data passed at `71f21d7`, as the lead asked before R13. After R13: `scripts/validate_variants.py`, whole and with `--only 20`, about 16 minutes
  on 16 cores, as two jobs at the same time with `.cache/runs/validate.sbatch CHECKOUT CALLS_VCF OUT [CHROMOSOME]` (not yet run); the true variants are the files of version 4.2.1 that just-dna-curation listed.
- R13, HG002: 7026296 (`test`, 40 cores, 3 hours, since 10:29). Two jobs `jp-truth-whole` and `jp-truth-chr20` follow its success, into `.cache/validation/our-HG002-*`. 7026297 and then
  7025446 (`compute`) are `afternotok`: cancel them when it succeeded. All on
  `.cache/runs/2026-12-25-hg002`, checkout `run-r13-parts` (`9e6da17`), sheet `data/trio/hg002.tsv`. Never two jobs at once on this folder, and leave
  `deepvariant/*.parts` alone between the jobs. When one finishes the run, cancel the ones after it. When one fails for another reason than the time limit, cancel
  them too, and tell the lead. The folder holds copies of scripts and rules: only `small_variants.sh` is new, the old one is `small_variants.sh.at-65e3de4`.
  A dry run on a copy (`cp -as`, with `.oxo-flow`, `rules`, `scripts` and the sheets as real files) shows what would run without touching the folder.
  For a new run: `init`, then `tmp = "/scratch"` in `main.oxoflow`, then `.cache/runs/run.sbatch CHECKOUT RUN_DIR`; or `init-run.sbatch`, which does all three.
  HG003 and HG004 only after HG002 has passed.

## How runs are set up

- `.cache/runs/checkout.sh NAME COMMIT` makes the clean checkout `.worktrees/run-NAME`, one per run, since the launcher writes its image cache there.
- `.cache/runs/test.sbatch CHECKOUT PIPELINE WORK STAGE...`, `fetch.sbatch` and `reference.sbatch` beside it. Work folders `.cache/runs/DATE-NAME`, logs `logs/`.
- An image is built in the checkout `.worktrees/run-images`, then copied to `containers/`.
- A test takes 2 to 9 minutes and at most 12 GB. A DeepVariant container takes about 3 minutes to start the first time on a node.
- `requeue` has a default limit of 14 days, which keeps small jobs out of the gaps: set a limit from the steps' own values.

## Kept

- The kit retired nothing here. The watcher `jobs` misses the start of a job that is over within about 2 minutes, never its end.
