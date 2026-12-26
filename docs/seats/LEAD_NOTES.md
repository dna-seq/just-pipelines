# Lead notes

As of 2026-12-26, 20:35 CET.

## Where things stand

- **Plan:** `docs/ROADMAP.md`. **Decisions:** `docs/DECISIONS.md`, D9 to D17 are of 25 December, D18 to D20 of 26 December. **Results:** `docs/VALIDATION.md`; its first table is also in
  the README and changes with every result (D14).
- **Seven pipelines on `main`:** `dna` (pairs and single reads), `rna`, `methylation`, `chromatin` (ATAC, DNase, ChIP, CUT&RUN, CUT&Tag, STARR), `nanopore`,
  `contacts` (Hi-C, Micro-C), `ends` (CAGE, RAMPAGE, PRO-cap, eCLIP). All have a result on real data except CUT&RUN and CUT&Tag.
- **The loop** (D7) is a scheduled prompt of this session, every two hours. It lives through a clear but not through a new session: look with `CronList` first, else
  start it again with `CronCreate`; the prompt text is in the last handoff under `.git/seats/handoffs/lead/delivered/`.
- **Subagents** run on Opus 5.6 (D13), each in a worktree of its own from a brief that begins with `.cache/briefs/RULES.md` (not in git; its kit path is old,
  the clone pins v0.8.19). I rebase the branch, run the tests, add the row to the joint table and push.
- **Duties given by the kit on 25 December:** ownership questions, and a daily check that every plan item has an owner and a date (done once, 25 December).

## Open, in this order

1. **Many genomes** (D18, D19; Anton: no go needed, no fight for the small gap to Google's entry). The seven UK genomes are done. Running or queued with the runner: the trio HG005 to HG007 (HG006 again, its node was
   too slow), PGA6 of Genom Austria, five dogs, three cats. If PGA6 is right: the other 22 Austrians, then more UK genomes. The trio has a truth set: write its accuracy into `docs/VALIDATION.md`.
1b. **X and Y of dog and cat** (RM8): the dog's border holds, the cat's was measured in one male and is new (`3e9ec81`). Runner's R25 tests it. Y of male dogs is not usable with this reference.
2. **KronGenome** (Anton, 26 December: work for its tracks, add tracks as pipelines are validated, redo weak ones, read how it checks quality). Its 21 benchmark
   experiments are all handed over, in `#kron-fm > tracks from raw reads`. Next in its list of
   5,388 experiments (`human-experiments-in-priority-order.tsv` in its scratch folder `for-just-pipelines`, not in git): 100 with an ENCODE audit error, then 508 eCLIP.
   It still owes: where its quality checks are, whether our tracks are enough for the fair test with two heads, a list of 91 stranded RNA-seq experiments.
2b. **One file for KronGenome's builder, to be handed over on 27 December at 08:53 CET** (Anton, 26 December: all wrong tracks and all new tracks in one file, in 12 hours, as the builder is out of quota). It is
   `.cache/kron-handoff/tracks-for-krongenome.md` in the main clone, made by `make.py` there from `text.md`, the run folders and `docs/RUN_LOG.md`. Before sending: take in what finished overnight (RAMPAGE, DNase-seq; give each a
   verdict in `V` or `JUDGED`), build it again, read it, then `hand.sh --as lead FILE kron-fm/dna-builder --into` the clone of kron-fm. A one-time timer of this session does it; if the session is gone, do it by hand.
   New in it: nine of the builder's DNase-seq files are from ENCODE's processing of 2017 and hold about 1 % of the reads; ENCODE's files of 2020 are good.
3. **Fragment length of single ChIP reads** landed (`96c3f68`); H3K36me3 in testis is weak all the same. **Old CAGE tracks of ENCODE hold almost no reads** (six of nine libraries looked at); KronGenome's
   builder was asked which of its stores use them.
4. **Short reads landed** (`d9446d6`): under 40 bases a lower limit for bwa-mem3, adapter columns, old quality scale. The runner has ten weak experiments for it and reports the first linker DNase-seq before the
   rest. Decided: only reads under 30 bases are worth repeating; the threshold of peaks stays, so shallow samples such as FOXP2 get almost none; old run folders of `dna` and `chromatin` align again
   after `init`. CAGE and RAMPAGE linkers are landed (`33da3a7`), runs R24.
