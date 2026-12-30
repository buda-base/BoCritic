"""The metre: how long a line of verse should be, and how long each reading makes it (ADR 0014).

The rule for what a line is, how its syllables are counted and which length its neighbours call
for is BoOrtho's (``verse_lines``, ``verse_length``). Here it is applied to the readings at a variant location,
each put in the base witness's line, and to the lines of the critical text.
"""

from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass

from boortho import verse_length, verse_lines

from .reader import VariantLocation
from .result import MetreBreak


@dataclass(frozen=True)
class LineMetre:
    """The line of verse a location is in. ``length`` is how many syllables it should have, and
    ``off`` how many each reading makes it lack (below 0: how many it has too many), 0 when it has
    its length. ``left`` and ``right`` are the base witness's line before and after the location."""

    length: int
    off: tuple[int | None, ...]  # None for a reading that isn't within one line
    left: str
    right: str


class Verse:
    """The base witness's lines, to look up the metre at a location."""

    def __init__(self, text: str) -> None:
        self.text = text
        self.lines = verse_lines(text)
        self._starts = [line.start for line in self.lines]

    def at(self, location: VariantLocation) -> LineMetre | None:
        """The metre at ``location``; None where there is none (prose), or where the location isn't
        within one line."""
        start, end = location.base_span
        index = bisect_right(self._starts, start) - 1
        if index < 0 or end > self.lines[index].end:
            return None
        length = verse_length(self.lines, index)
        if length is None:
            return None
        line = self.lines[index]
        left, right = self.text[line.start : start], self.text[end : line.end]
        return LineMetre(length, tuple(_off(left, r.text, right, length) for r in location.readings), left, right)


def _off(left: str, reading: str, right: str, length: int) -> int | None:
    placed = verse_lines(left + reading + right)
    return placed[0].off(length) if len(placed) == 1 and placed[0].end == len(left + reading + right) else None


def metre_breaks(text: str) -> tuple[MetreBreak, ...]:
    """The lines of ``text`` that haven't the length the lines around them call for."""
    found = verse_lines(text)
    breaks = []
    for index, line in enumerate(found):
        length = verse_length(found, index)
        if length is not None and (off := line.off(length)):
            start, end = line.syllables[0][0], line.syllables[-1][1]
            breaks.append(MetreBreak(start, end, length, off))
    return tuple(breaks)
