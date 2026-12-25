# chromatin: ATAC-seq, DNase-seq, ChIP-seq, CUT&RUN and CUT&Tag

Reads in; peaks, coverage tracks, a table of counts and a quality report out. For any genome with a profile. All assays share
one pipeline, because only two things differ: what is counted (cuts or fragments) and whether there is a control.

For research use. Differential analysis and motif search are not part of it: the tables of counts go into DESeq2, edgeR
or limma, the peaks into any motif tool.

## Input

```bash
just-pipelines reference human chromatin
just-pipelines init chromatin runs/marks --samples samples.tsv --genome human
just-pipelines run runs/marks
```

FASTQ files, paired or single-end, in one or several lanes, or BAM and CRAM files. An alignment made on exactly our reference is
reused. Besides the [usual columns](../../README.md#sample-sheet):

| Column | Meaning |
|---|---|
| `assay` | `atac`, `dnase`, `chip`, `cutrun`, `cuttag`, or `control` for an input or IgG sample. Needed. |
| `control` | Name of the input or IgG sample of this sample. `init` refuses a name that is not in the sheet, and any control of `dnase`. |
| `target` | What the antibody binds; not for `dnase`. Samples of one assay and target share one table of counts. |
| `group` | Samples with the same assay, target and group are biological replicates. |
| `peaks` | `narrow` (default) for open chromatin, transcription factors, H3K4me3 and H3K27ac; `broad` for H3K27me3, H3K9me3 and H3K36me3. `dnase` is always narrow. |

```text
sample	assay	target	group	control	peaks	reads1	reads2
open_1	atac		liver			open_1_R1.fastq.gz	open_1_R2.fastq.gz
open_2	atac		liver			open_2_R1.fastq.gz	open_2_R2.fastq.gz
k562	dnase		k562			k562.fastq.gz	
ctcf_1	chip	CTCF	liver	input		ctcf_1_R1.fastq.gz	ctcf_1_R2.fastq.gz
k27_1	chip	H3K27me3	liver	input	broad	k27_1_R1.fastq.gz	k27_1_R2.fastq.gz
input	control					input_R1.fastq.gz	input_R2.fastq.gz
```

A sample and its control, and replicates of one group, must be all paired or all single-end.

## Results

| File | Content |
|---|---|
| `results/peaks/SAMPLE.narrowPeak`, `.broadPeak` | Peaks of each sample |
| `results/consensus/SET.GROUP.narrowPeak`, `.broadPeak` | Peaks that the replicates of a group agree on |
| `results/consensus/SET.bed` | Peaks of all groups of an assay and target, joined where they overlap |
| `results/counts/SET.tsv` | Counts of every sample in these common peaks |
| `results/coverage/SAMPLE.bw` | Signal for a genome browser, per million fragments (per million cuts for ATAC-seq and DNase-seq) |
| `results/coverage/SAMPLE.raw.bw` | [Raw counts](#raw-tracks) on every base, of controls too: cuts for ATAC-seq and DNase-seq, fragments for the others |
| `results/coverage/tracks.tsv` | One line per raw track: what is counted, library size, the file of its control, and the columns of the sample sheet |
| `results/coverage/ucsc_names.tsv` | Our name and the name at UCSC of every contig |
| `results/quality_report.html`, `quality.tsv` | Quality of all samples |
| `fragments/SAMPLE.bed.gz` | The fragments behind all of this, indexed. ATAC-seq and CUT&Tag: shifted to the middle of the cut |
| `aligned/SAMPLE.cram` | All alignments, with duplicates marked |

SET is the assay, the target and the shape, for example `chip.CTCF.narrow`.

### Raw tracks

Whole numbers, not divided by anything, for those who do their own statistics. They count the lines of `fragments/SAMPLE.bed.gz`: each
different fragment once, without duplicates, mitochondria, low mapping quality, blacklist and decoys.

- **ATAC-seq**: the cuts, two per pair, one per single read, on the middle base of the cut ([shift](#decisions)), not widened.
- **DNase-seq**: the cuts, two per pair, one per single read, on the first base of the read, not moved and not widened. DNase I cuts *between* two bases.
  Of a fragment that begins at the cut this is the base to the right of it, of one that ends there the base to the left. So one cut can count on two
  neighbouring bases. Hotspot2, the program of ENCODE, counts reads of the reverse strand one base further to the right. Move them if you compare.
- **Everything else**: how many fragments cover the base. Single reads are made as long as the average fragment; `tracks.tsv` has the
  length in `reads_extended_to`.
- **Controls** have a track of their own, always of fragments, never subtracted or divided. The line of a treated sample names it in `control_file`.
  Several samples can share one. Single reads of a control get the average length of the samples it belongs to, so that both tracks compare.
- **Library size** is the number of fragments, or of cuts for ATAC-seq and DNase-seq, in the track: divide by it and multiply by a million for a signal per million.
- `strand` is always `both`, `places` always `unique`: fragments that fit elsewhere are left out by `min_mapq`.
- Contigs have the names of our reference. `ucsc_names.tsv` translates chromosomes and mitochondria (`1` to `chr1`, `MT` to `chrM`) and
  leaves the names of unplaced sequences as they are, although UCSC may call them differently.

`SAMPLE.bw`, the signal for a genome browser, is not in `tracks.tsv`. For ATAC-seq and DNase-seq it shows cuts widened to 150 bases.

## Steps

1. **Align** with [modules/short_reads](../../modules/short_reads.oxoflow): trim (FASTQ files; reads restored from BAM or CRAM are not trimmed again), align, mark duplicates, sort, in one stream.
2. **Fragments.** Kept are proper pairs or single reads with a mapping quality of 30 or more (`min_mapq`), each different
   fragment once. Left out are mitochondria and what touches the blacklist of the genome; dog and cat have none, which is fine.
   Everything after this step reads only this small file.
3. **Quality**: library complexity (NRF, PBC1, PBC2), fragment sizes, enrichment at gene starts, strand correlation (NSC, RSC).
4. **Peaks** per sample at a false discovery rate of 0.01 (`max_qvalue`), with the control if there is one, and the coverage track.
   A control gets peaks as well, called alone: they show where the input is uneven.
5. **Consensus**, common peaks and counts.
6. **Report.**

### Decisions

- **ATAC-seq peaks come from the cuts**, each widened to 150 bases, as in the ENCODE pipeline, not from whole fragments. Long
  fragments span nucleosomes, so whole fragments also fill the closed DNA between two open places. This is an argument, not a
  proof: on our simulated data both ways found all 61 open places without a false one, only the peaks from cuts were narrower
  (median 571 against 627 bases). `macs3 hmmratac` missed one place, split two and
  reported 14 small regions beside them.
- **DNase-seq peaks come from the cuts as well**, with the same window: `--nomodel --shift -75 --extsize 150`. The makers of MACS3 recommend this
  way for DNase-seq, half the window back and then the whole window ([manual](https://macs3-project.github.io/MACS/docs/callpeak.html)); their example is 200 bases wide. We take 150, the width
  of the peaks of [Hotspot2](https://github.com/Altius/hotspot2), the program of ENCODE, so that ATAC-seq and DNase-seq compare. Other widths were not tried. Hotspot2 itself is not in our images.
- **DNase-seq has no control here.** `init` refuses one, because peaks are compared with the cuts around them. Naked DNA cut with DNase I shows which
  sequences the enzyme prefers; that belongs into a model of footprints, which this pipeline does not make. Run such a sample as `control`, without naming it anywhere.
- **Duplicates of single DNase-seq reads:** two reads that begin at the same base of the same strand count once, although two cells can be cut
  at the same place. So the raw track of single reads never exceeds 2 at a base. Pairs are told apart by both ends and have no such limit.
  Column 5 of `fragments/SAMPLE.bed.gz` has the number of copies.
- **Quality of DNase-seq:** the share in peaks is one of cuts, not of fragments, like SPOT of ENCODE. Strand correlation is not reported, and
  no fragment length for single reads, because they do not show it.
- **Tn5 shift: 4 bases inwards on both sides.** The transposase copies 9 bases, and the fifth is the middle. In BED
  coordinates that is start + 4 and end - 4. The well-known "+4/-5" applied to a BED end is one base off, so that the two strands
  disagree.
- **Replicates: a majority must agree, no IDR.** Peaks are called on all replicates together, and kept if more than half of the
  replicates have a peak there of their own, sharing half of its length. This is ENCODE's overlap rule, extended to any number of
  replicates. A majority was more reliable than agreement of two in a study with more than two replicates
  ([Yang 2014](https://doi.org/10.5936/csbj.201401002)). IDR takes exactly two replicates, does not suit broad peaks, and its
  program has not changed since 2018.
- **Counts.** ATAC-seq and DNase-seq: fragments with at least one end in the peak, each once. Others: fragments that overlap it; single reads
  are first made as long as the average fragment.
- **Genome size** for the statistics: all known nuclear bases of the reference without the blacklist. There is no table of species.
- **Duplicates** are left out for CUT&RUN and CUT&Tag too. For very narrow targets this can cost some signal.

### Tools and why

| Step | Tool | Reason |
|---|---|---|
| Peaks | [MACS3](https://github.com/macs3-project/MACS) 3.1.0 (October 2026, BSD-3) | One caller for all these assays, with and without control, narrow and broad. Actively developed; this release made peak calling much faster |
| bigWig | [bigtools](https://github.com/jackh726/bigtools) 0.5.8 (June 2026, MIT) | Rust, replaces UCSC's programs |
| Consensus, counts, quality | our scripts with [polars-bio](https://github.com/biodatageeks/polars-bio) 0.38.0 (November 2026, Apache-2.0) | Rust core. A few lines each on the fragment file, instead of bedtools, deepTools, featureCounts and phantompeakqualtools |
| Fragments | samtools, awk, sort | In a stream, without decoding bases and qualities |

Looked at and not taken, December 2026:

| Tool | Why not |
|---|---|
| [macs3-rust](https://github.com/mobashirrahman/macs3-rust) 0.1.0 | A port of MACS3 3.0.5 by one person, two months old. Its gain of 2 to 5 times is smaller than what MACS3 3.1.0 itself reports. Worth another look |
| [drongo](https://github.com/rustgenomics/drongo) 0.5, [lanceotron-rs](https://crates.io/crates/lanceotron-rs) 0.1 | Rust, promising, but first published this month |
| [SnapATAC2](https://github.com/kaizhang/SnapATAC2) 2.10 | For single cells; calls MACS3 for peaks, and an older one |
| [gtars](https://github.com/databio/gtars) 0.12 | Rust; "still in early development" by its own account. Its parts for coverage and consensus would save us few lines |
| [deepTools](https://github.com/deeptools/deepTools) 4.1 | Now with a Rust core and good, but works on BAM files, one pass per question. We need one pass in all |
| [chromap](https://github.com/haowenz/chromap) 0.3.3 | Very fast, but a second aligner with its own index, and no CRAM for other uses |
| [Genrich](https://github.com/jsh58/Genrich) 0.6.2 | C; joins replicates well, but needs all alignments sorted by name once more, and has no mode for broad marks |
| [Omnipeak](https://doi.org/10.1093/nar/gkaf1454) | Did well in its makers' own comparison (2026); Java |
| SEACR, HMMRATAC, IDR, phantompeakqualtools | R, Java or not maintained |

For CUT&RUN no caller was best for every mark in an [independent comparison](https://doi.org/10.1093/bioinformatics/btaf375) of MACS2,
SEACR, GoPeaks and LanceOtron, so MACS3 is used there as well.

## What is tested

The whole test, from reads to results, passed on a cluster with our image, on simulated data.

Tested on a laptop, without containers: everything after the fragment files, that is quality, peaks (MACS3 3.1.0), coverage,
consensus, counts and the table of the report. The fragments came straight from the simulated truth of `test/make_data.py`: two
ATAC-seq and two ChIP-seq replicates, a broad mark, CUT&Tag, a single-end ChIP-seq sample and two inputs on a genome of 2.7 million
bases. `test/check.py` compares with numbers that it works out itself:

- All 61 open places and all 18 binding sites were found, without a false peak; the consensus left out the 7 places that only one
  replicate has.
- 99.5 % of the bases in broad peaks lie in the two simulated domains.
- Counts of pairs agree with the truth exactly; the share of fragments in peaks, the enrichment at gene starts, the coverage and
  the fragment length of the single-end sample agree within the limits of the check.

- The raw tracks are compared base by base with the fragments of the run, and those of pairs also with the simulated ones. In December 2026
  every base agreed with the fragments, and less than 0.1 % differed from the simulated ones. Of single reads only the length they are extended to is
  compared with the truth.

- **DNase-seq**, added in December 2026 and run with the whole test: two replicates of pairs and one sample of single reads, all of 36 bases. All 61 open places were found without a
  false peak, and nothing on the decoy. The raw tracks of the pairs differ from the simulated cuts by 0.02 %, those of the single reads by 1.2 %, because some short reads
  find no place. Counter-check: with the shift of ATAC-seq the same test fails for all three.

The simulated data are easy: strong peaks, an even background, no repeats of real genomes. They show that the steps are right, not how
well peaks are found in real data. For that, see the results on [ATAC-seq of GM12878](../../docs/VALIDATION.md#chromatin-results-on-atac-seq-of-gm12878) and
[DNase-seq of K562](../../docs/VALIDATION.md#chromatin-results-on-dnase-seq-of-k562).

The script of the raw tracks also ran on its own on one real ATAC-seq sample with 26 million fragments: under a minute, 13 GB of memory, and as many
cuts as twice the fragments. How the memory grows with deeper samples was not measured; the step asks for 32 GB.

Not tested: DNase-seq with reads longer than 36 bases, replicates of single DNase-seq reads, DNase-seq of other species; raw tracks of real ChIP-seq, CUT&RUN and CUT&Tag; a control of ATAC-seq or CUT&Tag in `tracks.tsv`; alignment of single-end reads, making fragments from CRAM (`fragments.sh`), reuse and realignment of BAM
and CRAM files, ChIP-seq on real data, CUT&RUN (handled exactly like paired ChIP-seq), CUT&Tag with a control.