4b. **Speed test of bwa-mem4 and minibwa**, for the record only (D20): jobs `jp-aligner-speed6248` and `jp-aligner-speed8360` wait for cores. The subagent is stopped (it kept the session from a
   reset), so read the logs in `.cache/validation/aligners/logs` and `scripts/speed.sbatch` there and write the table yourself. Then one table in `#just-pipelines > genomics` (Anton was promised it), and delete the big index folders `idx4` and `idxm` there.
4a. **CAGE is done**: 61 experiments, in `docs/VALIDATION.md`, KronGenome's builder told. Now 155 RAMPAGE and 40 weak DNase-seq (runner). One of 34 read 1 files of paired eCLIP still holds a sample barcode (ENCFF603RJN), the
   others were not surveyed. Reads of 20 bases with an unreadable base in the middle do not align (ENCSR000EJR, 10 % lost): find a way only if a second experiment has it.
4c. **`fetch` warns** when an old sheet lacks a linker (`c80f101`).
5. **Decisions left by the controls work**, none urgent: duplicates of pooled controls are looked for over all lanes, ENCODE does it per control; deep pools are not cut down;
   24 inputs with 1.6 billion reads shared by 304 samples, not known to fit; `init` could refuse `both-N` on single reads.
6. **Worktrees:** `.worktrees/loop` is an old branch of mine, not looked at since 25 December. The big test folders below `.cache/validation/` (`short-reads` 28 GB, `cage-fetch` 11 GB) can go when nobody needs their runs.
7. **Only the image `tools` is published** (25 December); six are left, see RM13. Without `containers/deepvariant.sif` `dna` and `nanopore` cannot run. Anton agreed (D9); the seats may not start `image.yml`.
   Asked on 27 December to start it on GitHub: Actions, "image", Run workflow, `all`.
8. **just-dna-lite** has the trio and reports what its app does with it. Ukrainian trial files come about 27 December: `scripts/restore_pairs.py` on one person, and EG600036 as
   pairs and as single reads.
9. **oxo-flow issues 1717 to 1721** (D10): read the answers. New, to be reported: a deleted temporary file is planned before damage is noticed; a damaged result over 64 MiB is
   kept (small workflows in `.cache/briefs/robust-report.md`).
10. **Asked of Anton, open:** which chat should be public, and for whom.
11. **Not started:** Clair3 v2 for the insertions and deletions of `nanopore` (0.93); CUT&RUN and CUT&Tag on real data; the pattern of single
    molecules of methylation (entropy-age; the file that describes a result is done, they were asked if a field is missing); typer and polars in old scripts.

## Things that cost time

- `git merge --ff-only` is refused when the runner pushed in between. Check that `main` equals `origin/main` and holds the change before telling anyone a commit (a wrong one was named on 26 December).
- A fix goes through the simulated test before it lands: it caught a wrong first fix of TPM.
- The names of the group's large graphics cards never go into this public repository or a public channel (Anton, 26 December). Our jobs never go there.

- Submit a test from a worktree of its own (`.worktrees/test-NAME`, detached), so that the files under it do not change while it waits. New worktrees need links to `containers/*.sif`, `uv sync` and `scripts/get-oxo-flow.sh`.
- A new address of a file in a genome profile makes `init` refuse every reference that is built already.
- A cause is recorded only after it was reproduced in a tiny workflow (the "changed limit" was wrong; it was the path of the image).
- In any channel Anton reads, name an item in words, never by its code alone.
- `gh issue create` passes the forge gate only with the file's whole path written out, and no absolute paths or `/api/...` in the text.
- Compute nodes have no libraries for a browser: the page runs in a job, the browser on the login node through `ssh -L` (`.cache/ui-demo/`).
- After a rebase with conflicts in the two table files, keep both sides (`both.py` in the scratchpad did it) and check that sections were not dropped.
- Reports to Anton: the result first, about eight lines.
