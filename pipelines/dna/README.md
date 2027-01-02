# dna: whole genomes from short reads

FASTQ (pairs or [single reads](#single-reads)), BAM or CRAM in. Out comes a VCF for [just-dna-lite](https://github.com/dna-seq/just-dna-lite), with nuclear and mitochondrial
variants.

| File | Content |
|---|---|
| `results/SAMPLE.vcf.gz` | Small variants, nuclear and mitochondrial. **This is the file for just-dna-lite** |
| `results/SAMPLE.sv.vcf.gz` | Structural variants. Not written for single reads |
| `results/quality_report.html` | Quality report over all samples |
| `deepvariant/SAMPLE.g.vcf.gz` | gVCF, for joint calling later |
| `aligned/SAMPLE.cram` | Alignments, with duplicates marked |
| `qc/SAMPLE.copies.json` | Mitochondrial copies per cell, number of X and Y chromosomes |

The sample sheet can have two more columns, `adapter1` and `adapter2`: what read 1 and read 2 run into in short fragments. Without them it is found from the reads. Reads under 40 bases are aligned with
[other limits](../chromatin/README.md#short-reads); how good the variants from such reads are was not tested.

## Settings

| Name | Default | Meaning |
|---|---|---|
| `mito_min_fraction` | 0.02 | Report mitochondrial variants found in at least this share of the reads. Below 0.05 they get the filter `low_fraction` |
| `deepvariant_jemalloc` | yes | A faster memory allocator for the first stage of DeepVariant. The calls are the same. `no` switches it off |
| `mito_caller` | pileup | `pileup` is our own caller. `mutect2` uses GATK instead, to compare |

## Is the library good enough?

The quality report has a table "What is unusual about the library". It says "nothing unusual" or names what to look at:

| Sign | Limit | What it can mean |
|---|---|---|
| Mean depth | under 15 | Variants on one of two copies are missed |
| Reads that align | under 90 % | DNA of bacteria or of another species |
| Reads lost where A and T are frequent (`at_dropout`) | 5 or more | More insertions and deletions are missed. HG007 with 8.6 missed 2.0 % of them, HG005 with 1.9 missed 0.7 % |
| Reads lost where G and C are frequent (`gc_dropout`) | 3 or more | Variants there may be missed; not measured |
| Reads joined from two places | 2 % or more | False translocations and small inversions. One dog with 3.7 % had thousands |
| Translocations that pass with 5 reads or fewer | 500 or more | Nearly all of them are false. Use only those with many reads: the field `SU` |

The limits come from 27 libraries ([how they were chosen](../../docs/VALIDATION.md#dna-small-variants)). A warning does not prove that calls are wrong.

## How it works

```mermaid
flowchart LR
    F[FASTQ] --> A
    B[BAM / CRAM] -->|other reference| A["trim (only FASTQ), align,<br/>mark duplicates, sort"]
    B -->|same reference| R[keep alignment]
    A --> C[CRAM]
    R --> C
    C --> D[DeepVariant]
    C --> M[mitochondria:<br/>two alignments, one caller]
    C -->|only pairs| S[dysgu]
    C --> Q[riker, copy numbers]
    D --> V[VCF for<br/>just-dna-lite]
    M --> V
    S --> SV[structural variants]
    Q --> P[quality report]
```

### Reusing an alignment

A BAM or CRAM file is reused only if its header shows that every sequence of our reference is there with the same
MD5 checksum, mitochondria included. Extra decoy sequences are harmless. Any other extra sequence, such as an ALT contig,
may hold reads that belong on our reference, so such a file is aligned again. So is a file without checksums in its
header, because nothing proves what it was aligned to. `init --realign` aligns everything again.

A reused alignment is not changed. Only what is missing is added: duplicate marks, sort order, index, read group.

### Single reads

A sample may have single reads: rows with only `reads1`, or a BAM or CRAM file with unpaired reads. If it is really a paired run that an archive
merged into one file, [try to restore the pairs](../../docs/restoring-pairs.md) first. What is different for single reads:

- **No structural variants.** They are found from the distance of the two reads of a pair. The quality report says "not called" for the sample, and there is no
  file `SAMPLE.sv.vcf.gz`.
- **Too many duplicates.** Two single reads count as copies if they start at the same base of the same strand. Different molecules do that by chance, and
  more often at high depth. For evenly spread reads of 100 bases that is about 8 % of the reads at 32x and 21 % at 100x. They are not used for
  small variants. In mitochondria this would remove nearly all reads, so duplicates are not marked there. Real copies are then counted too.
- **Small variants** come from the same DeepVariant model. Its documentation does not mention single-end reads. The model for whole genomes was given the
  insert size of each read as one of its inputs. In the source code of version 1.10, single reads are accepted and this input is 0 for them. So the model
  works with a value it hardly knows. [What we measured](#what-is-tested).
- **Repeats.** A read alone finds its place in a repeat less often than a pair.
- **Mitochondria.** From pairs we leave out those with one read on a chromosome, because they come mostly from nuclear copies of mitochondrial DNA. Single reads do
  not show this, so more false variants with a small share are possible.

One sample cannot have both paired and single reads; give them as two samples. If one BAM file holds both kinds, structural variants are called from its pairs,
and the report shows the share of reads in pairs.

### Mitochondria

Mitochondrial DNA is a circle, but a reference file is a line. Reads across the cut align badly, and variants there get
lost. So the mitochondrial reads are aligned twice: to the normal sequence, and to a copy rotated by half its length.
Every position is called from the copy where it lies far from the cut. The borders depend only on the length, so this works
for any species.

Our caller, [mito_pileup.py](../../modules/scripts/mito_pileup.py), then counts the reads of each allele and measures the error rate of the sample for each
kind of base change. It is short and new. We found no ready tool without Java that handles substitutions, deletions, a circular genome
and any species. The final VCF has:

- `AF`, the share of molecules with the variant, and `AD`, the read counts;
- one allele (`1`) if the variant is in at least half of the molecules, otherwise `0/1`. just-dna-lite compares
  mitochondrial variants by a single allele, so a minor variant is not reported as the sample's sequence;
- a filter where a call should not be trusted: `low_fraction` (below 5 %), `weak_evidence`, `strand_bias`,
  `possible_numt` (could come from nuclear copies of mitochondrial DNA), `homopolymer`, and `unreliable_site`
  (six positions of the human sequence).

Below 5 % short reads are not reliable, whatever the caller: a
[2026 preprint](https://doi.org/10.64898/2026.10.05.26364752) with a similar method found false calls up to 4.7 %.

Ensembl's dog and cat files contain no mitochondrial sequence. The profiles add it from RefSeq (NC_002008.4, NC_001700.1).
The cat sequence itself [seems to contain about 40 errors](https://pmc.ncbi.nlm.nih.gov/articles/PMC10655372/), so every cat will show variants there.

### X and Y

With one X and one Y, DeepVariant calls both with one copy, except in the regions they share (PAR), and the final VCF shows
one allele there. This works for human, dog and cat. The border of the cat was measured in one male, as no source
gives it, so it can be wrong by about 1,000 bases. From 6.8 Mb to the border male cats have more than two copies: do not trust calls there.

In a male dog, reads of two slightly different copies of Y lie on one place of the reference. So `y_copies` is about 2, which is no
extra chromosome, and variants on Y are not usable. The sex is found correctly.

### Space for small variants

DeepVariant reads a copy of the reads as BAM, because it is faster than from CRAM. The copy lies in the temporary folder and holds only the part of the genome that is being
called, about a tenth. For chromosome 20 of a human sample at 34x it was 1.1 GB, so expect 5 to 7 GB for a part.

### Sites without a call

Where DeepVariant sees a possible variant but cannot decide, the final VCF has a line with the genotype `./.` (`.` where there is one copy, as on X and Y of a man) and the filter `NoCall`. Take it as "not known": neither as a variant nor as
"the same as the reference". Of such single bases 11 to 23 % are true variants ([measured on six people](../../docs/VALIDATION.md#dna-places-where-deepvariant-could-not-decide)).
The report counts these sites in the column "Sites without a call". Count variants with `FILTER` = `PASS` only. Files made before January 2027 lack these lines; there the sites are in `deepvariant/SAMPLE.vcf.gz`.

## Tools and why

| Step | Tool | Reason |
|---|---|---|
| Trimming, read statistics | [fasterp](https://github.com/drbh/fasterp) | fastp in Rust, same options and report |
| Alignment | [bwa-mem3](https://github.com/fg-labs/bwa-mem3) | Successor of bwa-mem2, meant to give the same alignments faster |
| Duplicates | [dupblaster](https://github.com/fulcrumgenomics/dupblaster) | Works inside the stream. DeepVariant hardly needs it, but the other callers do |
| Sorting | [mako](https://github.com/fg-labs/mako) | Fast sorting in Rust |
| Small variants | [DeepVariant](https://github.com/google/deepvariant) | Best open caller in an [independent comparison](https://doi.org/10.1186/s13059-026-04048-4); Google's container with the memory allocator jemalloc added |
| Mitochondria | our own caller on [bcftools](https://github.com/samtools/bcftools) read counts | See above |
| Structural variants | [dysgu](https://github.com/kcleal/dysgu) | Among the best open callers for short reads that are still maintained |
| Quality | [riker](https://github.com/fulcrumgenomics/riker), [MultiQC](https://github.com/MultiQC/MultiQC) | All metrics in one pass; one report |
| CRAM and VCF files | samtools, bcftools | Older. Kept to read, write and convert files; the Rust versions are only weeks old |

Known limits: MultiQC does not show the duplicate rates of dupblaster yet (see `qc/SAMPLE.duplicate-metrics.tsv`). DeepVariant
has no model for dogs or cats; it is trained on humans.

## What is tested

[test/run.sh](test/run.sh) makes a tiny genome with X, Y and a circular mitochondrial sequence, runs the pipeline and compares with the truth. Accuracy on a real
sample is in [docs/VALIDATION.md](../../docs/VALIDATION.md).

- `first`: pairs on two lanes, and the same molecules as single reads. `inputs`: the same reads as BAM and CRAM files, aligned or not. In all eight samples all 176
  small variants were found, mitochondria included, none too many, and the numbers of X, Y and mitochondrial copies were right. The two large deletions were found
  from pairs; the samples of single reads have no file of structural variants, and the report says why. A sample with both kinds of reads is refused.
- `compare`: what single reads lose. The same molecules, 100 bases per read, 300 per fragment, depth 32, on a genome of 2.2 million bases. About 12 % of it are repeats that differ
  by up to 10 %:

  | Reads | Variants | In the truth | Missed | False | Recall | Precision |
  |---|---|---|---|---|---|---|
  | Pairs | Single bases | 3,902 | 0 | 0 | 1.0000 | 1.0000 |
  | Single | Single bases | 3,902 | 34 | 0 | 0.9913 | 1.0000 |
  | Pairs | Insertions and deletions | 490 | 0 | 0 | 1.0000 | 1.0000 |
  | Single | Insertions and deletions | 490 | 8 | 0 | 0.9837 | 1.0000 |

  Simulated reads are much easier than real ones, so expect more errors of both kinds on a real genome.

Not tested: single reads of a real sample, and how many false mitochondrial variants nuclear copies cause there; files that hold both pairs and single reads.
