# chromatin: ATAC-seq, DNase-seq, ChIP-seq, CUT&RUN, CUT&Tag and STARR-seq

Reads in; peaks, coverage tracks, a table of counts and a quality report out. For any genome with a profile. All assays share
one pipeline, because only two things differ: what is counted (cuts or fragments) and whether there is a control. STARR-seq is not about chromatin, but it is counted in the same way.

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
| `assay` | `atac`, `dnase`, `chip`, `cutrun`, `cuttag`, `starr` for the RNA of STARR-seq, or `control` for an input or IgG sample, and for the DNA of a STARR-seq library. Needed. |
| `control` | Name of the input or IgG sample of this sample. `init` refuses a name that is not in the sheet, any control of `dnase`, and `chip` and `starr` without one. If ChIP-seq really has none: `--set allow_no_control=true`. |
| `target` | What the antibody binds; not for `dnase` and `starr`. Samples of one assay and target share one table of counts. |
| `group` | Samples with the same assay, target and group are biological replicates. |
| `peaks` | `narrow` (default) for open chromatin, transcription factors, H3K4me3 and H3K27ac; `broad` for H3K27me3, H3K9me3 and H3K36me3. `dnase` and `starr` are always narrow. |
| `adapter1`, `adapter2` | What read 1 and read 2 run into in short fragments. Without them it is found from the reads, but not always: [look at old, short reads](#short-reads). |
| `note_...` | Anything else about the sample, such as `note_treatment`; see [notes](../../README.md#notes-about-a-sample). |

```text
sample	assay	target	group	control	peaks	reads1	reads2
open_1	atac		liver			open_1_R1.fastq.gz	open_1_R2.fastq.gz
open_2	atac		liver			open_2_R1.fastq.gz	open_2_R2.fastq.gz
k562	dnase		k562			k562.fastq.gz	
ctcf_1	chip	CTCF	liver	input		ctcf_1_R1.fastq.gz	ctcf_1_R2.fastq.gz
k27_1	chip	H3K27me3	liver	input	broad	k27_1_R1.fastq.gz	k27_1_R2.fastq.gz
input	control					input_R1.fastq.gz	input_R2.fastq.gz
enh_1	starr		k562	plasmids		enh_1_R1.fastq.gz	enh_1_R2.fastq.gz
plasmids	control					plasmids_R1.fastq.gz	plasmids_R2.fastq.gz
```

A sample and its control, and replicates of one group, must be all paired or all single-end.

### Several controls

A sample names one control. If there are several, for example an input of each replicate, give them all the same name in `sample`: they become lanes of one control. `just-pipelines fetch` does this for
experiments of ENCODE. A file may be in several such controls, but then it is aligned for each of them.

- **ENCODE pools as well.** Its [pipeline for ChIP-seq](https://github.com/ENCODE-DCC/chip-seq-pipeline2/blob/26eeda81a0540dc793fc69b0c390d232ca7ca50a/docs/input.md) compares every replicate with all controls together (`always_use_pooled_ctl`, on by
  default). Only if that is switched off does depth decide: a replicate then gets its own control, unless two controls differ by more than 1.2 times in depth (`ctl_depth_ratio`), its own control has fewer reads than the replicate, or it has none.
- **A very deep control is used whole here.** ENCODE takes a random part of it, as many reads as 5 times those of the sample, or 200 million if that is more ([code](https://github.com/ENCODE-DCC/chip-seq-pipeline2/blob/26eeda81a0540dc793fc69b0c390d232ca7ca50a/src/encode_task_choose_ctl.py)).
  MACS3 scales the deeper of the two down in both cases. The largest such control that `fetch` makes has 24 inputs, 144 GB and 1.6 billion reads. Nothing of that size was run; the step for peaks asks for 32 GB of memory.
- **Copies are looked for across all lanes**, as if they were one library. ENCODE looks in each control alone and then joins them. Two different molecules at the same place in two inputs count once here, twice there. For pairs this
  hardly ever happens. For single reads we worked out the loss from the numbers of reads in 166 such controls of ENCODE, as if the reads were spread evenly: at most 1.2 % for human, 9 % for fly and 15 % for worm.
- **Not pooled by `fetch`**, and left to you: pairs with single reads, reads that differ by 7 bases or more in length (from there on ENCODE's own [check](https://github.com/ENCODE-DCC/encoded/blob/dev/src/encoded/audit/experiment.py) reports it), and machines of different makers.

## Results

| File | Content |
|---|---|
| `results/peaks/SAMPLE.narrowPeak`, `.broadPeak` | Peaks of each sample |
| `results/consensus/SET.GROUP.narrowPeak`, `.broadPeak` | Peaks that the replicates of a group agree on |
| `results/consensus/SET.bed` | Peaks of all groups of an assay and target, joined where they overlap |
| `results/counts/SET.tsv` | Counts of every sample in these common peaks |
| `results/coverage/SAMPLE.bw` | Signal for a genome browser, per million fragments (per million cuts for ATAC-seq and DNase-seq) |
| `results/coverage/SAMPLE.raw.bw` | [Raw counts](#raw-tracks) on every base, of controls too: cuts for ATAC-seq and DNase-seq, fragments for the others |
| `results/coverage/SAMPLE.raw.smoothed.bw` | ATAC-seq and DNase-seq only: the same cuts, each [spread over 150 bases](#raw-tracks) |
| `results/coverage/SAMPLE.raw.once.bw` | DNase-seq only: the same without copies, see [duplicates](#duplicates-of-dnase-seq) |
| `results/coverage/tracks.tsv` | One line per raw track: what is counted, how reads with several places and duplicates count, library size, the file of its control, and the columns of the sample sheet with your notes |
| `results/samples.tsv` | The sample sheet, one line per sample |
| `results/coverage/ucsc_names.tsv` | Our name and the name at UCSC of every contig |
| `results/quality_report.html`, `quality.tsv` | Quality of all samples |
| `fragments/SAMPLE.bed.gz` | The fragments behind all of this, indexed. ATAC-seq and CUT&Tag: shifted to the middle of the cut |
| `aligned/SAMPLE.cram` | All alignments, with duplicates marked |

SET is the assay, the target and the shape, for example `chip.CTCF.narrow`.

### Raw tracks

Whole numbers, not divided by anything, for those who do their own statistics. They count the lines of `fragments/SAMPLE.bed.gz`: each
different fragment once, without mitochondria, low mapping quality, blacklist and decoys. Only `SAMPLE.raw.bw` of DNase-seq also counts the
[copies](#duplicates-of-dnase-seq). The column `duplicates` of `tracks.tsv` says it for each file.

- **ATAC-seq**: the cuts, two per pair, one per single read, on the middle base of the cut ([shift](#decisions)), not widened.
- **DNase-seq**: the cuts, two per pair, one per single read, on the first base of the read, not moved and not widened. DNase I cuts *between* two bases.
  Of a fragment that begins at the cut this is the base to the right of it, of one that ends there the base to the left. So one cut can count on two
  neighbouring bases. Hotspot2, the program of ENCODE, counts reads of the reverse strand one base further to the right. Move them if you compare.
- **Smoothed cuts** (`SAMPLE.raw.smoothed.bw`, ATAC-seq and DNase-seq): each cut of `SAMPLE.raw.bw` adds 1 to each of the 150 bases around it, 75 before the cut, the cut itself and 74 after it.
  Still raw counts: the sum is 150 times the number of cuts, less what would lie outside of the chromosomes. In `tracks.tsv` such a track is `smoothed cuts`, `reads_extended_to` has the window, and
  `library_size` is still the number of cuts. Change the window with `--set cut_window=100`. Single cuts are sparse, so use this one to compare with smoothed files.
  Divide it by the window before a logarithm such as log(1 + x): else a single cut already gives a large value, and the track agrees badly with `SAMPLE.raw.bw`
  (ENCSR628PLS, cells of 32 bases: correlation 0.59 as it is, 0.88 after division by 150).
  [ENCODE's pipeline for ATAC-seq](https://github.com/ENCODE-DCC/atac-seq-pipeline/blob/47ba8dff9c332e24b48e767303e9fcac98589cf2/src/encode_task_macs2_signal_track_atac.py) begins its signal files in the same way
  (`smooth_win` 150: MACS2 with `--shift -75 --extsize 150`). It then scales to a million and divides by a background that MACS2 works out from the same sample. We do neither.
  ENCODE's signal of DNase-seq also counts cuts in 150 bases, but in steps of 20 bases ([Hotspot2](https://github.com/Altius/hotspot2/blob/v2.1/scripts/density-peaks.bash)).
- **STARR-seq**: how many different fragments among the RNA cover the base. The track of its control is the same for the DNA of the library. Activity is
  RNA over DNA, each divided by its library size; we write both and never the ratio. See [what is counted](#starr-seq).
- **Everything else**: how many fragments cover the base. Single reads are made as long as the average fragment; `tracks.tsv` has the
  length in `reads_extended_to`.
- **Controls** have a track of their own, always of fragments, never subtracted or divided. The line of a treated sample names it in `control_file`.
  Several samples can share one. Single reads of a control get the average length of the samples it belongs to, so that both tracks compare.
- **Library size** is the number of fragments, or of cuts for ATAC-seq and DNase-seq, that the track counts, with the copies if the track has them: divide by it and multiply by a million for a signal per million.
- `strand` is always `both`.
- **Reads that fit several places are left out**, so `places` is always `unique` and `several_places` says `left out (mapping quality below 30)`, or 10 or 1 for [short reads](#short-reads). The aligner gives each read
  one place and a mapping quality, which is 0 if another place is just as good and low if one is almost as good. Below `min_mapq` the read does not count
  anywhere. Of a pair both reads must reach it; a read in a repeat can reach it because its mate lies in a place that is sure.
- Contigs have the names of our reference. `ucsc_names.tsv` translates chromosomes and mitochondria (`1` to `chr1`, `MT` to `chrM`) and
  leaves the names of unplaced sequences as they are, although UCSC may call them differently.

`SAMPLE.bw`, the signal for a genome browser, is not in `tracks.tsv`. For ATAC-seq and DNase-seq it shows cuts widened to 150 bases.

## Steps

1. **Align** with [modules/short_reads](../../modules/short_reads.oxoflow): trim (FASTQ files; reads restored from BAM or CRAM are not trimmed again), align, mark duplicates, sort, in one stream.
2. **Fragments.** Kept are proper pairs or single reads with a mapping quality of 30 or more (`min_mapq`; less for [reads under 30 bases](#short-reads)), each different
   fragment once. Left out are mitochondria and what touches the blacklist of the genome; dog and cat have none, which is fine.
   Everything after this step reads only this small file.
3. **Quality**: library complexity (NRF, PBC1, PBC2), fragment sizes, enrichment at gene starts, strand correlation of single reads (RSC).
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
- **Duplicates of DNase-seq** count in `SAMPLE.raw.bw` and nowhere else, see [below](#duplicates-of-dnase-seq).
- **Strand correlation of ChIP-seq.** RSC sets the peak at the fragment length beside the false peak at the read length, both above the background at a distance of 1,500 bases, as ENCODE's program does. 0.8 or more is good.
  In real libraries of single reads, two replicates of H3K4me1 got 2.7 and 3.1, two controls and a weak library 0.13 to 0.17. It is given for single reads only: of pairs, a control got 2.0. NSC is not reported: it divides by the background alone, which is almost zero here, because our fragments leave out the regions on the blacklist. So it cannot be compared with ENCODE's limit of 1.05.
- **Fragment length of single reads** comes from the same curve. If the peak is not clear (RSC under 0.8, as in most controls), 200 bases are taken. Peaks and tracks widen the reads to this length.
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

### Short reads

Reads of 20 to 36 bases were usual until about 2012, and much of ENCODE is made of them. bwa-mem3 reports nothing with a score below 30, so by itself it aligns no read under 30 bases. If the reads of a
sample have **less than 40 bases after trimming** (the median of the first 25,000; of several lanes the shortest counts), they are aligned with other limits, and the log of the alignment says so:

| | From 40 bases on | Shorter |
|---|---|---|
| Lowest score (`-T`) | 30 | the length less 10, that is two wrong bases, but at least 20 |
| Seed (`-k`) | 19 | 12. A longer seed overlooks places that fit almost as well, and the mapping quality is then too good. Below 22 bases it stays 19, or too few reads would be left |

**Mapping quality.** It grows with the difference to the second best place, so short reads cannot reach 30. `min_mapq` holds for reads of 30 bases or more. From 21 to 29 bases 10 is enough, and
below 21 bases it is 1, that is one place that is better than all others. If `min_mapq` is lower than that, it holds for all.

**Measured** on 100,000 simulated reads of each length from the whole human genome, with 0.1 % of the bases changed by variants and 0.9 % by errors, and on 50,000 reads with their bases shuffled, which belong nowhere (December 2026).
Beside it bwa 0.7.19 `aln`, with the settings and the lowest mapping quality of ENCODE: its [pipeline for ChIP-seq](https://github.com/ENCODE-DCC/chip-seq-pipeline2/blob/26eeda81a0540dc793fc69b0c390d232ca7ca50a/src/encode_task_bwa.py) asks for 30 (today it takes bowtie2 if nothing else is chosen; that was not tried), that for
[DNase-seq](https://github.com/ENCODE-DCC/dnase-seq-pipeline/blob/581ee2cd9a79c255ae9d082ac8f5a0caf237b5be/wdl/subworkflows/align_fastq_with_bwa.wdl) for 10.

| Bases | Found and right: before | now | bwa aln | Wrong place, of those kept: now | bwa aln | Shuffled reads kept: now | bwa aln |
|---|---|---|---|---|---|---|---|
| 20 | 0 | 58.3 % | 61.3 % | 1.32 % | 0.86 % | 1.8 % | 21.0 % |
| 21 | 0 | 57.6 % | 67.4 % | 0.72 % | 0.57 % | 0.6 % | 29.4 % |
| 25 | 0 | 60.8 % | 67.0 % | 0.22 % | 0.01 % | 0.2 % | 4.4 % |
| 28 | 0 | 69.7 % | 71.0 % | 0.22 % | 0.00 % | 0.2 % | 0.5 % |
| 32 | 57.7 % | 70.7 % | 73.4 % | 0.04 % | 0.00 % | 0.00 % | 0.04 % |
| 36 | 73.5 % | 75.9 % | 75.4 % | 0.03 % | 0.00 % | 0.00 % | 0.01 % |
| 50 | 82.3 % | 82.3 % | 84.3 % | 0.03 % | 0.00 % | 0.00 % | 0.00 % |

bwa aln: mapping quality of 10 or more for 20 and 21 bases, as for DNase-seq, 30 for the others, as for ChIP-seq.

- **Fewer than bwa aln finds below 30 bases, but far fewer foreign reads get a place.** bwa aln allows two wrong bases in 20, and then a fifth to a third of the shuffled reads fit somewhere. No second aligner was added: it would need its own index for every genome.
- **On real reads** of 25 bases (FOXP2, ENCSR000BGB) we keep 51.6 % of the reads and ENCODE 53.6 %. We have 90 % of the reads that ENCODE keeps, 0.09 % of them at another place. Limits of 10, 15 and 20 gave equally good peaks, 30 worse ones.
- **The seed for 20 and 21 bases** was chosen on real reads too: with 19 instead of 12, DNase-seq with a linker (ENCSR000EJX) has 21 % more fragments, and of the strongest 125,000 peaks 84.6 instead of 82.4 % are ENCODE's.
- More results: [short reads of ENCODE](../../docs/VALIDATION.md#chromatin-results-on-short-reads).

**Longer reads do not change.** Samples with reads of 50 bases or more give the same alignments as before, unless trimming leaves less than 40 of them.

**Old DNase-seq can hold a linker.** In the oldest protocol an enzyme leaves 20 or 21 bases of DNA, and then the read runs into the linker `TCGTATGCCGTCTTCTGCTTG`. It is not found by itself, and then hardly any read aligns: name it
in `adapter1`. `just-pipelines fetch` does this for the two laboratories of ENCODE that used the protocol: we looked into all their 137 files with reads of 36 bases or more, and 136 have the linker. For other short reads of DNase-seq it prints a `NOTE`
if ENCODE names no adapter. The adapters that ENCODE does name are not filled in: in some files read 1 runs into the one that is listed for read 2. They are found from the reads.
Of an adapter in the sheet the first 12 bases are looked for, and then reads are not thrown away for unread bases (N) behind the DNA.

### Is the library good enough?

Peaks are called in every library, also in one without open chromatin, and their number does not show it. The testis ENCSR978QUT (DNase-seq) has 494,532 peaks, about four times as many as a usual sample, but a signal at gene starts of only 2.6
times the surroundings. 87 % of its strongest 1,000 peaks are in ENCODE's strict set, 26 % of the next 4,000, and about 4 % of the rest.

**For few but sure peaks of DNase-seq, take those with 20 or more in column 9** (-log10 of the q-value). In all 15 samples that we compared, 85 to 100 % of them are in ENCODE's default set, but only 1 to 18 % of those under 5. The weak ones are not all noise: in five of seven pairs of replicates 28 to 51 % of the peaks from 3 to 5 come back in the other replicate, and 2 to 9 % by chance; in two pairs only 7 and 10 % in one direction
([table](../../docs/VALIDATION.md#chromatin-how-far-down-our-dnase-seq-peaks-can-be-trusted)). `awk '$9 >= 20'` keeps only these. Deep libraries with a weak signal have the most weak peaks, and there it is not known how many are real.

**For ATAC-seq and DNase-seq the log and the quality report warn if the signal at gene starts (`tss_enrichment`) is under 3.** All other DNase-seq samples so far have 4.8 or more, the ATAC-seq samples 8.2 or more. The limit was chosen after seeing these samples.
There is no such warning for ChIP-seq, because many proteins and marks do not lie at gene starts.

**The log also warns** if less than half of the reads are left after trimming, or if less than half of those align. The column `aligned` of `quality.tsv` has the share.

**Old base qualities.** Until about 2011 Illumina wrote them on another scale (64 added instead of 33). All pipelines for short reads find this out from the reads and convert them, and the log says so.
ENCODE's metadata does not name the scale. **One name for all reads**, as in some old files, is no problem either: each read gets a number.

### Duplicates of DNase-seq

Two cells can be cut at the same base, and then their reads look like copies made by PCR. ENCODE therefore marks duplicates of DNase-seq but **keeps them in its signal**, and
`SAMPLE.raw.bw` does the same, so that it compares with ENCODE's files:

- [ENCODE4's pipeline](https://www.encodeproject.org/pipelines/ENCPL848KLD/) marks duplicates with Picard and then removes only [reads that failed its checks](https://github.com/ENCODE-DCC/dnase-seq-pipeline/blob/581ee2cd9a79c255ae9d082ac8f5a0caf237b5be/wdl/subworkflows/filter_bam_reads_with_qc_fail_flag.wdl) (flag 512)
  and [reads outside of the nuclear chromosomes](https://github.com/ENCODE-DCC/dnase-seq-pipeline/blob/581ee2cd9a79c255ae9d082ac8f5a0caf237b5be/wdl/subworkflows/filter_bam_reads_with_nonnuclear_flag.wdl), not those with the flag of a duplicate (1024). It is the same for single reads and pairs.
- [Hotspot2](https://github.com/Altius/hotspot2/blob/v2.1/scripts/cutcounts.bash) counts every read of that file. Its density is the signal file, and its peaks come from the same counts.
- The [older pipeline](https://github.com/ENCODE-DCC/dnase_pipeline/blob/master/dnanexus/dnase-filter-se/resources/usr/bin/dnase_filter_se.sh) says it in a comment: "we don't filter dups for non UMI reads by convention". For pairs with a random barcode (UMI) it removed
  duplicates. ENCODE4's pipeline reads the barcode, but does not use it to find duplicates and removes none.
- The [newer files made with Hotspot3](https://github.com/vierstralab/nf-aligning#libraries-with-a-high-duplication-rate) keep duplicates too.

`SAMPLE.raw.once.bw` has each different fragment once. Of single reads that means: reads with the same first base and strand count once, so it never exceeds 2 at a base.
Take it for libraries with many PCR copies. Peaks, tables of counts, quality and `SAMPLE.bw` still use each different fragment once.

**Where we still differ from ENCODE:** it takes a mapping quality of 10 or more, at most 2 mismatches, and pairs of up to 750 bases; we take 30 (`--set min_mapq=10` changes it for the whole run,
peaks included). It counts reads of the reverse strand one base further to the right. It leaves out "bad spots", where at least 80 % of the cuts within 125 bases
lie within 25 bases (5 cuts or more); in the library that we checked these are 0.15 % of the cuts of chromosome 20. We do not. [What this means for one library](../../docs/VALIDATION.md#chromatin-results-on-dnase-seq-of-k562).

### STARR-seq

A library of plasmids with pieces of the genome is brought into cells. A piece that is an enhancer makes RNA of itself. Its activity is how much more
of it there is in the RNA than in the DNA of the library. This part is for **whole-genome** STARR-seq.

- **What is counted: whole fragments**, from the first base of one read to the last base of the other, not cuts and not reads. The enhancer can lie anywhere in the
  piece. The makers of [STARRPeaker](https://doi.org/10.1186/s13059-020-02194-x), the program behind
  [ENCODE's pipeline](https://www.encodeproject.org/pipelines/ENCPL408LAJ/), compared the two: counting where reads begin gave broader peaks with less enrichment.
  They count each fragment at its middle, in windows of 500 bases; we count every base that it covers. So the numbers in ENCODE's files are not ours, even for the same reads.
- **The DNA is needed.** Some pieces are far more common in the library than others and give more RNA without being active. `init` refuses `starr` without a `control`.
- **Copies count once**, in RNA and DNA, as in ENCODE's pipeline, in the [first STARR-seq](https://doi.org/10.1126/science.1232542) and in
  [the one of LNCaP cells](https://doi.org/10.1186/s13059-017-1345-5). Without a molecular barcode nothing tells copies made by PCR from several RNA molecules of one plasmid. Leaving out copies
  [weakens strong enhancers](https://doi.org/10.1101/gr.277204.122), the more so the fewer different plasmids the library has. A human whole-genome library can have
  hundreds of millions, so it should cost less there. In the [fly data that we ran](../../docs/VALIDATION.md#chromatin-results-on-starr-seq-of-fly-cells), 96 % of the RNA reads are copies. The [glucocorticoid study](https://doi.org/10.1038/s41467-018-07607-x) kept all copies when it called peaks.
- **Libraries made in several PCR reactions with an index each:** ENCODE and the study of LNCaP cells leave out copies within each reaction and then add up the reactions, because
  the same fragment in two reactions comes from two molecules. Several rows of one sample are *not* that: they are taken for one library, and copies are found across them. Give each
  reaction as a sample of its own, all with the same `group`, and add up their raw tracks. Their fragments are joined for the consensus peaks.
- **Barcodes (UMI)** in the reads are not used.
- **Peaks: MACS3 with the DNA as control**, the same call as for ChIP-seq, at a false discovery rate of 0.01. The studies of LNCaP cells and of glucocorticoids did it this way (MACS2), and the
  [protocol of the laboratory that invented STARR-seq](https://doi.org/10.1002/cpmb.105) names it. The paper on STARRPeaker warns that MACS2 finds more places that are not confirmed, because
  the counts vary more than it assumes. STARRPeaker corrects for this and for GC content and folding of the RNA, but it is written for Python 2 and needs prepared tracks for each genome, so it cannot serve any genome.
  **Take the peaks as candidates and the two tracks as the result.** Places with less RNA than DNA (silencers) are not reported.
- **Mapping quality** 30 or more, as in the text of ENCODE's document; its commands use 40. `--set min_mapq=40` does the same.
- **Not for** libraries of selected regions (capture, ATAC-STARR-seq) or designed sequences: there the background of a whole genome is missing, so the peaks mean little, and in small libraries many molecules look like copies.
- **Quality:** strand correlation is not reported. The limits of ENCODE for library complexity are not made for this assay.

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
  false peak, and nothing on the decoy. The raw tracks of the pairs differ from the simulated cuts by 0.02 %, those of the single reads by 0.12 %. Counter-check: with the shift of ATAC-seq the same test fails for all three.

- **Short, old reads** (December 2026): DNase-seq with 25 bases, and with 20 or 21 bases, a linker and N behind them; both with base qualities on the old scale, the first with one name for all reads. All 61 open places were found in both without a
  false peak, 100 % of the cuts in the first and 91 % in the second, whose reads must fit without a wrong base. Before the change 7 % of the reads of 25 bases aligned and none with the linker. Without `adapter1` all reads with the linker are lost, and the log warns.
  Alignments of pairs of 75 bases and of single reads of 50 bases, on one and two lanes, from FASTQ and BAM files, simulated and real, did not change.
- **Copies of DNase-seq** (December 2026): the track with copies differs from the simulated cuts with their copies by 0.02 % for pairs and 0.16 % for single reads, the one without by 0.02 % and 0.12 %. Counter-check: exchanged,
  they differ by 12 % or more.
- **Smoothed cuts** (December 2026): for ATAC-seq and DNase-seq every base agrees with the cuts of the run spread by the test itself, and the sum is 150 times the cuts. Counter-check: a window of 100 bases, one that
  begins at the cut, and cuts that were not spread differ by 33 % or more. On a real ATAC-seq sample with 100 million fragments, chromosome 20 also agrees with the pileup of MACS3.

- **STARR-seq**, added in December 2026 and run with the whole test: RNA of two replicates and the DNA of their library, pairs of 75 bases, fragments of about 400 bases, a third
  of them sequenced twice. All 20 active places were found in both replicates, without a false peak. At 3 places only the library has more; RNA over DNA is at most 1.1 there
  and at least 4.6 at the active places. The raw tracks differ from the simulated fragments by less than 0.1 %. Counter-checks: called without the DNA, the 3 places become false peaks; the same
  comparison notices when copies are counted (33 % differ) and when RNA and DNA are exchanged (49 % or more). The simulation takes a library in which hardly any fragment is there twice.
- **Controls on two lanes** (December 2026): the inputs of ChIP-seq, one of pairs and one of single reads, come as two files each, with copies of a fragment on either lane. Fragments, share of duplicates and raw track agree with
  the truth as before, and each read still names its lane. Counter-check: with each lane as a library of its own, only half of the duplicates are found. `init` refuses ChIP-seq without a control and takes it with the setting.
- **Notes** of the sample sheet reach `results/samples.tsv` and `tracks.tsv` unchanged, also with signs that mean something to a shell. After a correction and a second `init`, only the table
  of the tracks is made again.

The simulated data are easy: strong peaks, an even background, no repeats of real genomes. They show that the steps are right, not how
well peaks are found in real data. For that, see the results on [ATAC-seq of GM12878](../../docs/VALIDATION.md#chromatin-results-on-atac-seq-of-gm12878) and
[DNase-seq of K562](../../docs/VALIDATION.md#chromatin-results-on-dnase-seq-of-k562) and
[STARR-seq of fly cells](../../docs/VALIDATION.md#chromatin-results-on-starr-seq-of-fly-cells).

The script of the raw tracks also ran on its own on one real ATAC-seq sample with 26 million fragments: under a minute, 13 GB of memory, and as many
cuts as twice the fragments. With the smoothed track, a sample of 100 million fragments took 4 minutes on 8 cores and just fitted into 32 GB; one of 185 million took 70 GB. The step asks for 48 GB.

Not tested: STARR-seq with single reads, of mammals, with several PCR reactions per sample, or with a library that is too small; DNase-seq with reads longer than 36 bases, replicates of single DNase-seq reads, DNase-seq of other species; pairs under 36 bases; reads of 26 to 35 bases on real data; an adapter in the sheet for pairs; raw tracks of real ChIP-seq, CUT&RUN and CUT&Tag; a control of ATAC-seq or CUT&Tag in `tracks.tsv`; reuse and realignment of BAM
and CRAM files on real data, CUT&RUN (handled exactly like paired ChIP-seq), CUT&Tag with a control, several real controls as lanes of one.
