"""Collation: both shapes of input give the same kind of variant locations."""

import pytest

from bocritic import Collation, propose_edition
from bocritic.reader import Reading, VariantLocation

from .demos import DEMOS, load_demo

SIGLA = ["A", "B", "C"]


def alignment(*rows):
    """An alignment from rows of one string (or ``None``) per witness, and the witnesses' texts."""
    texts = [""] * len(rows[0])
    spans = []
    for row in rows:
        cells = []
        for w, token in enumerate(row):
            start = len(texts[w])
            texts[w] += token or ""
            cells.append(None if token is None else (start, len(texts[w])))
        spans.append(cells)
    return spans, texts


def readings(collation):
    return [
        [(r.text, "".join(collation.sigla[w] for w in r.witnesses)) for r in location.readings]
        for location in collation.locations
    ]


def test_differing_rows_are_split_on_a_syllable_the_alignment_paired_off_wrongly():
    rows, texts = alignment(("ཀ་",) * 3, ("ཁ་", "ག་", "ཁ་"), ("ང་", None, "ང་"), (None, "ང་", None), ("ཅ་", "ཅ་", "ཆ་"))

    assert readings(Collation.from_alignment(rows, texts, SIGLA)) == [
        [("ཁ་", "AC"), ("ག་", "B")],
        [("ཅ་", "AB"), ("ཆ་", "C")],
    ]


def test_changes_to_syllables_next_to_each_other_are_one_location():
    rows, texts = alignment(("ཀ་",) * 3, ("ཁ་", "ག་", "ཁ་"), ("ང་", "ང་", "ཅ་"), ("ཉ།",) * 3)

    assert readings(Collation.from_alignment(rows, texts, SIGLA)) == [
        [("ཁ་ང་", "A"), ("ག་ང་", "B"), ("ཁ་ཅ་", "C")],
    ]


def test_the_punctuation_around_a_changed_syllable_is_a_location_of_its_own():
    rows, texts = alignment(("ཀ་", "ཀ་", "ཀ་"), ("ཁ། །", "ག།", "ཁ། །"), ("ང་", "ང་", "ང་"))

    assert readings(Collation.from_alignment(rows, texts, SIGLA)) == [
        [("ཁ", "AC"), ("ག", "B")],
        [("། །", "AC"), ("།", "B")],
    ]


def test_an_omission_and_an_addition_have_an_empty_span_where_the_text_would_go():
    rows, texts = alignment(
        ("ཀ་", "ཀ་", "ཀ་"), ("ཁ་", None, "ཁ་"), ("ང་", "ང་", "ང་"), (None, None, "ཅ་"), ("ཉ་", "ཉ་", "ཉ་")
    )

    omission, addition = Collation.from_alignment(rows, texts, SIGLA).locations

    assert omission.spans == ((2, 4), (2, 2), (2, 4))
    assert addition.spans == ((6, 6), (4, 4), (6, 8))
    assert addition.base_span == (6, 6)


@pytest.mark.parametrize("key, count", [("tilo-naro", 907), ("zab-mo-nang-don", 5936), ("zla-od-gzhon-nu", 504)])
def test_the_demos_have_the_locations_pydurma_ui_finds(key, count):
    demo = load_demo(key)
    collation = Collation.from_alignment(demo.alignment, demo.texts, demo.sigla)

    assert len(collation.locations) == count


@pytest.mark.parametrize("key", DEMOS)
@pytest.mark.parametrize("shape", ["alignment", "matrix"])
def test_every_witness_is_its_base_text_with_its_own_readings_put_in(key, shape):
    demo = load_demo(key)
    collation = getattr(Collation, f"from_{shape}")(getattr(demo, shape), demo.texts, demo.sigla)

    for w, text in enumerate(demo.texts):
        rebuilt, cursor = [], 0
        for location in collation.locations:
            start, end = location.base_span
            rebuilt += [demo.texts[0][cursor:start], *(r.text for r in location.readings if w in r.witnesses)]
            cursor = end
        assert "".join([*rebuilt, demo.texts[0][cursor:]]) == text


def test_an_edition_is_proposed_from_an_alignment():
    rows, texts = alignment(("ཀ་", "ཀ་", "ཀ་"), ("ཁ་", "ག་", "ག་"), ("ང་", "ང་", "ང་"), ("ཉ་", "ཉ་", "ཅ་"), ("མ།",) * 3)

    edition = propose_edition(Collation.from_alignment(rows, texts, SIGLA))

    assert edition.text == "ཀ་ག་ང་ཉ་མ།"
    assert len(edition.notes) == 2


@pytest.mark.parametrize(
    "rows, message",
    [
        ([[(0, 2), (0, 2)], [(2, 4), (3, 4)]], "row 1, witness B.*does not follow on"),
        ([[(0, 2), (0, 2)]], "witness A: the alignment ends at 2, its text at 4"),
        ([[(0, 4)]], "row 0 has 1 cells for 2 witnesses"),
    ],
)
def test_an_alignment_that_loses_text_is_refused(rows, message):
    with pytest.raises(ValueError, match=message):
        Collation.from_alignment(rows, ["ཀ་ཁ་", "ཀ་ཁ་"], ["A", "B"])


def test_the_callers_own_locations_give_the_same_edition():
    collation = Collation.from_alignment(*alignment(("ཀ་", "ཀ་", "ཀ་"), ("ཁ་", "ག་", "ག་"), ("ང་", "ང་", "ང་")), SIGLA)
    given = Collation.from_locations(collation.locations, collation.texts, collation.sigla)
    assert given == collation
    assert propose_edition(given) == propose_edition(collation)


def test_the_caller_can_count_a_witness_for_the_base():
    texts = ["ཀ་ཁ་ང་", "ཀ་ཁ།ང་", "ཀ་ག་ང་"]
    location = VariantLocation((1,), (Reading("ཁ་", (0, 1)), Reading("ག་", (2,))), ((2, 4),) * 3)
    [note] = propose_edition(Collation.from_locations([location], texts, ["A", "B", "C"])).notes
    assert [r.sigla for r in note.readings] == [("A", "B"), ("C",)]


@pytest.mark.parametrize(
    "witnesses, spans, message",
    [
        (((0, 1), (1,)), ((2, 4), (2, 4)), "each witness must have exactly one reading"),
        (((0,), (1,)), ((2, 4),), "1 spans for 2 witnesses"),
        (((0,), (1,)), ((2, 4), (2, 9)), "witness B: \\(2, 9\\) is outside its text"),
        (((1,), (0,)), ((2, 4), (2, 4)), "the base witness's reading must come first"),
    ],
)
def test_locations_that_do_not_match_the_texts_are_refused(witnesses, spans, message):
    location = VariantLocation((1,), tuple(Reading(str(i), ws) for i, ws in enumerate(witnesses)), spans)
    with pytest.raises(ValueError, match=message):
        Collation.from_locations([location], ["ཀ་ཁ་", "ཀ་ག་"], ["A", "B"])


def test_locations_out_of_order_are_refused():
    location = VariantLocation((1,), (Reading("ཁ་", (0,)), Reading("ག་", (1,))), ((2, 4), (2, 4)))
    with pytest.raises(ValueError, match="before the end of the previous one"):
        Collation.from_locations([location, location], ["ཀ་ཁ་", "ཀ་ག་"], ["A", "B"])
