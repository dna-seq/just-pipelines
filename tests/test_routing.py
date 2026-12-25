import pytest

from just_pipelines.headers import AlignmentHeader, Sequence
from just_pipelines.routing import Route, route_alignment

REFERENCE = (Sequence("chr1", 100, "aa"), Sequence("chrM", 16, "mm"))


def _header(*sequences: Sequence) -> AlignmentHeader:
    return AlignmentHeader(sequences, "coordinate", frozenset({"s"}), True)


@pytest.mark.parametrize(
    ("header", "route", "reason"),
    [
        (_header(*REFERENCE), Route.REUSE, "every sequence checksum matches"),
        (_header(*REFERENCE, Sequence("chrUn_1_decoy", 5, "dd")), Route.REUSE, "matches"),
        (_header(), Route.REALIGN, "unaligned"),
        (_header(REFERENCE[0]), Route.REALIGN, "lacks chrM"),
        (_header(REFERENCE[0], Sequence("chrM", 16, "other")), Route.REALIGN, "different or unproven"),
        (
            _header(Sequence("chr1", 100, None), Sequence("chrM", 16, None)),
            Route.REALIGN,
            "no sequence checksums",
        ),
        (_header(*REFERENCE, Sequence("chr1_alt", 5, "xx")), Route.REALIGN, "also has chr1_alt"),
    ],
)
def test_reuse_needs_exactly_our_reference(header: AlignmentHeader, route: Route, reason: str) -> None:
    decision = route_alignment(header, REFERENCE)
    assert decision.route == route
    assert reason in decision.reason


def test_realignment_can_be_forced() -> None:
    assert route_alignment(_header(*REFERENCE), REFERENCE, force_realign=True).route == Route.REALIGN
