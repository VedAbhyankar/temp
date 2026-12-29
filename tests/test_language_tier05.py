"""Sprint K7 of docs/project/plans/language_spec.md (sections 2.8, 12.3 and 12.5): Tier 5's construct rows of the table.

The file simulation/language/tables/constructs/tier05.toml loads with the four rows gravitation, spring, remove_spring and
formulation. gravitation and formulation carry tier 5 (A5.1, A5.12); spring and remove_spring carry tier 9 (A9.1, A9.17),
the coordinator's ruling of section 12.5 (note 163, item 3). Each example matches its form through the matcher; each call
names the Scene method with the parameters that method takes; each program of the Tier 5 corpus that checks lowers to the
calls of its rows.

The examples are read as in test_language_tier01.py, through the same stand-in for the parser (B10, B11).
"""

import inspect
from pathlib import Path

import pytest

from simulation.language.lowering import lower
from simulation.language.checker import signatures
from simulation.language.frontend import tables
from simulation.language.frontend.syntax import TokenKind
from simulation.scene import Scene
from tests.test_language_tier00 import _construct, _lines
from tests.test_language_tier01 import _program

CONSTRUCTS = tables.CONSTRUCTS
CORPUS = Path(__file__).resolve().parents[1] / "worlds" / "tier5"
ROWS = ("gravitation", "spring", "remove_spring", "formulation", "phase_patch")
TIERS = {"gravitation": ("5", "A5.1"), "spring": ("9", "A9.1"), "remove_spring": ("9", "A9.17"),
         "formulation": ("5", "A5.12"), "phase_patch": ("5", "A5.44")}
METHODS = {"gravitation": "set_gravitation", "spring": "add_spring", "remove_spring": "remove_spring",
           "formulation": "set_formulation", "phase_patch": "show_phase_patch"}


@pytest.fixture(scope="module")
def table():
    return tables.load_constructs(CONSTRUCTS)


def test_the_four_rows_are_in_the_tier05_file_with_their_tier_assumption_and_phase(table):
    for word in ROWS:
        row = table.top[word]
        assert "tier05.toml" in row.where, word
        assert (row.tier, row.assumption) == TIERS[word], word
        assert row.built and row.example, word
        assert row.block == (("stiffness", "rest_length", "cubic") if word == "spring" else ()), word
        assert row.owner is None, word
    assert table.properties[("spring", "stiffness")].tier == "9"
    assert table.properties[("spring", "rest_length")].slots["rest_length"]["required"] is False
    assert {word for word, row in table.top.items() if "tier05.toml" in row.where} == set(ROWS)


def test_the_spring_rows_keep_hooke_s_tier_nine_by_the_ruling(table):
    assert table.top["spring"].tier == "9" and table.top["remove_spring"].tier == "9"
    assert table.top["gravitation"].tier == "5" and table.top["formulation"].tier == "5"


def test_the_phases_follow_the_construct_table_settings_declarations_and_schedules(table):
    assert table.top["gravitation"].phase == 2 and table.top["gravitation"].once is True
    assert table.top["formulation"].phase == 2 and table.top["formulation"].once is False
    assert table.top["spring"].phase == 3 and table.top["spring"].once is False
    assert table.top["remove_spring"].phase == 4 and table.top["remove_spring"].once is False


def test_the_gravitation_switch_is_off_by_default_and_on_or_off_when_stated(table):
    row = table.top["gravitation"]
    assert row.slots["switch"]["type"] == "switch"
    assert row.slots["switch"]["default"] == "off" and row.slots["switch"]["assumption"] == "A5.1"
    assert row.forms == ("gravitation <switch>",)


def test_the_formulation_words_are_the_engine_s_and_the_fields_it_names(table):
    row = table.top["formulation"]
    assert {" ".join(alt) for alt in signatures.word_alternatives(row.slots["formulation"]["type"])} == {"force",
                                                                                                    "potential"}
    assert {" ".join(alt) for alt in signatures.word_alternatives(row.slots["field"]["type"])} == {"gravitation",
                                                                                                  "planet"}


