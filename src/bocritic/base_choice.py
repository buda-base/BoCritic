"""Which witness to start an edition from: the one the proposed edition changes least.

One run says it for every witness: at each location, the witnesses that don't have the chosen reading
would need a correction there. The number does not depend on the base witness of the run, except where
the scores are equal and the base witness's reading is kept.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .result import CriticalEdition, Note, encode
from .witness_check import WitnessCheck, WitnessMatch

# A witness that is one of these is suggested only when none is anything else: a fragment needs few
# corrections and is a poor start.
_POOR_START = {
    WitnessMatch.PART_OF_TEXT,
    WitnessMatch.CONTAINS_MORE,
    WitnessMatch.DIFFERENT_TEXT,
    WitnessMatch.TOO_SHORT,
}


@dataclass(frozen=True)
class BaseCandidate:
    """``corrections`` are the locations where the edition surely has another reading than this witness,
    ``unsure`` those where it does and a reviewer should look first (``Note.review``)."""

    siglum: str
    corrections: int
    unsure: int
    match: WitnessMatch | None = None


@dataclass(frozen=True)
class BaseChoice:
    """The witnesses, the best start first."""

    candidates: tuple[BaseCandidate, ...]

    @property
    def suggested(self) -> str:
        return self.candidates[0].siglum

    def to_dict(self) -> dict[str, Any]:
        return {**encode(self), "suggested": self.suggested}


def suggest_base(edition: CriticalEdition, check: WitnessCheck | None = None) -> BaseChoice:
    """Rank the witnesses of ``edition`` by how little it changes them. With ``check``, those that are
    not a whole version of the text come last."""
    if check is not None and [w.siglum for w in check.witnesses] != list(edition.sigla):
        raise ValueError("the witness check and the edition don't have the same witnesses")
    matches = {w.siglum: w.match for w in check.witnesses} if check is not None else {}
    corrections = dict.fromkeys(edition.sigla, 0)
    unsure = dict.fromkeys(edition.sigla, 0)
    for note in edition.notes:
        counts = unsure if note.review else corrections
        for siglum in _changed(note):
            counts[siglum] += 1
    candidates = [BaseCandidate(s, corrections[s], unsure[s], matches.get(s)) for s in edition.sigla]
    candidates.sort(key=lambda c: (c.match in _POOR_START, c.corrections, c.unsure))
    return BaseChoice(tuple(candidates))


def _changed(note: Note) -> list[str]:
    """The witnesses whose reading is not the chosen one."""
    return [siglum for reading in note.readings if not reading.chosen for siglum in reading.sigla]
