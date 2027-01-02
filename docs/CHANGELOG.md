# Changelog

Newest first.

## Unreleased

- `dna` and `nanopore`: `results/SAMPLE.vcf.gz` now has the places where DeepVariant could not decide, with the genotype `./.` (`.` where there is one copy) and the filter `NoCall`. Before, they had no line, and a program could take them for "the same as the reference" ([why](VALIDATION.md#dna-places-where-deepvariant-could-not-decide)).
  A human genome gets 470,000 to 605,000 more lines, and the file grows by about an eighth. Calls do not change. Count variants with the filter `PASS`.
- oxo-flow 0.39.0 instead of 0.38.1; get it with `scripts/get-oxo-flow.sh`. Run folders and references of 0.38.1 are continued, and finished steps are not repeated. Tried with simulated runs of `rna` and `nanopore`: killed in the middle with 0.38.1, 0.39.0 ran only the steps that were missing; on finished runs it ran none. **Do not go back:** 0.38.1 repeats every step that uses an image in a folder that 0.39.0 has worked on. Replace the program only when no run is using it.
  New: if the file of an image (`containers/NAME.sif`) is built or copied again, all finished steps that use it run again, even if the image is the same.
- New, as a test: `just-pipelines note`, `why`, `verdicts`, `affected` and `link` keep the reasons for trusting a result and find what was built on it. `init` names the runs that its inputs come from ([how to use it](keeping-reasons.md#how-to-use-it)).
- `scripts/check_run.py`, eCLIP: a strong place needs at least 10 crosslinks. Before, it could be two in a small library, and three good experiments got "with care" ([numbers](VALIDATION.md#check_runpy-verdicts-for-experiments-of-encode)).
- `ends`, eCLIP: `gene_strand`, the share on the strand of the gene, counts each base once. Before, a few very strong places could decide it, and `scripts/check_run.py` rejected a good library of a protein that binds transfer RNA ([how measured](VALIDATION.md#ends-the-strand-check-of-eclip)). Tracks do not change.
- `dna`: the quality report counts the translocations that pass with 5 reads or fewer, and warns from 500 on: in such a library nearly all are false ([how measured](VALIDATION.md#dna-false-translocations)). The calls themselves do not change.
- `nanopore`: the list of tandem repeats no longer holds runs of a single base and pieces of satellite arrays, whose lengths long reads do not tell. The human list shrinks from 381,934 to 206,736 repeats, and the step needs a tenth of the time on chromosome 20
  ([how measured](VALIDATION.md#nanopore-hg002-chromosome-20)). A reference that is already built is reported as outdated; `just-pipelines reference GENOME nanopore --rebuild repeats` renews the list in minutes.
- `scripts/check_run.py` compares the sex of the reads with ENCODE's donor by six genes of chromosome Y instead of one, which is weak in PRO-cap ([five more samples of another person](VALIDATION.md#encode-names-the-wrong-sex-for-some-donors)).
- `scripts/check_run.py`: a kidney without the genes of its cortex, but with PAX2, PAX8 and EMX2, gets "with care" as a part of the organ and no longer "do not use" (PRO-cap ENCSR660UDB).
- `scripts/check_run.py`: nerve cells may have the genes of the brain, whatever they are called; it takes the kind of cell from ENCODE's record.
- `scripts/check_run.py`, RNA-seq: says when the RNA is badly broken (transcript integrity below 55).
- `scripts/check_run.py`, RNA-seq: says when 40 % or more of the reads fit nowhere in the genome, which can mean another species, such as bacteria.
- Genome `mouse`: variants in the mitochondrion at 5171 to 5182 are marked as unreliable, because the length of the eleven A there cannot be read safely ([how measured](VALIDATION.md#the-mitochondrial-mask-of-the-mouse)). A mouse reference that is already built keeps the old, empty mask until it is built again.
- `scripts/check_run.py` no longer looks for genes of other organs or cells in an RNA-seq library that is mostly DNA: there every gene has a few reads.
- `scripts/check_run.py`, RNA-seq: levels are measured among the protein-coding genes. Before, a few small RNA genes with most of the reads made replicates look unlike and hid RNA of other organs; nine of 101 verdicts change ([numbers](VALIDATION.md#check_runpy-verdicts-for-experiments-of-encode)). It also says when such genes have a quarter of the reads, and names the part of the cell, such as "K562, nucleus only".
- `scripts/check_run.py` also compares primary cells with the kind of cell that ENCODE names ([four faults found](VALIDATION.md#check_runpy-verdicts-for-experiments-of-encode)), and no longer looks for genes of organs in eCLIP, where it has no gene levels.
- `rna`: salmon keeps its large temporary file in the temporary folder (`--tmp`) and not in the run folder. On a slow shared storage reading it back took up to 2.5 hours for one library. Its tables do not change. The temporary folder needs more space.
- `rna`: new setting `max_low_quality`, as in `ends`: reads with more than this percent of bases under quality 15 are left out. It is 40, as before; `--set max_low_quality=100` keeps all. Results do not change by themselves.
- `scripts/check_run.py` says "do not use" for a tissue that ENCODE names as a whole organ, but in which at most one of our genes of that organ is there. ENCODE's "thyroid gland" ENCSR000AFK and ENCSR000AGY hold no thyroid.

- `rna`: the step `quality` asks for 64 GB instead of 32. One deep human library ran out of memory at 45 GB. On a smaller computer the step runs alone with what there is. Results do not change.

- `just-pipelines reference GENOME PIPELINE --files FOLDER` takes files of the genome profile from a folder if name and MD5 fit, and downloads only the rest. The log of the step `fetch` names each file and says why one was not used.

- `ends`, eCLIP and its input: reads with many bases of low quality are kept, as in RAMPAGE (`max_low_quality` `auto` is 100). Two experiments of 2015 find 95 to 96 % of ENCODE's places instead of 92 to 93 %. **Counts change;** `--set max_low_quality=40` gives the old way.
- `ends`, paired eCLIP: linkers of the protocol that are left at the start of read 1 are cut off. Before, such pairs did not align: 3 to 10 % of the pairs of a sample, none of its input ([numbers](VALIDATION.md#ends-linkers-left-in-paired-eclip)). **Counts change;** run paired eCLIP again.
- `ends`: the warning about libraries with under 2 million different molecules now covers PRO-cap too, not only RAMPAGE ([why](VALIDATION.md#ends-how-many-molecules-pro-cap-needs)). Tracks do not change.

- `scripts/check_run.py` names libraries whose reads are of the other sex than ENCODE's donor ([seven found](VALIDATION.md#encode-names-the-wrong-sex-for-some-donors)).
- New `scripts/check_run.py RUN_DIR`: a verdict for each experiment of ENCODE in a finished run of `ends`, `rna` or `chromatin`. It compares the replicates, looks for genes of other organs, and compares placed reads and strands with ENCODE's ([more](../README.md#public-reads)).

- `ends`: the log warns if more than a quarter of the reads have the same bases where the sheet expects random ones (UMI), and `quality.tsv` has their share (`same_umi`). Tracks do not change.

- `init` on a folder with finished steps also notices a changed genome profile: another border between X and Y, another mask of the mitochondria, other names of the chromosomes. It names the steps that used it and stops, as with changed scripts. Before, their old results stayed without a word.

- `ends` and `rna`: `quality.tsv` has the number of raw reads (`raw_reads`, in `rna` `raw_fragments`) and the share of them with one place (`unique_of_raw`), which can be compared with ENCODE's. `unique` counts from the trimmed reads, as before.

- `ends`: `quality.tsv` has the number of different ends, and the log and the quality report warn about RAMPAGE libraries with under 2 million of them, whose weak starts are probably not repeatable ([why](../pipelines/ends/README.md#is-the-library-good-enough)). Tracks do not change.
  The table of warnings is now the same in `dna`, `chromatin` and `ends`.

- `dna`: if `dysgu` stops without a result, the log says so. It can end with code 0 after an error; the run stopped before too, but with a message about a missing file.

- `ends`: **RAMPAGE keeps reads of low quality.** Their start is good where their end is bad, and three experiments got better or stayed as good ([why](../pipelines/ends/README.md#steps-and-tools)). Counts of RAMPAGE rise, by 8 % in a normal library and to about double where the filter took half of the reads. The new setting `max_low_quality` changes
  the limit; all other assays leave out the same reads as before.

- **The images are published** ([list](https://github.com/orgs/dna-seq/packages?repo_name=just-pipelines)), except `dorado`. A run downloads them; nothing has to be built. `scripts/restore_pairs.py`, `scripts/validate_variants.py` and the simulated
  tests now take the published images too, if none were built. Before, they stopped without `containers/tools.sif`.

- `chromatin`: the log and the quality report warn about ATAC-seq and DNase-seq libraries with almost no signal at gene starts, whose peaks are mostly noise ([why](../pipelines/chromatin/README.md#is-the-library-good-enough)). Results do not change.

- `rna`, `ends` and `methylation`: a BAM or CRAM file that mixes pairs and single reads was used without its single reads, and nothing said so. They are still left out, but the log now counts them and warns. Whether a file holds
  pairs is now read from 10,000 reads and not from the first one, so a file of pairs that begins with single reads is not taken for single reads.

- `init` writes the commit of the code into `commit.json`, and `results/SAMPLE.CpG.json` of `methylation` names it. Masked bases that were not measured are `null` there, no longer 0.

- `dna`: the quality report says what is unusual about a library, such as few reads in DNA rich in A and T, a low depth, or reads joined from two places ([limits](../pipelines/dna/README.md#is-the-library-good-enough)). Results do not change.

- `methylation` writes `results/SAMPLE.CpG.json` beside each table of calls: the reference with the MD5 of every sequence, strands, masked read ends, and the rules for duplicates and variants. Results made before do not have it.

- **Slow computers:** the sorter `mako` now waits 30 minutes without progress, not one, before it stops a run. When one program of a stream fails, the log gives the exit codes of all of them. The warning about lost reads names low base qualities when they are the reason.

- The image `dorado` can be built: its recipe has the checksum of the download. Basecalling itself is not tested.

- **Short and old reads.** `chromatin` and `dna`: reads under 30 bases now align. Before, bwa-mem3 reported none of them, and nothing said so. Samples with reads under 40 bases get their own limits for the score, the seed and, in `chromatin`, the
  mapping quality ([how and why](../pipelines/chromatin/README.md#short-reads)). Of FOXP2 (ENCSR000BGB, 25 bases) 79 and 91 % of the reads align, of old DNase-seq with a linker (ENCSR000EJX) 95 %; before none did. **Run samples with reads under 30 bases again.**
  Reads of 30 to 39 bases gain little: of CTCF in K562 (36 bases) 96 instead of 90 % and 65 instead of 64 % align, and lists of peaks of equal length agree with ENCODE as well as before. Reads of 50 bases or more give the same alignments.

- `chromatin` and `dna`: new columns `adapter1` and `adapter2`, as in `ends`. `fetch` fills in the linker of old DNase-seq for the two laboratories that used it. A run folder that is renewed with `init` aligns again, because the command of the step changed.

- **Old base qualities** (Illumina until about 2011, 64 added instead of 33) are recognised in the reads and converted, in all pipelines that trim short reads. Before, all of them were 31 too high, so bad reads were kept. Files on today's scale give the same output, byte for byte.

- Single reads that all have one name, as in some old files, are accepted. `init` took them for pairs.

- The log of the alignment warns if most reads are lost in trimming or do not align. `quality.tsv` of `chromatin` has a new column `aligned`.

- `fetch`: CAGE of ENCODE gets `trim1` = 9 and the `adapter1` of its linkers, as measured in the reads of all 210 files. Before, both stayed empty without a word, and every start would have been nine bases off or the read lost. Four old
  experiments, whose reads run against the RNA, cannot be used by `ends`; `fetch` leaves them out and says so.

- `ends`: RAMPAGE reads lose 9 bases at the start of read 1, not 6: behind the barcode stands `GGG` of a primer. With 6, starts were at wrong bases or not counted. **Run RAMPAGE samples again.**

- `ends` looks for linkers that are left at the start of the reads. The log then says `WARNING` and which column to set; `quality.tsv` has the new column `linker_left`, which must be 0.

- `chromatin`: the fragment length of single reads is no longer taken from the shoulder of the false peak at the read length. Two controls with reads of 50 bases got 62 bases, a weak library with reads of 76 bases got 66, and its peaks were
  called with that. Without a clear peak it is 200 bases now. RSC takes its background at a distance of 1,500 bases, as ENCODE's program does. NSC is gone from the quality table: it was empty for controls and weak libraries, and its
  numbers could not be compared with ENCODE's limit. RSC is given for single reads only,
  because it did not tell controls of pairs from samples. Peaks and tracks of pairs do not change.

- `ends`: single eCLIP reads whose adapter carries a barcode of the sample keep their short fragments. The barcode is found from the reads and cut with the two random bases before it, also where a second adapter was joined. Of a million reads of SRSF1
  (ENCSR321PWZ) 86.7 and 88.1 % align in full length instead of 79.6 and 82.5 %. Its input, reads without such a barcode and pairs do not change. `quality.tsv` has a new column `sample_barcode`. The whole experiment was not repeated yet.
  **Run single-end eCLIP samples again**; an `adapter1` in the sheet still goes first.

- `rna`: TPM of single reads is calculated with an effective length of at least half the transcript. Before, salmon's assumption of 250 bases for each fragment gave genes with short transcripts a TPM several times too high.
  On a real library 68 % of the genes are now within a factor of 1.25 of ENCODE's TPM, before 25 %. Only the two tables of TPM change; salmon's files, counts, tracks and paired reads are as they were. **Make the tables of
  old runs with single reads again** by `init` and `run`.

- `fetch`: PRO-cap of the laboratory that made most of ENCODE's gets `umi` = `both-6` and its adapters, as measured in four experiments. An RNA library that ENCODE calls unstranded gets an empty `strandedness`, so the reads
  decide: one of them was stranded.

- `dna` and `nanopore`: DeepVariant uses the memory allocator jemalloc in its first stage. On chromosome 20 of HG003 (8 cores, two runs each in turns on one node) the step took 1,052 and 1,093 s instead of 1,141 and 1,201 s,
  8 % less, and the VCF and g.VCF have the same lines. `--set deepvariant_jemalloc=no` switches it off. The image is now our own, `containers/deepvariant`: Google's image with one package added, as Google plans it for version 1.11.
  **It has to be built or published before the next run.** A run folder that is renewed with `init` runs DeepVariant again, because its image is another one. A whole genome and real long reads were not timed.

- A result that was cut short after its step had finished is made again when `run` is repeated once. `run` now compares the sizes of all results with those that oxo-flow noted, names the damaged files and lets their
  steps run again. Before, `nanopore` needed two repeats, because the untagged alignment, a temporary file, was gone. And in every pipeline a damaged result of more than 64 MiB, such as the alignment of a
  real genome, was not made again at all: only the steps that read it ran again, on the damaged file.

- `nanopore`: repeating `run` on a finished folder starts nothing any more. With results of more than 64 MiB it started the small variants or the phasing again, and they failed, because the untagged alignment was gone. If you
  repeat `init` on a folder of an older version, the alignment, the small variants, the phasing and what depends on them run once more.

- `fetch` asks ENCODE for several experiments at the same time, at most 4 questions a second, and shows how far it is. 200 experiments took 80 seconds instead of 6 minutes. An entry of ENCODE that is not as expected is skipped with a
  `NOTE` instead of stopping all others.

- **`chromatin` refuses ChIP-seq without a control.** `init` names the sample. If there really is no input or IgG: `--set allow_no_control=true`; `init` then lists the samples without one. The same list is shown for eCLIP with
  `allow_no_input`. ATAC-seq, CUT&RUN and CUT&Tag run without a control as before.

- `fetch` with ENCODE fills in `control` where ENCODE names several. ChIP-seq: they become lanes of one control sample, as ENCODE's pipeline pools them. eCLIP: the input that ENCODE called the peaks of this replicate with. A
  `NOTE` says what was pooled, or why not. The same file can now be in several controls of a sheet.

- Downloads (`fetch` and `reference`): a download that was killed before its first piece of 16 MB was complete could count as complete up to its last byte, holes included. The checksum noticed it at the end,
  and the whole file was fetched again. The list of finished pieces is now written before the first byte.

- `ends` takes a random barcode that is split over both reads of a pair: `umi` = `both-6` cuts 6 bases off each read and uses all 12 as the barcode. The PRO-cap reads of ENCODE's ENCSR100LIJ need it; ENCODE's metadata does not mention
  the barcode. Single reads with this value are refused. Passed on simulated data. In the first 20 million pairs of that library, 6 bases alone would have lost 38 % of the molecules at the 20 strongest starts.

- `ends`: pairs with a random barcode in the reads are cut where the other read begins, as eCLIP already was; in ENCSR100LIJ 27 % more pairs are counted. Copies are now recognized by both ends of the fragment before the aligner left
  out bases, so an error near an end no longer makes a copy count again. This applies to every paired library with a barcode; the real eCLIP results were not repeated with it, the simulated ones pass.

- `just-pipelines fetch` takes experiments of ENCODE (`ENCSR...`). It downloads their FASTQ files from ENCODE, with the controls of ChIP-seq and eCLIP, and writes one sample sheet per pipeline with the columns that ENCODE's metadata decides.
  What it does not decide stays empty and is said. A question to an archive that got no answer is asked three times. The last line of the list also shows the size and the number of all files.

- `ends`: the README said that all eCLIP files of ENCODE have the random barcode in the names of the reads. That is true for pairs only; single reads begin with it (`umi` = `read1-10`).

- `dna` and `nanopore`: DeepVariant reads a temporary BAM copy of the part of the genome it calls, no longer the CRAM file. On chromosome 20 of HG003 (16 cores) its first stage took 6 min 25 s
  instead of 7 min 34 s, and the VCF and g.VCF have the same lines. The copy needs space in the temporary folder. The simulated tests of both pipelines pass with it. A whole genome and real long reads were not timed.

- `just-pipelines reference` continues after it was killed while it built an index of bwa-mem3: the genome's index and the two of the mitochondrial
  sequence are now built with `--force`, as the one for methylation already was. Before, every later attempt stopped with "output exists". The index
  files are the same, so the recipes keep their numbers and no finished index is built again.

- A step that was killed outright left its temporary folder behind. The next step that starts on the same computer removes such a folder: each one names
  its computer and process, and only one whose process is gone is touched.

- `contacts` writes a `.hic` file by default again (`--set hic=no` turns it off): between chromosomes only and with six bin sizes (`hic_resolutions`), which takes 8 minutes instead of more than an hour on a human library of 99 million read pairs.

- `chromatin`: the raw track of DNase-seq (`SAMPLE.raw.bw`) now counts duplicates, as ENCODE's signal does; `SAMPLE.raw.once.bw` is the track as it was before. ATAC-seq and DNase-seq also get `SAMPLE.raw.smoothed.bw`, in which
  each cut counts on the 150 bases around it (`cut_window`). `scripts/compare_cuts.py` compares the numbers of reads at each base as well.

- `tracks.tsv` of `rna`, `ends` and `chromatin` says in words how a read with several places counts in each file (`several_places`) and how copies count (`duplicates`).

- `ends` takes eCLIP: raw counts of crosslinks on their exact base, per strand, copies removed by their random barcode. The size-matched input is a sample of its own with its own tracks, marked `input` in the file names and in
  `tracks.tsv`, so that it is not taken for binding; `init` refuses eCLIP without it. A table compares both per window. Passed on simulated data; RBFOX2 of ENCODE has its motif exactly at the crosslinks. Pipelines can now say in
  `pipeline.toml` what kind of sample a column may name (`names_only`) and which setting lifts a needed column (`needed_unless`).

- New pipeline `ends` for CAGE, RAMPAGE and PRO-cap: raw counts of RNA starts on their exact base, per strand, for reads with one place and with several. Passed on simulated data; two real PRO-cap libraries agree with ENCODE's tracks. The scripts it shares with `rna` moved to `modules/scripts/`, and `scripts/compare_ends.py` makes the comparison.

- `dna` takes single reads, from FASTQ, BAM or CRAM: small variants, mitochondria, copies of X and Y. Structural variants need pairs and are not called; the report says so.
  `dna` and `chromatin` refuse a sample with both paired and single reads, and a file of interleaved pairs given as single reads. The coverage in the
  report of `methylation` was 0 for single reads; it is counted now.

- `scripts/restore_pairs.py` finds the pairs again in a file in which an archive merged both mates, tests them against a reference, and writes the two files
  ([how](restoring-pairs.md)). Tested on simulated files only.

- `dna`: a chromosome without any read has 0 copies in `copies.json`, for example Y of a woman; before, the number was missing. For `dna` and `nanopore`, autosomes without reads do not count for the usual depth, and fewer than 0.5 copies of X leave the sex unknown, because then the reads of X are missing.

- `rna`: reads on a decoy, such as the virus EBV, no longer count as mapped in `quality.tsv`. They lowered the ribosomal and mitochondrial shares a little, by a factor of 0.9996 on simulated reads.

- GitHub checks the style of the code and runs the unit tests on every push and pull request (`.github/workflows/test.yml`). The simulated tests of the pipelines still run by hand.

- The downloads of `just-pipelines reference` work like those of `fetch` now, with the same code: a broken connection counts as a failure only if it brought nothing, and an interrupted download goes on where it stopped, also in a new run. Files without ranges, such as the mitochondria from NCBI, still begin anew. Tried on simulated broken connections and on two real files.

- `fetch` no longer overwrites a sample sheet that was filled in. It adds only the runs that the sheet lacks, or writes `samples.2.tsv` beside it and says so.

- Indexes carry the number of the recipe that built them. `reference` and `init` warn in one line when an index is from another recipe, or from before the recipes had numbers, and go on with it. `just-pipelines reference GENOME PIPELINE --rebuild NAME` deletes that index and builds it again; nothing is rebuilt unasked.

- `init` on a folder with finished steps no longer keeps results of old scripts without a word: it names the changed scripts and the steps that used them, and stops. `--rerun-changed` deletes the results of these steps, so that they run again; `--keep-results` keeps them and lists them in `kept_results.tsv`. `init` also names files of samples that left the sheet, refuses a folder that is running, and does not replace the folders `rules`, `scripts` or `profiles` of a folder that it did not make.

- One joint table of all validation, in the README and in `docs/VALIDATION.md`.

- `chromatin` takes whole-genome STARR-seq (`assay` = `starr` for the RNA, `control` for the DNA of the library): two raw tracks of fragment coverage, never a ratio, and peaks of RNA over DNA. `init` refuses it without its control. On the first STARR-seq of fly cells the activity agrees with the published one (correlation 0.88 to 0.90), and we find fewer than half as many peaks. Not tested on mammals.

- Columns `note_...` of the sample sheet hold free notes about a sample, such as `note_treatment`, in every pipeline. Every run has its sheet in `results/samples.tsv`, and `rna` and `chromatin` write the notes into `tracks.tsv`. Other unknown columns are still refused, and now also a column that is there twice.

- The validation table leads with the result and links each number to its evidence. The coverage step of `rna` asks for 4 threads instead of 8: it used about two.

- New pipeline `contacts`: Hi-C and Micro-C to pairs of contacts and maps (`.mcool`, and `.hic` on request), with raw counts and balancing weights. New image `contacts` with kira-pairs, hictk and pairix. `modules/scripts/align.sh` can align the two reads of a pair on their own; the other pipelines do as before. `scripts/compare_contacts.py` compares a map with a published one.

- `chromatin` takes DNase-seq (`assay` = `dnase`), pairs and single reads: peaks and raw tracks from the cuts, without the shift of ATAC-seq. `init` refuses a control, a target and broad peaks for it. On two K562 libraries the peaks agree with ENCODE's, and 96 % of the cuts lie at the same base as in its alignment. `scripts/compare_cuts.py` makes this comparison.

- `nanopore`: DeepVariant misses true variants when the depth is high. Samples above 55x are now called from a random share of their reads (`small_variants_max_depth`, 0 switches it off), always the same reads; all other steps use all of them. On chromosome 20 of HG002 at 97x, 31 of 71,333 true single-base variants are missed instead of 2,138. The report shows the share. Not tested: real HiFi reads, other chemistries, other samples.

- `dna` and `nanopore`: the report counts the sites that the final VCF leaves out because DeepVariant gave no genotype. The number alone does not show how many true variants are missing. The calls of `dna` are unchanged on simulated reads; short reads at a high depth were not tested.

- `just-pipelines ui` lifts the limit of the web page on its own server: the page adds up the threads of all steps and refused the `dna` pipeline. A refusal of the server is now shown with its text.

- `dna` ran on HG002 and was compared with Genome in a Bottle 4.2.1: F1 0.9972 for single bases, 0.9976 for insertions and deletions.

- The repository runs the seats kit: a lead and a runner (`docs/seats/`, `docs/DECISIONS.md` D1 to D3).
- `dna` and the other short-read pipelines give MultiQC a trimming report it can read.
- Profile `haumea-requeue`: steps go to the Slurm account `cluster`. Not tested: no step started in two hours of waiting.
- The plan moved from `docs/next-steps.md` to `docs/ROADMAP.md`; the runs to do are in `docs/RUNS.md`.
- `just-pipelines fetch` downloads public reads from EBI, or else from NCBI, and writes their sample sheet. Tried on tiny runs, one of
  them converted from NCBI and equal to the copy at EBI, and on whole human genomes from EBI.
- The command line reads a file `.env`.
- Fixed after the first runs: `chromatin` stopped at a number that samtools does not read; `nanopore` stopped while phasing, and a long header
  could make a sorted file look unsorted; a reused alignment now carries the name of the sample in the sheet.
- The test of `methylation` expected the wrong conversion rate and too few duplicates among single reads.
- `nanopore`: tandem repeats were reported one base too far left.
- `scripts/validate_variants.py` compares calls with Genome in a Bottle; results are collected in `docs/VALIDATION.md`.
- `human` now takes its sequence and genes from Ensembl 116, so chromosomes are called `1` and `MT`, not `chr1` and `chrM`. A reference built before has to be
  built again. BAM and CRAM files made on NCBI's file, such as those of the 1000 Genomes project, are aligned again and no longer reused.
- A genome profile can mask parts of a sequence (`mask`).
- `scripts/check_downloads.py` checks that all files of the genome profiles can be downloaded.
- Results no longer hold anything on decoy sequences such as the virus EBV: `chromatin` (fragments, peaks, counts), `methylation`, `nanopore` (depth, copy numbers, modified bases) and `rna` (junctions) did report them. The simulated genome has a decoy now, so the tests can see it.
- `methylation`: the trimming report has the form that MultiQC reads. `rna` and `methylation` restore the original qualities of BAM and CRAM files.
- Two input files that use one read group for different reads are refused. The human index is built with the threads of its rule, not with all of the computer.
- Trimming, the filter for decoys and the rule `metrics` are shared by the pipelines.
- `fetch` loads each file in segments over several connections (`--connections`, 16 in all). A lost connection counts as a failure only if it brought nothing, and a file that is given up is reported at once. Downloads that an older version began are continued.
- Building an index asks for the memory and time it was measured to need: 80 GB for `bwa_mem3`, 2 hours for both.
- `methylation` ran on a real human EM-seq sample and agrees with Bismark: correlation 0.994 over 16.8 million CpGs. `scripts/compare_methylation.py` makes the comparison.
- `methylation`: the summary showed 0 masked bases for read pairs although the masking worked. The counts were right.
- `just-pipelines reference` builds only the parts that are missing. Before, starting it from another copy of this repository downloaded a finished genome again, in a folder that runs may be reading: oxo-flow repeats a step whose image has another path. (We first blamed a changed time limit; a test with a tiny workflow showed that limits change nothing.)
- `dna` and `nanopore`: the numbers of X, Y and mitochondrial copies come from the median depth of windows of 10 kb. Repeats had doubled the count of Y in a real 45x sample: 2.2 instead of 1. The sex itself was right. Both simulated tests passed.
- `dna` and `nanopore`: DeepVariant calls the genome in up to about ten parts of whole chromosomes and keeps the finished ones, so a step that was stopped, for example by a time limit, goes on where it was. Stopped and continued on simulated data: every variant is the same as in one go. In the gVCF, the only difference is on X and Y, where the blocks without variants no longer skip a few positions; why DeepVariant skipped them is not known.
- `rna` and `chromatin` ran on real human samples: SEQC against known mixtures and PCR, and ATAC-seq against the peaks of ENCODE. `scripts/check_mixture.py`, `scripts/compare_expression.py` and `scripts/compare_peaks.py` make the comparisons.
- `methylation` lists the CpGs that have reads but are left out as variants, with their reads: `results/SAMPLE.CpG.left_out.tsv.gz`. Tested on simulated data; the same list was made for the real EM-seq sample with a separate script (315,889 CpGs).
- `just-pipelines ui` unpacks the web page itself and no longer needs `dpkg-deb`, so it also works outside Debian and Ubuntu.
- A run folder names its images by links of its own (`images/NAME-VERSION.sif`). So `init` from another copy of this repository no longer makes oxo-flow repeat every finished step. Run folders made before this change repeat their steps once if `init` is run on them again.
- `rna` writes coverage as bigWig files: raw counts of reads per base, per strand of the RNA, separately for reads with one place and with several. It now needs the image `chromatin` too, for bigtools. In a run folder made before, `init` adds the new steps.
- `chromatin` writes raw tracks beside the signal per million: cuts for ATAC-seq, fragments for the other assays and for controls.
- Both describe their tracks in `results/coverage/tracks.tsv`, with library sizes and the columns of the sample sheet, and give the names of the contigs at UCSC in `results/coverage/ucsc_names.tsv`. Tested on simulated data; the scripts also ran on one real sample each.
- Pictures of the web page with the `dna` pipeline on real reads, in the README and in `docs/running-locally.md`.
- `nanopore` ran on chromosome 20 of HG002. It showed that DeepVariant misses 3 % of the single-base variants at a depth of 97, and almost none at 48.
- `methylation` on a second EM-seq sample agrees with the levels its authors published: correlation 0.984 over 26.7 million CpGs.
- `dna` on the parents of HG002: F1 0.9970 and 0.9971 for single bases, 0.9968 and 0.9974 for insertions and deletions.
- ATAC-seq with all reads of both replicates finds 98 % of ENCODE's strict peaks; with a quarter of the reads it was 84 %.
- The trio: 0.15 % of the child's variants do not fit the parents; with father and child swapped it is 23 %.
- `dna` on the reads of the precisionFDA Truth Challenge V2: fifth of six, F1 0.9964 for single bases and 0.9957 for insertions and deletions. Why it is behind Google's entry of 2020 is not explained yet.