@pytest.mark.parametrize("word", ROWS)
def test_the_example_matches_its_form_through_the_matcher(table, word):
    constructs = [c for c in _program(table.top[word].example) if c.word.text == word]
    assert constructs, word
    for construct in constructs:
        assert signatures.check(construct, table, "example.scene") == [], word


@pytest.mark.parametrize("text", ["gravitation", "remove_spring", "formulation gravitation"])
def test_a_phrase_no_form_derives_is_refused_by_the_matcher(table, text):
    errors = signatures.check(_program(text)[0], table, "example.scene")
    assert [error.code for error in errors] == ["E220"], text


@pytest.mark.parametrize("word", ROWS)
def test_each_call_names_the_scene_method_and_the_parameters_it_takes(table, word):
    parameters = [name for name in inspect.signature(getattr(Scene, METHODS[word])).parameters if name != "self"]
    row = table.top[word]
    assert row.calls, word
    for call in row.calls:
        assert call["method"] == METHODS[word], word
        assert set(call["args"]) <= set(parameters), (word, call["args"])


def test_the_spring_calls_take_the_second_body_or_the_anchor_and_the_scene_s_parameters(table):
    calls = table.top["spring"].calls
    assert [call["when"] for call in calls] == ["second", "point"]
    assert calls[0]["args"]["second_id"] == "second" and "anchor" not in calls[0]["args"]
    assert calls[1]["args"]["anchor"] == "point" and "second_id" not in calls[1]["args"]


def test_the_corpus_programs_that_check_lower_and_their_calls_are_scene_methods(table):
    lowered, waiting = [], []
    for path in sorted(CORPUS.glob("*.scene")):
        try:
            form = lower.lower(path.read_text(encoding="utf-8"), file=path.name, table=table, folder=path.parent)
        except lower.LowerError:
            waiting.append(path.name)
            continue
        for call in form.calls:
            assert callable(getattr(Scene, call.method, None)), (path.name, call.method)
        lowered.append(path.name)
    assert "NEWTONS_CANNON.scene" in lowered and "ADAMS_PLANET.scene" in lowered
    assert len(lowered) + len(waiting) == len(list(CORPUS.glob("*.scene")))


def test_every_gravitation_line_of_the_tier5_corpus_checks_against_its_row(table):
    matched = 0
    for path in sorted(CORPUS.glob("*.scene")):
        for depth, tokens in _lines(path.read_text(encoding="utf-8")):
            if depth == 0 and tokens[0].kind is TokenKind.NAME and tokens[0].text == "gravitation":
                matched += 1
                assert signatures.check(_construct(tokens), table, path.name) == [], (path.name, tokens)
    assert matched >= 1


def test_gravitation_on_and_off_lower_to_set_gravitation_with_the_switch(table):
    from simulation.language.lowering import form as F

    for word, value in (("on", True), ("off", False)):
        text = f'scene "pull"\naxes 2\ntier 5\ngravitation {word}\nstop at 1.0 s\n'
        form = lower.lower(text, file="pull.scene", table=table)
        calls = [call for call in form.calls if call.method == "set_gravitation"]
        assert len(calls) == 1, word
        assert calls[0].args["on"].value == F.Switch(value), word


def test_formulation_lowers_to_set_formulation_with_its_field_and_word(table):
    from simulation.language.lowering import form as F

    text = 'scene "law"\naxes 2\ntier 5\nformulation gravitation potential\nstop at 1.0 s\n'
    calls = [call for call in lower.lower(text, file="law.scene", table=table).calls
             if call.method == "set_formulation"]
    assert len(calls) == 1
    assert calls[0].args["name"].value == F.Word("gravitation")
    assert calls[0].args["formulation"].value == F.Word("potential")
