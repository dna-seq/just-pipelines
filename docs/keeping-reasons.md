# Runs that keep their reasons: design of a small test

Design and test of 2026-12-31. The commands are built and passed most of our own tests, see [Results](#results-of-the-test). Not built: a pipeline that reads a decision and follows it.

## The problem

oxo-flow records what ran: commands, checksums, times. It does not record why: which result we trust, what we chose because of it, and which later runs were built on it.
With about 1,000 run folders these reasons are in a run log, in chats and in a script with verdicts typed by hand. When a verdict turns out wrong, somebody has to find by memory what depends on it.

## What the test holds

Three things, all as text files in the run folder, written and read by a few commands. An AI agent, a script and a person use the same ones.

**1. Notes.** `notes.jsonl`, one line for each note, only added to:

| Field | Meaning |
|---|---|
| `id`, `at`, `by` | a short random name, the time, and who: a person, a script or a model with its version |
| `on` | the file or the run it is about, with the checksum |
| `about` | one sample or experiment, if the file or run holds several; each has its own verdict |
| `say` | the verdict in a word: `use`, `with care`, `part`, `do not use`, or free text |
| `why` | the reason, in a sentence |
| `evidence` | files it rests on, with their checksums, or web addresses |
| `basis` | `measured`, `inferred` or `guess` |
| `replaces` | the older note that this one makes invalid |

A note is never edited or deleted. A note whose file has changed since is shown as outdated, and so is one whose evidence has changed.

**2. Decisions.** A note with `question` and `choices`; `say` must be one of the choices. A pipeline can read the present decision and follow that branch, with oxo-flow's own conditions. A repeated run takes the kept decision and asks nobody again.
If the evidence has changed, the run stops and says so; it does not choose by itself.

**3. Parents.** `parents.jsonl`: each file that this run took from another run, with that run's folder, the path and the checksum. `init` writes it when an input lies in another run folder; `link` adds one by hand, also for work outside our pipelines, such as training a model.
A link says how the run depends on its parent: it `used` the file, it relied on it as `evidence`, or it only `waits` for it. It can also name the decision that led to the run, so that work which is only planned or queued is found when the decision changes.

## Commands

| Command | Answer |
|---|---|
| `note FILE --say … --why …` | adds a note; `--question` and `--choice` make it a decision |
| `why FILE` | the step and command that made it, its inputs, its notes with the older ones, and the same for its parents |
| `affected FILE --among FOLDER` | all runs built on it, directly or through others, with the notes that rest on it |
| `affected RUN --note ID` | all runs started because of that decision, and what follows them |
| `link RUN FILE` | names a parent; `--how used`, `evidence` or `waits`, `--because ID` for a decision |
| `verdicts --among FOLDER` | the present verdicts of all runs, one a line |

All have `--json`. The answer for an agent is short: it names files to read and does not print them.

## How to use it

First say who you are, in each command with `--by` or once for the shell. Without a name no note is taken.

```bash
export JUST_PIPELINES_BY="Name, or model and version"

# A verdict, with what it rests on. --evidence may be repeated; it is a file or a web address.
just-pipelines note runs/liver/results/quality.tsv --say "with care" --why "One replicate has few reads" \
    --evidence runs/liver/results/checks.tsv --basis measured

# A decision
just-pipelines note runs/liver --question "Which caller for the mitochondrion?" --choice pileup --choice mutserve \
    --say pileup --why "It found all known variants in the test"

# Another verdict in place of an older one, whose name `note --show` prints
just-pipelines note runs/liver/results/quality.tsv --say use --why "Sequenced again" --replaces 1f3a9c0e

just-pipelines note runs/liver/results/quality.tsv --show              # the notes on a file
just-pipelines why runs/liver/results/quality.tsv                      # how it was made, and from what
just-pipelines link models/age runs/liver/results/quality.tsv          # other work that used a result
just-pipelines affected runs/liver/results/quality.tsv --among runs    # what was built on it
just-pipelines verdicts --among runs --about ENCSR261KBX               # what is said about one experiment
```

`note --show`, `why` and `affected` take `--json`. For a script, `answers` in the output of `note FILE --show --json` is the simplest: one entry for each question (`null` for the
verdict on the file itself), with `state` and `say`. `say` is filled only if `state` is `present`. It is empty if the answer is `disputed`, because two notes that nobody replaced
differ, or `outdated`, because the file or the evidence has changed.

Good to know:

- Notes lie in the run folder of their file. A folder of other work becomes one with its first `link`.
- `init` writes `parents.jsonl` by itself if an input of the sample sheet lies in another run folder. It does not list the reference; `main.oxoflow` names that.
- Within a run, `affected` and `why` follow oxo-flow's record from file to file, and from the sample that took a parent. After `link` the whole folder counts as affected.
  Files that a script wrote into a run folder later are not in that record.
- `affected` looks into the folders given with `--among` and those directly in them, not deeper.
- The checksum is oxo-flow's own if the file has the size and is not newer than its step. Otherwise it is computed up to 64 MiB. Of a larger file only size and time are kept, and
  the note says so.
- If a run folder was moved, `affected` finds its children by the checksum. `why` does not search and shows the parent as gone. Files that are gone and fit nothing are counted.
- A line that cannot be read stops `note` and `why`, which name its file and number. `affected` goes on without that file, names it as not looked at and ends with exit code 3. Repair the line by hand.
- A verdict is about the whole file or run. If it holds several experiments, name one with `--about`; verdicts about different ones do not dispute each other.

Not tested: writers on two computers at the same moment. Eight on one computer lost nothing, also on NFS and BeeGFS. With another shared file system, ask whether its locks work between computers.

## What it must not become

- No server, database, background process or index that can go stale. If looking through 1,000 folders takes longer than 10 seconds, we think again.
- No new syntax in the pipelines, no class for each result. A run without notes behaves as today.
- No AI inside. The commands check the form; they cannot tell whether a reason is true.

## Results of the test

Measured on 31 December 2026 with the 880 ENCODE experiments, about 690 run folders. Only the small tables and oxo-flow's records were copied for it.

| Test | Result |
|---|---|
| 1. The table from the notes equals the one from the script | passed: the same verdict and remark for all 880 |
| 2. `why` shows verdicts that changed, old and new, with both reasons | passed for all four |
| 3. `affected` finds what was built on a changed result, and nothing else | passed for two results; it takes about 2 seconds |
| 4. A new agent answers ten questions correctly, and faster than one with the run log | **half passed**: more correct, not faster |
| 5. At most about 500 lines of code without tests | **missed**: 600 lines, 503 without the blank ones |

**Test 4.** The agent with the commands gave ten right answers in 134 seconds with 93,000 tokens. The agent with the run log gave nine in 92 seconds with 149,000 tokens; it counted test runs as repeats of an experiment, and it could not say who had given the verdicts by hand.
This is one agent on each side, so the difference in time means little. Both asked for a list of all verdicts; `verdicts` was added after this test.

**A second case: training of a model.** A project that trains genomic models wrote down a finished chain of its runs. We rebuilt it with small stand-in files and wrote down the expected answers first; all four were right.
Its hardest question was about a plan. An agent had decided to train longer, a job and a measurement were queued, and another model waited for the card. Then the decision was reversed, and no checkpoint was ever made.
Our first version followed files only and would have missed all three. That is why a link now says how a run depends on its parent, and can name a decision.

**What we learned**

- A verdict belongs to an experiment and not to a file, because one table can hold several. Hence `--about`.
- Work can depend on a decision before any file exists.
- One unreadable line must not hide the answer from everybody, but it has to be named.
- The notes are as good as what people write into them. Verdicts by hand that cite "the run log" as evidence are hard to check later.
- The verdicts came from our script, so tests 1 and 2 show that nothing is lost, and not that agents will keep such notes in daily work.

Not tested: writers on two computers at the same moment, real links between training runs, and notes kept by several agents over weeks.

## How we judge the test

On the 880 ENCODE experiments that we ran for KronGenome:

1. The verdicts typed into our script become notes, and the table made from the notes is the same as the one made by the script.
2. We take the four verdicts that changed on 31 December. `why` shows the old and the new one with both reasons.
3. We change one result on purpose. `affected` finds every run and table built on it, and nothing else.
4. A new agent that knows only the commands answers ten questions about our runs, correctly and faster than one with the run log. The questions are written before the test.
5. At most about 500 lines of code without tests. If it needs much more, it failed.

## Left out on purpose

Permits for side effects and an experiment that states its question before it runs come later, if this works. So do larger decision trees: a tree is runs that name their parents, each with its decision.

## Open questions

The agent that keeps those training runs reviewed the design. Our answers so far:

- **Checksums of large files:** compute them once, when the file is made, and reuse them. Size and time are only a hint, and `why` says so. oxo-flow could do this best, because it is there when the file is made.
- **Two notes that contradict each other:** showing the dispute is enough for reading. A pipeline that follows decisions must stop on it, and must check the decision again just before it starts a job. This is the reason why we do not let pipelines follow decisions yet.
- **A run folder that was moved:** a checksum finds a copy, but it cannot tell two runs with equal files apart. A run needs a name of its own that stays; oxo-flow could give it.
