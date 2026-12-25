# Validation: how reliable are the results?

Each pipeline is measured in two ways. **Simulated data** show that the parts fit together, because we made the data and know the truth.
**Real data** with a trusted result show how accurate the pipeline is. Only the second says something about real samples.

A number goes in here only with the sample, the commit of the pipeline and the way to repeat it. Bad results go in too.

| Pipeline | Simulated data | Real data |
|---|---|---|
| `dna` | passed | not measured yet; HG002 comes first |
| `rna` | passed | not measured yet; samples chosen |
| `methylation` | passed | not measured yet; samples chosen |
| `chromatin` | passed | not measured yet; sample for ATAC-seq chosen, ChIP-seq still open |
| `nanopore` | passed | not measured yet |

## `dna`: small variants

**Truth:** Genome in a Bottle, version 4.2.1, on GRCh38, chromosomes 1 to 22. Its trusted regions leave out the hardest parts of the genome, and
X, Y and mitochondria. So the numbers are better than those over the whole genome.

**Samples:** HG002 first, then its parents HG003 and HG004, then the second trio, HG005 to HG007. DeepVariant was trained on several of these
people. Its chromosome 20 was kept out of the training, so we report that chromosome on its own as well.

**Comparison:** [scripts/validate_variants.py](../scripts/validate_variants.py) runs hap.py with vcfeval:

```bash
scripts/validate_variants.py results/HG002.vcf.gz TRUTH.vcf.gz TRUTH.bed references/human/ref.fa OUT
scripts/validate_variants.py ... OUT20 --only 20   # one chromosome
```

- **Recall:** the share of the true variants that were found.
- **Precision:** the share of the reported variants that are true.
- **F1:** both in one number.

**Results of our pipeline:** none yet.

**For comparison:** calls that Google published for HG002, made with DeepVariant 1.0 from about 30x of NovaSeq reads. We only compared them, to test the
script (2026-12-25, chromosomes 1 to 22, 16 minutes on 16 cores).

| Variants | In the truth | Missed | False | Recall | Precision | F1 |
|---|---|---|---|---|---|---|
| Single bases | 3,365,127 | 20,926 | 4,998 | 0.9938 | 0.9985 | 0.9961 |
| Insertions and deletions | 525,469 | 4,085 | 1,688 | 0.9922 | 0.9969 | 0.9946 |

Our reads of HG002 are deeper and longer (about 58x, 2 x 250 bases), so a better result of our pipeline would not only be due to the pipeline.

## `dna`: dogs and cats

There is no truth set. The cat FcatDNA1 (ERR14064517) has published calls on the same reference. How far both agree is not accuracy, but
large differences would show a fault.

## `methylation`

| Sample | Reads | Compare with | Note |
|---|---|---|---|
| Human fibroblasts, EM-seq, GSE253985 | SRR27696463 | counts per CpG made with Bismark 3.6.0 | those counts did not mask the biased read ends, so about 1.3 % of them are wrong |
| Mouse cortex, RRBS, GSM3426754 | SRR8032927, SRR8032928 | the authors' counts | on GRCm38, our mouse is GRCm39; unclear if the counts hold one run or both |

We compare the level at CpGs with at least 10 reads in both. The other counts are no truth either: agreement shows that two methods see the same.

## `rna`, `chromatin`, `nanopore`

- `rna`: a sample with known amounts of added RNA (ERCC) or with qPCR values is to be chosen.
- `chromatin`: samples from ENCODE with reads and accepted peaks are to be chosen.
- `nanopore`: HG002 against the same truth as above, and against the truth set for structural variants.

## `rna`: samples chosen

Four samples of the public project SEQC (GSE47774): two reference RNAs, **A** and **B**, and two mixtures of them. **C** is three parts A and one part B,
**D** is one part A and three parts B. This gives a truth without another program:

- Each gene in C and D must lie between A and B, at the place that the mixture predicts, after a correction for the different amounts of mRNA in A and B.
- The differences between A and B are compared with the TaqMan PCR measurements of the older project MAQC.

## `chromatin`: ATAC-seq sample chosen

Two replicates of the cell line GM12878 from [ENCODE](https://www.encodeproject.org/experiments/ENCSR637XSC/). We compare our peaks with the peaks that ENCODE
published for GRCh38. That shows agreement with another pipeline, not truth: ENCODE used all twelve runs, we use two. The cells carry the virus EBV,
so the run also shows on real data that nothing of it gets into the results.
