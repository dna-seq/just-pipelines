# Lead notes

As of 2026-12-26, 13:00 CET.

## Where things stand

- **Plan:** `docs/ROADMAP.md`. **Decisions:** `docs/DECISIONS.md`, D9 to D17 are of 25 December. **Results:** `docs/VALIDATION.md`; its first table is also in
  the README and changes with every result (D14).
- **Seven pipelines on `main`:** `dna` (pairs and single reads), `rna`, `methylation`, `chromatin` (ATAC, DNase, ChIP, CUT&RUN, CUT&Tag, STARR), `nanopore`,
  `contacts` (Hi-C, Micro-C), `ends` (CAGE, RAMPAGE, PRO-cap, eCLIP). All have a result on real data except CUT&RUN, CUT&Tag, CAGE and RAMPAGE.
- **The loop** (D7) is a scheduled prompt of this session, every two hours (started again 02:20 on 26 December). It ends with the session: a new holder
  starts it again with `CronCreate`; the prompt text is in the last handoff under `.git/seats/handoffs/lead/delivered/`.
- **Subagents** run on Opus 5.6 (D13), each in a worktree of its own from a brief that begins with `.cache/briefs/RULES.md` (not in git; its kit path is old,
  the kit is now under `seats/0.8.14`). I rebase the branch, run the tests, add the row to the joint table and push.
- **Duties given by the kit on 25 December:** ownership questions, and a daily check that every plan item has an owner and a date (done once, 25 December).

## Open, in this order

1. **Many genomes** (D18, D19; Anton: no go needed, no fight for the small gap to Google's entry). The runner has seven UK genomes running and twelve more queued: the trio
   HG005 to HG007, PGA6 of Genom Austria, five dogs, three cats. If PGA6 is right: the other 22 Austrians, then more UK genomes. The trio has a truth set: write its accuracy
   into `docs/VALIDATION.md`.
2. **KronGenome** (Anton, 26 December: work for its tracks, add tracks as pipelines are validated, redo weak ones, read how it checks quality). its 21 benchmark
   experiments are in the hand-over in `#kron-fm > tracks from raw reads`. All 21 are handed over. Next in its list of
   5,388 experiments (`human-experiments-in-priority-order.tsv` in its scratch folder `for-just-pipelines`, not in git): 100 with an ENCODE audit error, then 508 eCLIP.
   It still owes: where its quality checks are, whether our tracks are enough for the fair test with two heads, a list of 91 stranded RNA-seq experiments.
3. **NSC of ChIP-seq in `chromatin` is wrong** (mine, 26 December): empty for all controls and weak libraries, and on another scale than ENCODE's (H3K4me3 1.52 against 2.69, H3K4me1 1.48 against
   1.07), while the report quotes ENCODE's limit of 1.05. ENCODE takes the background at 1,500 bases (`run_spp.R`, line 715) and the whole chromosome; we look up to 600 and divide by the mappable genome. The
   comparison of the corrections is `.cache/validation/nsc/` (`nsc.py`, job `jp-nsc`). Then change `signal_quality.py`; `.worktrees/short-reads` also works in `chromatin`, so land after it or rebase.
4. **Subagents running, 26 December 14:00:** (a) `.worktrees/short-reads`: reads under 40 bases in `chromatin`, adapter columns, old quality scale (report `short-reads-report.md`); 180
   experiments of ENCODE under 30 bases, 4,761 with 30 to 39. (b) `.worktrees/cage-fetch`: linkers of old CAGE files in `fetch` and a warning in `ends` (`cage-fetch-report.md`). (c) the
   short speed test of bwa-mem4 and minibwa (`aligners-report.md`), for the record only: bwa-mem3 stays (D20). When (c) ends: one table in `#just-pipelines > genomics`. All in `.cache/briefs/`.
5. **Decisions left by the controls work**, none urgent: duplicates of pooled controls are looked for over all lanes, ENCODE does it per control; deep pools are not cut down;
   24 inputs with 1.6 billion reads shared by 304 samples, not known to fit; `init` could refuse `both-N` on single reads.
6. **After the merge of 26 December not repeated:** RBFOX2 eCLIP with the new comparison of copies (counts may change slightly).
7. **The images are NOT published**, now seven with `deepvariant`; without `containers/deepvariant.sif` `dna` and `nanopore` cannot run. Anton agreed (D9); the permission check refuses
   `gh workflow run image.yml`. Anton can start it on GitHub: Actions, "image", Run workflow, `all`.
8. **just-dna-lite** has the trio and reports what its app does with it. Ukrainian trial files come about 27 December: `scripts/restore_pairs.py` on one person, and EG600036 as
   pairs and as single reads.
9. **oxo-flow issues 1717 to 1721** (D10): read the answers. New, to be reported: a deleted temporary file is planned before damage is noticed; a damaged result over 64 MiB is
   kept (small workflows in `.cache/briefs/robust-report.md`).
10. **Asked of Anton, open:** which chat should be public, and for whom.
11. **Not started:** Clair3 v2 for the insertions and deletions of `nanopore` (0.93); CUT&RUN, CUT&Tag, CAGE and RAMPAGE on real data; the small file that describes a methylation
    result and the pattern of single molecules (entropy-age); typer and polars in old scripts.

## Things that cost time

- The names of the group's large graphics cards never go into this public repository or a public channel (Anton, 26 December). Our jobs never go there.

- A cause is recorded only after it was reproduced in a tiny workflow (the "changed limit" was wrong; it was the path of the image).
- In any channel Anton reads, name an item in words, never by its code alone.
- `gh issue create` passes the forge gate only with the file's whole path written out, and no absolute paths or `/api/...` in the text.
- Compute nodes have no libraries for a browser: the page runs in a job, the browser on the login node through `ssh -L` (`.cache/ui-demo/`).
- After a rebase with conflicts in the two table files, keep both sides (`both.py` in the scratchpad did it) and check that sections were not dropped.
- Reports to Anton: the result first, about eight lines.
