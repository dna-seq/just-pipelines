# Runs that keep their reasons: design of a small test

Draft of 2026-12-31, nothing of it is built yet. It is a test in `just-pipelines`; if it works, we propose it to oxo-flow.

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
| `say` | the verdict in a word: `use`, `with care`, `part`, `do not use`, or free text |
| `why` | the reason, in a sentence |
| `evidence` | files it rests on, with their checksums, or web addresses |
| `basis` | `measured`, `inferred` or `guess` |
| `replaces` | the older note that this one makes invalid |

A note is never edited or deleted. A note whose file has changed since is shown as outdated, and so is one whose evidence has changed.

**2. Decisions.** A note with `question` and `choices`; `say` must be one of the choices. A pipeline can read the present decision and follow that branch, with oxo-flow's own conditions. A repeated run takes the kept decision and asks nobody again.
If the evidence has changed, the run stops and says so; it does not choose by itself.

**3. Parents.** `parents.jsonl`: each file that this run took from another run, with that run's folder, the path and the checksum. `init` writes it when an input lies in another run folder; `link` adds one by hand, also for work outside our pipelines, such as training a model.

## Commands

| Command | Answer |
|---|---|
| `note FILE --say … --why …` | adds a note; `--question` and `--choices` make it a decision |
| `why FILE` | the step and command that made it, its inputs, its notes with the older ones, and the same for its parents |
| `affected FILE --among FOLDER` | all runs built on it, directly or through others, with the notes that rest on it |
| `link RUN FILE` | names a parent |

All have `--json`. The answer for an agent is short: it names files to read and does not print them.

## What it must not become

- No server, database, background process or index that can go stale. If looking through 1,000 folders takes longer than 10 seconds, we think again.
- No new syntax in the pipelines, no class for each result. A run without notes behaves as today.
- No AI inside. The commands check the form; they cannot tell whether a reason is true.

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

- Is a checksum of a 100 GB alignment worth its minutes, or are size and time enough? oxo-flow itself leaves out checksums of files over 64 MiB.
- Two agents write notes on one file at the same moment and contradict each other. The test shows both and calls the file disputed; is that enough?
- When a run folder is moved or deleted, its children lose the way to it. Is the checksum enough to find it again?
