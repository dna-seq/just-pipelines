# Roadmap

Open work only, in order. Each item is a section `## RMn — name` with a line saying its state and its
owner. A done item leaves this file; `docs/CHANGELOG.md` says what landed.

## RM2 — see the profile haumea-requeue work

**State:** unattended · **Owner:** runner

`profiles/haumea-requeue.toml` submits steps to the account `cluster` (D4), but no run has used it: on 2026-12-25 no step started there in over two hours. Run the `dna` test with it once, and see that a
step that was stopped and requeued starts again cleanly. The earlier run with each step as a Slurm job was stopped halfway.

## RM5 — `dna` on real data

**State:** building · **Owner:** runner

HG002 or HG003 against the truth set of Genome in a Bottle; then a dog and a cat.

Checked 2026-12-25: HG002 and both parents are measured and handed to just-dna-lite. Running: the first of eleven UK genomes. Then the dogs and cats, whose reads are complete. Landing of the UK eleven: about 2026-12-28, at two genomes a day on the cores we may use.

## RM6 — `nanopore` on real data

**State:** building · **Owner:** runner

`nanopore`: HG002, chromosome 20, which also checks the choice of Sniffles over dysgu.
Time and memory of the steps are estimates.

Checked 2026-12-25: small variants of chromosome 20 are measured; the run with the depth limit through the whole pipeline is under way, landing 2026-12-26. Open after it: a whole genome, structural variants against their truth set, PacBio HiFi.

## RM11 — `--engine docker`

**State:** waits until 2027-01-04, after the experiments for KronGenome; nobody has asked for Docker yet · **Owner:** lead

It works neither with Podman nor with files that a command does not name, such as the index next to `ref.fa`. The branch `feat/docker-engine` holds a
wrapper that solved both in small test workflows. The launcher does not use it yet.

## RM12 — Mutect2 instead of our mitochondrial caller

**State:** unattended · **Owner:** runner

The option has not been run to the end; its last run was stopped halfway.

## RM14 — public genomes called again on modern references, to test just-dna-lite

**State:** building · **Owner:** lead

antonkulaga, 2026-12-25: the public genomes that just-dna-lite is tested with are on hg19, and most public dogs and cats are on old assemblies
too. Align them again on our references (human GRCh38, dog ROS_Cfam_1.0, cat F.catus_Fca126_mat1.0), give the VCF and the gVCF of each, and
tell the leads of just-dna-lite and just-dna-curation to test with them.

Both leads answered. The files are FASTQ at EBI (`just-pipelines fetch`), in this order:

| Genomes | Runs | Reference | Why |
|---|---|---|---|
| HG002, HG003 (male), HG004 (female): a son and his parents | SRR11321732, SRR11321731, SRR11321730 | GRCh38 | known variants; relatedness in just-dna-lite |
| Dog E419 (female) | SRR34539791 | ROS_Cfam_1.0 | just-dna-lite has its old calls on CanFam3.1 |
| Cat FcatDNA1 (male) | ERR14064517 | F.catus_Fca126_mat1.0 | its published calls are on this reference, so they check ours |
| Dogs: a Dalmatian and three Collies (female, female, female, male) | SRR7120157, SRR5190660, SRR5190663, SRR5190662 | ROS_Cfam_1.0 | expected carriers of changes in the dog module |
| Cats: a Russian Blue (sex unknown) and Toothless (female) | DRR488561, SRR31633376 | F.catus_Fca126_mat1.0 | expected difference in coat |

Take the trio from this one series: in the archive several other libraries named after the father are filed under the mother.

After the trio come HG005, HG006 and HG007. Then, with the go of antonkulaga (2026-12-25), the people of the Personal Genome Project UK (101 with reads,
PRJEB17529; the 11 with answers about their traits first) and the 23 of Genom Austria (BAM files on hg19). just-dna-lite downloads these and checks
the terms. The 43 people of the Harvard project are known only as VCF files on hg19; no public reads were found.

1. The tests passed, and the references with their indexes are built: done on 2026-12-25.
2. HG002 first, against its known variants (RM5); then its parents, one dog and one cat; then the rest.

DeepVariant is trained on humans, so the calls of dogs and cats have an unknown accuracy, and the files say so.

## RM15 — European sources in the genome profiles

**State:** parked until a genome profile changes its sequences or genes anyway, since every built reference is refused after the switch · **Owner:** lead

D5. The profiles of human, mouse, dog and cat already take their genes from Ensembl 116, or GENCODE with the same ids. Left:

