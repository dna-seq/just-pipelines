# Lead notes

As of 2026-12-30, 09:10 CET.

## Where things stand

- **Plan:** `docs/ROADMAP.md`. **Decisions:** `docs/DECISIONS.md`, D9 to D17 are of 25 December, D18 to D20 of 26 December. **Results:** `docs/VALIDATION.md`; its first table is also in
  the README and changes with every result (D14).
- **Seven pipelines on `main`:** `dna` (pairs and single reads), `rna`, `methylation`, `chromatin` (ATAC, DNase, ChIP, CUT&RUN, CUT&Tag, STARR), `nanopore`,
  `contacts` (Hi-C, Micro-C), `ends` (CAGE, RAMPAGE, PRO-cap, eCLIP). All have a result on real data except CUT&RUN and CUT&Tag.
- **The loop** (D7) is a scheduled prompt of this session, every two hours. It lives through a clear but not through a new session: look with `CronList` first, else
  start it again with `CronCreate`; the prompt text is in the last handoff under `.git/seats/handoffs/lead/delivered/`.
- **Subagents** run on Opus 5.6 (D13), each in a worktree of its own from a brief that begins with `.cache/briefs/RULES.md` (not in git; its kit path is old,
  the clone pins v0.8.24). I rebase the branch, run the tests, add the row to the joint table and push.
- **Duties given by the kit on 25 December:** ownership questions, and a daily check that every plan item has an owner and a date (done once, 25 December).

## Open, in this order

