# ends: CAGE, RAMPAGE and PRO-cap to raw counts of RNA starts on every base

These assays read the 5' end of RNA, so the first base of the right read is the base where the RNA begins. This pipeline puts each start on its exact
base and writes the counts as bigWig files, for models of DNA, browsers and own statistics. It does not call peaks and does not compare samples.

```bash
uv run just-pipelines reference human ends        # once per genome; the same index as for rna
uv run just-pipelines init ends runs/my_starts --samples samples.tsv --genome human
uv run just-pipelines run runs/my_starts
```

## Input

FASTQ, BAM or CRAM, paired or single reads, one row per lane. Reads of a BAM or CRAM file are taken out and aligned again. One sample cannot have both
paired and single reads. Besides the [usual columns](../../README.md#sample-sheet):

| Column | Meaning |
|---|---|
| `assay` | `cage`, `rampage` or `procap`. Needed |
| `trim1`, `trim2` | Bases at the start of read 1 and read 2 that belong to the library, not to the RNA. `auto` (default): 6 and 15 for RAMPAGE, otherwise 0. **Look at your reads**: a barcode that stays puts every start at the wrong base or leaves the read out |
| `umi` | A random barcode before the RNA, as read and length: `read1-6`. It is cut off before `trim1` and `trim2` count |
| `start_read` | `read1` or `read2`, the read that begins at the 5' end of the RNA. `auto` (default): see below |
| `adapter1`, `adapter2` | What read 1 and read 2 run into in short fragments, a barcode of the other read included. Without them it is found from the reads |

```text
sample	assay	trim1	umi	reads1	reads2
liver	cage			liver_R1.fastq.gz	
brain	rampage			brain_R1.fastq.gz	brain_R2.fastq.gz
k562	procap	7		k562_R1.fastq.gz	k562_R2.fastq.gz
```

Our own CRAM files hold the reads after trimming. To use one as input, set `trim1` and `trim2` to 0 and leave out `umi`.

## What is counted, for each assay

| | CAGE | RAMPAGE | PRO-cap |
|---|---|---|---|
| Read that begins at the start of the RNA | read 1, or the only read | read 1 | read 2 of pairs, or the only read |
| Direction of that read | that of the RNA | that of the RNA | that of the RNA |
| Bases cut first (`auto`) | none | 6 of read 1, 15 of read 2 | none |
| Extra G at the cap | taken off | taken off | there is none |
| Introns | up to the limit of the aligner | the same | up to 1000 bases, and 1000 between the reads |
| Bases that may differ from the genome | 4 % of the read or pair | the same | 1 |

Where this comes from:

- **RAMPAGE.** ENCODE's [alignment script](https://github.com/ENCODE-DCC/long-rna-seq-pipeline/blob/master/dnanexus/rampage/rampage-align-pe/resources/usr/bin/rampage_align_star.sh)
  cuts 6 and 15 bases and allows 4 % of differences; its [signal script](https://github.com/ENCODE-DCC/long-rna-seq-pipeline/blob/master/dnanexus/rampage/rampage-signals/resources/usr/bin/rampage_signal.sh)
  counts the 5' end of read 1 on its own strand. ENCODE treats CAGE with the [same pipeline](https://www.encodeproject.org/pipelines/ENCPL122WIM/).
- **CAGE.** FANTOM5 counts the 5' end of each alignment with a mapping quality of 20 or more ([Lizio 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4310165/)).
- **PRO-cap.** The [description of ENCODE's processing](https://www.encodeproject.org/documents/76e480aa-3883-4aaf-a75f-4a95eab81ac2/)
  says that the 5' end of read 2 is the start of the RNA. It allows one difference and 1000 bases for introns. ENCODE's peak caller
  [PINTS](https://github.com/hyulab/PINTS/blob/main/pints/io_engine.py) takes read 2 for these paired libraries (`CoPRO`) and the only read of single ones, neither turned around.
  Paired libraries with the adapters the other way round exist: set `start_read` to `read1`.

`right_strand` in `quality.tsv` helps to see whether the right read is counted: 0.80 to 0.85 in the two real PRO-cap libraries below, where many promoters also start RNAs in the other
direction, and almost 1 in simulated data. We did not measure how low it gets with the wrong read.

**The extra G.** Reverse transcription often adds a G opposite the cap, so the read begins one base before the RNA. If the first base of a read is a G and
the genome has another base there, the start is moved one base into the RNA. That is the rule of
[CAGEr](https://rdrr.io/bioc/CAGEr/src/R/ImportFunctions.R). One G at most is taken off. If the genome has a G there as well, nobody can see whether the G was added, and the
start stays: some RNAs are then counted one base too early. CAGEr can also estimate how many; we do not, because the counts would no longer be reads. In PRO-cap an
enzyme removes the cap and an adapter is joined to the RNA itself, so a G is a G.

**Other differences at the start.** The aligner leaves out first bases that do not fit. The start is still the first base of the read, so a wrong
base there does not move it. With more than three such bases (`max_clip`) the start is not known, and the read is not counted.

**Known junctions need 5 bases on both sides** in this pipeline, 1 in `rna`. Otherwise a read that starts a few bases before an exon can be put at the end of the
exon before it, hundreds of bases away. On our simulated CAGE and RAMPAGE reads, up to 5 % of the starts were wrong with 1 base, and 0.2 % with 5. The price: an RNA
that starts less than 5 bases before the end of an exon loses these bases, and its start is at a wrong place or not counted.

**Bases of the library are cut before adapters are looked for.** In one step, fasterp, as fastp, leaves the bases that it cut from read 1 at the far end of read 2 of short fragments.
That cost 5 % of the simulated PRO-cap reads.

**Duplicates are counted.** Many RNAs start at the same base, so equal reads are signal. Only a UMI tells copies from molecules: reads with the same UMI, start and
fragment length count once. An error in a UMI makes a new molecule; this is not corrected. ENCODE differs for RAMPAGE: its signal leaves out pairs that also have the same first 15 bases in read 2.
`quality.tsv` shows the share of duplicates.

**Related assays**, not tested: GRO-cap and csRNA-seq with single reads should work as `procap`, STRIPE-seq as `cage` with its barcode in `umi` and the
bases of its linker in `trim1`. PRO-seq and GRO-seq do not read the start of the RNA and do not belong here.

## Results

| File in `results/` | Content |
|---|---|
| `coverage/SAMPLE.unique.plus.bw`, `.unique.minus.bw`, `.multi.plus.bw`, `.multi.minus.bw` | How many RNAs start on each base, on each strand of the RNA |
| `coverage/tracks.tsv` | One line per track: strand, places, library size, assay, the read that was counted, and the columns of the sample sheet |
| `coverage/ucsc_names.tsv` | Our name and the name at UCSC of every contig |
| `quality.tsv` | The important numbers of each library |
| `quality_report.html` | MultiQC report |

- **Raw counts**: whole numbers, positive on both strands, not divided by anything.
- **Places.** `unique`: reads with one place in the genome. `multi`: reads with 2 to 20 places, counted once at each of them. ENCODE's tracks for PRO-cap have only the first kind.
- **Library size**: 5' ends in the tracks, each read once, of both strands and any number of places. The same for all tracks of a sample. Divide by it and multiply by a million for
  counts per million.
- **Decoys** such as the virus EBV are left out. A track without any read holds a single 0, because a bigWig file cannot be empty. Spike-ins have to be decoys of the
  genome profile; the human one has none, so their reads stay unaligned.
- `aligned/SAMPLE.cram` in the run folder has all alignments, `coverage/SAMPLE.tsv.gz` the counts as text.

Columns of `quality.tsv` to look at first: `unique`, `near_starts` (5' ends within 50 bases of an annotated start), `right_strand` and `ribosomal`. The report explains all of them.
`unique`, `several_places` and `duplicates` count reads on decoys too, all other numbers do not.

## Steps and tools

| Step | Tool | Why |
|---|---|---|
| Trim, UMI | [fasterp](https://github.com/drbh/fasterp) 0.4.0 | fastp in Rust |
| Align | [rustar-aligner](https://github.com/scverse/rustar-aligner) 0.2.0 (commit a41c6ff) | STAR in Rust, with the index and the script of [`rna`](../rna). ENCODE uses STAR for these assays |
| Mark duplicates, sort | [dupblaster](https://github.com/fulcrumgenomics/dupblaster) 0.3.1, mako 0.1.9 | In the same stream; the marks are only counted |
| Count | samtools 1.25 and our `count_ends.py` | The extra G needs the first base of the read and the base of the genome, which `samtools depth` and `bedtools` do not look at |
| bigWig | [bigtools](https://github.com/jackh726/bigtools) 0.5.8 | Rust; from the image of `chromatin` |
| Report | [MultiQC](https://github.com/MultiQC/MultiQC) 1.35 | |

No table of clusters of start sites: none of our images has a tool for it, and the tracks do not need one.

The one setting, changed with `--set`: `max_clip` (3), see above. Memory and time are as for [`rna`](../rna/README.md#memory): the human index takes 26 GB.

## What is tested

`test/run.sh WORK_DIR` simulates 76 genes on both strands with 867 known starts: sharp and broad promoters, an intron 40 bases after a start, starts one base before an exon, two genes with a
second copy, ribosomal RNA, starts at random places, sequencing errors and a decoy. The reads are CAGE on two lanes and RAMPAGE, both with an extra G on 60 % of the reads, paired PRO-cap with a
barcode and adapters, and single PRO-cap reads with a UMI and one to four copies, 60,000 RNAs each. It passed on a cluster in December 2026, from FASTQ, BAM and CRAM:

- **Exact base and strand:** compared with the RNAs put in, 0.1 to 0.3 % are missing or at another base in the tracks with one place, and at most 1.4 % in those with several.
- **Counts:** the error of a base with 200 RNAs or more is at most 1 %.
- **Counter-checks**, which have to fail: with plus and minus exchanged, the difference is 190 % or more (a start at a wrong base counts twice); with the extra G left in, it is 87 to 97 %.
- **UMIs:** the copies found agree with the truth within 0.1 % of the reads. The simulated UMIs have no errors.

Starts whose extra G cannot be seen, because the genome has a G there as well, are expected one base early, as described above.

**Real data:** two PRO-cap libraries of K562 cells from ENCODE put the starts on the same bases as ENCODE's own tracks, with a correlation of 0.95 to 0.98 on
chromosome 1 and about 0 after a move by one base in one of them, 0.16 at most in the other: [results](../../docs/VALIDATION.md#ends-results-on-pro-cap-of-k562).

Not tested: CAGE and RAMPAGE on real data, so neither the share of extra Gs nor the cut of 6 and 15 bases; real UMIs; `start_read` = `read1` for pairs; a UMI together with `trim1`; single PRO-cap reads on real data;
the tracks with several places on real data; related assays; other species than human; Docker and Podman.
