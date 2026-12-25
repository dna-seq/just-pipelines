# dna: whole genomes from short reads

FASTQ, BAM or CRAM in. Out comes a VCF for [just-dna-lite](https://github.com/dna-seq/just-dna-lite), with nuclear and mitochondrial
variants.

| File | Content |
|---|---|
| `results/SAMPLE.vcf.gz` | Small variants, nuclear and mitochondrial. **This is the file for just-dna-lite** |
| `results/SAMPLE.sv.vcf.gz` | Structural variants |
| `results/quality_report.html` | Quality report over all samples |
| `deepvariant/SAMPLE.g.vcf.gz` | gVCF, for joint calling later |
| `aligned/SAMPLE.cram` | Alignments, with duplicates marked |
| `qc/SAMPLE.copies.json` | Mitochondrial copies per cell, number of X and Y chromosomes |

## Settings

| Name | Default | Meaning |
|---|---|---|
| `mito_min_fraction` | 0.02 | Report mitochondrial variants found in at least this share of the reads. Below 0.05 they get the filter `low_fraction` |
| `mito_caller` | pileup | `pileup` is our own caller. `mutect2` uses GATK instead, to compare |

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
    C --> S[dysgu]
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
one allele there. This works for human. For dog and cat it is switched off until the PAR border on their assemblies is
taken from a source and checked, so males get two-copy calls on X.

### Sites without a call

Where DeepVariant sees a possible variant but cannot decide (genotype `./.`, filter `NoCall`), the final VCF has no line. The report
counts these sites in the column "Sites without a call". Most are errors of the reads, but true variants can be among them. They are all in `deepvariant/SAMPLE.vcf.gz`.

## Tools and why

| Step | Tool | Reason |
|---|---|---|
| Trimming, read statistics | [fasterp](https://github.com/drbh/fasterp) | fastp in Rust, same options and report |
| Alignment | [bwa-mem3](https://github.com/fg-labs/bwa-mem3) | Successor of bwa-mem2, meant to give the same alignments faster |
| Duplicates | [dupblaster](https://github.com/fulcrumgenomics/dupblaster) | Works inside the stream. DeepVariant hardly needs it, but the other callers do |
| Sorting | [mako](https://github.com/fg-labs/mako) | Fast sorting in Rust |
| Small variants | [DeepVariant](https://github.com/google/deepvariant) | Best open caller in an [independent comparison](https://doi.org/10.1186/s13059-026-04048-4); official container |
| Mitochondria | our own caller on [bcftools](https://github.com/samtools/bcftools) read counts | See above |
| Structural variants | [dysgu](https://github.com/kcleal/dysgu) | Among the best open callers for short reads that are still maintained |
| Quality | [riker](https://github.com/fulcrumgenomics/riker), [MultiQC](https://github.com/MultiQC/MultiQC) | All metrics in one pass; one report |
| CRAM and VCF files | samtools, bcftools | Older. Kept to read, write and convert files; the Rust versions are only weeks old |

Known limits: MultiQC does not show the duplicate rates of dupblaster yet (see `qc/SAMPLE.duplicate-metrics.tsv`). DeepVariant
has no model for dogs or cats; it is trained on humans.
