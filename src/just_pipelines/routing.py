"""Decide for each sample whether its alignment is reused or its reads are aligned again."""

from dataclasses import dataclass
from enum import StrEnum

from just_pipelines.headers import AlignmentHeader, Sequence


class Route(StrEnum):
    FASTQ = "fastq"
    REALIGN = "realign"
    REUSE = "reuse"
    SIGNAL = "signal"


@dataclass(frozen=True)
class Decision:
    route: Route
    reason: str


def _some(names: list[str]) -> str:
    return ", ".join(names[:3]) + (f" and {len(names) - 3} more" if len(names) > 3 else "")


def route_alignment(
    header: AlignmentHeader, reference: tuple[Sequence, ...], force_realign: bool = False
) -> Decision:
    """Reuse an alignment only when it was made on exactly our reference.

    Every reference sequence, mitochondria included, must be in the file with the same checksum.
    Extra decoy sequences are harmless. Any other extra sequence, such as an ALT contig, may hold
    reads that belong on our reference, so those files are aligned again.
    """
    if not header.sequences:
        return Decision(Route.REALIGN, "the file holds unaligned reads")
    if force_realign:
        return Decision(Route.REALIGN, "realignment was requested")
    if all(s.md5 is None for s in header.sequences):
        return Decision(Route.REALIGN, "the header has no sequence checksums, so its reference is unproven")

    in_file = {s.name: s for s in header.sequences}
    missing = [s.name for s in reference if s.name not in in_file]
    if missing:
        return Decision(Route.REALIGN, f"the file's reference lacks {_some(missing)}")
    different = [s.name for s in reference if in_file[s.name].md5 != s.md5]
    if different:
        return Decision(Route.REALIGN, f"different or unproven sequence for {_some(different)}")
    ours = {s.name for s in reference}
    extra = [n for n in in_file if n not in ours and not n.endswith("_decoy")]
    if extra:
        return Decision(Route.REALIGN, f"the file's reference also has {_some(extra)}")
    return Decision(Route.REUSE, "same reference, every sequence checksum matches")
