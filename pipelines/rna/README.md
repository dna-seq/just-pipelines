# rna: bulk RNA-seq (short reads) to counts per gene and per transcript

FASTQ, BAM or CRAM in; tables of counts and TPM over all samples out, for DESeq2, edgeR, limma, tximport and others,
plus splice junctions, CRAM and a quality report. The pipeline does not compare groups of samples.

```bash
uv run just-pipelines reference human rna        # once per genome
uv run just-pipelines init rna runs/my_rna --samples samples.tsv --genome human
uv run just-pipelines run runs/my_rna
```

## Input

Paired or single reads, one row per lane. Reads of a BAM or CRAM file are taken out and aligned again. One sample cannot
have both paired and single reads. The column `strandedness` is optional:

| Value | Library |
|---|---|
| `auto` (default) | Found from the reads |
| `reverse` | The first read is antisense to the RNA: dUTP kits, for example Illumina Stranded |
| `forward` | The first read has the direction of the RNA |
| `unstranded` | Both directions |

## Results

| File in `results/` | Content |
|---|---|
| `gene_counts.tsv`, `gene_tpm.tsv` | One row per gene, one column per sample. Counts are rounded to whole numbers |
| `transcript_counts.tsv`, `transcript_tpm.tsv` | The same per transcript |
| `genes.tsv`, `transcripts.tsv` | Name, type and place of each gene; the gene of each transcript |
| `salmon/SAMPLE/` | Output of salmon, for tximport, which corrects for the length of transcripts |
| `junctions/SAMPLE.SJ.out.tab` | Splice junctions in the format of STAR |
| `quality.tsv` | The important numbers of each library: strandedness, shares of ribosomal and mitochondrial RNA, duplicates, exonic share and others |
| `quality_report.html` | MultiQC report |

`aligned/SAMPLE.cram` has the alignments with duplicates marked. Duplicates are counted: in RNA-seq many of them come
from strongly expressed genes, not from PCR.

## Steps and tools

| Step | Tool | Why |
|---|---|---|
| Trim | [fasterp](https://github.com/drbh/fasterp) 0.4.0 | fastp in Rust |
| Align | [rustar-aligner](https://github.com/scverse/rustar-aligner) 0.2.0 (commit a41c6ff) | STAR in Rust, by scverse. Its authors, and an independent check, found practically the same alignments as STAR 2.7.11b, whose last release is from January 2024 |
| Mark duplicates, sort | [dupblaster](https://github.com/fulcrumgenomics/dupblaster) 0.3.1, mako 0.1.9 | In the same stream as the alignment |
| Quantify | [salmon](https://github.com/COMBINE-lab/salmon) 2.14.0 | Rewritten in Rust in version 2. It turns the spliced alignments into alignments to transcripts, so nothing is aligned twice, and it finds the strandedness |
| Quality | [RustQC](https://github.com/seqeralabs/RustQC) 1.0.0 | dupRadar, featureCounts, RSeQC and Qualimap in one pass |
| Report | [MultiQC](https://github.com/MultiQC/MultiQC) 1.35 | |

Looked at and not taken:

- **STAR** 2.7.11b: see above. **STAR-rs** 3.1.0: another STAR in Rust, with few users.
- **minimap2** 2.31 with `splice:sr`: its author measured 20 GB instead of 49 GB for STAR, and fewer wrong variants near
  junctions, but slightly fewer junctions of the annotation. The best alternative if memory is short. **minibwa** cannot
  align over introns.
- **salmon** on the reads, or on STAR's alignments to transcripts: the same accuracy on our simulated data, but with a second
  index or more files.
- **kallistors** 0.8.0: very fast, but no alignment to the genome, so no junctions and little quality control.
- **piscem**, **alevin-fry**, **oarfish**: made for parts of salmon, single cells and long reads.

## Good to know

- salmon sets some rare isoforms to zero. Its option `--useEM` does that less, but in our simulations with many silent
  isoforms it found almost three times as many isoforms that were not there. Trust genes more than rare transcripts.
- The ribosomal share counts reads in genes that the annotation calls rRNA. Copies missing in the reference are missed.
- Single reads that start at the same base count as duplicates, so this share is high in deep libraries with single reads.
- No second pass of alignment, no correction for GC content, no bigWig files.

## Memory

The index of the human genome takes 26 GB and is held in memory while aligning. Four human samples needed 49 GB at most, so a computer with 64 GB
aligns one sample at a time. Building the index took 43 minutes on 16 cores and 22 GB. With less than about 35 GB, `just-pipelines reference`
builds a sparse index, which by our calculation takes about 19 GB. We have not measured that one.

## What is tested

`test/run.sh WORK_DIR` simulates 62 genes with isoforms, overlaps on both strands, near-identical copies, isoforms
unknown to the annotation, ribosomal and mitochondrial RNA, DNA background and duplicates. It compares counts, TPM,
junctions, strandedness and quality numbers with the truth, for a reverse, a forward and a single-read library, from FASTQ, BAM
and CRAM. In December 2026 all checks passed: the largest error of a gene with 200 fragments or more was 5 %, and 1 to 2 % of
the fragments went to a wrong transcript.

That run was on one computer with oxo-flow and the programs of our images, but with another program than Apptainer to start
them.

On real data it ran with Apptainer on a cluster, on four human samples of the project SEQC: [results](../../docs/VALIDATION.md#rna-results-on-seqc).

Not tested: Docker and Podman; the dog and cat genomes; stranded, single-read and degraded real libraries; the sparse index.
