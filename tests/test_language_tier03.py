"""Sprint K5 of docs/project/plans/language_spec.md (sections 12.3 and 12.5): Tier 3's rows of the construct table.

The file simulation/language/tables/constructs/tier03.toml loads with the four rows of Tier 3, gravity (the uniform field,
A2.14), switch (the fields of the environment, A5.15), unregister (A5.15) and heat_bath (the bath, A3.13). Each row's
tier, assumption, phase and once are as the spec's table and I6 give them; each form matches its example through
signatures.check; each call names a Scene method with the parameters it takes; each example lowers, in a program with its
setting, to the calls its row gives; and a phrase no form derives is refused (E220). The tier 3 corpus is checked by
tools/world.py check and by the parity gate.

The examples are read as in test_language_tier00.py and test_language_tier01.py, through the same stand-in for the parser.
"""

import inspect
from collections import Counter

import pytest

from simulation.language.lowering import lower
from simulation.language.checker import signatures
from simulation.language.frontend import tables
from simulation.scene import Scene
from tests.test_language_tier00 import _construct, _lines

CONSTRUCTS = tables.CONSTRUCTS
TIER3 = ("gravity", "switch", "unregister", "heat_bath")
FIELD_WORDS = {"planet": ("3", "A5.15", "planet"), "uniform_field": ("3", "A5.15", "uniform field"),
               "gravitation": ("5", "A5.1", "gravitation")}
PHASES = {"gravity": 2, "switch": 5, "unregister": 4, "heat_bath": 2}
ONCE = {"gravity": True, "switch": False, "unregister": False, "heat_bath": True}
ASSUMPTIONS = {"gravity": "A2.14", "switch": "A5.15", "unregister": "A5.15", "heat_bath": "A3.13"}
METHODS = {  # each row's Scene method, and the parameters it takes
    "gravity": ("set_gravity", ["field"]),
    "switch": ("set_field_on", ["name", "on"]),
    "unregister": ("unregister", ["name", "object_id"]),
    "heat_bath": ("set_heat_bath", ["capacity"]),
}


@pytest.fixture(scope="module")
def table():
    return tables.load_constructs(CONSTRUCTS)


def _program(text):
    """The top-level constructs of an example (its own header is added), each with its property lines as its block."""
    lines = _lines(text + "\n")
    tops = []
    for depth, tokens in lines:
        if depth == 0:
            tops.append([tokens, []])
        else:
            tops[-1][1].append(tokens)
    return tuple(_construct(tokens, [_construct(child) for child in children]) for tokens, children in tops)


def _lowered(setup, line):
    """The calls a program lowers to: its header, the setting it needs, a body Ball, then the construct line."""
    text = ("scene \"Tier 3\"\naxes 2\ntier 3\nstep 0.001 s\n" + setup +
            "\nbody Ball\n  mass 1.0 kg\n  place (0.0, 0.0) m\n  velocity (0.0, 0.0) m/s\n" + line + "\nstop at 1.0 s\n")
    return [(call.method, call.phase, tuple(sorted(call.args))) for call in lower.lower(text, file="tier3.scene").calls]


# ---- the rows: tier, assumption, phase, once, and the file that holds them ---------------------------------------------

def test_the_four_rows_load_from_the_tier3_file_with_their_tier_assumption_phase_and_once(table):
    for word in TIER3:
        row = table.top[word]
        assert "tier03.toml" in row.where, (word, row.where)
        assert row.tier == "3", word
        assert row.assumption == ASSUMPTIONS[word], word
        assert row.phase == PHASES[word], word
        assert row.once is ONCE[word], word
        assert row.built and row.example, word
    assert {word for word, r in table.top.items() if "tier03.toml" in r.where} == set(TIER3)


def test_each_row_has_one_form_whose_holes_name_its_slots(table):
    expected = {
        "gravity": ("gravity <g>",),
        "switch": ("switch <field> <state> [ from <time> ]",),
        "unregister": ("unregister <body> from <field>",),
        "heat_bath": ("heat_bath <capacity>",),
    }
    for word, forms in expected.items():
        row = table.top[word]
        assert row.forms == forms, word
        assert row.block == () and row.owner is None, word


def test_the_switch_field_is_one_of_the_two_fields_the_scene_makes_at_this_tier(table):
    for word in ("switch", "unregister"):
        slot = table.top[word].slots["field"]
        assert slot["type"] == "word: planet | uniform_field | gravitation", word
        assert {w: (v["tier"], v["assumption"], v["engine"]) for w, v in slot["words"].items()} == FIELD_WORDS, word
        names = {" ".join(alternative) for alternative in signatures.word_alternatives(slot["type"])}
        assert names == {"planet", "uniform_field", "gravitation"}, word


