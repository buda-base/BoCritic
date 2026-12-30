"""In verse the metre chooses between two correct forms of a particle, and is shown everywhere else (ADR 0014)."""

from bocritic import Collation, CriticalEdition, propose_edition
from bocritic.result import RuleTried, RuleUse

from .collation import collation

LINE = "སངས་རྒྱས་ཆོས་དང་དགེ་འདུན་ལ། །"


def edition(*rows, before=(LINE, LINE), after=(LINE, LINE)):
    width = len(rows[0])
    matrix, texts = collation(*((line,) * width for line in before), *rows, *((line,) * width for line in after))
    return propose_edition(Collation.from_matrix(matrix, texts, ["A", "B", "C"][:width]))


def test_the_form_that_gives_the_line_its_length_beats_the_other_in_two_witnesses():
    result = edition(("རྒྱལ་",) * 3, ("བའི་", "བའི་", "བ་ཡི་"), ("བཀའ་བཞིན་བྱེད་པ། །",) * 3)

    [note] = result.notes
    assert note.tag == "rule/fits_the_metre"
    assert note.metre == 7
    assert [(r.text, r.metre_off, r.chosen) for r in note.readings] == [("བའི་", 1, False), ("བ་ཡི་", 0, True)]
    assert note.rules_used == (RuleUse("metre", "7 syllables", "བའི", "བ་ཡི"),)
    assert result.metre_breaks == ()


def test_the_form_written_onto_the_syllable_is_chosen_where_the_other_is_one_too_many():
    result = edition(("བླ་",) * 3, ("མ་ཡིས་", "མ་ཡིས་", "མས་"), ("བཀའ་དྲིན་གནང་བ་ན། །",) * 3)

    [note] = result.notes
    assert note.tag == "rule/fits_the_metre"
    assert [(r.text, r.metre_off, r.chosen) for r in note.readings] == [("མ་ཡིས་", -1, False), ("མས་", 0, True)]


def test_in_prose_the_same_readings_are_weighed():
    result = edition(
        ("རྒྱལ་",) * 3,
        ("བའི་", "བའི་", "བ་ཡི་"),
        ("བཀའ་བཞིན་བྱེད་པ། །",) * 3,
        before=("ཀ་ཁ་ག། །", LINE),
    )

    [note] = result.notes
    assert note.tag.weighed
    assert note.metre is None and {r.metre_off for r in note.readings} == {None}


def test_where_neither_form_fits_the_location_is_weighed_and_says_so():
    result = edition(("རྒྱལ་",) * 3, ("བའི་", "བའི་", "བ་ཡི་"), ("བཀའ་བཞིན། །",) * 3)

    [note] = result.notes
    assert note.tag.weighed
    assert note.rules_tried[-1] == RuleTried("metre", "neither form of the particle gives the line its length")


def test_readings_that_differ_in_more_than_the_form_are_weighed_with_the_metre_shown():
    result = edition(("རྒྱལ་བའི་བཀའ་",) * 3, ("བཞིན་", "བཞིན་དུ་", "བཞིན་"), ("བྱེད་པ། །",) * 3)

    [note] = result.notes
    assert note.tag.weighed
    assert [(r.text, r.metre_off, r.chosen) for r in note.readings] == [("བཞིན་", 1, True), ("བཞིན་དུ་", 0, False)]


def test_a_line_of_the_critical_text_that_is_too_short_is_listed():
    short = "རྒྱལ་བའི་བཀའ་བཞིན་བྱེད། །"
    result = edition((short, short), ("",) * 2, before=(LINE, LINE), after=(LINE, LINE))

    [found] = result.metre_breaks
    assert result.text[found.start : found.end] == "རྒྱལ་བའི་བཀའ་བཞིན་བྱེད"
    assert (found.length, found.off) == (7, 2)


def test_the_metre_survives_a_round_trip_and_older_results_still_load():
    result = edition(("རྒྱལ་",) * 3, ("བའི་", "བའི་", "བ་ཡི་"), ("བཀའ་བཞིན་བྱེད་པ། །",) * 3)
    data = result.to_dict()

    assert CriticalEdition.from_json(result.to_json()) == result
    del data["metre_breaks"], data["notes"][0]["metre"]
    for reading in data["notes"][0]["readings"]:
        del reading["metre_off"]
    assert CriticalEdition.from_dict(data).notes[0].metre is None
