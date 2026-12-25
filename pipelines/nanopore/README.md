# nanopore: long-read whole genomes

From nanopore reads (or PacBio HiFi) to phased variants, structural variants, methylation of each haplotype, repeat lengths
and mitochondria, for any genome with a profile. **Not finished: it has not run as a whole yet**, see [below](#what-is-tested).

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
| Small variants | DeepVariant 1.10.0 | Official image, models for R10.4.1 and HiFi. Clair3 2.0.6 reports better values, but its official installation is based on conda |
| Phasing | LongPhase 2.1.2 | Phases SNVs and indels and marks the reads |
| Structural variants | Sniffles 2.8.1 | On our simulated reads it found all 14; dysgu 1.10.0 missed both duplications and doubted both homozygous deletions of 6 kb |
| Modified bases | modkit 0.6.4 | Joins both strands and splits by haplotype. Research use only. minimod 0.5.0 (MIT) is the open alternative |
| Repeats | STRdust 1.7.1 | Uses the haplotypes. pytrf 1.5.0 finds the repeats in the genome itself, so no human catalogue is needed |
| Depth | mosdepth 0.3.15, cramino 2.1.0 | |
| Mitochondria | rammap, bcftools, [mito_pileup.py](../../modules/scripts/mito_pileup.py) | Reads are aligned to the circle cut at two places. Each half is called where the cut is far away |

HiPhase, sawfish and TRGT may be used only with PacBio data, so they are left out.

## Settings

See `[config]` in [workflow.oxoflow](workflow.oxoflow), or `just-pipelines list`.

## What is tested

Only single steps, by hand, on the simulated reads of [test/make_data.py](test/make_data.py) (2.1 Mb genome, 36x, 1.5 % errors):

- Filter, alignment, phasing and haplotype marks, modified bases, mitochondria: the scripts of the pipeline.
- Structural variants, repeats and copy numbers: the tools or the Python script with the same options, not the whole step.
- Phasing started from the true variants, not from those of DeepVariant.

Not tested: the workflow as a whole, DeepVariant on these reads, HiFi reads, reuse of a finished alignment, the final VCF and the
report of this pipeline, real data, run time and memory on a whole genome, and basecalling. The recipe of the image `dorado`
lacks the checksum of its download and does not build yet.

oxo-flow accepts the workflow and plans the right steps for FASTQ and for raw signal; that is only the plan, nothing was computed.
`test/run.sh WORK_DIR` is written to test the workflow as a whole, but was never started.

## Limits

- Large deletions of mitochondrial DNA are not called.
- Insertions and deletions in runs of one base are the weak point of nanopore reads. In mitochondria they are marked `homopolymer`.
- Copy numbers are not corrected for GC content.
