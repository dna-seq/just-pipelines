# Runs

The runner's brief, in order, written by the lead. Results go to `docs/RUN_LOG.md`. Jobs are named `jp-...` and use
`--account=cluster`: partition `test` for up to 3 hours, else `requeue`. WORK is a folder below `.cache/`, a new one for each pipeline.
Independent runs may go at the same time.

**Commit for all of them:** `8d753f6` or later on `main`; the log names the one used. **Passed** means that `test/run.sh` ends with exit 0 and
its `check.py` reports no difference from the truth, for `first` and for `inputs`.

| Run | Command | Serves | Look at as well |
|---|---|---|---|
| R1 | `pipelines/dna/test/run.sh WORK first`, then `inputs` | RM3: shared scripts changed since its last run | the MultiQC report lists the trimming of each lane |
| R2 | `pipelines/rna/test/run.sh WORK first`, then `inputs` | RM3: first run with the image and the launcher | |
| R3 | `sbatch scripts/build-image.sbatch methylation` | RM3 | passed: the `.sif` is there and its programs start |
| R4 | `sbatch scripts/build-image.sbatch chromatin` | RM3: never built with the present recipe | as R3 |
| R5 | `pipelines/nanopore/test/run.sh WORK first`, then `inputs`, then `signal` | RM3: first run as a whole | `signal` only shows the plan |
| R6 | `pipelines/methylation/test/run.sh WORK first`, then `inputs` | RM3: first run, after R3 | |
| R7 | `pipelines/chromatin/test/run.sh WORK first`, then `inputs` | RM3: first run, after R4 | |
| R8 | R1 with `--profile haumea-requeue` at the end of the command | RM2, after R1 | a step that was requeued starts again cleanly |
| R9 | R5, R6 and R7 again, with the commit "Fix the faults of the first runs" or later | RM3 | R6: both stages |
| R10 | R1 again, stage `inputs`, same commit | RM3 | the MultiQC report has the rows `ready` and `unmarked`, and `ready.sv.vcf.gz` holds the sample `ready` |
| R11 | `just-pipelines fetch` of the runs in RM14, one folder for the trio, one for the dogs, one for the cats, in jobs in `requeue` | RM14 | 100 GB, 198 GB and 198 GB; repeating the command continues. Fill in the sex in the sheets |
| R12 | RM4 for `dna`: human, dog, cat | RM4 | |
| R13 | `dna` on HG002 as one job on `compute`, after R10, R11 and R12; then stop and report | RM5, RM14 | `scripts/validate_variants.py` against the truth set of Genome in a Bottle, whole and for chromosome 20 alone; the lead writes the result into VALIDATION.md |
| R14 | R5 again, all three stages, new reference, with the commit "Repeats begin at the right base" or later | RM3 | |
| R15 | `methylation` on SRR27696463 (human EM-seq): `just-pipelines fetch`, `reference human methylation`, then the run with `library` = `emseq` | RM16 | after the human reference of R12; memory and time of the index. The lead compares with the counts of entropy-age |
| R16 | Branch `loop`: all five `pipelines/NAME/test/run.sh`, `first` and `inputs`. The simulated genome now has a decoy with reads, and no result may name it. Counter-check: `chromatin` and `methylation` `first` with the scripts of `main` (`fragments.sh`, `methylation_calls.sh`) must fail with "has results on the decoy" | RM18 | the images that are there. Lands on `main` after they pass; the calling step of R15 waits for it |
| R17 | `dna` on the first genome of Genom Austria, PGA6, from its BAM file (b37 with decoy, 8 read groups, 608 million reads of 151 bases), aligned again on `human` | RM14 | after HG002 has passed its comparison. The test for 22 more. Report time, disk and the share of duplicates: 22 % in the 10 kb we looked at. The qualities were recalibrated by GATK and the original ones are not in the file |
| R18 | `rna` on four public samples of SEQC, library 1 of BGI, flowcell AC0AYTACXX, 17 GB. A: SRR896663, SRR896665, SRR896667. B: SRR896747, SRR896749, SRR896755, SRR896757. C: SRR896823, SRR896827, SRR896829, SRR896831, SRR896835, SRR896837. D: SRR896903, SRR896909, SRR896911, SRR896913 | RM16 | first `reference human rna`. `fetch` names every run as a sample of its own: write A, B, C and D into the column `sample`. After HG002 and R15 |
| R19 | `chromatin`, assay `atac`, on GM12878 of ENCODE (ENCSR637XSC): replicate 1 SRR14107729, replicate 2 SRR14107737, one group | RM16 | `reference human chromatin` first. Report the line `decoy` of the counts: these cells carry the virus EBV. After R18 |
| R20 | The 21 experiments of ENCODE that KronGenome's benchmark rests on, from the raw reads, each with our pipeline for its kind. `chromatin` `atac`: ENCSR325NFE, ENCSR410DWV, ENCSR487QSB, ENCSR628PLS, ENCSR814RGG. `chromatin` `chip` with the experiment's control: ENCSR682BFG, ENCSR754DRC, ENCSR863PSM, ENCSR962OTG. `ends` PRO-cap: ENCSR046BCI, ENCSR100LIJ, ENCSR799DGV, ENCSR935RNW. `ends` eCLIP with its control: ENCSR154HRN, ENCSR249ROI, ENCSR321PWZ, ENCSR484LTQ, ENCSR862QCH. `rna`: ENCSR527JGN, ENCSR619DQO, ENCSR701YIC | RM21 | In parallel with the genomes, on free cores; the kinds in this order. Until `fetch` takes an ENCODE accession (being built), find the runs on the experiment's page as for R19. The four ChIP-seq experiments are our first ChIP-seq on real data: compare the peaks with ENCODE's by `scripts/compare_peaks.py`. Report where the tracks are, for kron-fm's builder |
| R21 | With commit `d6edb82` or later: kill `just-pipelines reference` while it builds the index of bwa-mem3 and while it builds the mitochondrial indexes, then repeat the command; then the kill tests of `dna` and `nanopore` again | RM3: robust against a cancelled job | Passed: the reference is finished by the repeated command and its index files equal those of an undisturbed build; no folder `just-pipelines.XXXXXX` of a killed step is left in the temporary folder after the next step on the same computer; `test/run.sh` of all seven pipelines still passes, since the shared start of every step changed |
