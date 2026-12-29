"""Suggesting the witness to start from."""

import pytest

from bocritic import Collation, check_witnesses, propose_edition, suggest_base

from .demos import DEMOS, load_demo


@pytest.fixture(scope="module", params=DEMOS)
def demo(request):
    loaded = load_demo(request.param)
    return Collation.from_alignment(loaded.alignment, loaded.texts, loaded.sigla)


def test_the_first_candidate_needs_the_fewest_corrections(demo):
    edition = propose_edition(demo)
    choice = suggest_base(edition)

    assert choice.suggested == choice.candidates[0].siglum
    assert sorted(c.siglum for c in choice.candidates) == sorted(demo.sigla)
    counts = [c.corrections for c in choice.candidates]
    assert counts == sorted(counts)
    for candidate in choice.candidates:
        changed = [n for n in edition.notes if any(candidate.siglum in r.sigla and not r.chosen for r in n.readings)]
        assert candidate.corrections == sum(not n.review for n in changed)
        assert candidate.unsure == sum(n.review for n in changed)


def test_a_witness_that_is_not_the_whole_text_comes_last(demo):
    edition = propose_edition(demo)
    best = suggest_base(edition).suggested
    texts = [t[: len(t) // 4] if s == best else t for s, t in zip(demo.sigla, demo.texts)]
    choice = suggest_base(edition, check_witnesses(texts, demo.sigla))

    assert choice.candidates[-1].siglum == best
    assert choice.candidates[-1].match.value == "part_of_text"
    assert choice.to_dict()["suggested"] == choice.suggested != best


def test_the_check_must_be_of_the_same_witnesses(demo):
    with pytest.raises(ValueError, match="same witnesses"):
        suggest_base(propose_edition(demo), check_witnesses(demo.texts[:2], demo.sigla[:2]))