- The mitochondria of dog and cat and the Epstein-Barr virus come from NCBI. **ENA has the same sequences**, compared base by base on 2026-12-26: U96639.2, U20753.1 and
  AJ507799.2, from `https://www.ebi.ac.uk/ena/browser/api/fasta/RECORD`; the name to replace is then such as `ENA|U20753|U20753.1`. Not switched yet: a new address makes `init` refuse
  every reference that is already built, and the human index takes hours. Switch when a profile changes its sequences or genes anyway.
- `human-t2t` and `dog-canfam4` use RefSeq genes, so their results have no Ensembl ids. Look for an annotation with Ensembl ids; if there is none,
  add a column with them.

Done on 2026-12-25: the human sequence and genes come from Ensembl 116. The parts that NCBI's file masks are masked in the profile.

## RM16 — measure every pipeline on real data

**State:** building · **Owner:** lead

D6. The samples and results are in [VALIDATION.md](VALIDATION.md). Still to choose: a ChIP-seq sample, and the truth set for structural variants.

- `rna`, `methylation` and ATAC-seq have their first results. Open for `methylation`: entropy-age's masked counts, by gene set.
- `chromatin`: the same ATAC-seq replicates with all four runs each, to see whether the depth explains the peaks that only ENCODE has.

## RM17 — describe a methylation result in a small file beside it

**State:** parked until entropy-age says which CpGs it wants the pattern of single molecules for · **Owner:** lead

**The file is done** (2026-12-26): `results/SAMPLE.CpG.json` has the reference with its checksums, that both strands are added together, the masked read ends, and the rules for duplicates and variants. Asked for by entropy-age.
The CpGs left out as variants are listed since 2026-12-25 (`SAMPLE.CpG.left_out.tsv.gz`). Left: the pattern of single molecules at chosen CpGs.

## RM18 — the improvement loop

**State:** building · **Owner:** lead

D7. Every round: take in results and answers, fix, write numbers into VALIDATION.md, ask the lead of the field, tell others about faults in their data.

## RM19 — setting up without obstacles

**State:** building · **Owner:** lead

D8. `scripts/check_downloads.py` shows whether every file of the genomes can still be fetched; on 2026-12-25 all could. The images are published since
2026-12-27. What still stands in the way of a new user: the human index took 56 GB of memory.

## RM20 — shared code, second round

**State:** waits until 2027-01-04, after the experiments for KronGenome: it changes steps that are running now · **Owner:** lead

Still written several times: sorting with mako and writing the CRAM file (five places), restoring reads from BAM and CRAM (pairs are shared
by `rna`, `ends` and `methylation` since 2026-12-27; `align.sh` has its own). Reads restored from BAM or CRAM are not trimmed in `dna` and
`chromatin`. polars has two versions in the images. Not worth sharing: one alignment script for all, the report scripts, the check scripts.

## RM21 — tracks for KronGenome

**State:** building · **Owner:** lead

D12. Their training tracks come from files that ENCODE, FANTOM5 and GTEx processed. kron-fm's builder answered on 2026-12-25:

- **What costs their model most:** the local shape of the signal, so reads counted at single bases, with the cut site or the 5' end placed exactly. Then controls of
  ChIP: a plain ratio to the input mirrored the control. Reads with several places matter less.
- **Output they need:** bigWig per base with raw counts, the library size as a number beside it, one file per strand, unique and multi-placed reads apart, treatment
  and control as two files, the names of UCSC or a map, and the annotation of the sample beside every track. Being built for `rna` and `chromatin`.
- **Their kinds of data, and where we stand (2026-12-25):** RNA-seq signal, splice junctions, ATAC-seq, ChIP-seq and methylation are covered; the raw tracks of
  `rna` and `chromatin` are on `main`. Being built: DNase-seq in `chromatin`, and a new pipeline for 5' end assays (CAGE, RAMPAGE, PRO-cap). Not started: eCLIP,
  STARR-seq, Hi-C contacts, and runs aligned straight to T2T-CHM13. Free columns of the sample sheet (tissue, treatment, age) do not reach `tracks.tsv` yet.
- **Pilot:** GM12878 ATAC-seq (ENCSR637XSC), one stranded polyA RNA-seq of their list, CTCF and H3K4me3 with inputs in K562, GM12878 and HepG2, K562 DNase-seq
  (ENCSR828ZUY), K562 PRO-cap (ENCSR114HGS).
