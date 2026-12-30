"""The metre rule: in a line of verse, a particle takes the form that gives the line its length.

After a vowel, three particles can be written onto the syllable or stand as a syllable of their
own (པའི / པ་ཡི, པས / པ་ཡིས, པའང / པ་ཡང). They mean the same and both are correct, so BoOrtho's
particle rules cannot choose, and a language model hardly can. The metre can: the rule chooses
where the readings differ only in this and exactly one of the two forms fits (ADR 0014).
"""

from __future__ import annotations

from ..particles import has_no_suffix
from ..result import ResolutionTag, RuleTried, RuleUse
from ..tibetan import syllables
from ..unicode import graphical
from .core import Resolved, Situation

RULE = "metre"
_WRITTEN_ON = {"ཡི": "འི", "ཡིས": "ས", "ཡང": "འང"}

NO_FORM_FITS = "neither form of the particle gives the line its length"
BOTH_FIT = "both forms of the particle can give the line its length"


def metre(situation: Situation) -> Resolved | RuleTried | None:
    line = situation.metre
    if line is None or None in line.off:
        return None
    placed = [[graphical(s) for s in syllables(line.left + t + line.right)] for t in situation.texts]
    if len({tuple(p) for p in placed}) < 2 or len({_written_on(p) for p in placed}) > 1:
        return None
    fitting = [i for i, off in enumerate(line.off) if off == 0]
    if not fitting:
        return RuleTried(RULE, NO_FORM_FITS)
    forms = {tuple(placed[i]) for i in fitting}
    if len(forms) > 1:
        return RuleTried(RULE, BOTH_FIT)
    chosen = max(fitting, key=lambda i: (i == 0, situation.support(i), -i))
    used = dict.fromkeys(
        RuleUse(RULE, f"{line.length} syllables", _word(text), _word(situation.texts[chosen]))
        for i, text in enumerate(situation.texts)
        if tuple(placed[i]) not in forms
    )
    return Resolved(chosen, ResolutionTag.RULE_FITS_THE_METRE, tuple(used))


def _written_on(line: list[str]) -> tuple[str, ...]:
    """The syllables of ``line`` with every such particle written onto the syllable before it."""
    out: list[str] = []
    for syllable in line:
        if out and syllable in _WRITTEN_ON and (has_no_suffix(out[-1]) or out[-1].endswith("འ")):
            stem = out.pop()
            if len(stem) > 1:
                stem = stem.removesuffix("འ")
            syllable = stem + _WRITTEN_ON[syllable]
        out.append(syllable)
    return tuple(out)


def _word(text: str) -> str:
    return text.strip("་༌ \n\t")
