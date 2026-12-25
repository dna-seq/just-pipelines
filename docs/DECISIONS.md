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
