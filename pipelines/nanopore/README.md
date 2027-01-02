# nanopore: long-read whole genomes

From nanopore reads (or PacBio HiFi) to phased variants, structural variants, methylation of each haplotype, repeat lengths
and mitochondria, for any genome with a profile. It has not run on a whole real genome yet, see [below](#what-is-tested).

## Input

One row per file; several rows of one sample are joined. Give one of:

| Column | Content |
|---|---|
| `reads1` | FASTQ. It carries no modified bases, so the methylation files stay empty |
| `alignment` | BAM or CRAM, aligned or not. The tags for modified bases (`MM`, `ML`) are kept, also when the reads are aligned again |
| `signal` | Folder of POD5 files. Needs a GPU and the image `dorado` |

`platform` is `ont` (default, for R10.4.1 pores) or `hifi`. The two differ only in the preset of the aligner, the model of
DeepVariant and the mode of LongPhase. Dorado reads the chemistry from the signal, so there is no column for it.

## Results

| File in `results/` | Content |
|---|---|
| `SAMPLE.vcf.gz` | Small variants, nuclear and mitochondrial, phased, for just-dna-lite. Same form as from [dna](../dna/README.md) |
| `SAMPLE.sv.vcf.gz` | Structural variants, phased where the reads allow it |
| `SAMPLE.methylation.{all,haplotype1,haplotype2}.bed.gz` | 5mC and 5hmC at every CpG (bedMethyl) |
| `SAMPLE.repeats.vcf.gz` | Lengths of short tandem repeats on both haplotypes |
| `SAMPLE.depth.bed.gz`, `SAMPLE.copy_number.bed` | Depth and copies in windows of 10 kb; gains and losses from about 50 kb on |
| `quality_report.html` | One report for all samples |

`aligned/SAMPLE.cram` holds the reads with their haplotype (tags `HP`, `PS`) and modified bases.

## Steps and tools

| Step | Tool | Why |
|---|---|---|
| Basecalling, optional | Dorado 2.2.0 | The makers' basecaller. Research use only, only for nanopore data |
| Filter | chopper 0.15.0 | Rust, passes the tags on. nanoq had no release since 2023 |
| Alignment | rammap 1.3.0 | Rust port of minimap2. On our simulated reads its alignments were the same as those of minimap2 2.31 |
| Sorting | mako 0.1.9 | As in the other pipelines |
| Small variants | DeepVariant 1.10.0 | Google's image with the memory allocator jemalloc added, models for R10.4.1 and HiFi. Clair3 2.0.6 reports better values, but its official installation is based on conda |
| Phasing | LongPhase 2.1.2 | Phases SNVs and indels and marks the reads |
| Structural variants | Sniffles 2.8.1 | On our simulated reads it found all 14; dysgu 1.10.0 missed both duplications and doubted both homozygous deletions of 6 kb |
| Modified bases | modkit 0.6.4 | Joins both strands and splits by haplotype. Research use only. minimod 0.5.0 (MIT) is the open alternative |
| Repeats | STRdust 1.7.1 | Uses the haplotypes. pytrf 1.5.0 finds the repeats in the genome itself, so no human catalogue is needed. Runs of a single base and pieces of satellite arrays are left out |
| Depth | mosdepth 0.3.15, cramino 2.1.0 | |
| Mitochondria | rammap, bcftools, [mito_pileup.py](../../modules/scripts/mito_pileup.py) | Reads are aligned to the circle cut at two places. Each half is called where the cut is far away |

HiPhase, sawfish and TRGT may be used only with PacBio data, so they are left out.

## Settings

See `[config]` in [workflow.oxoflow](workflow.oxoflow), or `just-pipelines list`. Two need an explanation:

| Name | Default | Meaning |
|---|---|---|
| `small_variants_max_depth` | 55 | If a sample is deeper, DeepVariant gets a random share of its reads: the limit divided by the depth. 0 always gives it all reads |
| `deepvariant_jemalloc` | yes | A faster memory allocator for the first stage of DeepVariant. `no` switches it off |

## Good to know

- **More depth is not better for DeepVariant on nanopore reads.** On chromosome 20 of HG002 (97x) it missed 2,138 of 71,333 true single-base variants with all
  reads, and 31 with the limit of 55. In a test on 2 million bases the loss began between 57x and 66x.
- **Only the small variants use fewer reads.** Phasing, structural variants, modified bases, repeats, mitochondria and depth use all of them. In the VCF, the
  depth (`DP`) and the read counts (`AD`) of nuclear variants are those of the share.
- **The same reads are chosen every time**, by their names. The report shows the share as "Reads for small variants"; depth, limit and share are in `qc/SAMPLE.read_share.tsv`.
- **The depth** is the mean depth of a chromosome in the middle: half of all nuclear bases lie on chromosomes that are no deeper. So the limit also works if the
  reads cover only one chromosome, but not for reads of small regions.
- **Sites without a call:** where DeepVariant sees a possible variant but cannot decide (`./.`, filter `NoCall`), the final VCF has a line with `./.` (`.` where there is one copy) and this filter. It means "not known", not "the same as the reference". The report counts these sites.
  Most are errors of the reads, but true variants can be among them. They are all in `deepvariant/SAMPLE.vcf.gz`. The number does not measure how many true variants are
  missing: on chromosome 20 of HG002 it was 56,285 with all reads and 60,118 with the limit, which misses far fewer.
- **Space:** the temporary folder holds a copy of the reads for the part of the genome that is being called, up to about a sixth of them for human.

## What is tested

**Simulated reads** of [test/make_data.py](test/make_data.py) (2.1 Mb genome, 36x, 1.5 % errors), the whole workflow with `test/run.sh`:

- `first` and `inputs`: unaligned BAM, FASTQ, a finished alignment, an alignment that is made again, and reads with few errors as `hifi`.
- `depth`: the finished alignment with a limit of 25. All 1,581 nuclear single-base variants were found, none too many; structural variants, repeats and methylation
  still use all reads. 94 % of the insertions and deletions called were right, against 97 % at 36x; the test accepts 90 % here and 95 % otherwise.
- By hand: the finished alignment was cut in half and `run` repeated once. It was made again, and the check of `first` passed; a further repeat started nothing. At 44x, where the
  alignments are larger than 64 MiB, one repeat was enough too. These runs had one sample cut; a whole genome was not tried.

**Real reads:** chromosome 20 of HG002, R10.4.1, two flow cells, 97x, against Genome in a Bottle 4.2.1. Only the step `small_variants` ran with the limit, on 56.9 % of the reads:

| Variants | Reads | In the truth | Missed | False | F1 |
|---|---|---|---|---|---|
| Single bases | all | 71,333 | 2,138 | 67 | 0.9843 |
| Single bases | limit of 55 | 71,333 | 31 | 46 | 0.9995 |
| Insertions and deletions | all | 11,256 | 1,176 | 506 | 0.9236 |
| Insertions and deletions | limit of 55 | 11,256 | 866 | 611 | 0.9343 |

**Not tested** for the limit: real HiFi reads, which get the same limit although the loss was only seen with nanopore reads; other chemistries and basecalling models;
other samples, chromosomes and random shares; the whole workflow on real reads with the limit. In `dna`, short reads at a high depth were not tested, and there is no limit.

**Not tested** at all: a whole genome, with its run time and memory, and basecalling. The image `dorado` builds and the program starts, but it has not read a signal yet.

## Limits

- Large deletions of mitochondrial DNA are not called.
- Insertions and deletions in runs of one base are the weak point of nanopore reads. In mitochondria they are marked `homopolymer`.
- Copy numbers are not corrected for GC content.
