# just-pipelines

Pipelines that turn raw sequencing reads into clean result files, for **humans, dogs, cats** and any other species with a
reference genome. Built from modern tools, run in containers.

Part of the [Just-DNA-Seq](https://github.com/dna-seq) ecosystem: these pipelines do the heavy computing, and
**[just-dna-lite](https://github.com/dna-seq/just-dna-lite)** does the annotation and analysis that follow.

## Our philosophy

**This is for research, not for the clinic.** We pick tools that are new and fast, and we accept that some of them are still
rough. Many were written in the last year or two, often in Rust, often with the help of AI, to replace programs that have
been with us for a decade. That makes a genome quicker and cheaper to process and lets us try ideas early. The price: most of these
tools are tested mainly by their own authors, they change every few weeks, and some have bugs that nobody has met yet.

So:

- **For research, teaching, citizen science and curiosity**: welcome, this is made for you. Tell us what breaks.
- **For diagnosis or any decision about a patient**: use the classics. A pipeline around BWA-MEM, GATK and their
  published best practices, such as [nf-core/sarek](https://nf-co.re/sarek), in a laboratory that has validated it, is slower and
  well understood. That is what you want there. Do not use this repository.

We say openly [what is tested and what is not](#what-is-tested).

## The Just-DNA-Seq ecosystem

| Project | What it does with our results |
|---|---|
| **[just-dna-lite](https://github.com/dna-seq/just-dna-lite)** | Open the VCF and read a report in plain language: longevity, heart, drugs, blood groups and more. Runs on your own computer |
| [just-prs](https://github.com/dna-seq/just-prs) | Polygenic scores from the PGS Catalog |
| [just-biomarkers](https://github.com/dna-seq/just-biomarkers) | Epigenetic clocks and other biomarkers from methylation data |
| [Module catalog](https://module-registry.just-dna.life) and [just-module-creator](https://github.com/dna-seq/just-module-creator) | Find annotation modules, or write your own from a paper |

**After the DNA pipeline, take `results/SAMPLE.vcf.gz` to [just-dna-lite](https://github.com/dna-seq/just-dna-lite).** We annotate nothing
here on purpose.

## Pipelines

| Name | Input | Result | State |
|---|---|---|---|
| [`dna`](pipelines/dna) | Whole genomes, short reads: FASTQ, BAM, CRAM | Variants (nuclear and mitochondrial), structural variants, copy numbers | works on simulated data; accuracy measured on HG002 |
| [`rna`](pipelines/rna) | RNA-seq: FASTQ, BAM, CRAM | Gene and transcript counts, junctions, coverage tracks | works on simulated data; one real data set checked |
| [`methylation`](pipelines/methylation) | Bisulfite, enzymatic, RRBS and TAPS short reads | Methylation per CpG | works on simulated data; one real sample checked |
| [`chromatin`](pipelines/chromatin) | ATAC-seq, DNase-seq, ChIP-seq, CUT&RUN, CUT&Tag, STARR-seq | Peaks, coverage tracks, counts | works on simulated data; ATAC-seq, DNase-seq and STARR-seq (fly) checked on real data |
| [`nanopore`](pipelines/nanopore) | Oxford Nanopore or PacBio HiFi whole genomes | Variants, phasing, methylation, repeats | works on simulated data; small variants measured on one chromosome |
| [`contacts`](pipelines/contacts) | Hi-C and Micro-C: FASTQ, BAM, CRAM | Pairs of contacts, contact maps (`.mcool`, `.hic`) | works on simulated data; Hi-C checked on real data |
| [`ends`](pipelines/ends) | CAGE, RAMPAGE, PRO-cap, eCLIP: FASTQ, BAM, CRAM | Raw counts of RNA starts or crosslinks on every base, per strand | works on simulated data; PRO-cap, CAGE, RAMPAGE and eCLIP checked on real data |

`just-pipelines list` shows them with their settings.

## Quick start

You need Linux on x86-64, [uv](https://docs.astral.sh/uv/) and [Apptainer](https://apptainer.org/). Everything else comes in containers.
Running on a laptop, how much memory you need, and the graphical interface: see [Running locally](docs/running-locally.md).

```bash
git clone https://github.com/dna-seq/just-pipelines && cd just-pipelines
```

```bash
uv sync && scripts/get-oxo-flow.sh
```

The programs come in containers. They are downloaded at the first run; to build them yourself, see [our images](containers/README.md). Only `dorado`, for basecalling, is not published and has to be built.

Download a genome and build the indexes that a pipeline needs, once. One command does it: sequence, genes and excluded regions are fetched and checked, nothing has
to be downloaded by hand. `just-pipelines list` shows the genomes:

```bash
uv run just-pipelines reference human dna
```

If the download is interrupted, repeat the command: it goes on where it stopped. If you have some of the files already, add `--files FOLDER`: a file there with
the name and the MD5 of the genome profile is used, everything else is downloaded.

Finished indexes are never built again unasked. If a corrected recipe would build one in another way, `reference` and `init` say so in one line and go on with
the index that is there. `--rebuild NAME`, for example `--rebuild mito`, deletes that index and builds it again; do this only when no run is using it.

Describe your samples in a [table](#sample-sheet), check them, and run:

```bash
uv run just-pipelines init dna runs/family --genome human --samples samples.tsv
```

```bash
uv run just-pipelines run runs/family
```

`init` computes nothing. It checks the files, says for each sample what will be done and why, and writes a run folder with
the workflow, its scripts and all settings. `run --dry-run` shows every command. Repeating `run` continues where it stopped.

`init` can be repeated on the same folder, for example after an update of this repository or with more samples. A finished step does not run again
because a script changed, or the genome profile (the border between X and Y, the mask of the mitochondria). So if finished steps used scripts or a profile that are different now, `init` names them, changes nothing and asks you to choose:
`--rerun-changed` deletes their results, so that they run again, and `--keep-results` keeps them and lists them in `kept_results.tsv` in the run folder.
Files of samples that are no longer in the sheet stay; `init` lists them.

### Public reads

`fetch` downloads public reads, checks every file against its checksum, and writes the sample sheet:

```bash
uv run just-pipelines fetch SRR34539791 --dir data/dogs
```

It takes runs, experiments, samples and projects (`ERR...`, `SRR...`, `SAMEA...`, `PRJEB...`) and names of GEO (`GSM...`, `GSE...`). The archive at EBI (ENA)
comes first; NCBI is asked only for what EBI does not have, and its files are converted. `--dry-run` shows the files and their size.
Repeating the command continues an interrupted download. Then use `data/dogs/samples.tsv` with `init`; the sex is left empty, fill it in if you know it.
What you changed in the sheet stays when the command is repeated: only runs that it lacks are added. If that is not possible, for example because the sheet lists
other files, the new sheet is written beside it as `samples.2.tsv`, and `fetch` says so.

It also takes experiments of [ENCODE](https://www.encodeproject.org), several at once:

```bash
uv run just-pipelines fetch ENCSR863PSM ENCSR154HRN --dir data/encode --dry-run
```

- The files come from ENCODE itself, not from EBI: in paired eCLIP the random barcode is in the names of the reads, and the public archives replace these names.
- There is one sheet for each pipeline, such as `samples.chromatin.tsv` or `samples.ends.tsv`. Each biological replicate is a sample, `ENCSR863PSM_rep1`; technical replicates are lanes of it.
- The columns of the pipeline are filled in as far as ENCODE's metadata decides them: assay, target, group, narrow or broad peaks, strandedness, enzyme, place of the random barcode. For PRO-cap and CAGE, barcodes and linkers come from what we [measured in the reads](pipelines/ends/README.md#linkers-that-are-left). A library that ENCODE calls unstranded is left to the reads, because one was not. Old DNase-seq of two laboratories gets its
  [linker](pipelines/chromatin/README.md#short-reads) as `adapter1`, as measured in the reads. Cells,
  treatment, target and laboratory go into [notes](#notes-about-a-sample).
- For ChIP-seq and eCLIP the control experiments are fetched too, and `control` names the one that ENCODE gives for each replicate. For other assays, such as RNA-seq after a knockdown, `fetch` only names them.
- If ENCODE names **several controls** for a sample of ChIP-seq, they become lanes of one control sample, because [ENCODE's pipeline pools them too](pipelines/chromatin/README.md#several-controls). Inputs of eCLIP are never pooled: the
  sample gets the one that ENCODE called the peaks of this replicate with.
- **Read the lines that begin with `NOTE`.** They say what was pooled and what ENCODE leaves open; such a cell stays empty. Without a control `init` refuses ChIP-seq and eCLIP and names the sample. If there really is none:
  `--set allow_no_control=true` for `chromatin`, `--set allow_no_input=true` for `ends`.
- Hundreds of experiments in one call are fine; 200 took 80 seconds with `--dry-run`. `fetch` asks ENCODE at most 4 times a second, because ENCODE [shuts out](https://www.encodeproject.org/help/rest-api/) whoever asks more than 10 times.
- Experiments without files for the public are skipped, with a `NOTE`. Assays that no pipeline here is made for get a sheet with the usual columns only.

**After a run of `ends`, `rna` or `chromatin` on experiments of ENCODE**, one command gives a verdict for each: use, with care, or do not use, and why.

```bash
scripts/check_run.py RUN_DIR    # writes RUN_DIR/results/checks.tsv
```

It adds what no single library shows: whether the replicates agree, whether a tissue holds genes of another organ, whether cells have the genes of the kind that ENCODE names, whether we placed far fewer reads than ENCODE or far more, and whether the strands are as ENCODE says.
For `chromatin` it looks at the enrichment, the number of different fragments, weak peaks in deep libraries, and whether the replicates share their strongest peaks.
The limits come from ENCODE's own experiments, mostly found in the same results that they judge, so read the reasons and not only the verdict ([how it did](docs/VALIDATION.md#check_runpy-verdicts-for-experiments-of-encode)).

Settings of your computer, such as `https_proxy` or `APPTAINER_CACHEDIR`, can be put into a file `.env` in this folder.

### Another species, reference or setting

A genome is one small file in [`genomes/`](genomes). To use another reference or species, copy one, change the links, and give its path:

```bash
uv run just-pipelines reference my_ferret.toml dna
```

For a species with an assembly in RefSeq, one command writes the file. It takes the links and checksums from NCBI, tells chromosomes from sex chromosomes and adds a mitochondrial sequence if the assembly has none:

```bash
uv run just-pipelines profile GCF_011762595.2 dolphin
uv run just-pipelines reference dolphin.toml rna
```

Such a profile is for RNA-seq. For variants, the parts that a sex has only once must be added by hand. A sex chromosome that the assembly only numbers, such as chromosome 1 of the silkworm, is taken for an ordinary one.

Eight more profiles are for RNA-seq only: shrew, beluga, quail, common lizard, túngara frog, guppy, whale shark and silkworm, all from RefSeq. They are new and no run with them has finished yet.

Settings are changed with `--set`, for example `init ... --set mito_min_fraction=0.05`.

### On a cluster

Add `--profile NAME` to `reference` and `run`; the profiles are in [`profiles/`](profiles). With `--profile haumea` each step becomes a Slurm
job with its own CPUs and memory on the Haumea cluster in Rostock, and temporary files go to the local disk of the node. `haumea-requeue`
does the same with the account `cluster`, whose jobs can be stopped and started again. Start `run`
inside `tmux`: it has to stay alive to submit the next steps.

### Sample sheet

A tab-separated table. Paths may be relative to the table. All samples of one run use one genome.

| Column | Meaning |
|---|---|
| `sample` | Name. Repeat it on several rows for several lanes |
| `sex` | `XX`, `XY`, or empty to estimate it from the reads |
| `reads1`, `reads2` | FASTQ files of a pair. For single reads only `reads1`; all pipelines take them. If an archive merged the pairs into one file, [restore them](docs/restoring-pairs.md) |
| `alignment` | Instead of FASTQ: a BAM or CRAM file, aligned or not |
| `signal` | Instead of FASTQ: a folder of raw nanopore signal |
| `reference` | Only for a CRAM file written with another reference: that FASTA file |
| `note_...` | [Notes about the sample](#notes-about-a-sample), as many columns as you like |

```text
sample	sex	reads1	reads2	alignment
mother	XX	mother_L1_R1.fastq.gz	mother_L1_R2.fastq.gz	
mother	XX	mother_L2_R1.fastq.gz	mother_L2_R2.fastq.gz	
father	XY			father.cram
```

Some pipelines have columns of their own, see their README. Any other column is refused, because it may be a typing mistake.

#### Notes about a sample

Treatment, age, tissue: what no file name tells goes into columns whose names begin with `note_`, such as `note_treatment` or `note_age`. Every pipeline takes them.
The names may hold letters, digits and `_`. The text is free, except for tabs, line breaks and `"`. All rows of a sample need the same notes.

No step uses the notes. They are written, with the rest of the sheet, to `results/samples.tsv` of every run, one line per sample, and `rna` and `chromatin` write them beside every
coverage track in `results/coverage/tracks.tsv`. Files are named there without their folders. An empty note becomes `-`. To correct a note, change the sheet, then repeat `init` and `run`.

## What we want to build

This is the specification. If the code disagrees with it, one of them has to change.

| Topic | Decision |
|---|---|
| Aim | One set of pipelines for the common kinds of sequencing data that works the same way for every species, on a cluster or on one large computer. It replaces our old WDL pipeline [dna-seq](https://github.com/dna-seq-legacy/dna-seq) and shares no code with it |
| Species | Human, dog, cat and mouse are included, with a second assembly for human (`human-t2t`) and dog (`dog-canfam4`). Genome and species are easy to swap: one profile file, nothing about a species in the code |
| Reference | The best one by default, and the one just-dna-lite uses: human GRCh38, dog ROS_Cfam_1.0, cat F.catus_Fca126_mat1.0 |
| Input | FASTQ, BAM or CRAM, chosen in the sample sheet |
| Existing alignments | Reused if they were made on exactly our reference, proven by the checksum of every sequence. Otherwise the reads are aligned again |
| Mitochondria | A full part of the DNA pipelines, for every species: circular genome, heteroplasmy, copy number |
| Annotation and analysis | Not here. The results go to just-dna-lite and the other projects of the ecosystem. No VEP or similar |
| Tools | As modern as possible, preferably Rust, even if a bit rough. Legacy tools such as GATK are left out, or optional and off by default. Versions are checked at the source with `scripts/check_versions.py`, not from memory |
| Workflow runner | [oxo-flow](https://github.com/Traitome/oxo-flow). No WDL |
| Installation | Containers only. No conda, Bioconda, mamba or pixi, and no images built from them |
| Python | Only with [uv](https://docs.astral.sh/uv/): `uv sync` and `uv run` for our command line, locked `uv` installs inside the images, `uvx` for a tool needed once |
| Tables and genome intervals | [polars-bio](https://github.com/biodatageeks/polars-bio) (with polars) everywhere. The one exception is large joins: polars-bio writes Parquet and [DuckDB](https://duckdb.org/) joins it, which is more efficient there. No pandas or numpy in our code |
| Containers | Apptainer or Podman rather than Docker. A few images: one with our small tools that work in one stream, one more per pipeline where needed, and official images of big tools |
| Where it runs | Command line on the Haumea cluster (Slurm, Apptainer). Command line or graphical interface on a Linux computer |
| Speed | Tools pass reads on in streams. Steps that do not depend on each other run at the same time |

## How the repository is organised

```text
pipelines/NAME/    one folder per pipeline: manifest, rules, scripts, test, README
modules/           rules and scripts that several pipelines share, and one file per index
genomes/           one profile per genome
containers/        recipes of our images
profiles/          settings per cluster
src/               the command line: checks samples and writes run folders
```

[Adding a pipeline](docs/adding-a-pipeline.md) explains the rest.

## How a run looks

In the terminal by default. `just-pipelines ui` shows the same run in the web page of oxo-flow
([how, and who may use it](docs/running-locally.md#with-a-graphical-interface)). Here the `dna` pipeline on real reads of HG002:

![The steps of the DNA pipeline as a graph in the web page of oxo-flow](docs/images/ui-dna-steps.jpg)

## What is tested

Every pipeline is tested twice: on a **simulated** genome where we know the truth, and on **real** public human data against a result from outside this
project. The samples, commands and limits behind each number are in [docs/VALIDATION.md](docs/VALIDATION.md).

| What you get | Pipeline | Checked against | Result | Simulated | Real data |
|---|---|---|---|:-:|:-:|
| **Small variants**, short reads | `dna` | Genome in a Bottle, six people of two families | [**F1 0.993 to 0.997** single bases, **0.984 to 0.998** insertions and deletions, the lowest from uneven libraries; 0.15 to 0.56 % of the child's variants do not fit the parents](docs/VALIDATION.md#dna-small-variants) | ✅ | ✅ |
| **Small variants**, the same reads as other pipelines | `dna` | precisionFDA Truth Challenge V2, HG002 at 35x | [**fifth of six:** F1 0.9964 and 0.9957, behind DRAGEN, Sentieon, Roche and Google's entry of 2020, ahead of GATK](docs/VALIDATION.md#dna-beside-other-pipelines-on-the-same-reads) | ✅ | 🟡 |
| **Small variants**, long reads | `nanopore` | Genome in a Bottle, HG002, chromosome 20 | [**F1 0.9995** single bases, 0.93 insertions and deletions](docs/VALIDATION.md#nanopore-hg002-chromosome-20) | ✅ | ✅ |
| **Gene expression** | `rna` | known mixtures and PCR of 10,192 genes (SEQC) | [**94 %** of genes fit the mixture; **97 %** change in the direction PCR sees](docs/VALIDATION.md#rna-results-on-seqc) | ✅ | ✅ |
| **Methylation per CpG** | `methylation` | Bismark, run by two other groups, two samples | [**correlation 0.994** and **0.984** over 16.8 and 26.7 million CpGs](docs/VALIDATION.md#methylation-one-human-em-seq-sample) | ✅ | ✅ |
| **Open chromatin**, ATAC-seq | `chromatin` | ENCODE, GM12878 | [**98 %** of ENCODE's strict peaks found; 96 % of ours are in ENCODE's default set](docs/VALIDATION.md#chromatin-results-on-atac-seq-of-gm12878) | ✅ | ✅ |
| **Histone marks**, ChIP-seq | `chromatin` | ENCODE, four experiments, two cell types | [**95 to 99 %** of our peaks are in ENCODE's default set; 64 to 93 % of ENCODE's found, its weak ones are missing](docs/VALIDATION.md#21-experiments-of-encode-from-the-raw-reads) | ✅ | ✅ |
| **Open chromatin**, DNase-seq | `chromatin` | ENCODE, K562 | [**83 to 87 %** of ENCODE's peaks found; 96 % of cuts at the same base](docs/VALIDATION.md#chromatin-results-on-dnase-seq-of-k562) | ✅ | ✅ |
| **Contact maps**, Hi-C | `contacts` | 4DN, GM12878 | [**correlation 0.98** at 1 Mb with 4DN's map of the same reads](docs/VALIDATION.md#contacts-results-on-hi-c-of-gm12878) | ✅ | ✅ |
| **5' ends of RNA**, PRO-cap | `ends` | ENCODE, K562 and four more cell lines | [**correlation 0.91 to 0.98** per base with ENCODE's tracks of the same reads](docs/VALIDATION.md#ends-results-on-pro-cap-of-k562) | ✅ | ✅ |
| **5' ends of RNA**, CAGE and RAMPAGE | `ends` | ENCODE, K562 | [**correlation 0.87 to 0.97** per base with ENCODE's tracks of the same reads](docs/VALIDATION.md#ends-results-on-cage-and-rampage-of-k562) | ✅ | ✅ |
| **Crosslinks of a protein to RNA**, eCLIP | `ends` | ENCODE, RBFOX2 in HepG2 | [**96 to 99 %** of ENCODE's crosslinks at the same base; the known motif is 30 times more often exactly there than in the input](docs/VALIDATION.md#ends-results-on-eclip-of-rbfox2) | ✅ | ✅ |
| **Enhancer activity**, STARR-seq | `chromatin` | published fly data | [activity **correlates 0.88 to 0.90**; under half of the published peaks found](docs/VALIDATION.md#chromatin-results-on-starr-seq-of-fly-cells) | ✅ | 🟡 |
| **Signal tracks** per base, RNA-seq | `rna` | the reads themselves, SEQC | sums over one chromosome agree for two samples; stranded libraries not run | ✅ | 🟡 |
| Structural variants, mitochondria, X and Y | `dna` | nothing yet | [ran on HG002; one X and one Y found](docs/VALIDATION.md#numbers-of-x-and-y-hg002) | ✅ | 🟡 |
| Phasing, repeats, methylation of long reads | `nanopore` | nothing yet | ran on chromosome 20 of HG002 | ✅ | 🟡 |
| Small variants from **single reads** | `dna` | the simulated truth | 99.1 % of single bases found, against 100 % with pairs | ✅ | ⬜ |
| **Transcription factors**, ChIP-seq | `chromatin` | ENCODE, CTCF in K562 | [**95 to 99 %** of ENCODE's peaks found in each replicate](docs/VALIDATION.md#chromatin-results-on-short-reads) | ✅ | ✅ |
| CUT&RUN, CUT&Tag | `chromatin` | | | ✅ | ⬜ |

✅ passed or compared with an outside result · 🟡 ran on real data, comparison partial or missing · ⬜ not yet

Each row rests on one data set so far, and agreement with another pipeline is not proof that both are right. We publish weak results too: see STARR-seq.

On simulated data, where we know the truth because we made it:

- all seven pipelines passed their whole tests on a cluster, with our images. The simulated genome holds a decoy like the virus in the human reference, and no result may name it. The results of `dna` are below;
- `fetch` downloaded whole human samples from EBI, and one tiny run from NCBI. The indexes for human, dog and cat were built with our commands;
- `fetch` with ENCODE: unit tests on the recorded metadata of eight experiments and their six controls. The list of files was compared with ENCODE's own search, without downloading, for the first six of them and for 6 random experiments of each of 19
  assays. One experiment, eCLIP of HNRNPA1 with its input (ENCSR154HRN, 2 GB), was downloaded, killed after 16 segments and continued; all six checksums were right. What `control` becomes was counted for all 592 experiments of ENCODE in which a sample of ChIP-seq or eCLIP has several controls (December 2026): all 54 such samples of eCLIP and 767 of 776 of TF ChIP-seq get one. Since then `ends` ran on such sheets of 49 CAGE experiments.

The DNA pipeline, on a tiny made-up genome with X, Y and a circular mitochondrial sequence:

| What | Result |
|---|---|
| FASTQ on two lanes; BAM and CRAM kept as they are; BAM aligned again; unaligned BAM | In each of the five cases all 176 small variants found, none too many |
| Single reads: FASTQ on two lanes, aligned and unaligned BAM | The same 176, none too many. No structural variants, as intended |
| Mitochondria | All 11 variants found, also next to the cut. The one in 3 % of the molecules is marked as not reliable, as intended |
| Two deletions of 1200 bases | Both found. The test does not look for false structural variants |
| Number of X, Y and mitochondrial copies | Right |

[docs/VALIDATION.md](docs/VALIDATION.md) collects the measurements on real data. [What to do next](docs/ROADMAP.md) is a list of its own. Simulated reads are much easier than real ones, so this shows that the parts fit together, not how accurate they are. **Not tested**:

- how accurate structural variants and variants on X, Y and in mitochondria of real samples are;
- CUT&RUN and CUT&Tag on real data, and STARR-seq of mammals; `nanopore` beyond the small variants of one chromosome;
- X of male cats in more than one animal: the border to the part shared with Y was measured in the same male that [the run with it](docs/VALIDATION.md#dna-dogs-and-cats) used;
- `dna` with single reads of a real sample;
- how accurate small variants in dogs and cats are: DeepVariant is trained on humans. The [first dog](docs/VALIDATION.md#dna-dogs-and-cats) looks plausible, but there is no truth set;
- Docker and Podman as the engine that runs the steps, ARM processors, macOS and Windows.

Run the tests yourself. The second and third need Apptainer and our image, and take a few minutes on 16 cores:

```bash
uv run pytest && uv run ruff check .
```

```bash
pipelines/dna/test/run.sh .cache/test first
```

```bash
pipelines/dna/test/run.sh .cache/test inputs
```

## Licence

AGPL-3.0. The tools in the containers have their own licences. The command line of oxo-flow is Apache-2.0; its graphical interface is free
for academic and personal use only, see [Running locally](docs/running-locally.md).
