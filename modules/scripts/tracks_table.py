"""Join the descriptions of all coverage tracks with the sample sheet, and list the names that UCSC gives the contigs.

tracks_table.py GENOME_TOML REFERENCE_DIR OUT_TRACKS OUT_NAMES SHEET PART...

SHEET is results/samples.tsv, which has the notes about the samples (columns note_...).

A PART describes the tracks of one sample: sample, file, counted, strand, places, several_places (in words, how a read
that fits several places counts), duplicates (in words), library_size, assay, and more if the pipeline knows more. If a part has the column `role` (ip or input), the table also says which samples an
input belongs to. Where a part and the sample sheet have the same column, the part is right: it knows
what was found from the reads.
"""

import re
import sys
import tomllib
from pathlib import Path

import polars as pl

NOT_ABOUT_THE_SAMPLE = ["reads1", "reads2", "alignment", "signal", "reference"]  # its files
ACCESSION = re.compile(r"[A-Z]+_?[0-9]{5,}\.[0-9]+$")  # NC_073302.1, CM050753.1


def read(path: Path) -> pl.DataFrame:
    return pl.read_csv(path, separator="\t", infer_schema=False, quote_char=None)


def describe(parts: list[pl.DataFrame], samples: pl.DataFrame) -> pl.DataFrame:
    tracks = pl.concat(parts)
    known = [c for c in samples.columns if c != "sample" and c in tracks.columns]
    sheet = samples.drop(*NOT_ABOUT_THE_SAMPLE, *known, strict=False)
    joined = tracks.join(sheet, on="sample", how="left", maintain_order="left")
    if "control" in joined.columns:  # treatment and control are two files; this names the second one
        # A sample can have several tracks: the control of a track is the one of the same strand and places.
        same = [c for c in ("strand", "places") if len(tracks) > tracks["sample"].n_unique()]
        files = tracks.select(*same, control="sample", control_file="file")
        joined = joined.join(files, on=["control", *same], how="left", maintain_order="left")
        if "role" in tracks.columns:
            named = samples.filter(pl.col("control").is_in(tracks["sample"].implode()))
            belongs = named.group_by(sample="control", maintain_order=True).agg(
                input_of=pl.col("sample").str.join(",")
            )
            joined = joined.join(belongs, on="sample", how="left", maintain_order="left")
    return joined.with_columns(pl.all().replace("", None).fill_null("-"))


def ucsc_name(contig: str, genome: dict) -> str:
    """Chromosomes get `chr`. The names of other sequences cannot be worked out, so they stay.

    A genome whose chromosomes have accessions for names has the same names at UCSC.
    """
    if contig.startswith("chr") or ACCESSION.match(contig):
        return contig
    if contig == genome["mito_contig"]:
        return "chrM"
    if contig in (genome.get("x_contig"), genome.get("y_contig")) or re.match(
        genome["autosome_pattern"], contig
    ):
        return f"chr{contig}"
    return contig


def main() -> None:
    genome_file, reference, out_tracks, out_names, samples, *parts = map(Path, sys.argv[1:])
    table = describe([read(part) for part in parts], read(samples))
    table.write_csv(out_tracks, separator="\t")
    genome = tomllib.loads(genome_file.read_text())
    contigs = [
        line.split("\t")[0]
        for name in ("nuclear.bed", "mito.bed")
        for line in (reference / name).read_text().splitlines()
    ]
    names = pl.DataFrame({"name": contigs, "ucsc": [ucsc_name(contig, genome) for contig in contigs]})
    names.write_csv(out_names, separator="\t")
    print(f"{len(table)} tracks, {len(names)} contigs")


if __name__ == "__main__":
    main()
