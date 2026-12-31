# Decisions

The calls settled with the maintainer, one section each, `## Dn — the call (date)`, newest last: what
was decided, why, and the alternative it rejected. A call is never edited after the fact; a later one
that changes it says which it amends.

The decisions about the pipelines themselves are in the README, "What we want to build".

## D1 — two seats, lead and runner (2026-12-25)

The repository runs the seats kit with a lead, who owns the plan and the code, and a runner, who keeps the cluster jobs going.
Chosen by antonkulaga, as were D2 and D3. Why: most of the open work is batch jobs, which would hold up the coding.
Rejected: a lead alone, and a third seat for correspondence, as there are no outside users yet.

## D2 — the lead pushes to `main` (2026-12-25)

The lead pushes `main` as a fast-forward; the runner pushes only its log, status and notes. Tags, releases and published images
stay with the maintainers. Why: one author so far, and reviews would hold up every fix. Rejected: pull requests for everything.

## D3 — the kit is tracked (2026-12-25)

The seat table, the primings and the kit's version are committed, so every clone loads the kit. Why: one author in the last 30
days. Rejected: an overlay that only one machine sees.

## D4 — the runner's share of the cluster (2026-12-25)

"It can use as many cores as it wants on cluster, while itmz can be 16." The runner has no core limit on the account `cluster` and at
most 16 cores at once on `itmz`. Said by antonkulaga. Rejected: 16 cores over everything, the first draft.

## D5 — European sources and Ensembl ids first (2026-12-25)

"I hope you prefer Ensembl and European stuff to NCBI stuff when possible, as it is higher quality", and "we must use latest Ensembl ids
and not Entrez". Genomes, genes and reads come from Ensembl, GENCODE and ENA in their latest release. Genes are named by Ensembl ids. NCBI and UCSC
are used only for what the European sources lack, and the profile says why. Said by antonkulaga. Rejected: whichever source is at hand.

## D6 — validation results are documented for every pipeline (2026-12-25)

"We want to document validation results for each of the pipelines to see how reliable they are." They are in `docs/VALIDATION.md`, with the sample, the
commit and the way to repeat them. The `dna` pipeline is measured against Genome in a Bottle. Said by antonkulaga. Rejected: results only in the run log.

## D7 — work in a loop with the leads of the fields (2026-12-25)

"Have a loop when you work: refine, check, ask other leads, and improve in a loop based on feedback." just-dna-lite's lead is asked about genomes, kron-fm's
DNA builder about chromatin and rarer assays, entropy-age's lead about methylation. Independent work goes in parallel, and we look for elements that all
pipelines can share. "If you discover problems with data given from other agents you should give them feedback", because their analyses may be wrong for the
same reason. Said by antonkulaga. Rejected: each pipeline improved alone, without the people who use its results.

## D8 — every reference genome has a downloader (2026-12-25)

"All reference genomes must have downloaders", so that nobody has to download files by hand. A profile names every file with its address and checksum, and
`just-pipelines reference` fetches them. Samples that other projects hand us need none. Said by antonkulaga. Rejected: instructions to download files.

## D9 — the container images are published now (2026-12-25)

Asked whether to publish the images on ghcr.io now or after the result of HG002, antonkulaga answered: "Sure." So new users need not build them. Only the images
that passed our tests are published; `dorado` waits until it can be built. Rejected: waiting for the accuracy numbers of `dna`.

## D10 — problems with oxo-flow go to its maintainers (2026-12-25)

antonkulaga: "if we got any problems with https://github.com/Traitome/oxo-flow we can always submit PRs or open issues to make their maintainers happy."
A fault that we work around is also reported there, with a small example. Rejected: only working around it here.

## D11 — screenshots of the web page are kept in the repository (2026-12-25)

antonkulaga: "how does the UI look (make screenshots on a headless browser) with our pipelines, maybe worth putting into the repo as JPGs and give the genomic one
into the README." About the warning not to run the page on a shared computer: "we do not care about project warnings on running on a shared platform as you do it
only to make screenshots." The warning stays for users.

## D12 — the track pipelines grow together with the builder of KronGenome (2026-12-25)

antonkulaga: "KronGenome builder so far did a huge number of assays to extend its training data. Can you talk with it to actually extend our track pipelines. I am
also curious if redoing some tracks from scratch (after we validate pipelines) from ENA data can improve KronGenome training tracks." The assays and outputs
are agreed with kron-fm's builder; redone tracks are first compared with the published ones, before any training.

