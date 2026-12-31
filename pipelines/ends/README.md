# ends: CAGE, RAMPAGE, PRO-cap and eCLIP to raw counts on every base

CAGE, RAMPAGE and PRO-cap read the 5' end of RNA, so the first base of the right read is the base where the RNA begins. In eCLIP the right read begins just after the
base that was crosslinked to a protein. This pipeline puts each RNA start or crosslink on its exact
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
| `assay` | `cage`, `rampage`, `procap`, `eclip`, or `eclip_input` for the size-matched input of an eCLIP sample. Needed |
| `control` | eCLIP: the sample that is its size-matched input. Needed, see [below](#eclip) |
| `target` | eCLIP: the protein, for example `RBFOX2`. Only for the tables |
| `trim1`, `trim2` | Bases at the start of read 1 and read 2 that belong to the library, not to the RNA. `auto` (default): 9 and 15 for RAMPAGE, otherwise 0. **Look at your reads**: a barcode that stays puts every start at the wrong base or leaves the read out. `ends` [warns](#linkers-that-are-left) if it sees one |
| `umi` | A random barcode before the RNA, as read and length: `read1-6`. `both-6`: 6 bases at the start of each read of a pair, together one barcode of 12; only for pairs. It is cut off before `trim1` and `trim2` count. `name`: it is in the names of the reads already. Needed for eCLIP |
| `start_read` | `read1` or `read2`, the read that begins at the 5' end of the RNA. `auto` (default): see below |
| `adapter1`, `adapter2` | What read 1 and read 2 run into in short fragments, a barcode of the other read included. Without them it is found from the reads; for eCLIP they are those of the protocol, and in single reads a barcode of the sample before the adapter is [found from the reads](#eclip). An `adapter1` that you give is used alone |

```text
sample	assay	trim1	umi	reads1	reads2
liver	cage			liver_R1.fastq.gz	
brain	rampage			brain_R1.fastq.gz	brain_R2.fastq.gz
k562	procap	7		k562_R1.fastq.gz	k562_R2.fastq.gz
caco2	procap		both-6	caco2_R1.fastq.gz	caco2_R2.fastq.gz
```

Our own CRAM files hold the reads after trimming. To use one as input, set `trim1` and `trim2` to 0 and leave out `umi`.

## What is counted, for each assay

eCLIP has [its own section](#eclip).

| | CAGE | RAMPAGE | PRO-cap |
|---|---|---|---|
| Read that begins at the start of the RNA | read 1, or the only read | read 1 | read 2 of pairs, or the only read |
| Direction of that read | that of the RNA | that of the RNA | that of the RNA |
| Bases cut first (`auto`) | none | 9 of read 1, 15 of read 2 | none |
| Extra G at the cap | taken off | taken off | there is none |
| Introns | up to the limit of the aligner | the same | up to 1000 bases, and 1000 between the reads |
| Bases that may differ from the genome | 4 % of the read or pair | the same | 1 |

Where this comes from:

- **RAMPAGE.** ENCODE's [alignment script](https://github.com/ENCODE-DCC/long-rna-seq-pipeline/blob/master/dnanexus/rampage/rampage-align-pe/resources/usr/bin/rampage_align_star.sh)
  cuts 6 and 15 bases and allows 4 % of differences. We cut 9 of read 1, [see below](#linkers-that-are-left); its [signal script](https://github.com/ENCODE-DCC/long-rna-seq-pipeline/blob/master/dnanexus/rampage/rampage-signals/resources/usr/bin/rampage_signal.sh)
  counts the 5' end of read 1 on its own strand. ENCODE treats CAGE with the [same pipeline](https://www.encodeproject.org/pipelines/ENCPL122WIM/).
- **CAGE.** FANTOM5 counts the 5' end of each alignment with a mapping quality of 20 or more ([Lizio 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4310165/)).
- **PRO-cap.** The [description of ENCODE's processing](https://www.encodeproject.org/documents/76e480aa-3883-4aaf-a75f-4a95eab81ac2/)
  says that the 5' end of read 2 is the start of the RNA. It allows one difference and 1000 bases for introns. ENCODE's peak caller
  [PINTS](https://github.com/hyulab/PINTS/blob/main/pints/io_engine.py) takes read 2 for these paired libraries (`CoPRO`) and the only read of single ones, neither turned around.
  If the adapters of a library are the other way round, set `start_read` to `read1`.

`near_starts` and `right_strand` in `quality.tsv` show whether the right read is counted. In a real PRO-cap library they are 0.49 and 0.85 with read 2, and 0.05 and 0.12 with read 1.

## Linkers that are left

**CAGE.** In the older protocol of RIKEN ([Takahashi 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC4094367/)) a read is: a barcode of three bases, `CAGCAG`, where the enzyme EcoP15I binds, 27 bases of the RNA, and a second linker, `TCGTATGCCGTCTTCTGCTTG`.
ENCODE's metadata does not say so. We looked at the first 200,000 reads of all 210 CAGE files that ENCODE had in December 2026:

| Laboratory, length of the reads | Files | Barcode and `CAGCAG` before the RNA | Second linker in the read |
|---|---|---|---|
| Piero Carninci, RIKEN, 51 bases | 60 | all | in 40 to 98 % of the reads, mostly after 26 to 28 bases |
| Piero Carninci, RIKEN, 26 to 38 bases | 79 | 74 | only where two linkers were joined with little or no RNA between them |
| Susan Celniker, LBNL, fly, 36 or 38 bases | 71 | all | the same |

So `just-pipelines fetch` writes `trim1` = `9` and this `adapter1` for both laboratories. For your own CAGE of this kind, do the same. Newer protocols without this enzyme have other linkers.

The five other files are the only ones of five old experiments:

- **ENCSR000CIN, ENCSR000CIO, ENCSR000CIP and ENCSR000CIQ cannot be used here.** Their reads run against the RNA: a barcode of three bases, the far end of the 27 bases, and the start of the RNA only at the end, before `CTGCTG`. Of 200,000 reads each, 5 to 8 % of those near an
  annotated start were on its strand, against 93 to 95 % in the four other files that we tried. `fetch` leaves them out and says so.
- **ENCSR000CIR** has 26 bases of RNA and no linkers any more, so nothing has to be cut. It has hardly any extra G (0.3 %, against 17 to 70 % in three others). Probably the first base was cut too; then starts without an extra G are one base too far inside.

**RAMPAGE.** Read 1 begins with a barcode of 6 bases and then `GGG`, the end of the primer at which reverse transcription switches from the RNA to the primer ([ENCODE's drawing of the library](https://www.encodeproject.org/documents/28a9fcd3-1a6a-4c88-9e30-bd4e43afce42/)).
The first 100,000 reads of all 251 RAMPAGE pairs of ENCODE begin like this, and the 15 bases of read 2 fit too. ENCODE cuts only the 6 and lets the aligner leave out the rest. Here the first base of the read is the start, so all 9 have to go. In real data
with only 6 cut, 55 % of the ends were not counted, and the correlation with ENCODE fell from 0.91 and 0.97 to 0.32 and 0.23. **Before December 2026 `auto` was 6: run RAMPAGE samples again.**

**The warning.** Before it aligns, `ends` looks at the first 200,000 reads of each file (`start_bases.py`). RNAs start at many places, so after the cut their reads have different bases at each place, except for the G of the cap. If at least three places in a row,
among the first 25, have the same base in 80 % of the reads, the log says `WARNING`, names the bases, and says what to put into `trim1` or `trim2`. The number of bases is also in the column `linker_left` of `quality.tsv`, which must be 0.

**Random bases that are not random.** If the sheet expects a UMI and more than a quarter of these reads begin with the same bases, the log warns too, and `same_umi` in `quality.tsv` has the share. Different molecules then look like copies and are lost.
In the first reads of 214 PRO-cap experiments of ENCODE the median is 2 %, and three were over the limit: ENCSR796JNK (`ATTGGC`, 33 %), ENCSR526QVD and ENCSR077MAX. The limit was chosen from these numbers.
In the last two the cause was reads without RNA, in which the adapter begins at the first or second base. They are removed, so since 28 December 2026 reads whose adapter begins within the random bases do not count here, if the sheet names the adapter.
Without them the share falls from 27 % to 5 to 7 % in the four files concerned, and there is no warning. Four more experiments have a fixed barcode of 7 bases instead, which belongs into `trim1`.

- **No false alarm** in the first reads of any file of ENCODE that we tried with the right bases cut: 210 of CAGE, 251 pairs of RAMPAGE, 104 files of PRO-cap and 124 of eCLIP, a part of what there is.
- **It misses some.** Without a cut it named the linker in 201 of the 205 CAGE files with `CAGCAG`. In the four others up to half of the reads have other bases there, mostly linkers without RNA. In three it named only the first 3 or 4 of the 9 bases, so look at the reads
  and do not just take the number. It cannot see a linker of one or two bases, one that fewer reads have, and random bases that the sheet does not name.
- In one of 34 files of read 1 of paired eCLIP it found a barcode of 7 bases, `ACAAGTT` (ENCFF603RJN), although ENCODE usually cuts it. The other files were not looked at.

## eCLIP

```text
sample	assay	control	target	trim1	umi	reads1	reads2
rbfox2_rep1	eclip	hepg2_input	RBFOX2	7	read2-10	ip_R1.fastq.gz	ip_R2.fastq.gz
hepg2_input	eclip_input				read2-10	input_R1.fastq.gz	input_R2.fastq.gz
```

**The input is background, not binding.** Every eCLIP experiment has a size-matched input: RNA of the same sizes from the same cells, without the step with the antibody. Whoever takes it for a signal trains on the wrong thing. So:

- `init` refuses an eCLIP sample without `control`, and a `control` that is not an `eclip_input`. If there really is none: `--set allow_no_input=true`.
- Sample and input get their own raw tracks, with other names: `rbfox2_rep1.ip.unique.plus.bw` and `hepg2_input.input.unique.plus.bw`. Nothing is subtracted or divided.
- In `tracks.tsv`, `role` is `ip` or `input`. `control_file` names the track of the input beside each track of a sample, `input_of` the samples that an input belongs to. **For binding, take the lines with `role` = `ip` only.**

**Which base is counted.** Reverse transcription mostly stops at the base that is bound to the protein, so the cDNA ends one base after it. The read that starts there is read 2 of pairs
([Van Nostrand 2016](https://doi.org/10.1038/nmeth.3810)) and the only read, or read 1, of the later single-end protocol, seCLIP ([Blue 2022](https://doi.org/10.1038/s41596-022-00680-z)). Both read in the direction of
the RNA. We count **the base just before the first base of that read**: for a read whose first base is 1001 on the plus strand, base 1000; for a read that begins at 1001 on the minus strand, base 1002. (ENCODE's
signal files show the coverage of the whole read 2 instead, per million reads.) Two limits:

- Some cDNAs do not stop at the crosslink but go on through it. Their count lies before the real site. Nobody can tell them apart in a single read, so they are counted too.
- If the read begins with the first base of an exon, the crosslink was at the end of the exon before it, but the count goes to the last base of the intron.

**Barcodes.** The random barcode (UMI) has 5 or 10 bases at the start of read 2, or 10 at the start of a single read. In pairs, read 1 begins with a barcode of the sample; cut it with `trim1`, and give one file per
barcode as lanes of one sample if their lengths are the same. **In the paired eCLIP files of ENCODE both are gone from the reads**, and the random barcode is the first part of the read name: `umi` = `name`, no `trim1`. Take the files from ENCODE, because
the public archives replace the names. **In its files with single reads**, such as SRSF1 (ENCSR321PWZ), the barcode is still in the reads: `umi` = `read1-10`. 30 paired files have no barcode in the names either. `just-pipelines fetch ENCSR...` tells
them apart by ENCODE's metadata; it leaves `umi` empty for these 30. Where ENCODE names two inputs for a sample, `fetch` takes the one that ENCODE called the peaks of this replicate with. The names that `umi_tools` and
this pipeline write work with `name` as well.

**In pairs read 1 can still begin with a linker.** ENCODE cut the barcode of the sample off once, but in many fragments the adapter was joined twice, and a piece of it with a second barcode is left: `GATCT`, `ATGACC`, four random bases, `T`. Such a pair does not align in
full length, and only the sample loses it, because the inputs have no such barcode. `ends` cuts the twelve [linkers of the protocol](https://github.com/YeoLab/eclip/blob/master/example/inputs/yeolabbarcodes_20170101.fasta) there, with as much of the adapter as is left before them.
In 16 libraries of ENCODE 5 to 14 % of the pairs had one, in 9 inputs 0.07 % at most ([numbers](../../docs/VALIDATION.md#ends-linkers-left-in-paired-eclip)). Your own linkers are not known to `ends`: cut them with `trim1`.

**Single reads can end in a barcode of the sample.** In the single-end protocol the adapter that is joined to the RNA can carry one: a short fragment reads RNA, two random bases, eight bases of the barcode, adapter. The laboratory of the protocol lists
[eight such adapters](https://github.com/YeoLab/eclip/blob/c0fffc4979a92371dc0667a03e3d957bf7f77600/bin/generate_adaptertrim_fasta.ipynb), all of this form, and [says](https://github.com/YeoLab/eclip#readme) that other libraries have none. If these ten bases stay, the read
does not align in full length, and the sample loses its short fragments but its input does not. `ends` finds the barcode by itself (`sample_barcode.py`), for each file of single reads:

- Among the first 200,000 reads it takes those with `AGATCGGAAG` and counts the eight bases before it. If at least 20 % have the same eight, and the two bases before these differ, that is the barcode. We looked at the first 200,000 reads of all 108 files of
  ENCODE with single eCLIP reads: the share is 38 to 94 % in the 42 files with a barcode, and 11 % at most in the 66 others, among them all 54 inputs. There the most frequent eight bases have the same two bases before them, as pieces of one frequent RNA do. Each barcode found is one of the
  published ones. In 11 files it is not the one named in the [laboratory's own list of these samples](https://github.com/YeoLab/encode_analysis/tree/main/configs), so look at the reads rather than at such a list.
- The read is cut two bases before the first barcode with its adapter, also with up to two wrong bases, and at an adapter that has lost a part of its barcode. Often a second adapter was joined to the rest of a first one; then the rest is cut too. At the end of a read
  five bases of the barcode are enough. Four are there by chance in 1 of 256 reads, and with them only 0.06 % more reads aligned. Reads with fewer than 18 bases left are left out.
- **By chance** about 0.1 % of the reads without an adapter lose 7 or more bases at their far end (0.01 to 0.35 % with nine other barcodes on real reads). The crosslink stays where it is, because it is at the other end of the read.
- Without a barcode nothing changes. The log of the step names the barcode, and `sample_barcode` in `quality.tsv` is the share of reads that were cut.

**Copies are not signal here**, unlike in CAGE. Reads with the same random barcode, crosslink and fragment length count once, as in [ENCODE's pipeline](https://www.encodeproject.org/documents/739ca190-8d43-4a68-90ce-1a0ddfffc6fd/@@download/attachment/eCLIP_analysisSOP_v2.2.pdf).
Without a random barcode `init` refuses the sample.

**Where we differ from ENCODE's pipeline:**

| ENCODE | Here | Why |
|---|---|---|
| Looks for adapters twice, because some were joined twice | Once with fasterp. Then, in pairs, each read is cut where the other one begins (`pair_ends.py`), and a second adapter is cut from the start of read 1, with the linker of the sample behind it | This also finds the random barcode at the end of read 1, see below. In single reads with a barcode of the sample, `sample_barcode.py` cuts all copies. In single reads without one, about 1 % keep a piece of a second adapter. Reads with a leftover are mostly lost, not misplaced |
| Aligns to the repeats of RepBase first and keeps only the rest | Aligns to the whole genome at once. Reads with several places, as from repeats and ribosomal RNA, go to the `multi` tracks | RepBase is not free. A read from a repeat with only one best place stays in the `unique` track here, and is missing at ENCODE |
| Removes ribosomal RNA in the same step | Leaves it in; `ribosomal` in `quality.tsv` says how much it is, from the annotation | You can mask these genes; you cannot get back what was removed |
| Calls peaks with CLIPper | No peaks | CLIPper belongs to the time of Python 2, and the tracks do not need it |

As at ENCODE, reads align in full length, without clipping, and need 18 bases after trimming.

**Why pairs are cut a second time.** In a fragment shorter than the reads, read 1 goes on into the random barcode of the other end. fasterp, as fastp, does not see this if read 2 is shorter than read 1, which is usual for
the inputs of ENCODE because they have no barcode of the sample. The aligner then refuses the pair. On the real input below this lost a third of the reads that ENCODE has, and so most of the short fragments; in the
samples hardly any. A background with other gaps than the sample would have been the result.

**The table of ratios**, `input_ratio/SAMPLE.input_ratio.tsv.gz`, compares sample and input in windows of 50 bases (`ratio_window`), with the counts of both and `log2_ratio`. It is there to look up a place, with reads of one place only. It is not a test and not a signal
track: a window with one read against none has a ratio too, so look at the counts beside it.

**Relatives**, not tested: iCLIP and irCLIP reads also begin just after the crosslink. With `assay` = `eclip` they should work if the random barcode is one piece at the start of the read, or in the name of the read; the barcode of the
first iCLIP protocol is in two pieces and has to be moved to the names first. They often have no size-matched input. PAR-CLIP and HITS-CLIP show the crosslink in another way and do not belong here.

## Is the library good enough?

**RAMPAGE and PRO-cap: look at `different_ends` in `quality.tsv`,** the counted ends without copies. Under 2 million, the log and the quality report warn: weak starts are then probably not repeatable, though the strongest ones can still be right.
In 45 pairs of replicates of ENCODE, 18 of the 19 with fewer in one replicate agreed badly, and 6 of the 26 others. The limit was found there and then tested on 14 other pairs, which all came out as expected ([numbers](../../docs/VALIDATION.md#ends-the-first-five-rampage-experiments-and-one-library-with-two-tissues)).

For PRO-cap the same limit was found in another way: four good pairs of replicates were thinned by the computer. With 2 million molecules they agreed almost as before, with 1 million clearly less ([numbers](../../docs/VALIDATION.md#ends-how-many-molecules-pro-cap-needs)).

For eCLIP the number is given without a warning, because no limit was tested. In single reads without a random barcode, as in CAGE, copies cannot be told from a strong start, so the number is `NA`.

**To compare with ENCODE, use `unique_of_raw`.** It counts from the reads in the files, as ENCODE does; `unique` counts from those left after trimming and is higher.

## Details

**The extra G.** Reverse transcription often adds a G opposite the cap, so the read begins one base before the RNA. If the first base of a read is a G and
the genome has another base there, the start is moved one base into the RNA. That is the rule of
[CAGEr](https://rdrr.io/bioc/CAGEr/src/R/ImportFunctions.R). One G at most is taken off. If the genome has a G there as well, nobody can see whether the G was added, and the
start stays: some RNAs are then counted one base too early. CAGEr can also estimate how many; we do not, because the counts would no longer be reads. In PRO-cap an
enzyme removes the cap and an adapter is joined to the RNA itself, so a G is a G.

**Other differences at the start.** The aligner leaves out first bases that do not fit. The start is still the first base of the read, so a wrong
base there does not move it. With more than three such bases (`max_clip`) the start is not known, and the read is not counted, unless all of them but one are those of the genome:
the aligner also leaves out nine bases for a single variant of the person among them.

**Known junctions need 5 bases on both sides** in this pipeline, 1 in `rna`. Otherwise a read that starts a few bases before an exon can be put at the end of the
exon before it, hundreds of bases away. On our simulated CAGE and RAMPAGE reads, up to 5 % of the starts were wrong with 1 base, and 0.2 % with 5. The price: an RNA
that starts less than 5 bases before the end of an exon loses these bases, and its start is at a wrong place or not counted.

**Bases of the library are cut before adapters are looked for.** In one step, fasterp, as fastp, leaves the bases that it cut from read 1 at the far end of read 2 of short fragments.
That cost 5 % of the simulated PRO-cap reads.

**Duplicates are counted, except in eCLIP.** Many RNAs start at the same base, so equal reads are signal. Only a UMI tells copies from molecules: reads with the same UMI, start and
fragment length count once. In pairs, both ends of the fragment are compared as they were before the aligner left out bases, so that an error near an end does not make a copy count again. An error can still move an end across an intron, and then the copy counts again (about 1 in 1000 simulated reads or fewer). An error in a UMI makes a new molecule; this is not corrected. ENCODE differs for RAMPAGE: its signal leaves out pairs that also have the same first 15 bases in read 2.
`quality.tsv` shows the share of duplicates.

**Pairs with a random barcode in the reads are cut a second time**, as [in eCLIP](#eclip): in a fragment shorter than the reads, each read runs into the barcode of the other one, which is no adapter. In the first million pairs of
ENCSR100LIJ (605,000 after trimming), 60 % had one place in the genome without this step. With it 86 % of the 536,000 pairs left had one, 27 % more pairs in the count. Pairs with fewer than 18 bases left in a read are left out.

**A random barcode in both reads.** PRO-cap files of ENCODE can carry 6 random bases at the start of both reads: `umi` = `both-6`. ENCODE's metadata does not say so. We measured it on ENCSR100LIJ: the
aligner left out exactly 6 bases at the start of 66 % of read 1 and 60 % of read 2. Three more experiments of the same laboratory have them too, so `fetch` sets this and the adapters for that laboratory, which made 218 of ENCODE's 224 PRO-cap experiments. Look at your files too, others can differ. Give both halves: 6 bases make only 4,096 barcodes, 12 make
16.8 million. With one half, different molecules that start at the same strong base and have the same length are taken for copies. In the first 20 million pairs of ENCSR100LIJ (replicate 1), the 20 strongest starts have 82,426 pairs:
68,574 molecules with 12 bases, 42,626 with the 6 of read 1, so 38 % would have been lost. Part of the difference are errors in the barcode: 7 % of the 68,574 differ from a more frequent one by one base of read 2. Over all starts the loss is 4 %. Single reads with `both-6` are refused when the run begins to align.

**Pairs without RNA.** In many PRO-cap libraries adapters were also joined to each other, with a part of the random bases or none. Cutting six bases
then takes the first bases of the adapter, and the trimmer does not know the rest. Until 28 December 2026 these pairs went to the aligner, which could not
place them: in the sigmoid colon (ENCSR179FHG) they were 88 % of the reads without a place. They did not make false starts: in a part of the genome of four such experiments,
61 of 4 million placed reads begin with the adapter. But they cost time, and the share of reads with one place looked too low.
Now a pair is left out if both of its reads begin within their adapter (`pair_ends.py`). The adapters must be in the sample sheet. In that sample the share of reads with one
place rises from 44 to 85 %, and the number of these reads and all tracks stay the same ([numbers](../../docs/VALIDATION.md)).

**Related assays**, not tested: GRO-cap and csRNA-seq with single reads should work as `procap`, STRIPE-seq as `cage` with its barcode in `umi` and the
bases of its linker in `trim1`. PRO-seq and GRO-seq do not read the start of the RNA and do not belong here.

## Results

| File in `results/` | Content |
|---|---|
| `coverage/SAMPLE.unique.plus.bw`, `.unique.minus.bw`, `.multi.plus.bw`, `.multi.minus.bw` | How many RNAs start on each base, on each strand of the RNA |
| `coverage/SAMPLE.ip.unique.plus.bw` and so on | eCLIP: how many crosslinks lie on each base |
| `coverage/SAMPLE.input.unique.plus.bw` and so on | The same for a size-matched input: **background, not binding** |
| `input_ratio/SAMPLE.input_ratio.tsv.gz` | eCLIP: counts of sample and input per window, and their ratio |
| `coverage/tracks.tsv` | One line per track: strand, places, how reads with several places and copies count, library size, assay, the read that was counted, `role` (`ip` or `input` for eCLIP), and the columns of the sample sheet |
| `coverage/ucsc_names.tsv` | Our name and the name at UCSC of every contig |
| `quality.tsv` | The important numbers of each library |
| `quality_report.html` | MultiQC report |

- **Raw counts**: whole numbers, positive on both strands, not divided by anything.
- **Places.** `unique`: reads with one place in the genome. `multi`: reads with 2 to 20 places, counted once at each of them. The column `several_places` of
  `tracks.tsv` says this for each file: `left out`, or `each place counts 1; reads with one place are left out`. ENCODE's tracks for PRO-cap have only the first kind.
- **Library size**: 5' ends in the tracks, each read once, of both strands and any number of places. The same for all tracks of a sample. Divide by it and multiply by a million for
  counts per million.
- **Decoys** such as the virus EBV are left out. A track without any read holds a single 0, because a bigWig file cannot be empty. Spike-ins have to be decoys of the
  genome profile; the human one has none, so their reads stay unaligned.
- `aligned/SAMPLE.cram` in the run folder has all alignments, `coverage/SAMPLE.tsv.gz` the counts as text.

Columns of `quality.tsv` to look at first: `linker_left`, which must be 0, `unique`, `near_starts` (5' ends within 50 bases of an annotated start), `right_strand` and `ribosomal`; for eCLIP `umi_copies` and `gene_strand` (bases with crosslinks in genes that lie on the strand of the gene, each base counted once). The report explains all of them.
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

**Reads of low quality.** A read is left out if more than `max_low_quality` percent of its bases have a quality under 15. `auto` is 40, and 100 for RAMPAGE and eCLIP, which keeps all. In two eCLIP experiments of 2015 this found 95 to 96 % of ENCODE's places instead of 92 to 93 %, and the places won lay near the motif of the protein as often as the others
([numbers](../../docs/RUN_LOG.md#eclip-2015)). In RAMPAGE the start is at the good end of read 1. In three experiments of ENCODE this gave 6 to 45 % more
different ends, replicates that agree as well or better, and no fewer ends near annotated starts ([numbers](../../docs/VALIDATION.md#ends-the-first-five-rampage-experiments-and-one-library-with-two-tissues)). For the other assays this was not tested.

No table of clusters of start sites: none of our images has a tool for it, and the tracks do not need one.

Settings, changed with `--set`: `max_low_quality` (`auto`), `max_clip` (3), `allow_no_input` (false) and `ratio_window` (50), see above. Memory and time are as for [`rna`](../rna/README.md#memory): the human index takes 26 GB.

## What is tested

`test/run.sh WORK_DIR` simulates 76 genes on both strands with 867 known starts: sharp and broad promoters, an intron 40 bases after a start, starts one base before an exon, two genes with a
second copy, ribosomal RNA, starts at random places, sequencing errors and a decoy. The reads are CAGE on two lanes (as are the inputs of eCLIP), CAGE with linkers on both sides of 26 or 27 bases of RNA, and RAMPAGE, all with an extra G on 60 % of the reads, paired PRO-cap with a
barcode and adapters, paired PRO-cap with six random bases in both reads, and single PRO-cap reads with a UMI and one to four copies, 60,000 RNAs each. It passed on a cluster in December 2026, from FASTQ, BAM and CRAM:

- **Exact base and strand:** compared with the RNAs put in, 0.1 to 0.3 % are missing or at another base in the tracks with one place, and at most 1.4 % in those with several.
- **Counts:** the error of a base with 200 RNAs or more is at most 1 %.
- **Counter-checks**, which have to fail: with plus and minus exchanged, the difference is 190 % or more (a start at a wrong base counts twice); with the extra G left in, it is 87 to 97 %.
- **UMIs:** the copies found agree with the truth within 0.1 % of the reads, 0.3 % with a barcode in both reads. The simulated UMIs have no errors.
- **A barcode in both reads:** half of the RNAs come with two more molecules of the same start and length, one with the same six bases in read 1, one with the same in read 2. The library bases after the barcode are cut with `trim1` and `trim2`.
  0.2 % of the RNAs are missing or at another base in the tracks with one place, at most 1.6 % in those with several. With the barcode of one read alone, 26 % would be off. Without the second cut of pairs 8 % of the molecules would be lost.

- **A linker that nobody cut** in a BAM file is named in the log, with the right `trim1`, and is in `quality.tsv`; all other samples have 0 there.

**eCLIP** in the same test: 54 crosslinked bases in exons and introns on both strands, two of the genes with a second copy. 60 % of the cDNAs come from these sites, and 30 % of those do not stop there. Pairs, with a barcode of the sample
or, for the input, without one but some adapters twice; single reads; a size-matched input for each, with background only; one to four copies of each molecule.

- **Exact base and strand:** 0.3 to 1.0 % of the cDNAs are missing or at another base in the tracks with one place, 0.2 to 1.5 % in those with several.
- **Counter-checks**, which have to fail: moved by one base the difference is 100 to 160 %, with plus and minus exchanged 180 % or more, with the copies of the PCR left in 100 %, and with the input in the place of the sample 160 % or more.
- **Sites:** 37 to 43 % of the counts of a sample with one place lie on these bases, and next to none of an input. `init` refuses the sheet without the input.
- **A barcode of the sample in single reads** and a second adapter behind a broken first one in 10 % of them: the barcode is found, also from a BAM file, and none in the input. Without `sample_barcode.py` 8 % of the cDNAs would be missing, and the test fails.
- **Without `pair_ends.py`** 4 to 6 % of the input would be missing or wrong.

Starts whose extra G cannot be seen, because the genome has a G there as well, are expected one base early, as described above.

**Real data:** two PRO-cap libraries of K562 cells from ENCODE put the starts on the same bases as ENCODE's own tracks, with a correlation of 0.95 to 0.98 on
chromosome 1 and about 0 after a move by one base in one of them, 0.16 at most in the other: [results](../../docs/VALIDATION.md#ends-results-on-pro-cap-of-k562).

**CAGE and RAMPAGE:** K562 cells from ENCODE, two replicates of CAGE with 36 bases and one of RAMPAGE. The starts are at the same bases as in ENCODE's tracks, with a correlation of 0.87 to 0.97 on chromosome 1. The rest is mostly explained by the three bases of
the linker that ENCODE does not cut: [results](../../docs/VALIDATION.md#ends-results-on-cage-and-rampage-of-k562).

**Real single reads:** a million reads of each replicate of SRSF1 (ENCSR321PWZ) and of the two files of its input. The barcode `GATATCGA` was found in both replicates, none in the input.

| | Replicate 1 | Replicate 2 |
|---|---|---|
| Still with a piece of adapter or barcode, before | 21.8 % | 18.2 % |
| the same, now | 0.2 % | 0.2 % |
| Reads that align in full length, before | 79.6 % | 82.5 % |
| the same, now | 86.7 % | 88.1 % |
| the same, with barcode and adapter in `adapter1` | 82.8 % | 85.2 % |

1.8 and 1.4 % of the reads have fewer than 18 bases of RNA and are left out now. The reads of the input that go to the aligner, and those of a million pairs of HNRNPA1 (ENCSR154HRN), are the same to the byte as before. The whole experiment was not repeated yet, so its tracks were not compared with those of ENCODE again.

**Real eCLIP:** RBFOX2 in HepG2 cells and its input, from ENCODE. The crosslinks lie exactly on the two Gs of its motif GCAUG, on the first one 30 times more often than those of the input. 96 to 99 % of ENCODE's crosslinks are at the same
base here. The `unique` tracks also have high stacks of reads at genes of small RNAs, which ENCODE removes: [results](../../docs/VALIDATION.md#ends-results-on-eclip-of-rbfox2).

Not tested: iCLIP and irCLIP; the tracks of a whole single-end eCLIP experiment with the barcode cut; other barcodes than `GATATCGA` on real reads, beyond that they are found; single reads of eCLIP as a real BAM or CRAM file; eCLIP samples with a 10-base random barcode on real data; CAGE with 51 bases beyond 200,000 reads of one file, CAGE of the fly beyond its first bases, and newer CAGE protocols; paired PRO-cap that starts with read 1; `both-6` on real data beyond the first 20 million pairs of one library, and its tracks against ENCODE's; `both-6` with other assays; single PRO-cap reads on real data;
the tracks with several places on real data; related assays; other species than human; Docker and Podman.
