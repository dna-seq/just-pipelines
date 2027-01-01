# Adding a pipeline

Each pipeline is one folder. Nothing outside it has to change, except when a piece is worth sharing.

```text
pipelines/NAME/
    pipeline.toml        what it reads and needs: inputs, containers, indexes, own columns of the sample sheet
    workflow.oxoflow     its rules; the [config] table holds its settings with their defaults
    scripts/             scripts of its steps
    test/run.sh          runs everything on small simulated data and compares with the truth
    test/test_*.py       unit tests of its scripts
    README.md            input, results, tools and why, settings, what is tested
modules/                 rule files that several pipelines include, for example short_reads
modules/reference/       one file per index; `just-pipelines reference` includes the ones a pipeline names
modules/scripts/         scripts that several pipelines use
containers/NAME/         recipe of one image of ours
genomes/                 one profile per genome
```

[pipelines/dna](../pipelines/dna) is the example to follow.

## How a run is put together

`just-pipelines init NAME RUN_DIR` checks the sample sheet and writes a self-contained run folder:

```text
main.oxoflow     genome, containers, samples and settings; includes the files in rules/
rules/           workflow.oxoflow and the modules it names
scripts/         all scripts of the pipeline and of modules/scripts, in one folder
genome.toml      the genome profile
samples.tsv      one row per sample: sample, route, sex and the pipeline's own columns
results/samples.tsv  the sample sheet for the reader of the results, with the columns note_...
lanes/SAMPLE.tsv one row per input: kind, lane, file, second file
code.json        checksums of the files in rules/ and scripts/
```

The notes are left out of `samples.tsv` on purpose: they are free text, and what is in `samples.tsv` can get into a command. In `pipeline.toml` a column of the
sheet can say which other sample it names (`names_sample`) and what that sample must be (`names_only`), what it does not go with (`not_with`), when it must be filled (`needed_with`), and which
setting lifts that for which values (`needed_unless`). `shared_files` says which samples may have a file in common.

oxo-flow refuses to include a file from outside the folder of the main file. That is why everything is copied, and
it also keeps a record of what was run.

oxo-flow does not repeat a finished step when only a script changed. When `init` is repeated, it therefore looks for the finished steps that use a
changed script (`src/just_pipelines/changes.py`): a script counts if the `shell` of the rule names it, or if such a script names or imports it.

oxo-flow does repeat all steps of an image when its file was built or copied again, even if nothing in it changed (since 0.39.0).

A step that reads a file of a rule with `temporary = true` names that file as `ancient` too, as in `nanopore`. The file is deleted when all its readers are done. Without
`ancient`, oxo-flow (0.38.1 and 0.39.0) starts a finished reader with a result of more than 64 MiB again when `run` is repeated, does not make the deleted file again for it, and the step fails. A changed
input, setting or command still reaches the readers. A test checks this.

What a rule can use:

| Placeholder | Meaning |
|---|---|
| `{config.reference}` | Folder of the genome: `ref.fa`, `ref.fa.fai`, `ref.dict`, `contigs.tsv` (name, length, known bases), `nuclear.bed`, `mito.bed`, `genes.gtf`, `blacklist.bed`, and what the indexes add |
| `{config.genome}`, `{config.assembly}`, `{config.mito_contig}` | From the genome profile. More of it is in `genome.toml` |
| `{config.SETTING}` | A setting of the pipeline. Users change it with `--set SETTING=VALUE` |
| `{config.tmp}` | Folder for temporary files |
| `{sample}`, `{meta.COLUMN}` | Sample name, and its columns in `samples.tsv`. `{meta.route}` is `fastq`, `realign`, `reuse` or `signal` |
| `config.sample_names` | All samples, for `expand_inputs` in rules that join samples |

### Indexes

Each file in `modules/reference/` has a number, for example `mito_recipe = 1`, and its last command writes this number into `index/NAME.done`. Raise it when the
files of the index change: then `reference` and `init` tell users that their index is outdated and how to build it again. A test notices a changed
recipe and asks for a new number. New sequences or genes are found in another way, by comparing the genome profile.

## Rules to follow

1. **No conda in any form**: no Bioconda, mamba, pixi or biocontainers. Images are built from release binaries, source,
   crates.io or PyPI, or are the official image of the tool's makers. Pin images by digest and downloads by SHA-256.
2. **Modern tools first.** Prefer the newer Rust tool where there is evidence that it gives right results. An older tool
   needs a reason in the README. Look versions up at their source; do not write them from memory.
3. **Streams instead of files** where tools allow it, and steps that do not depend on each other as separate rules, so that
   they run at the same time.
4. **Any genome.** Nothing about a species in rules or scripts. Take it from the genome profile, or work it out from
   the sequence.
5. **Few settings**, each with a default that is right for most users and a comment that explains it.
6. **Scripts** start with `source "$(dirname "$0")/step.sh" THREADS TMP`. It sets `THREADS`, `MEMORY_GB` and `WORK`,
   a temporary folder that is removed at the end. Python scripts use only the standard library unless their image has
   more. Script names are unique in the whole repository. Code that both a script and the package `just_pipelines` need lies in
   `modules/scripts/`, and the package reaches it through a link, as `src/just_pipelines/downloads.py`.
7. **Every rule** has a description, a log, a container, and `threads`, `memory` and `time_limit`. Results go to
   `results/`, quality data to `qc/`.
8. **Tests compare with a known truth.** `test/run.sh WORK_DIR` simulates small data, runs the real pipeline and checks
   the results. It should take a few minutes on 16 cores. [tests/synthetic.py](../tests/synthetic.py) helps with it.
9. **Say what is not tested.**

`uv run pytest` checks several of these rules for every pipeline.
