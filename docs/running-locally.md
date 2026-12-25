# Running on your own computer

How to run the pipeline on one Linux workstation or laptop, without a cluster. The commands of the pipeline itself are in
the [README](../README.md).

**What has been tried.** Installing Apptainer, running, stopping, continuing, limiting and the graphical interface were
tried on a laptop with 12 threads and 39 GB of RAM, using tiny test steps and oxo-flow directly. No whole genome has been
run on a laptop yet. Steps nobody has tried are marked *not tested*. The memory numbers come from the tools' own
documentation.

## Will it fit?

For one human genome at 30x:

| RAM | What to expect |
|---|---|
| 32 GB | Only with the limits [below](#set-limits), and tight. Copy a finished reference from a larger computer. |
| 64 GB | Fits on paper with up to 16 threads. The dog and cat references can be built here, the human one cannot. |
| 80 GB or more | Everything, including building the human reference. |

Also needed:

- an **x86-64 processor with AVX2** (`grep -c avx2 /proc/cpuinfo` must not print 0);
- **about 300 GB of free disk space** per human genome. This is our estimate, best on an SSD;
- **time**: 10 hours to a day for one genome on 12 threads, most of it DeepVariant. This is calculated from benchmarks
  on servers, not measured.

### Where the memory goes

| Step | RAM | Disk | Source |
|---|---|---|---|
| Build the human reference index | 72 GB, needs a computer with 76 GB | 11 GB | [bwa-mem3](https://github.com/fg-labs/bwa-mem3/blob/v0.19.0/docs/src/user-guide/indexing.md) |
| Build the dog or cat index | 54 GB, needs a computer with 58 GB | about 9 GB | calculated with the same formula |
| Align, mark duplicates, sort (one stream) | about 27 GB with 8 threads, 34 GB with 16 | 5 GB for duplicates; sorting: unknown | sum of [bwa-mem3](https://github.com/fg-labs/bwa-mem3/tree/v0.19.0/docs), [dupblaster](https://github.com/fulcrumgenomics/dupblaster), `mako --help` |
| DeepVariant, last stage | 2 to 3 GB **per thread**, more with the gVCF we ask for | unknown | [DeepVariant](https://github.com/google/deepvariant/blob/r1.10/docs/deepvariant-details.md) |
| Structural variants (dysgu) | under 6 GB with one thread | over 5 GB | [dysgu](https://github.com/kcleal/dysgu#resource-requirements) |
| Mitochondria, only if you choose Mutect2 (runs twice) | about 7 GB | small | [GATK](https://github.com/broadinstitute/gatk/blob/4.7.0.0/scripts/mitochondria_m2_wdl/AlignAndCall.wdl) |

So the index decides whether you can start from nothing, and after that DeepVariant and the alignment decide.

### Too little memory for the index?

Build the reference once on a larger computer and copy its whole folder, for example `references/human`. The index does
not depend on the processor. (*Copying was not tested.*)

## Install Apptainer

**Ubuntu, with administrator rights** (*not tested here*, from the [Apptainer guide](https://apptainer.org/docs/admin/latest/installation.html)):

```bash
sudo add-apt-repository -y ppa:apptainer/ppa && sudo apt update && sudo apt install -y apptainer
```

**Any Linux, without administrator rights.** This takes under a minute and 171 MB. It needs `curl`, `cpio` and
`rpm2cpio`; if the last one is missing, ask an administrator for `apt install rpm2cpio`.

```bash
curl -fsSL -o install-unprivileged.sh https://raw.githubusercontent.com/apptainer/apptainer/main/tools/install-unprivileged.sh
```

```bash
bash install-unprivileged.sh ~/apptainer && export PATH=~/apptainer/bin:$PATH
```

On Ubuntu 24.04 and later use the first way. That system blocks the second one unless a protection is switched off for
the whole computer.

Check it:

```bash
apptainer exec docker://alpine:3 echo works
```

Then follow the README. The image with our tools, `ghcr.io/dna-seq/just-pipelines-tools`, is **not published yet**, so
build it as described there. DeepVariant (2.1 GB) is downloaded at the first run, and GATK (2.5 GB) only if you choose
Mutect2 for the mitochondria.

## Run

```bash
uv run just-pipelines run runs/family
```

- Steps ask for the size of a cluster node (40 threads, 120 GB). On a smaller computer oxo-flow warns, gives the step
  what is there, and runs such steps one after another.
- **Ctrl-C** stops the run. The same command continues it: finished steps are skipped, the interrupted one starts again.
- Do **not** add `--max-threads` or `--max-memory`. Below the size a step asks for, oxo-flow refuses to start.

### Set limits

oxo-flow counts swap as memory, so without a limit it can start too much at once and the computer becomes slow. This
gives the whole run 8 threads and 28 GB. It needs no administrator rights:

```bash
taskset -c 0-7 systemd-run --user --scope -q -p MemoryMax=28G -p MemorySwapMax=0 -p OOMPolicy=continue uv run just-pipelines run runs/family
```

| RAM | Threads (`taskset -c`) | `MemoryMax` |
|---|---|---|
| 32 GB | `0-7` | `28G` |
| 64 GB | `0-15`, or all if you have fewer | `56G` |

Fewer threads also means less memory, because sorting and DeepVariant need some for every thread. If a step goes over the
limit, only that step is stopped and reported as failed, and the rest of your computer is not affected. Then use fewer
threads and run again.

## With a graphical interface

**Who may use it.** oxo-flow's web interface is free for academic research, teaching, personal non-commercial projects
and evaluation. Any use by or for a company needs a paid licence, and so do contract research and projects paid by a company.
Read [LICENSE-ACADEMIC](https://github.com/Traitome/oxo-flow/blob/v0.38.1/LICENSE-ACADEMIC) and
[LICENSE-COMMERCIAL](https://github.com/Traitome/oxo-flow/blob/v0.38.1/LICENSE-COMMERCIAL). As we read them, the same
holds for the desktop packages, which contain this interface.

### Simplest: run in the terminal, look at a report

Start the run as above. When it has ended or failed, write a web page with the state of every step and the errors:

```bash
(cd runs/family && ../../.tools/bin/oxo-flow report main.oxoflow -o report.html) && xdg-open runs/family/report.html
```

No server, no login. The scientific results are in `runs/family/results/quality_report.html`.

### Watch a run in the browser

You can follow the steps live, read their logs, cancel and retry. Know this first:

- The interface works on **its own copy** of the run folder. Results land in
  `.cache/ui/workspace/users/default/runs/RUN_ID/`, not in `runs/family`. It cannot show a run started in the terminal.
- The **Run button in the browser cannot start our runs**, because it sends only one file. Step 3 does it instead.

**1. Get the interface.** The program from `scripts/get-oxo-flow.sh` comes without the web page. On Debian and Ubuntu,
unpack the full package without installing it:

```bash
mkdir -p .tools/ui && curl -fsSL -o .tools/ui/ui.deb https://github.com/Traitome/oxo-flow/releases/download/v0.38.1/oxo-flow-v0.38.1-desktop-amd64.deb
```

```bash
echo "b79be6704bf73013c97334445384587c99c115307a1e1366ca268b7e704adf32  .tools/ui/ui.deb" | sha256sum -c && dpkg-deb -x .tools/ui/ui.deb .tools/ui
```

**2. Start it** and leave the terminal open. Replace the two folders by those listed under `binds` in
`runs/family/main.oxoflow`. If one is missing here, the tools may not find your files.

```bash
mkdir -p .cache/ui && cd .cache/ui && APPTAINER_BIND=/data/reads:/data/reads:ro,/data/references/human:/data/references/human:ro OXO_FLOW_ENV_PASSTHROUGH=APPTAINER_BIND,APPTAINER_CACHEDIR ../../.tools/ui/usr/bin/oxo-flow serve --host 127.0.0.1 -p 18080
```

**3. Send the run**, in a second terminal. It prints the address to open:

```bash
python3 - runs/family <<'PY'
import json, pathlib, sys, urllib.request
server, run = "http://127.0.0.1:18080", pathlib.Path(sys.argv[1])
names = [p for g in ("*.oxoflow", "*.tsv", "*.toml", "*.bed", "rules/*", "lanes/*", "scripts/*", "profiles/*") for p in run.glob(g)]
files = {str(p.relative_to(run)): p.read_text() for p in names if p.is_file()}
body = {"toml_content": files.pop("main.oxoflow"), "include_files": files, "max_jobs": 4}
request = urllib.request.Request(f"{server}/api/runs", json.dumps(body).encode(), {"Content-Type": "application/json"})
print(f"{server}/runs/" + json.load(urllib.request.urlopen(request))["run_id"])
PY
```

**4. Watch.** The page of the run shows each step. If one fails, a red message names it, and its error text is in the
**Logs** tab. **Retry** runs only what is missing. **Cancel** stops the steps.

**5. Stop.** Cancel the run first, then press Ctrl-C in the first terminal. Steps that are still running when only the
server stops go on to their end.

Tried with a small made-up workflow of the same shape, not with a genome. Retry and Cancel were tried through the
server's interface for programs, not by clicking.

**Safety.** There is no login, and none is needed on your own computer: the server answers only to programs on the same
machine. But every user of that machine can reach it and run commands as you. So do not use it on a shared computer, do
not change `--host`, and never set `OXO_FLOW_DEV_MODE`.

### Other ways, not tested

- **VS Code**: the extension `traitome.oxo-flow` runs a workflow from the editor, in the folder where it is. Set its
  `oxo-flow.executablePath` to `.tools/bin/oxo-flow`, and start VS Code with the `APPTAINER_BIND` of step 2.
- **Desktop app**: a real window exists only for macOS. The Linux packages open your browser. There is none for Windows.

## Windows and macOS

Nobody has tested either.

**Windows.** Use [WSL2](https://learn.microsoft.com/windows/wsl/install) with Ubuntu, and do everything above inside it.
WSL2 gets only half of the computer's memory unless you set `memory=` in `.wslconfig`
([Microsoft](https://learn.microsoft.com/windows/wsl/wsl-config)). Keep the data inside the Linux file system, not under
`/mnt/c`, which is slower.

**Mac with Apple Silicon.** Not supported for now. Our image, DeepVariant and GATK exist only for x86-64. Apptainer itself
runs in a Linux virtual machine ([Lima](https://lima-vm.io/docs/examples/containers/apptainer/)), but emulating x86-64
there is very slow by Lima's own account, and whether DeepVariant works that way is unknown.
