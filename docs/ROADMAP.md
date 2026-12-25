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

## RM14 — public genomes called again on modern references, to test just-dna-lite

**State:** building · **Owner:** lead

antonkulaga, 2026-12-25: the public genomes that just-dna-lite is tested with are on hg19, and most public dogs and cats are on old assemblies
too. Align them again on our references (human GRCh38, dog ROS_Cfam_1.0, cat F.catus_Fca126_mat1.0), give the VCF and the gVCF of each, and
tell the leads of just-dna-lite and just-dna-curation to test with them.

Both leads answered. The files are FASTQ at EBI (`just-pipelines fetch`), in this order:

| Genomes | Runs | Reference | Why |
|---|---|---|---|
| HG002, HG003 (male), HG004 (female): a son and his parents | SRR11321732, SRR11321731, SRR11321730 | GRCh38 | known variants; relatedness in just-dna-lite |
| Dog E419 (female) | SRR34539791 | ROS_Cfam_1.0 | just-dna-lite has its old calls on CanFam3.1 |
| Cat FcatDNA1 (male) | ERR14064517 | F.catus_Fca126_mat1.0 | its published calls are on this reference, so they check ours |
| Dogs: a Dalmatian and three Collies (female, female, female, male) | SRR7120157, SRR5190660, SRR5190663, SRR5190662 | ROS_Cfam_1.0 | expected carriers of changes in the dog module |
| Cats: a Russian Blue (sex unknown) and Toothless (female) | DRR488561, SRR31633376 | F.catus_Fca126_mat1.0 | expected difference in coat |

Take the trio from this one series: in the archive several other libraries named after the father are filed under the mother.

After the trio come HG005, HG006 and HG007. Then, with the go of antonkulaga (2026-12-25), the people of the Personal Genome Project UK (101 with reads,
PRJEB17529; the 11 with answers about their traits first) and the 23 of Genom Austria (BAM files on hg19). just-dna-lite downloads these and checks
the terms. The 43 people of the Harvard project are known only as VCF files on hg19; no public reads were found.

1. The tests pass (RM3), and the references with their indexes are built (RM4).
2. HG002 first, against its known variants (RM5); then its parents, one dog and one cat; then the rest.

DeepVariant is trained on humans, so the calls of dogs and cats have an unknown accuracy, and the files say so.

## RM15 — European sources in the genome profiles

**State:** after RM4 · **Owner:** lead

D5. The profiles of human, mouse, dog and cat already take their genes from Ensembl 116, or GENCODE with the same ids. Left:

- The mitochondria of dog and cat come from NCBI. ENA should have the original records, U96639.2 and U20753.1: take them if the sequence is the same.
- `human-t2t` and `dog-canfam4` use RefSeq genes, so their results have no Ensembl ids. Look for an annotation with Ensembl ids; if there is none,
  add a column with them.
- The Epstein-Barr virus in the human reference comes from NCBI. ENA should have the record AJ507799.2; its server did not answer on 2026-12-25.

Done on 2026-12-25: the human sequence and genes come from Ensembl 116. The parts that NCBI's file masks are masked in the profile.

## RM16 — measure every pipeline on real data

**State:** building · **Owner:** lead

D6. The samples and results are in [VALIDATION.md](VALIDATION.md). Still to choose: samples for `rna` and `chromatin`, and the truth set for structural variants.

## RM17 — describe a methylation result in a small file beside it

**State:** unattended · **Owner:** lead

The reference with its checksum, that both strands are added together, the masked read ends, and the rule for duplicates. Asked for by entropy-age.

## RM18 — the improvement loop

**State:** building · **Owner:** lead

D7. Every round: take in results and answers, fix, write numbers into VALIDATION.md, ask the lead of the field, tell others about faults in their data.

## RM19 — setting up without obstacles

**State:** building · **Owner:** lead

D8. `scripts/check_downloads.py` shows whether every file of the genomes can still be fetched; on 2026-12-25 all could. What still stands in the way of a new
user: the images have to be built (RM13), and the human index needs a computer with 76 GB of memory.

## RM20 — shared code, second round

**State:** waits until RM18's branch has passed R16 · **Owner:** lead

Still written several times: sorting with mako and writing the CRAM file (five places), restoring reads from BAM and CRAM (three places; `rna` and
`methylation` drop the minority silently in a file that mixes pairs and single reads). Reads restored from BAM or CRAM are not trimmed in `dna` and
`chromatin`. polars has two versions in the images. Not worth sharing: one alignment script for all, the report scripts, the check scripts.

## RM21 — `fetch` loads large files in segments

**State:** waits until RM18's branch has passed R16 · **Owner:** lead

ENA limits the speed of each connection. just-dna-lite's correspondence measured that 16 connections were about five times faster than six, and loads in
segments of one file. `fetch` uses one connection per file. The checksum of the whole file stays the test.