def test_the_switch_state_is_a_switch_and_the_moment_is_optional_with_no_default(table):
    row = table.top["switch"]
    assert row.slots["state"]["type"] == "switch" and row.slots["state"]["required"] is True
    assert row.slots["time"]["type"] == "quantity s" and row.slots["time"]["required"] is False
    assert "default" not in row.slots["time"]


# ---- the examples: each form matches its example through the matcher ---------------------------------------------------

@pytest.mark.parametrize("word", TIER3)
def test_each_example_matches_its_form_through_the_matcher(table, word):
    constructs = _program(table.top[word].example)
    assert [construct.word.text for construct in constructs] == [word]
    assert signatures.check(constructs[0], table, "example.scene") == []


@pytest.mark.parametrize("text", ["gravity", "switch planet", "switch planet off from", "unregister Ball", "heat_bath"])
def test_a_phrase_no_form_derives_is_refused_by_the_matcher(table, text):
    errors = signatures.check(_program(text)[0], table, "example.scene")
    assert errors and {error.code for error in errors} <= {"E220", "E412", "E413", "E418"}, text


def test_a_switch_of_a_field_no_row_names_is_refused_as_a_phrase_no_form_derives(table):
    errors = signatures.check(_program("switch magnetism on")[0], table, "example.scene")
    assert [error.code for error in errors] == ["E220"]


# ---- the calls: each names its Scene method and the parameters that method takes ---------------------------------------

@pytest.mark.parametrize("word", TIER3)
def test_each_row_names_its_scene_method_and_the_parameters_it_takes(table, word):
    method, parameters = METHODS[word]
    assert callable(getattr(Scene, method)), method
    assert [name for name in inspect.signature(getattr(Scene, method)).parameters if name != "self"] == parameters
    for call in table.top[word].calls:
        assert call["method"] in {method, "schedule_field"} and set(call["args"]) <= set(parameters) | {"time"}, call


def test_switch_takes_set_field_on_without_a_moment_and_schedule_field_with_one(table):
    calls = table.top["switch"].calls
    assert [call["method"] for call in calls] == ["set_field_on", "schedule_field"]
    assert calls[0]["unless"] == "time" and "when" not in calls[0]
    assert calls[1]["when"] == "time" and calls[1]["args"] == {"name": "field", "time": "time", "on": "state"}
    assert inspect.signature(Scene.schedule_field).parameters.keys() >= {"self", "name", "time", "on"}


def test_unregister_names_the_body_by_its_object_id_and_the_field_by_its_name(table):
    (call,) = table.top["unregister"].calls
    assert call == {"method": "unregister", "args": {"name": "field", "object_id": "body"}}


# ---- the lowering: each example, in its program, makes the calls its row gives ------------------------------------------

def test_gravity_lowers_to_set_gravity_in_phase_2_before_the_bodies():
    calls = _lowered("", "gravity (0.0, -9.8) m/s^2")
    assert ("set_gravity", 2, ("field",)) in calls
    assert calls.index(("set_gravity", 2, ("field",))) < [c[0] for c in calls].index("add_body")


def test_switch_without_a_moment_lowers_to_set_field_on_and_with_one_to_schedule_field():
    setup = "planet earth"
    now = _lowered(setup, "switch planet off")
    assert ("set_field_on", 5, ("name", "on")) in now
    assert not any(method == "schedule_field" for method, _, _ in now)
    later = _lowered(setup, "switch planet off from 1.0 s")
    assert ("schedule_field", 5, ("name", "on", "time")) in later
    assert not any(method == "set_field_on" for method, _, _ in later)


def test_unregister_lowers_to_unregister_after_its_body_in_phase_4():
    calls = _lowered("gravity (0.0, -9.8) m/s^2", "unregister Ball from uniform_field")
    methods = [method for method, _, _ in calls]
    assert ("unregister", 4, ("name", "object_id")) in calls
    assert methods.index("unregister") > methods.index("add_body")


def test_heat_bath_lowers_to_set_heat_bath_with_its_capacity():
    calls = _lowered("planet earth", "heat_bath 26469.7 J/K")
    assert ("set_heat_bath", 2, ("capacity",)) in calls


@pytest.mark.parametrize("word", TIER3)
def test_each_example_adds_to_its_setting_only_the_calls_its_row_names(table, word):
    row = table.top[word]
    setup = {"switch": "planet earth", "unregister": "gravity (0.0, -9.8) m/s^2", "heat_bath": "planet earth"}.get(word, "")
    added = Counter(_lowered(setup, row.example)) - Counter(_lowered(setup, ""))
    assert added, word
    assert {method for method, _, _ in added} <= {call["method"] for call in row.calls}, (word, added)
