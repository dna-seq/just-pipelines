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
| `coverage/SAMPLE.unique.plus.bw`, `.unique.minus.bw`, `.multi.plus.bw`, `.multi.minus.bw` | [Coverage tracks](#coverage-tracks): raw counts of reads on every base. An unstranded library has only `.unique.both.bw` and `.multi.both.bw` |
| `coverage/tracks.tsv` | One line per track: what is counted, strand, places, how reads with several places and duplicates count, library size, strandedness, and the columns of the sample sheet |
| `coverage/ucsc_names.tsv` | Our name and the name at UCSC of every contig |
| `quality.tsv` | The important numbers of each library: strandedness, shares of ribosomal and mitochondrial RNA, duplicates, exonic share and others |
| `quality_report.html` | MultiQC report |

`aligned/SAMPLE.cram` has the alignments with duplicates marked. Duplicates are counted: in RNA-seq many of them come
from strongly expressed genes, not from PCR.

### Coverage tracks

bigWig files with whole numbers, not divided by anything, one value per base:

- **Strand** is the strand of the RNA, not of the read. It follows the strandedness that `quality.tsv` shows. An unstranded library
  has one track for both strands; its `strand` in `tracks.tsv` is `both`.
- **Places.** `unique`: reads with one place in the genome (`NH` is 1). `multi`: reads with 2 to 20 places, counted once at each of
  them, so a read with five places adds to five. Reads with more places are not aligned. The column `several_places` of `tracks.tsv` says this for each
  file: `left out`, or `each place counts 1; reads with one place are left out`.
- **What counts.** Every read on each base it is aligned to: not in introns and deletions. Both reads of a pair count, so a base
  that both show counts twice. Duplicates are kept, as in the tables of counts.
- **Library size** in `tracks.tsv`: aligned reads, each once, of both strands and any number of places. It is the same for all tracks
  of a sample. Divide by it and multiply by a million for reads per million.
- Decoy sequences are left out, as everywhere. A track without any read holds a single 0 on the first base, because a bigWig file cannot be empty.
- The contigs have the names of our reference. `ucsc_names.tsv` translates chromosomes and mitochondria, `1` to `chr1` and `MT` to `chrM`;
  the names of unplaced sequences are left as they are, although UCSC may call them differently.
  Where chromosomes have accessions for names (`NC_073302.1` of the shrew), UCSC uses the same names, and so does the table.

`coverage/SAMPLE.tsv.gz` in the run folder, next to `results/`, holds the same numbers as text. It can be deleted when the run is finished; a later `run` in the same folder may then make it again.

## Steps and tools

| Step | Tool | Why |
|---|---|---|
| Trim | [fasterp](https://github.com/drbh/fasterp) 0.4.0 | fastp in Rust |
| Align | [rustar-aligner](https://github.com/scverse/rustar-aligner) 0.2.0 (commit a41c6ff) | STAR in Rust, by scverse. Its authors, and an independent check, found practically the same alignments as STAR 2.7.11b, whose last release is from January 2024 |
| Mark duplicates, sort | [dupblaster](https://github.com/fulcrumgenomics/dupblaster) 0.3.1, mako 0.1.9 | In the same stream as the alignment |
| Quantify | [salmon](https://github.com/COMBINE-lab/salmon) 2.14.0 | Rewritten in Rust in version 2. It turns the spliced alignments into alignments to transcripts, so nothing is aligned twice, and it finds the strandedness |
| Quality | [RustQC](https://github.com/seqeralabs/RustQC) 1.0.0 | dupRadar, featureCounts, RSeQC and Qualimap in one pass |
| Coverage tracks | samtools 1.25 (`depth`), [bigtools](https://github.com/jackh726/bigtools) 0.5.8 | `samtools depth` knows spliced alignments and picks strand and places with one filter, straight from the CRAM file. bigtools (Rust) writes the bigWig; it comes from the image of `chromatin`, so this pipeline needs that image too |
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
- **TPM of single reads.** Single reads do not show how long the fragments are, and salmon assumes 250 bases. Transcripts shorter than that would get a TPM many times too high. So the tables calculate TPM of single reads with an
  effective length of at least half the transcript; the column `TPM` in `salmon/SAMPLE/quant.sf` is still salmon's own. Take TPM of genes with short transcripts with care, and do not compare it closely between single and paired
  libraries. Counts are not touched.
- The ribosomal share counts reads in genes that the annotation calls rRNA. Copies missing in the reference are missed.
- Single reads that start at the same base count as duplicates, so this share is high in deep libraries with single reads.
- **Reads of low quality.** A read is left out if more than `max_low_quality` percent of its bases (40) have a quality under 15. In 149 libraries of ENCODE this took 6.6 % of the reads in the middle and 28 % at most.
  `--set max_low_quality=100` keeps all. What that does to the counts was not measured yet.
- No second pass of alignment, no correction for GC content.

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

The coverage tracks are compared base by base with a count of the alignments that the test makes itself, and the unique ones also with the
simulated reads on each strand. In December 2026 every base agreed with the CRAM file, and at most 0.3 %
of the bases differed from the simulated reads. The check fails if plus and minus are exchanged. Reads with several places are
compared with the CRAM file only.

The two scripts of the tracks also ran on their own on one real, unstranded sample of SEQC with 60 million aligned reads: 14 minutes, 4 GB of memory,
and the sum of each track equals the aligned bases in the CRAM file. Nothing lay on the virus EBV.

Not tested: coverage tracks per strand on real data; Docker and Podman; the dog and cat genomes; stranded, single-read and degraded real libraries; the sparse index.
