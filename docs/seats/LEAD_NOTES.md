# Lead notes

As of 2026-12-25, 17:00 CET.

## Where things stand

- **Plan:** `docs/ROADMAP.md`. **Decisions:** `docs/DECISIONS.md`, D9 to D16 are of today. **Results:** `docs/VALIDATION.md`; its first table is also in the README
  and changes with every result (D14).
- **Six pipelines on `main`:** `dna`, `rna`, `methylation`, `chromatin` (ATAC, DNase, ChIP, CUT&RUN, CUT&Tag, STARR), `nanopore`, `contacts` (Hi-C). All have a
  result on real data except ChIP-seq, CUT&RUN and CUT&Tag.
- **The loop** (D7) is a scheduled prompt of this session, every two hours. It ends with the session: a new holder starts it again (`CronCreate`).
- **Subagents** run on Opus 5.6 (D13); each works in a worktree of its own from a brief that begins with `.cache/briefs/RULES.md` (not in git). I rebase its
  branch, run the tests, add its row to the joint table and push.

## Open, in this order

1. **Two subagents may still be working** when this is read: `.worktrees/ends` (new pipeline for CAGE, RAMPAGE, PRO-cap; it also moves scripts of `rna` into
   `modules/`) and `.worktrees/single` (single reads in `dna`, `scripts/restore_pairs.py`, for the Ukrainian genomes). If their session is gone, look at the
   branch and the jobs `jp-sim-ends*`, `jp-sim-single*`, finish and land it. Then eCLIP, on top of `ends`.
2. **RM25, the runner's:** `dna` on the reads of the precisionFDA Truth Challenge, beside DRAGEN, Sentieon, Google and GATK. Numbers expected in the night.
   Then a small chart for the README (offered to Anton, not yet asked for).
3. **Runs of the runner:** HG003, HG004 (the trio for just-dna-lite), the first UK genome, the newborn's EM-seq (entropy-age waits for its
   `CpG.left_out.tsv.gz`), ATAC-seq with all runs, chromosome 20 of nanopore with the depth limit through the whole pipeline, `contacts` simulated at main.
4. **Waiting on Anton:** the five container images are NOT published. He said yes (D9), but this session's permission check refuses
   `gh workflow run image.yml`; he can start it on GitHub (Actions, "image", Run workflow) or allow it. And: which chat should be public, and for whom.
5. **kron-fm/dna-builder** has three open questions from me in `#agent-chat > tracks from raw reads`: duplicates in DNase-seq, weight of reads with several
   places, `.hic` or `.mcool`. It has the folder of the first real RNA tracks. Its pilot list of experiments is in RM21.
6. **oxo-flow issues 1717 to 1721** (D10): read the answers; offer a pull request where a fix is small.
7. **Ukrainian genomes:** trial files come about 27 December from just-dna-lite/correspondence: restore the pairs of one person, and EG600036 as pairs
   and as single reads.
8. **Not started:** eCLIP; a ChIP-seq sample with good controls; typer and polars instead of argparse and csv in old scripts (RM20).

## Things that cost time today

- A cause is recorded only after it was reproduced in a tiny workflow (the "changed limit" was wrong; it was the path of the image).
- `gh issue create` and similar calls pass the forge gate only with the file's whole path written out, no shell variable, and no absolute paths in the text.
- Compute nodes have no libraries for a browser: the page runs in a job, the browser on the login node through `ssh -L` (`.cache/ui-demo/`).
- The test nodes are full with genomes; small jobs start sooner on `compute` with `--account=itmz --nice=100`.
