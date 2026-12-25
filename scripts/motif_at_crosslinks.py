#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = ["polars>=2.1,<2.2", "typer>=0.20"]
# ///
"""Is the motif of a protein beside the crosslinks of its eCLIP sample more often than beside those of the input?

Every file is bedGraph text of one strand and one chromosome, from `bigtools bigwigtobedgraph --chrom NAME`. CHROMOSOME_FA
has the sequence of that chromosome, from `samtools faidx`. The motif is written as DNA, for example GCATG for RBFOX2.

Each base with a crosslink counts once, however many reads it has. Prints the share of these bases that lie at each place
around the first base of a motif, in the direction of the RNA, and the share with a motif within a few bases.
"""

from pathlib import Path
from typing import Annotated

import polars as pl
import typer

COMPLEMENT = str.maketrans("ACGT", "TGCA")


def crosslinks(path: Path, least: int) -> pl.DataFrame:
    names = {"contig": pl.String, "start": pl.Int64, "end": pl.Int64, "count": pl.Float64}
    table = pl.read_csv(path, separator="\t", has_header=False, schema=names)
    return table.filter(pl.col("count") >= least).select(at=pl.int_ranges("start", "end")).explode("at")


def motif_starts(sequence: str, motif: str, minus: bool) -> pl.DataFrame:
    """0-based places of the first base of every motif in the direction of the RNA."""
    text = motif.translate(COMPLEMENT)[::-1] if minus else motif
    found, at = [], sequence.find(text)
    while at >= 0:
        found.append(at + len(motif) - 1 if minus else at)
        at = sequence.find(text, at + 1)
    return pl.DataFrame({"first": found}, schema={"first": pl.Int64})


def around(places: pl.DataFrame, motifs: pl.DataFrame, minus: bool, window: int) -> pl.DataFrame:
    """Crosslinks with a motif in the window: `at`, and `offset`, their place after the first base of the motif."""
    step = -1 if minus else 1
    near = motifs.select("first", offset=pl.int_ranges(-window, window + 1)).explode("offset")
    return places.join(near.select("offset", at=pl.col("first") + step * pl.col("offset")), on="at")


def main(
    chromosome: Annotated[Path, typer.Argument(help="Sequence of the chromosome, FASTA")],
    plus: Annotated[Path, typer.Argument(help="Sample, plus strand")],
    minus: Annotated[Path, typer.Argument(help="Sample, minus strand")],
    input_plus: Annotated[Path, typer.Argument(help="Input, plus strand")],
    input_minus: Annotated[Path, typer.Argument(help="Input, minus strand")],
    motif: Annotated[str, typer.Option(help="As DNA")] = "GCATG",
    window: Annotated[int, typer.Option(help="Bases on both sides")] = 10,
    least: Annotated[int, typer.Option(help="Leave out bases with fewer reads in their own library")] = 1,
) -> None:
    sequence = "".join(chromosome.read_text().splitlines()[1:]).upper()
    motifs = {strand: motif_starts(sequence, motif, strand) for strand in (False, True)}
    shares = []
    for name, files in (("sample", (plus, minus)), ("input", (input_plus, input_minus))):
        places = {strand: crosslinks(file, least) for strand, file in zip((False, True), files, strict=True)}
        total = sum(table.height for table in places.values())
        found = pl.concat([around(places[s], motifs[s], s, window).with_columns(strand=s) for s in places])
        near = found.select("at", "strand").unique().height
        print(
            f"{name}: {total} bases with {least} or more, {near / total:.2%} within {window} bases of {motif}"
        )
        shares.append(found.group_by("offset").agg((pl.len() / total).alias(name)))
    print("place\tsample\tinput\ttimes")
    every = pl.DataFrame({"offset": range(-window, window + 1)}, schema={"offset": pl.Int64})
    table = every.join(shares[0], on="offset", how="left").join(shares[1], on="offset", how="left")
    for offset, one, two in table.fill_null(0).sort("offset").iter_rows():
        times = f"{one / two:.2f}" if two else "-"
        print(f"{offset}\t{one:.4%}\t{two:.4%}\t{times}")


if __name__ == "__main__":
    typer.run(main)
