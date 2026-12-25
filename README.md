# just-pipelines

Pipelines for omics data, built from modern tools. The first one turns whole-genome sequencing reads of a
**human, dog or cat** into variant files for [just-dna-lite](https://github.com/dna-seq/just-dna-lite).

It replaces our old WDL pipeline, [dna-seq](https://github.com/dna-seq-legacy/dna-seq), and shares no code with it.

> **Status:** first version. See [What is tested](#what-is-tested) before you trust a result.

## What we want to build

This is the specification. If the code disagrees with it, one of them has to change.

**Goal.** One pipeline, from raw reads to a VCF that just-dna-lite can read, that works the same way for several
species, on a cluster or on one large computer.

| Topic | Decision |
|---|---|
| Species | Human, dog and cat. A species is one [profile file](species/); the workflow itself knows none of them. |
| Reference | One assembly per species, the one just-dna-lite uses: human GRCh38, dog ROS_Cfam_1.0, cat F.catus_Fca126_mat1.0. No support for older assemblies. |
| Input | FASTQ, BAM or CRAM, chosen in the sample sheet. Several lanes per sample are fine. |
| Existing alignments | Reused if they were made on exactly our reference, proven by the checksum of every sequence. Otherwise the reads are taken out and aligned again. |
| Mitochondria | A full part of the pipeline: circular genome handled, heteroplasmy reported, copy number estimated. For every species. |
| Output | One VCF per sample for just-dna-lite, plus gVCF, structural variants, CRAM and a quality report. |
| Annotation | Done by just-dna-lite. This pipeline annotates nothing: no VEP or similar. |
| Workflow runner | [oxo-flow](https://github.com/Traitome/oxo-flow). No WDL. |
| Tools | As modern as possible. Newer Rust tools are preferred where they are proven. An older tool needs a reason, given [below](#tools-and-why). Versions are checked against the real releases, not from memory. |
| Installation | Containers only. No conda, Bioconda, mamba or pixi, and no images built from them. |
| Containers | Apptainer or Podman preferred over Docker. |
| Where it runs | Slurm with Apptainer on the Haumea cluster (command line), and a Linux computer with enough memory (command line or graphical interface). |
| Speed | Steps that do not depend on each other run at the same time. |

## Quick start

You need Linux on x86-64, [uv](https://docs.astral.sh/uv/) and [Apptainer](https://apptainer.org/) (or Podman or Docker, see
[Running locally](docs/running-locally.md)).

```bash
git clone https://github.com/dna-seq/just-pipelines && cd just-pipelines
```

```bash
uv sync && scripts/get-oxo-flow.sh
```

Get the container with our tools. Until it is published, build it (about 10 minutes):

```bash
apptainer build containers/tools.sif containers/tools.def
```

Download and index a reference, once per species:

```bash
uv run just-pipelines reference --species human
```

Describe your samples in a table, check them, and run:

```bash
uv run just-pipelines init runs/family --species human --samples samples.tsv
```

```bash
uv run just-pipelines run runs/family
```

`init` computes nothing. It checks the files, says for each sample whether its alignment will be reused and why, and
writes a run folder that holds the workflow, its scripts and all settings. `run --dry-run` shows every command.
Repeating `run` continues where it stopped.

### On Haumea

Add `--profile haumea` to `reference` and `run`. Each step then becomes a Slurm job with its own CPUs and memory, and
temporary files go to the local disk of the node. Start `run` inside `tmux`: it has to stay alive to submit the next
steps. The image is built as a job:

```bash
mkdir -p logs && sbatch scripts/build-image.sbatch
```

### Sample sheet

A tab-separated table. Paths may be relative to the table.

| Column | Meaning |
|---|---|
| `sample` | Name. Repeat it on several rows for several lanes. |
| `sex` | `XX`, `XY`, or empty to estimate it from the reads. |
| `reads1`, `reads2` | FASTQ files of a pair. |
| `alignment` | Instead of FASTQ: a BAM or CRAM file, aligned or not. |
| `reference` | Only for a CRAM file written with another reference: that FASTA file. |

```text
sample	sex	reads1	reads2	alignment
mother	XX	mother_L1_R1.fastq.gz	mother_L1_R2.fastq.gz	
mother	XX	mother_L2_R1.fastq.gz	mother_L2_R2.fastq.gz	
father	XY			father.cram
rex				rex.bam
```

All samples of one run belong to one species.

### Results

| File | Content |
|---|---|
| `results/SAMPLE.vcf.gz` | Small variants, nuclear and mitochondrial. **This is the file for just-dna-lite.** |
| `results/SAMPLE.sv.vcf.gz` | Structural variants. |
| `results/quality_report.html` | Quality report over all samples. |
| `deepvariant/SAMPLE.g.vcf.gz` | gVCF, for joint calling later. |
| `aligned/SAMPLE.cram` | Alignments, with duplicates marked. |
| `qc/SAMPLE.copies.json` | Mitochondrial copies per cell, number of X and Y chromosomes. |

## How it works

```mermaid
flowchart LR
    F[FASTQ] --> A
    B[BAM / CRAM] -->|other reference| A[trim, align,<br/>mark duplicates, sort]
    B -->|same reference| R[keep alignment]
    A --> C[CRAM]
    R --> C
    C --> D[DeepVariant]
    C --> M[mitochondria:<br/>two alignments, Mutect2]
    C --> S[dysgu]
    C --> Q[riker, copy numbers]
    D --> V[VCF for<br/>just-dna-lite]
    M --> V
    S --> SV[structural variants]
    Q --> P[quality report]
```

### Reusing an alignment

A BAM or CRAM file is reused only if its header shows that every sequence of our reference is there with the same
MD5 checksum, mitochondria included. Extra decoy sequences are harmless. Any other extra sequence, such as an ALT contig,
may hold reads that belong on our reference, so such a file is aligned again. So is a file without checksums in its
header, because nothing proves what it was aligned to. `init --realign` aligns everything again.

A reused alignment is not changed. Only what is missing is added: duplicate marks, sort order, index, read group.

### Mitochondria

Mitochondrial DNA is a circle, but a reference file is a line. Reads across the cut align badly, and variants there get
lost. So the mitochondrial reads are aligned twice: to the normal sequence, and to a copy rotated by half its length.
Every position is called from the copy where it lies far from the cut. This follows GATK's method for human
mitochondria, but the borders depend only on the length, so it works for any species.

Mutect2 in mitochondria mode finds variants present in only a part of the molecules. The final VCF has:

- `AF`, the share of molecules with the variant, and `AD`, the read counts;
- one allele (`1`) if the variant is in at least half of the molecules, otherwise `0/1`. just-dna-lite compares
  mitochondrial variants by a single allele, so a minor variant is not reported as the sample's sequence;
- at the six positions of the human sequence known for false calls, the filter `unreliable_site`.

Ensembl's dog and cat files contain no mitochondrial sequence. The profiles add it from RefSeq (NC_002008.4, NC_001700.1).

### X and Y

With one X and one Y, DeepVariant calls both with one copy, except in the regions they share (PAR), and the final VCF shows
one allele there. This works for human. For dog and cat it is switched off until the PAR border on their assemblies is
taken from a source and checked, so males get two-copy calls on X.

### Tools and why

| Step | Tool | Reason |
|---|---|---|
| Trimming, read statistics | [fasterp](https://github.com/drbh/fasterp) | fastp in Rust, same options and report |
| Alignment | [bwa-mem3](https://github.com/fg-labs/bwa-mem3) | Successor of bwa-mem2 |
| Duplicates | [dupblaster](https://github.com/fulcrumgenomics/dupblaster) | Works inside the stream, no extra pass. DeepVariant hardly needs it, but Mutect2 and dysgu do |
| Sorting | [mako](https://github.com/fg-labs/mako) | Fast sorting in Rust |
| Small variants | [DeepVariant](https://github.com/google/deepvariant) | Accurate, official container |
| Mitochondria | [GATK Mutect2](https://github.com/broadinstitute/gatk) | Older, but the tested method for heteroplasmy |
| Structural variants | [dysgu](https://github.com/kcleal/dysgu) | Python package, made for bwa alignments |
| Quality | [riker](https://github.com/fulcrumgenomics/riker), [MultiQC](https://github.com/MultiQC/MultiQC) | All metrics in one pass; one report |
| CRAM and VCF files | samtools, bcftools | Older, kept only to read, write and convert files |

There are three containers. Our own holds the small tools, because they pass reads to each other in one stream.
DeepVariant and GATK come as their makers' official images. Images are pinned by digest, downloads by SHA-256.

## What is tested

Being filled in.

## Development

```bash
uv run pytest && uv run ruff check .
```

The whole pipeline on a made-up species with known variants, in a few minutes on 16 cores:

```bash
tests/run_synthetic.sh .cache/synthetic first
```

```bash
tests/run_synthetic.sh .cache/synthetic inputs
```

| Path | Content |
|---|---|
| `species/` | One profile per species |
| `workflows/` | The oxo-flow workflows and the scripts of their steps |
| `src/just_pipelines/` | The command line: sample sheet, reuse decision, run folders |
| `profiles/` | Settings per cluster |
| `containers/` | Recipe of our tools image |

To add a species, copy a profile, set the assembly and its sources, and run `reference`.

## Licence

AGPL-3.0. The tools have their own licences. oxo-flow's command line includes its web part, which is free for academic use
only; see its licence files.
