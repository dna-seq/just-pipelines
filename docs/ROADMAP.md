# Roadmap

Open work only, in order. Each item is a section `## RMn — name` with a line saying its state and its
owner. A done item leaves this file; `docs/CHANGELOG.md` says what landed.

## RM2 — see the profile haumea-requeue work

**State:** after RM3 · **Owner:** runner

`profiles/haumea-requeue.toml` submits steps to the account `cluster` (D4), but no run has used it. Run the `dna` test with it once, and see that a
step that was stopped and requeued starts again cleanly. The earlier run with each step as a Slurm job was stopped halfway.

## RM3 — every pipeline passes its simulated test

**State:** building · **Owner:** runner

The runs are in [RUNS.md](RUNS.md). `chromatin`, `methylation` and `nanopore` have never run as a whole: faults in the code come to the lead. "What is
tested" in the README changes with each result.

## RM4 — fetch references again, and build the indexes of a real genome

**State:** after RM3 · **Owner:** runner

The profiles of human, dog and cat changed (genes of the mitochondria, excluded regions, checksums), so a reference that was downloaded before is
refused. Move the old folder away and run `just-pipelines reference` again. The `bwa_mem3_meth` index of a human genome needs about 144 GB
of memory, according to the documentation of bwa-mem3.

## RM5 — `dna` on real data

**State:** after RM4 · **Owner:** runner

HG002 or HG003 against the truth set of Genome in a Bottle; then a dog and a cat.

## RM6 — `nanopore`, `chromatin`, `methylation` on real data

**State:** after RM4 · **Owner:** runner

`nanopore`: HG002, chromosome 20, which also checks the choice of Sniffles over dysgu. `chromatin` and `methylation`: one public sample each.
Time and memory of the steps are estimates, and so are the limits for variants in `methylation`.

## RM7 — references from files that are already on the disk

**State:** unattended · **Owner:** lead

`--files FOLDER` for `just-pipelines reference`, which looks for the files there first and checks their MD5; and a command that writes a profile from an
NCBI folder. Most such folders hold no assembly report, so species, X, Y and mitochondria must come from the FASTA headers. Birds have Z
and W. A `url` in a profile can already be a path.

## RM8 — the border between X and Y of dog and cat

**State:** after RM5 · **Owner:** lead

Compare the read depth of males and females along X. The border of the dog is provisional, the one of the cat is missing.

## RM9 — a mask for the mitochondrial sequence of the mouse

**State:** unattended · **Owner:** lead

## RM10 — the image `dorado`

**State:** unattended · **Owner:** lead

It cannot be built: the SHA-256 of the download is missing in its Containerfile.

## RM11 — `--engine docker`

**State:** unattended · **Owner:** lead

It works neither with Podman nor with files that a command does not name, such as the index next to `ref.fa`. The branch `feat/docker-engine` holds a
wrapper that solved both in small test workflows. The launcher does not use it yet.

## RM12 — Mutect2 instead of our mitochondrial caller

**State:** after RM3 · **Owner:** runner

The option has not been run to the end; its last run was stopped halfway.

## RM13 — publish the images

**State:** after RM3 · **Owner:** lead

Everyone has to build them now, and `.github/workflows/image.yml` has never run. Publishing is the maintainers' decision: once every simulated test
has passed, the lead asks them.