- **Judging without training:** a redone track against the published one, per channel; then an existing frozen model scored against both on chromosomes 8 and 9.
- **The builder's answers of 2026-12-25, evening:** DNase-seq duplicates as ENCODE's own pipeline treats them, said in `tracks.tsv`; the main track holds reads
  with one place only, a second one all reads; contact maps as `.hic` (Juicer's format 8 or 9), which their preparation reads. All three are being built.
  Their eCLIP head learned the coverage of read 2, not the crosslink; they take our crosslink tracks. Their maintainer decided that tracks are replaced in one go,
  once we have checked all we can. They score a frozen model against our two pilot sets (SEQC RNA-seq, GM12878 ATAC-seq) and send a table.
- **antonkulaga on 2026-12-26:** "you have to work for krongenome tracks as well and realign samples where it needs them also you help it to add more tracks
  as soon as you validate your pipelines and you help it to fix low quality tracks, also check how it checks tracks quality, maybe can borrow some ideas".
  So: each validated kind of data is offered to the builder as tracks at once; samples it names are aligned again by us; its weak tracks are redone from the
  reads; and its quality checks of tracks are read for what our pipelines can report themselves. Asked of the builder the same day: the list of samples
  to align again, its weak tracks, and where its quality checks are.

- **antonkulaga on 2026-12-27:** KronGenome has to move to training and validation data made by just-pipelines as soon as possible. Its 22 benchmark experiments are all made again, 21 can be used.
  Order of the rest of its list, as its builder asked: RNA-seq (251), PRO-cap (218), eCLIP (246), ATAC-seq (98), DNase-seq (about 470), ChIP-seq (about 3,560). For ATAC-seq and ChIP-seq
  no large fault of ENCODE's tracks was found, and nobody has shown yet that ours train a better model.

## RM22 — report what we found in oxo-flow

**State:** building · **Owner:** lead

D10. Known so far: another path of the same image counts as a changed rule and repeats finished steps (limits of time and memory do not, as we first thought); `{config.x}` in a `when` condition is always true;
`{config.x}` is not replaced in `[env_groups]`; the web page adds up the threads of all steps and refuses our `dna` run. Filed on 2026-12-25 with small examples as
issues 1717 to 1721 of Traitome/oxo-flow, all fixed on 2026-12-27 by their pull request 1795. Our own pull requests 1846, 1871, 1875, 1879 and 1899 are merged. All of this is in oxo-flow 0.39.0 (2026-12-31), which we use
since 2027-01-01. Left: a damaged result over 64 MiB is kept; the faults seen in long Slurm runs; `content_aware_cutoff` (skip later steps when a result did not change) is off.
Tried on 2027-01-01 with simulated RNA-seq: after the gene list was written again unchanged, 1 step ran instead of 6; after the alignment was repeated, 12 steps ran, because CRAM files and logs differ each time. Not tried there: a gene list
that really changes (only in a small example). It ignores files over 64 MiB and runs that submit each step to the cluster, so it would save us little as long as our alignments are not the same byte for byte.

## RM23 — new code on an old run folder: what is left

**State:** waits until 2027-01-15, a look for the next release of oxo-flow (after 0.39.0), whose record has to be checked then · **Owner:** lead

Done on 2026-12-25: `init` on a finished run folder names the changed scripts and the steps that used them (`--keep-results`, `--rerun-changed`); indexes carry
the number of their recipe; `fetch` keeps a sample sheet that the user filled in; the downloader of references continues broken downloads; pytest and ruff run
on GitHub. Since 2026-12-27 it also names a changed genome profile. Left: no report shows
`kept_results.tsv`; `--rerun-changed` edits the record of oxo-flow and has to be checked with every new version of it (done for 0.39.0).

## RM25 — accuracy beside the best pipelines, on the same reads

**State:** building · **Owner:** runner

D16. The precisionFDA Truth Challenge V2 gave all teams the same reads of HG002, HG003 and HG004 (Illumina, 35x) and published their calls and scores. Scores
to compare with, HG002, 2020: DRAGEN 0.9974 and 0.9973 (single bases; insertions and deletions), Sentieon 0.9972 and 0.9968, Google's BWA with DeepVariant
0.9968 and 0.9968, the best GATK 0.9914 and 0.9907. Step 1: our `dna` pipeline on those reads, and the calls of the best teams through our own script, so that
all are measured alike (they used the truth set 4.2, we use 4.2.1). Step 2, if cores allow: one or two other pipelines run by us on the same reads, for time
and memory too. The result goes into `docs/VALIDATION.md` and the table of the README, with a small chart.

## RM26 — RNA-seq of other species for KronGenome

**State:** building · **Owner:** lead

antonkulaga suggested on 2026-12-27 to run as much RNA-seq as possible of long-lived species and pets; KronGenome's builder asked for it, as input for the annotation of other species and as a judge
of exon ends. Order: dog and cat (references are ready), the benchmark species of gene finding, then long-lived species. A few deep libraries of different healthy tissues each, with coverage and junctions.
Counted at ENA on that day, paired runs with at least 30 million pairs of 150 bases: shrew 5, beluga 81, quail 273, lesser kestrel none, common lizard 12, túngara frog 7, guppy 96, whale shark 3 (blood only),
silkworm 576, dog 3202, cat 825, naked mole-rat 101, bowhead whale 4, Brandt's bat 13, African elephant 19, Asian elephant 70. Queued on 2026-12-28: 49 healthy dog tissues (PRJNA1376953) and 27 cat libraries (PRJNA312519, PRJNA882763), the deepest of each tissue.
Profiles of eight benchmark species were written on 2026-12-28 and their indexes and libraries queued; none has finished. The frog has no published mitochondrial sequence, so one of the same genus stands in. The assemblies, scored on RefSeq: shrew GCF_027595985.1, beluga GCF_002288925.2, quail GCF_054131305.1, kestrel GCF_017639655.2 (no reads), lizard GCF_965207765.1, frog GCF_040894005.1,
guppy GCF_904066995.2, whale shark GCF_001642345.1, silkworm GCF_030269925.1. Then the 95 long-lived species of the builder's list. Check whether junctions must be called without the annotation, so that they can judge it.

## RM27 — tracks for each parental copy in hybrid mice

**State:** waits until 2027-01-04, after PRO-cap and eCLIP · **Owner:** lead

KronGenome wants, for testing only, separate coverage of the C57BL/6J and the CAST/EiJ copy in ENCODE's cross B6CASTF1/J: 104 RNA-seq (single reads of 100 bases, 0.8 TB) and 221 DNase-seq experiments (pairs of 76 to 151 bases, 4.6 TB), counted at ENCODE
with the 22 of 5xFAD/CAST. Proposed: one reference, the known differences of CAST/EiJ, and a second alignment of each read that crosses one with the other parent's letters. The aligner of `rna` has it (`--waspOutputMode SAMtag --varVCFfile`); for `chromatin` it is to be written.
Trial first: two RNA-seq and two DNase-seq experiments, after PRO-cap and eCLIP. Checks: imprinted genes such as H19 and Peg3 are one-sided, the other genes near half; report the share of assigned reads and the bias.
Agreed with the builder on 2026-12-30: the trial of two and two; then RNA-seq of all tissues, and DNase-seq of five: liver, heart, kidney, lung and one region of the brain. The bias of each experiment goes into the table, since the ratio of the copies is what is scored. Xist in females is a third check.

## RM28 — runs that keep their decisions and know their parents

**State:** waits until 2027-01-14, the end of the 14 days for comments on the RFC · **Owner:** lead

The short test is built and measured ([results](keeping-reasons.md#results-of-the-test)). Feature request: [oxo-flow 1915](https://github.com/Traitome/oxo-flow/issues/1915); its author asked for an RFC in phases: [oxo-flow 1922](https://github.com/Traitome/oxo-flow/issues/1922). If phase 1 (a lasting name for each run) is accepted, we write it.

Asked by antonkulaga on 2026-12-31: which features for AI agents would make oxo-flow different, with side effects under control, inspectable runs, decision trees and reasons, and without the weight of Dagster. Proposed:
a decision as a step with declared choices, reason and evidence; notes on results that are replaced and never edited; runs that name the runs they build on; the question and the expectation written before a run; and a plan with approval for everything outside a run's own folder. All as plain files, no server.
First a small test of the first three in our launcher, on the 880 ENCODE experiments. It passes if it replaces the verdicts typed into a script and lists all that was built on a wrong result. Then a proposal to oxo-flow. Agreed by antonkulaga on 2026-12-31 (D21); design in [keeping-reasons.md](keeping-reasons.md), reviewed by kron-fm/astra.
In this order, as antonkulaga asked: the short test, astra's review, then a feature request at oxo-flow with one point for each feature and our reasons. Approval of side effects is too strict as a default ("only for paranoid people"): at most an option that is off. The training of KronGenome, run without oxo-flow so far, is the second case; astra is asked what it needs.
Also agreed: prepare the listing of our seven pipelines in the catalogue of oxo-flow-community. Their guide expects one workflow for each repository; the question how to list seven of one is in the maintainer's e-mail to its author.