## D13 — models of the sessions (2026-12-25)

antonkulaga: "let the lead model be Fable 5.2 but subagents, unless they are flagged by false positives on bio, should be Opus 5.6."

## D14 — one joint table of all validation (2026-12-25)

antonkulaga: "We have to maintain a joint table to have all types of validation in one place with synthetic data, run on real samples, run on projects for
validation like Genome in a Bottle and other columns, and we have to update the README with it." The table is in `docs/VALIDATION.md` and in the README, one row
for each kind of data, and changes with every new result. Rejected: results spread over sections only.

## D15 — more agents for the missing pipelines (2026-12-25)

antonkulaga: "I see some pipelines are not yet started, but what blocks you from allocating even more Opus 5.6 agents to implement and run most of them." Each
missing kind of data gets its own subagent with a simulated test and, where it fits, one real public sample. What limits us are the cores for real runs, not agents.

## D16 — accuracy is compared with the state of the art (2026-12-25)

antonkulaga: "I think we can even measure accuracy on some validation datasets like Genome in a Bottle and compare with state of the art pipelines." Our
pipelines run on the same public reads that the best pipelines were scored on, first the reads of the precisionFDA Truth Challenge V2, and the scores stand side
by side. Rejected: our numbers alone, or a comparison on different reads.

## D17 — no Parabricks and no large graphics card for variant calling (2026-12-25)

Asked whether to test NVIDIA Parabricks, which runs alignment and DeepVariant on a graphics card, antonkulaga answered that a large card is too much for that, and
"let's not rush yet, I do not want to use 1.9". Parabricks is based on DeepVariant 1.9, is not open source, and needs a card with 16 GB or more. We stay
with DeepVariant 1.10 on processors and look for speed there: its faster mode, its settings, and its small model. Rejected: an option of `dna` for Parabricks.

## D18 — cluster jobs need no go, and free cores are used (2026-12-26)

antonkulaga in the chat: "figure out optimization and then schedule many parallel jobs on moving public human and species genomes to proper references",
and "Do not ask my word, on cluster you don't need it, just do". The seats submit, move and resize their own cluster jobs without asking, and use what is
free of the group's 320 cores. This replaces the runner's own limit of 48 cores on `compute`. Jobs without a graphics card keep their low priority, so the
group's graphics-card jobs start first. The order of work stays: the short tests that decide the speed settings run before the many genomes. Rejected: a
fixed share of cores, and a question before each batch.

## D19 — the small gap to Google's challenge entry is left alone, many genomes come first (2026-12-26)

antonkulaga in the chat: "It can also happen that google made a mistake in its reporting. I think we should not fight for a very small number as we have to process a
lot of genomes for validation now". The search for the cause ends with what was measured: no step of ours explains it. The processors go to many genomes: the second trio
of Genome in a Bottle, Genom Austria, dogs, cats and more people of the Personal Genome Project UK. Rejected: more single tests on the challenge genome.

## D20 — bwa-mem3 stays the aligner of short reads (2026-12-26)

antonkulaga asked how bwa-mem4 and minibwa compare, and then in the chat: "maybe then we stick to bwa-mem3 then?" So bwa-mem3 stays. In a UK genome alignment takes about one
of seven hours, so a faster aligner saves little. A short test on our processors confirmed it on 2026-12-30: bwa-mem4 takes 18 to 20 % longer and minibwa 1.8 times as long ([VALIDATION.md](VALIDATION.md)); the planned run of whole genomes with both was
cancelled. Rejected: bwa-mem4 (its authors report 6 to 15 % on AMD servers) and minibwa (other alignments, so the variants would have to be checked again).

## D21 — test decisions, notes and parents of runs here first, and list our pipelines in the oxo-flow catalogue (2026-12-31)

antonkulaga asked which AI-native features would make oxo-flow different, without the weight of Dagster, and answered "ok on both" to two questions: a small test of three of them in `just-pipelines` before anything is proposed to oxo-flow ([design](keeping-reasons.md)),
and a listing of our pipelines in the catalogue of oxo-flow-community, the pipelines staying in this repository. kron-fm/astra reviews in addition. Rejected: to discuss the design with oxo-flow's author before anybody has tried it, and to move copies of the pipelines into their organisation, which would have to be maintained twice.
