# Restoring pairs from a merged file

Some archives merge the two files of a paired run into one and give the reads new names. The names then no longer say which reads belong
together. Often the order still does.

Pairs are worth restoring: structural variants need them, and a pair finds its place in the genome more often than a single read.

```bash
scripts/restore_pairs.py merged.fastq.gz --reference references/human/ref.fa --out reads/sample
```

This writes `reads/sample_1.fastq.gz` and `reads/sample_2.fastq.gz`, or nothing if no order holds. Without `--reference` it only
describes the file. It needs Apptainer, our image `tools`, and for the human genome the memory that bwa-mem3 takes for its index.

## What it does

1. **Reads the file once:** how many reads there are, and whether the name lines still end in `/1` and `/2`.
2. **Tries the layouts** that fit:

   | Layout | Order in the file |
   |---|---|
   | halves | all first mates, then all second mates |
   | interleaved | mate after mate |
   | blocks | halves again and again, for example one block per lane |

3. **Aligns 20,000 pairs** of each layout, taken evenly from the whole file. True mates lie on one chromosome, face each other, and are at most
   1000 bases long together. It prints the share of such pairs among those where both reads have a sure place.
4. **Writes the two files** if the share is 95 % or more (`--at-least`). The mates get the same new name. Memory stays small.

If nothing holds, it says how far behind the first reads their mates lie, if they lie at one distance. A wrong layout gives a share near 0, so there is
little room for a mistake. If no layout holds, use the file as single reads; [`dna`](../pipelines/dna) takes them.

## Limits

- Blocks of different lengths are found only by the marks `/1` and `/2`. Without them, all blocks must be equally long, and only the last may be shorter.
- If reads were removed from one of the two files before they were merged, the order is lost, and nothing is written.
- Which mate was the first is known only from the marks. For the variant callers this does not matter.
- The file is read three to five times. Expect an hour or more for a whole human genome; we have not measured it.
- Tested on simulated files only: each layout with and without marks, shuffled files, files with missing reads.
