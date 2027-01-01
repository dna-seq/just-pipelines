# Our images

One folder per image. `containers/NAME/` becomes `ghcr.io/dna-seq/just-pipelines-NAME:VERSION`. The version is written in
the `[containers]` table of the pipelines that use it: `NAME = { build = "NAME", version = "0.1.0" }`.

Podman, Docker and Apptainer all use the same recipe. There is no second one for Apptainer.

## Add an image

```text
containers/NAME/
    Containerfile       the recipe; the folder is its whole build context
    requirements.in     Python tools, pinned with ==    (only if there are any)
    requirements.txt    all their dependencies with hashes, written by uv
```

[tools/Containerfile](tools/Containerfile) is the example to follow:

1. One stage per tool, all starting from a common stage with the compilers, so that they are built at the same time.
   Declare `ARG JOBS=4` above the first `FROM` and `ARG JOBS` in each stage that compiles.
2. Base images are pinned by digest, with the tag in the comment above. Downloads are checked by SHA-256, crates are
   installed with `cargo install --locked NAME@VERSION`.
3. The final stage starts from a small base image and gets only the finished tools. It needs `bash`, and `ps` is useful.
4. The last `RUN` starts every tool, so that a broken image cannot be built.
5. Two details let the build run where only one user id is available, as on Haumea: `apt-get -o APT::Sandbox::User=root`
   and `tar --no-same-owner`.
6. When a recipe changes, raise the version in `pipeline.toml`.

Lock the Python tools again after a change of `requirements.in`:

```bash
uv pip compile --generate-hashes --python-version 3.13 --python-platform x86_64-manylinux_2_28 --no-build \
    -o containers/NAME/requirements.txt containers/NAME/requirements.in
```

## Build an image

From the root of the repository, here for `tools`:

```bash
IMAGE=ghcr.io/dna-seq/just-pipelines-tools:0.1.0

# Podman: --jobs stages at the same time, JOBS compilers in each. Use less if memory is short.
podman build --jobs 4 --build-arg JOBS=4 -t $IMAGE containers/tools

# Docker with BuildKit (on Ubuntu the packages docker.io and docker-buildx)
docker build --build-arg JOBS=4 -t $IMAGE -f containers/tools/Containerfile containers/tools
```

Apptainer cannot read a Containerfile without Podman, Docker or a BuildKit server next to it. There are three ways to the
image. `just-pipelines init` uses `containers/tools.sif` if it is there, and the published image if not.
If that file is built or copied again, oxo-flow repeats all finished steps that used it, in run folders and in references.

```bash
# 1. The image is published: nothing to build, Apptainer downloads it. To do it by hand:
apptainer build containers/tools.sif docker://$IMAGE

# 2. Built with Podman or Docker, on this or another computer:
podman save -o tools.tar $IMAGE
apptainer build containers/tools.sif docker-archive:tools.tar

# 3. On Haumea, without root and without Podman: the job unpacks a static Podman for itself.
mkdir -p logs && sbatch scripts/build-image.sbatch tools
```

## Publish

`.github/workflows/image.yml` builds and publishes the images. It runs only by hand (Actions > image > Run workflow) or
when a version tag such as `v0.1.0` is pushed. A version that is published already is skipped.
