# Lead notes

As of 2026-12-26, 02:25 CET.

## Where things stand

- **Plan:** `docs/ROADMAP.md`. **Decisions:** `docs/DECISIONS.md`, D9 to D17 are of 25 December. **Results:** `docs/VALIDATION.md`; its first table is also in
  the README and changes with every result (D14).
- **Seven pipelines on `main`:** `dna` (pairs and single reads), `rna`, `methylation`, `chromatin` (ATAC, DNase, ChIP, CUT&RUN, CUT&Tag, STARR), `nanopore`,
  `contacts` (Hi-C, Micro-C), `ends` (CAGE, RAMPAGE, PRO-cap, eCLIP). All have a result on real data except ChIP-seq, CUT&RUN, CUT&Tag, CAGE and RAMPAGE.
- **The loop** (D7) is a scheduled prompt of this session, every two hours (started again 02:20 on 26 December). It ends with the session: a new holder
  starts it again with `CronCreate`; the prompt text is in the last handoff under `.git/seats/handoffs/lead/delivered/`.
- **Subagents** run on Opus 5.6 (D13), each in a worktree of its own from a brief that begins with `.cache/briefs/RULES.md` (not in git; its kit path is old,
  the kit is now under `seats/0.8.8`). I rebase the branch, run the tests, add the row to the joint table and push.
- **Duties given by the kit on 25 December:** ownership questions, and a daily check that every plan item has an owner and a date (done once, 25 December).

## Open, in this order

0. **Anton's order of 2026-12-26, 02:30 CET, in `#just-pipelines > genomics`:** "figure out optimization and then schedule many parallel jobs on moving
   public human and species genomes to proper references", and "Do not ask my word, on cluster you don't need it, just do". So: finish the speed work
   (point 2) and take what is faster with the same accuracy; then, with the runner, queue the public genomes in parallel: the ten UK genomes, the Austrian
   ones, dogs, cats, on our references. The runner posted what it has ready in the same topic (its message 655153542): read it first. No go is needed for
   cluster jobs. Also unread in detail: the builder's second test (its message 655148896): smoothing closes only a small part of the gap to ENCODE's track.

1. **Why `dna` is behind Google's entry of 2020 on the same reads** (fifth of six; F1 0.9964 and 0.9957). Ruled out so far by the runner: the decoys, the small
   model, and probably the alignment. Running: Google's own alignment through our DeepVariant 1.10; without trimming; without marking duplicates; without
   re-alignment. Write the cause into `docs/VALIDATION.md` when it is found.
2. **Speed of DeepVariant** (Anton asked for a table): the subagent ended with the old session and wrote no report. Its measurements are in
   `.cache/validation/faster-dv/` (`bench-test.log`, `bench2-compute.log`, `bench3-compute.log`; times with `summary.sh`), on chromosome 20 of HG003. Seen so
   far: bin size 20 and the fast mode give the same calls as the default; without re-alignment 6 more false insertions and deletions; the small model
   switched off or set wider loses accuracy. A fourth round waits in the queue (`jp-faster4-*`): DeepVariant reading a BAM copy of each part instead of the
   CRAM, the uncommitted change in `.worktrees/faster` (`modules/scripts/small_variants.sh`). When it ends, I write the table myself.
   Post one table with a recommendation in `#just-pipelines > runs`. The runner tests the fast mode on a whole genome with a small graphics card. Anton's idea, answered
   but not planned: our own small model (a small KronLSTM) that settles more places before any picture is drawn.
3. **The images are NOT published.** Anton agreed (D9) and ran the rule refresh; the seats' permission check still refuses `gh workflow run image.yml`. The
   tooling seat knows and was asked for a rule. Anton can start it on GitHub: Actions, "image", Run workflow, `all`. Six images; `dorado` cannot be built.
4. **KronGenome's builder** (Anton, 26 December: work for its tracks too; align again what it needs, add tracks as pipelines are validated, redo its weak
   tracks, read how it checks track quality; asked of it in `#kron-fm > tracks from raw reads`, its list of 5,388 experiments by priority came, not in git: `human-experiments-in-priority-order.tsv` in its scratch folder `for-just-pipelines`; the 21 benchmark ones are the
   runner's R20; a subagent builds `fetch` for ENCODE accessions in `.worktrees/encode-fetch`, report to `.cache/briefs/encode-fetch-report.md`; its quality
   checks still unnamed)**:** has the SEQC RNA tracks, the ATAC-seq tracks and the smoothed ATAC-seq tracks. Its first test did not show our track to be
   better than ENCODE's (Spearman 0.577 against 0.702); it repeats it with the smoothed track. It owes a list of 91 stranded RNA-seq experiments; take one.
   It was told: ENCSR114HGS is uncapped RNA, and ENCODE's eCLIP files are coverage of read 2, not crosslinks. Its maintainer replaces tracks in one go.
5. **Runs of the runner:** ten more UK genomes (the last about Sunday), then dogs and cats; the Mendelian check for families.
6. **just-dna-lite** has the trio and reports what its app does with it. Ukrainian trial files come about 27 December: `scripts/restore_pairs.py` on one
   person, and EG600036 as pairs and as single reads.
7. **oxo-flow issues 1717 to 1721** (D10): read the answers; offer a pull request where a fix is small.
8. **Asked of Anton, open:** which chat should be public, and for whom. Offered, not asked for: a chart of our accuracy beside the other pipelines.
9. **Not started:** Clair3 v2 for the insertions and deletions of `nanopore` (0.93); a ChIP-seq sample with good controls; real CAGE; the small file that
   describes a methylation result and the pattern of single molecules (entropy-age); typer and polars in old scripts.

## Things that cost time

- The names of the group's large graphics cards never go into this public repository or a public channel (Anton, 26 December). Our jobs never go there.

- A cause is recorded only after it was reproduced in a tiny workflow (the "changed limit" was wrong; it was the path of the image).
- In any channel Anton reads, name an item in words, never by its code alone.
- `gh issue create` passes the forge gate only with the file's whole path written out, and no absolute paths or `/api/...` in the text.
- Compute nodes have no libraries for a browser: the page runs in a job, the browser on the login node through `ssh -L` (`.cache/ui-demo/`).
- After a rebase with conflicts in the two table files, keep both sides (`both.py` in the scratchpad did it) and check that sections were not dropped.
- Reports to Anton: the result first, about eight lines.
