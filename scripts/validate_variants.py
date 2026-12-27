#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = ["polars>=2.1,<2.2", "typer>=0.20"]
# ///
"""Compare the small variants of a sample with the truth set of Genome in a Bottle.

Runs hap.py with vcfeval, the comparison that DeepVariant and most papers report, so the numbers can be set side by
side. It counts only inside the trusted regions of the truth set, and only calls that passed the filters. Chromosome
names are changed to those of the reference (1 or chr1) where needed. Needs Apptainer. A whole
genome takes long: run it in a job.
"""

import subprocess
from pathlib import Path
from typing import Annotated

import polars as pl
import typer

REPO = Path(__file__).resolve().parents[1]
HAPPY = "docker://docker.io/jmcdani20/hap.py@sha256:0812d37e7210011e407914deb3da2094ec8258077b21d3211e694e5ca303b489"
COLUMNS = {
    "Type": "variants",
    "TRUTH.TOTAL": "in the truth",
    "TRUTH.FN": "missed",
    "QUERY.FP": "false",
    "METRIC.Recall": "recall",
    "METRIC.Precision": "precision",
    "METRIC.F1_Score": "F1",
}


def contained(image: str, binds: list[Path], command: str) -> None:
    folders = ",".join(sorted({str(path) for path in binds}))
    subprocess.run(
        [
            "apptainer",
            "exec",
            "--cleanenv",
            "--bind",
            folders,
            image,
            "bash",
            "-euo",
            "pipefail",
            "-c",
            command,
        ],
        check=True,
    )


def main(
    calls: Annotated[Path, typer.Argument(exists=True, help="VCF of the pipeline")],
    truth: Annotated[Path, typer.Argument(exists=True, help="VCF of the truth set")],
    regions: Annotated[Path, typer.Argument(exists=True, help="BED file with its trusted regions")],
    reference: Annotated[Path, typer.Argument(exists=True, help="ref.fa of the pipeline, with its index")],
    out: Annotated[Path, typer.Argument(help="Folder for the results")],
    only: Annotated[str, typer.Option(help="Only this chromosome, such as 20")] = "",
    threads: Annotated[int, typer.Option(min=1)] = 16,
) -> None:
    calls, truth, regions, reference, out = (p.resolve() for p in (calls, truth, regions, reference, out))
    (out / "tmp").mkdir(parents=True, exist_ok=True)
    first = Path(f"{reference}.fai").read_text().split("\t", 1)[0]
    old, new = ("", "chr") if first.startswith("chr") else ("chr", "")
    names = [*map(str, range(1, 23)), "X", "Y"]
    (out / "names").write_text("".join(f"{old}{n} {new}{n}\n" for n in names))
    contigs = ",".join(f"{new}{n}" for n in ([only.removeprefix("chr")] if only else range(1, 23)))
    binds = [path.parent for path in (calls, truth, regions, reference)] + [out]
    steps = [
        f"bcftools annotate --rename-chrs {out}/names '{file}' -Oz -o {out}/{name}.vcf.gz && tabix -f -p vcf {out}/{name}.vcf.gz"
        for file, name in ((calls, "calls"), (truth, "truth"))
    ]
    steps.append(f"sed -E 's/^(chr)?/{new}/' '{regions}' > {out}/regions.bed")
    tools = subprocess.check_output([REPO / "scripts" / "image.sh", "tools"], text=True).strip()
    contained(tools, binds, "\n".join(steps))
    contained(
        HAPPY,
        binds,
        f"/opt/hap.py/bin/hap.py {out}/truth.vcf.gz {out}/calls.vcf.gz -f {out}/regions.bed -r '{reference}' -o {out}/happy "
        f"-l {contigs} --engine=vcfeval --pass-only --threads {threads} --scratch-prefix {out}/tmp",
    )
    table = (
        pl.read_csv(out / "happy.summary.csv")
        .filter(pl.col("Filter") == "PASS")
        .select(list(COLUMNS))
        .rename(COLUMNS)
    )
    table.write_csv(out / "summary.tsv", separator="\t")
    with pl.Config(tbl_formatting="MARKDOWN", tbl_hide_column_data_types=True, tbl_hide_dataframe_shape=True):
        print(table)


if __name__ == "__main__":
    typer.run(main)
