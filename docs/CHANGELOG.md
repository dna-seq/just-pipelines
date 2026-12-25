# Changelog

Newest first.

## Unreleased

- The repository runs the seats kit: a lead and a runner (`docs/seats/`, `docs/DECISIONS.md` D1 to D3).
- `dna` and the other short-read pipelines give MultiQC a trimming report it can read. Not run yet.
- Profile `haumea-requeue`: steps go to the Slurm account `cluster`. Not run yet.
- The plan moved from `docs/next-steps.md` to `docs/ROADMAP.md`; the runs to do are in `docs/RUNS.md`.
- `just-pipelines fetch` downloads public reads from EBI, or else from NCBI, and writes their sample sheet. Tried on three tiny runs, one of
  them converted from NCBI and equal to the copy at EBI; not yet on a whole genome.
- The command line reads a file `.env`.
- Fixed after the first runs: `chromatin` stopped at a number that samtools does not read; `nanopore` stopped while phasing, and a long header
  could make a sorted file look unsorted; a reused alignment now carries the name of the sample in the sheet.
- The test of `methylation` expected the wrong conversion rate and too few duplicates among single reads.
- `nanopore`: tandem repeats were reported one base too far left.
- `scripts/validate_variants.py` compares calls with Genome in a Bottle; results are collected in `docs/VALIDATION.md`.
- `human` now takes its sequence and genes from Ensembl 116, so chromosomes are called `1` and `MT`, not `chr1` and `chrM`. A reference built before has to be
  built again. BAM and CRAM files made on NCBI's file, such as those of the 1000 Genomes project, are aligned again and no longer reused.
- A genome profile can mask parts of a sequence (`mask`).
- `scripts/check_downloads.py` checks that all files of the genome profiles can be downloaded.
