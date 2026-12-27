# methylation: bisulfite, enzymatic and TAPS short reads to methylation per CpG

FASTQ, BAM or CRAM in; methylated and unmethylated reads for every CpG out, as bedMethyl and bigWig, with CRAM and a
quality report. For research, not for clinical use.

**Status:** the whole test on simulated data passed on a cluster, from FASTQ, BAM and CRAM. On one real EM-seq sample the levels
agree with Bismark: [results](../../docs/VALIDATION.md#methylation-one-human-em-seq-sample). The limit for variants comes from the documentation
of the tool and has not been tested against known variants. Bisulfite, RRBS and TAPS have not been tested on real data.

```bash
just-pipelines reference human methylation      # once per genome; see "Memory" below
just-pipelines init methylation runs/my_run --samples samples.tsv --genome human
just-pipelines run runs/my_run
```

## Samples

| column | meaning |
|---|---|
| `sample` | name; several rows with the same name are lanes of one sample |
| `reads1`, `reads2` | FASTQ files; leave `reads2` empty for single reads |
| `alignment` | instead of FASTQ: a BAM or CRAM file, whose reads are restored and aligned again |
| `library` | `wgbs` (bisulfite, the default), `emseq` (enzymatic), `rrbs` (bisulfite after MspI) or `taps` |

Only directional libraries, which is what nearly all kits make. PBAT and most single-cell protocols are not
supported, because bwa-mem3 cannot align them.

## Steps

1. **Trimming**: fasterp. For RRBS Trim Galore, which also cuts off the two bases that were filled in at the MspI site.
2. **Alignment**: `bwa-mem3 mem --meth`. Finds candidate places with three letters, but scores them against the real
   sequence. So reads with much and with little methylation align equally well.
3. **Bias and conversion**: methylsieve. Measures methylation along the reads and masks the biased start of the reads
   (not for RRBS, where all reads start at a CpG). Measures conversion outside CpGs, in mitochondria and in spike-ins.
   Marks molecules that escaped the conversion, and they are not counted.
4. **Duplicates**: dupblaster, which keeps the two strands of a fragment apart. Not for RRBS, where all copies of a
   fragment start and end at the same place.
5. **Sorting**: mako. Steps 1 to 5 are one stream without files in between.
6. **Counting**: MethylDackel, both strands of a CpG together. Reads need mapping quality 10. Where mates overlap, the
   overlap is counted once.
7. **Report**: riker, MultiQC and one table for all samples.

### Variants at CpGs

A C>T variant looks like an unmethylated cytosine. The opposite strand tells them apart: conversion leaves its G alone,
while a variant changes it to A. A CpG is left out if at least a quarter of the reads of the opposite strand, and
at least 5 reads, show something else than G. RRBS and shallow data often have reads of one strand only; there
such variants stay in.

## Results

| file | content |
|---|---|
| `results/SAMPLE.CpG.bedmethyl.gz` | one line per CpG, in the 18 columns of modkit, with index |
| `results/SAMPLE.CpG.bw` | methylation in percent, for genome browsers |
| `results/SAMPLE.CpG.left_out.tsv.gz` | CpGs that have reads but are left out, with the reason (`variant`) and their reads. A CpG in neither table has no usable reads |
| `results/SAMPLE.CpG.json` | for other programs: what the table counts. The reference with the MD5 of every sequence, that both strands are added together, the masked read ends, the rules for duplicates and variants, the SHA-256 of the table, and the commit of the code that made it |
| `results/methylation_summary.tsv` | conversion, bias, duplicates and coverage of all samples |
| `results/quality_report.html` | the same with plots, and all other quality data |
| `aligned/SAMPLE.cram` | alignment; duplicates and unconverted molecules are marked |

In the bedMethyl file, column 10 is the number of reads, 11 the percent methylated, 12 the methylated and 13 the
unmethylated reads. Nanopore calls of modkit have the same columns. Two differences: `m` means 5mC and 5hmC together, which
bisulfite and EM-seq cannot tell apart, and the columns 14 to 18 are always 0. Spike-ins are not in the file.

The base qualities of masked read ends are 2 in the CRAM file. Keep the FASTQ files if you need the original ones.

## Settings

Change them with `just-pipelines init --set NAME=VALUE`.

| setting | default | meaning |
|---|---|---|
| `skip_unconverted` | `true` | Leave out molecules that escaped the conversion. Set it to `false` for samples with real methylation outside CpGs: neurons, embryonic stem cells, plants |
| `max_variant_fraction` | `0.25` | See "Variants at CpGs" |
| `control_contigs` | `lambda,pUC19` | Names of spike-ins. Used if the genome has them |

Spike-ins have to be sequences of the reference. Copy the genome profile, add their FASTA file as another
`[[sources]]` with the names `lambda` and `pUC19`, and give the path of the copy to `--genome`. Without them, look at the conversion
in mitochondria, which have next to no methylation.

## Memory

- **Index**: about 48 bytes per base, once per genome. bwa-mem3 estimates 144 GB for human, we measured 112 GB; dog and cat need about 115 GB
  by the same formula. A computer with 64 GB cannot build it. Build it on a cluster or a rented machine and copy the
  reference folder.
- **Alignment**: the index takes about 25 GB for human, so 64 GB should be enough. This is from the documentation of
  bwa-mem3; we have only run small genomes so far.

## Tools

| tool | version | date | licence | why |
|---|---|---|---|---|
| [bwa-mem3](https://github.com/fg-labs/bwa-mem3) | 0.19.0 | 2026-12 | MIT | bwa-meth's method in one fast program, and less biased by methylation |
| [methylsieve](https://github.com/fulcrumgenomics/methylsieve) | 0.3.0 | 2026-10 | MIT | conversion, bias and unconverted molecules in the stream |
| [dupblaster](https://github.com/fulcrumgenomics/dupblaster) | 0.3.1 | 2026-11 | MIT | marks duplicates in the stream and knows about strands |
| [mako](https://github.com/fg-labs/mako) | 0.1.9 | 2026-11 | MIT | sorting |
| [MethylDackel](https://github.com/dpryan79/MethylDackel) | 0.6.2 | 2026-10 | MIT | counts per CpG and leaves out variants; older in design, but nothing newer does both for bisulfite |
| [fasterp](https://github.com/drbh/fasterp) | 0.4.0 | 2026-11 | MIT | trimming in the stream |
| [Trim Galore](https://github.com/FelixKrueger/TrimGalore) | 2.7.0 | 2026-11 | GPL-3.0 | RRBS trimming; rewritten in Rust |
| [bigtools](https://github.com/jackh726/bigtools) | 0.5.8 | 2026-06 | MIT | bigWig |

Looked at and not used:

- **Bismark** 3.6 is now written in Rust, but aligns with Bowtie 2 and does not leave out variants.
- **rastair** 2 calls variants and methylation together, but only for chemistries that change the methylated cytosine
  (TAPS), and its licence forbids commercial use.
- **bwa-meth**: its method is in bwa-mem3. **biscuit** and **dnmtools** bring their own aligner or formats for no clear gain here.
- **methurator** estimates how many more CpGs deeper sequencing would find. Useful before ordering more, not in every run.

## Downstream: just-biomarkers

[just-biomarkers](https://github.com/dna-seq/just-biomarkers) computes ageing clocks from a table with one line per Illumina
probe (`cg...`) and one column per sample, with values from 0 to 1. Our file has genome positions instead. What is missing is a
step that maps positions to probes with the Illumina manifest of the assembly, for example from
[InfiniumAnnotation](https://zwdzwd.github.io/InfiniumAnnotation). It belongs into just-biomarkers. Its reader for
nanopore bedMethyl should take our files, since the columns are the same; this is not tested.

## Test

`pipelines/methylation/test/run.sh WORK_DIR` makes a genome of 0.6 million bases with a known methylation level at every
CpG, simulates bisulfite (two lanes), single-read, TAPS and RRBS libraries with variants, duplicates, unconverted
molecules and biased read ends, runs the pipeline and compares. `run.sh WORK_DIR inputs` repeats it from CRAM and BAM files.