1. **Many genomes** (D18, D19; Anton: no go needed, no fight for the small gap to Google's entry). Done and on the validation page: seven UK genomes, two families with truth sets (HG002 to HG007), PGA6 of Genom Austria,
   five dogs, three cats. The other 22 Austrians are in the queue since 30 December (`docs/RUNS.md` R27), then more UK genomes. Name them by the site's number (PGA1 to PGA23):
   the number inside 15 of the files is another one, and by sex only the site's fits all 23 (measured by just-dna-lite).
1b. **X of the male cat is done:** one allele after the border, and three more males show the same border (VALIDATION.md).
2. **KronGenome** (Anton, 26 December: work for its tracks, add tracks as pipelines are validated, redo weak ones, read how it checks quality). Its 21 benchmark
   experiments are all handed over, in `#kron-fm > tracks from raw reads`. Next in its list of
   5,388 experiments (`human-experiments-in-priority-order.tsv` in its scratch folder `for-just-pipelines`, not in git): 100 with an ENCODE audit error, then 508 eCLIP.
   Its four answers came on 27 December: it trains on all stores named; our ATAC-seq and ENCSR701YIC are enough for the fair test; the list of 91 RNA-seq experiments is withdrawn, our check of strands replaces it.
2b. **The file for KronGenome's builder** is `.cache/kron-handoff/tracks-for-krongenome.md` in the main clone (Anton linked it), with a `.tsv` of all track files beside it. Rebuild both as runs finish:
   `make.py RUN_LOG OUT`, then `table.py`; verdicts by rule (`rules.py`) and by hand (`V`), passages in `text.md`. Tell the builder when a verdict changes and when the weak DNase-seq are complete.
   Since 29 December `table.py` also writes the columns `action` and `new_name` and `corrections-for-krongenome.tsv` (`RENAME`, `MASK` and `OTHERS` at its top), and `parts.py` writes `parts-of-cells-for-krongenome.tsv` (54 experiments with RNA of a part of the cell).
   Folders that end in `-no-filter` are trials and are left out. **Next:** when the runner has checked all RNA-seq again with `51d3937`, rebuild with `make.py` and `table.py`: replicate 2 of ENCSR000AEV, ENCSR000AFA and ENCSR000AFG becomes `mask`.
   **To test next:** `.cache/validation/prostate-testis/yard2.py` tells whether foreign tissue came in as a copy of another library or before the library was made. Done for the stomach in the brain and skin samples (`stomach2.py`: came in as RNA). The fat ENCSR686JJB is open: its stomach library has to be found first.
   Before `table.py`, submit `small-rna/job.sbatch` in the same folder: it counts the reads on small RNA genes for libraries not counted yet (columns `reads_outside_small_rna_genes` and `..._and_copies`; KronGenome scales RNA-seq by them).
2c. **Automatic verdicts** (Anton asked on 27 December): `scripts/check_run.py` for `ends`, `rna` and `chromatin`; the runner runs it after each experiment of the shared list. Added on 27 December: few molecules in PRO-cap,
   the other sex than ENCODE's donor, two unlike libraries in one replicate, RNA-seq that is mostly DNA, replicates of eCLIP by strong sites. Limits were set on the runs they judge, so new batches are the test: read where the runner
   decides differently. `make.py` of the handover file takes its verdicts for new runs; `V` (by hand) and `rules.py` come before it. Not covered: ENCODE's own peaks, mixtures in `chromatin`.
   Added on 29 December: genes of the named organ or kind of cell are missing (`cell_markers.tsv`), RNA-seq levels among the protein-coding genes only, a note when small RNA genes have a quarter of the reads. Smooth muscle, bone, cartilage and nerve cells are not covered.
   ENCSR897KTO (lung cells, RNA-seq) is the first test: we expect fibroblasts. **Decided:** the filter for low base quality in `rna` stays at 40 %.
2f. **Paired eCLIP is made again** (linkers cut since `f036c25`). The runner compares HNRNPK (ENCSR268ETU) with the cut (job 7055425) and without the filter for low quality (7055103). **My decision then:** raise `max_low_quality` for eCLIP,
   as for RAMPAGE, or not. All paired eCLIP waits for it. Afterwards: a table of places won back in `VALIDATION.md`, take passage 9 out of `text.md`, tell KronGenome's builder.
2g. **PRO-cap of Lis's laboratory:** `fetch` does not set the barcode of 7 bases and the adapters yet; the sheet was made by hand for ENCSR261KBX and ENCSR604EBH. The brain RNA-seq ENCSR274JRR runs again with its larger library only.
2e. **KronGenome moves to our tracks** (Anton, 27 December: as fast as possible). Bins of 128 bases are no longer allowed, only 32 or 64. Its benchmark exists at both. Anton's decision open there: long training runs in stages, or wait for all kinds of tracks.
2d. **Pull request 3** (a tool that compares CAGE yields, by kron-fm/astra) is checked and agrees with our count; auto mode refused the merge, so it waits for Anton's word. It closes issue 2.
3. **Fragment length of single ChIP reads** landed (`96c3f68`); H3K36me3 in testis is weak all the same. **Old CAGE tracks of ENCODE hold almost no reads** (six of nine libraries looked at); KronGenome's
   builder was asked which of its stores use them.
4. **Short reads landed** (`d9446d6`): under 40 bases a lower limit for bwa-mem3, adapter columns, old quality scale. The runner has ten weak experiments for it and reports the first linker DNase-seq before the
   rest. Decided: only reads under 30 bases are worth repeating; the threshold of peaks stays, so shallow samples such as FOXP2 get almost none; old run folders of `dna` and `chromatin` align again
   after `init`. CAGE and RAMPAGE linkers are landed (`33da3a7`), runs R24.
4b. **Partition `test`: at most two short jobs of ours at a time, never arrays or `test,requeue`** (antonkulaga, 2026-12-30; `docs/RUNS.md`). Older scripts in `.cache` still name it: give `--partition` on the
   command line.
4a. **CAGE is done** (61 experiments). One of 34 read 1 files of paired eCLIP still holds a sample barcode (ENCFF603RJN), the others were not surveyed. Reads of 20 bases with an unreadable base in the middle do not align (ENCSR000EJR, 10 % lost): find a
   way only if a second experiment has it. Weak peaks in deep, weak DNase-seq: seven waiting experiments have two deep replicates and can show how many are real.
4c. **`fetch` warns** when an old sheet lacks a linker (`c80f101`).
5. **Decisions left by the controls work**, none urgent: duplicates of pooled controls are looked for over all lanes, ENCODE does it per control; deep pools are not cut down;
   24 inputs with 1.6 billion reads shared by 304 samples, not known to fit; `init` could refuse `both-N` on single reads.
6. **Worktrees:** `.worktrees/loop` is an old branch of mine, not looked at since 25 December. The big test folders below `.cache/validation/` (`short-reads` 28 GB, `cage-fetch` 11 GB) can go when nobody needs their runs.
7. **Seven images are published** at version 0.1.0 (27 December, started on Anton's word); `dorado` is not: research use only, basecalling not tested. **When a recipe changes, raise its version in every `pipeline.toml`**, else users keep the old image. A fresh copy without local images passed the whole test of `dna`; of the other pipelines only the images were started.
8. **just-dna-lite** has the trio and reports what its app does with it. The two Ukrainian trial files are here (`docs/RUNS.md` R26, after KronGenome), and the reads of 90 more UK genomes; the runner takes both after KronGenome.
8b. **The work goes on without us** (Anton, 27 December, 23:20: "even if you will be stopped we will get results"). `.cache/unattended/keeper.py` runs as the job `keeper` every two hours until 1 January, 23:30, each submitted
   in advance. It refills the workers, repeats downloads and weak DNase-seq (three times) and failed experiments (once), compares finished eCLIP, builds the handover list, and starts genomes, four at once, when under 40 worker hours are
   left: the two Ukrainian people (one also as single reads, one after `restore_pairs.py`), then UK genomes. Messages go to `outbox/`; the watcher `unattended` of this seat sends them, so it needs this session open, not working. Look at
   `logs/keeper.log`, `logs/sent.txt`, `state.json`, `refused/`. A file `STOP` there ends it; `submit.sh "DATE TIME"` submits more looks after changing the two end dates. What it reported has not been judged by anyone.
8c. **RNA-seq of other species** (28 December): 122 libraries, one a line in `.cache/other-species/list.tsv` (dog 1 to 49, cat 50 to 76, then eight benchmark species), each behind its index. The eight run from `.worktrees/run-species`; leave it at its commit.
   The keeper repeats a library but not an index. An index takes 2 to 3 hours with 16 cores: give it `--partition=requeue --time=08:00:00`, since `test` ends at 3 hours. Profiles of the 95 long-lived species are in `.cache/other-species/long-lived`,
   written by `just-pipelines profile`; nothing was built with them yet. The first two dogs were checked by hand (`VALIDATION.md`): good, but without a strand; KronGenome's builder knows. The first result of each other species still needs that look: strand, share of placed reads, junctions, genes of the tissue.
8d. **oxo-flow 0.39.0 since 1 January 2027**, with all our patches (1846, 1871, 1875, 1879, 1899); where point 9 says "in no release yet", that is over. Each checkout has its own `.tools/bin/oxo-flow`: older checkouts stay at 0.38.1, and that is fine, because a run folder is only
   ever run by its own checkout. Never run a folder or build into a reference with 0.38.1 once 0.39.0 worked on it; never rebuild or copy an image in `containers/`, or all steps that used it run again. New run checkouts: `scripts/get-oxo-flow.sh` there.
   Keeping reasons for decisions: our RFC is https://github.com/Traitome/oxo-flow/issues/1922, 14 days of comments from 1 January.
9. **oxo-flow** (D10): our first pull request is merged, https://github.com/Traitome/oxo-flow/pull/1846, in no release yet (newest 0.38.1). Work in `.cache/oxo-flow-src`, remote `fork`; commit there with the no-reply address of GitHub; build and test by
   `.cache/rust/ci.sbatch`. Eight of their tests fail on this cluster without our change too. Changed guide pages must be recorded with their `translate_docs.py record-direct`. Anton (28 December): where we can fix a fault, send a pull request and not only a report.
   **Merged on 2026-12-29, not in a release yet (after 0.38.1):** https://github.com/Traitome/oxo-flow/pull/1871, decimal numbers in conditions, and https://github.com/Traitome/oxo-flow/pull/1875, planning with many samples (2,000: 16 s to 4 s).
   Inputs with unusual endings still plan slowly (possible folders); the maintainer calls it future work.
   **Recomputing, tested with 0.38.1 (three samples):** changes of content, setting and command run only what they affect. Three faults to report: deleting one sample's intermediate file repeats that step for all samples; a damaged intermediate file is used without a warning
   unless `--verify-outputs` is given; an unchanged result still repeats the later steps. Asked Anton whether to try Dagster above oxo-flow for the list of experiments; wait for the answer.
   **Skipping later steps when a result is unchanged** (`[engine] content_aware_cutoff = true`, asked for by Anton): pull request 1879 is merged since 2026-12-29, 21:18 CET. The maintainer tested it, fixed two gaps himself (pull request 1881: `--verify-outputs`, interrupted steps) and finished the guide. Not in a release yet (the newest is 0.38.1) and without effect on cluster runs of oxo-flow (its issue 1876). **When it is released:** switch it on in our pipelines after a test, see ROADMAP RM22.
   **`json_value(file, field)` in conditions:** open as https://github.com/Traitome/oxo-flow/pull/1899 since 30 December, branch `feat/when-json-value` in `.cache/oxo-flow-merged`, on their main 3149d2d. Tests on that base: `.cache/rust/json/job2.log`, add the result to the pull request.
   Afterwards propose "recompute only if it improves". **Upload branches over SSH** (`git push git@github.com:antonkulaga/oxo-flow.git BRANCH`): the token of `gh` may not send workflow files, SSH may, so rebasing on their newest `main` is no problem.
   "Continue only if the metric improves" works today: a step compares with the best value so far and writes `keep 1` or `keep 0`, the later steps have that as condition.
   The runner's idea after that: tell oxo-flow how much time is left, so that it starts no step that cannot finish; ask the makers first. Also to try: `[types]` for sort order and genome build in one pipeline.
   **Then:** `plan_alias` (under a memory limit of Slurm a warning with
   the time is printed, so two outputs differ); "benign wait" is printed every 30 seconds; a deleted temporary file is planned before damage is noticed; a damaged result over 64 MiB is kept (`.cache/briefs/robust-report.md`).
   **Arms by a metric** (Anton asked on 28 December): work with `when`, tested with small workflows. Later steps of an arm need the condition too, and files of the other arm stay when the threshold changes. He was asked which decision he has in mind.
9b. **PRO-cap, two faults corrected on 28 December:** pairs without RNA (`fa77410`; tracks stay the same) and starts just before a variant (1 to 4 % more starts, tracks change). When the PRO-cap list is through, the runner counts the finished
   runs again from their alignments, so that the whole list has one version; `.cache/runs/recount.sbatch` did it for five samples. Then rebuild the handover list and tell KronGenome's builder. CAGE and RAMPAGE use the same rule and were not counted
   again. Still open: in A549 (ENCSR219IHS) many starts lie one base from ENCODE's, and one read in ten has a long foreign start.
9c. **KronGenome's table on 30 December:** 661 experiments, 3,844 tracks, all 380 RNA-seq libraries with the count of small RNA. The builder was told up to 640 experiments; tell the rest with the next batch, with the bacteria in replicate 1 of H4 and the
   cerebellum ENCSR407CCJ, which is of a man.
9d. **The organ rule of `check_run.py` is too weak for PRO-cap:** the levels in `organ_markers.tsv` are of RAMPAGE, and PRO-cap gives far less (SFTPB 25 in lung, 19,563 in RAMPAGE). So it said "use" for ENCSR964OON (a neck muscle that is lung) and ENCSR794VAJ (a nerve with a lung in one pair of files; made again by the
   runner without it). `.cache/validation/organs/organs.py` (job `jp-organs`) writes all organ genes and candidates for nerve into `organs.jsonl` for every PRO-cap, CAGE and RAMPAGE library. **Next:** levels for PRO-cap, genes of nerve, a named muscle without the genes of muscle (all skeletal muscles, not only the term
   "musculature of body"), then all PRO-cap runs again with the new rule, and tell KronGenome's builder what changes. They were asked whether they had already used the nerve.
10. **Asked of Anton, open:** which chat should be public, and for whom.
11. **Not started:** Clair3 v2 for the insertions and deletions of `nanopore` (0.93); CUT&RUN and CUT&Tag on real data; the pattern of single
    molecules of methylation (entropy-age; the file that describes a result is done, they were asked if a field is missing); typer and polars in old scripts.

## Things that cost time

- `git merge --ff-only` is refused when the runner pushed in between. Check that `main` equals `origin/main` and holds the change before telling anyone a commit (a wrong one was named on 26 December).
- In job scripts load `~/.bashrc` before `set -u`, or the script ends at once without a message (28 December; it would have stopped 122 runs). Slurm keeps the script as it was when submitted: after a fix, submit again.
- A new genome file is code too: run all tests, not only those of the changed files (28 December: 16 tests failed on `main` for a day, and the names for UCSC were wrong).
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
