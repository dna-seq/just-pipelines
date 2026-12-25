# Next steps

As of 25 December 2026. Every pipeline is in the repository; most of the work left is running them. Delete lines that are done.

## 1. Images

`tools`, `rna` and `nanopore` have been built with the present recipes. Still to build: `sbatch scripts/build-image.sbatch NAME` for
`chromatin` and `methylation`.

- `methylation`: a build was stopped while methylsieve was compiling. No error until then.
- `chromatin`: never built with the present recipe.
- `dorado` (basecalling) cannot be built yet: the SHA-256 of the download is missing in its Containerfile.

## 2. Tests on simulated data

`pipelines/NAME/test/run.sh WORK_DIR first`, then the same with `inputs`.

1. `dna`, because shared scripts changed since its last run.
2. `rna`: passed without Apptainer, so this checks the image and the launcher.
3. `nanopore`, `chromatin`, `methylation`: first runs. Expect to fix things.

The run of `dna` with each step as a Slurm job, and with Mutect2 instead of our mitochondrial caller, was stopped halfway.

## 3. References

- The profiles of human, dog and cat changed (genes of the mitochondria, excluded regions, checksums). A reference that was downloaded
  before is refused, with a message that says so. Move the old folder away and run `just-pipelines reference` again.
- A `url` in a profile can be a path, so files that are already on the disk need no download.
- Wanted: `--files FOLDER` for `just-pipelines reference`, which looks for the files there first and checks their MD5; and a command that
  writes a profile from an NCBI folder. Most such folders hold no assembly report, so species, X, Y and mitochondria must come from
  the FASTA headers. Birds have Z and W.
- PAR of dog and cat: compare the read depth of males and females along X.
- `mouse` has no mask for its mitochondrial sequence.
- The `bwa_mem3_meth` index of a human genome needs about 144 GB of memory, according to the documentation of bwa-mem3.

## 4. Real data

- `dna`: HG002 or HG003 against the truth set of Genome in a Bottle; then a dog and a cat.
- `nanopore`: HG002, chromosome 20. This also checks the choice of Sniffles over dysgu, which rests on simulated data.
- `chromatin` and `methylation`: one real sample each. Time and memory of the steps are estimates, and so are the limits for variants in
  `methylation`.

## 5. Known problems

- MultiQC skips the trimming reports of fasterp without a message. `pipelines/rna/scripts/rna_align.sh` has the fix (the line with
  `sed`); `modules/scripts/align.sh` needs it too.
- The table scripts of `rna` use polars from the image `tools`, which has it only because MultiQC needs it. Name it in
  `containers/tools/requirements.in`.
- `--engine docker` works neither with Podman nor with files that a command does not name, such as the index next to `ref.fa`. The branch
  `feat/docker-engine` holds a wrapper that solved both in small test workflows. The launcher does not use it yet.
- The images are not published, so everyone has to build them. `.github/workflows/image.yml` has never run.
