"""Sprint K4 of docs/project/plans/language_spec.md (sections 12.3 and 12.5): Tier 2's rows of the construct table.

The check: the file simulation/language/tables/constructs/tier02.toml loads with the four rows of Tier 2 (force, pair,
third_law, frame), each with its forms, slots, phase, once, tier, assumption, calls, say and example (I6); every row's
example matches its form through signatures.check; every call names a method of the Scene whose parameters it takes
(inspect.signature), and every required parameter of that method is given; a schedule's template is phase 5 of I3 (the
per-call phase of K4); the examples check and lower, through pipeline.check, to the row's calls; and every top-level line
of the Tier 2 corpus that uses one of the four words matches its row.

The examples and the corpus are lexed by lexer.lex and read through tier00's stand-in for the parser, as tier01's are.
"""

import inspect
from pathlib import Path

import pytest

from simulation.language.frontend import parser, tables
from simulation.language import pipeline
from simulation.language.checker import signatures
from simulation.language.frontend import syntax as S
from simulation.scene import Scene
from tests.test_language_tier00 import _construct, _lines, _program

CONSTRUCTS = tables.CONSTRUCTS
CORPUS = Path(__file__).resolve().parents[1] / "worlds" / "tier2"
TIER2_WORDS = ("force", "pair", "third_law", "frame")
ROW_PHASE = {"force": 4, "pair": 4, "third_law": 1, "frame": 4}
SCHEDULE_PHASE = 5  # I3: schedule_force and schedule_force_pair stand in phase 5
CORPUS_LINES = {"force": 37, "pair": 10, "third_law": 2, "frame": 1}  # the Tier 2 corpus, counted per word

PROGRAM = """scene "Pushed cart"
axes 2
tier 2
step 0.001 s

body Cart
  mass 50.0 kg
  place (0.0, 0.0) m
  velocity (0.0, 0.0) m/s

body Car
  mass 20.0 kg
  place (1.0, 0.0) m
  velocity (0.0, 0.0) m/s

force push on Cart = (200.0, 0.0) N from 0 s to 2.0 s
force pull on Car = (-5.0, 0.0) N
pair spring between Cart and Car = (6.0, 0.0) N from 0 s to 1.0 s
third_law on
frame Cart turning off
stop at 3.0 s
"""


@pytest.fixture(scope="module")
def table():
    return tables.load_constructs(CONSTRUCTS)


def test_the_table_loads_with_the_four_tier2_rows(table):
    assert {word for word, row in table.top.items() if "tier02.toml" in row.where} == set(TIER2_WORDS)
    for word in TIER2_WORDS:
        row = table.top[word]
        assert row.tier == "2", word
        assert row.built and row.example, word
        assert row.phase == ROW_PHASE[word], word


def test_the_once_settings_are_the_switch_and_the_frame_and_the_others_repeat(table):
    assert {word: table.top[word].once for word in TIER2_WORDS} == {
        "force": False, "pair": False, "third_law": True, "frame": True}


def test_the_assumptions_are_the_spec_s_and_the_switch_carries_the_bent_one(table):
    assert {word: table.top[word].assumption for word in TIER2_WORDS} == {
        "force": "A2.12", "pair": "A2.18", "third_law": "A2.18", "frame": "A2.20"}
    assert table.top["third_law"].slots["switch"]["assumption"] == "A2.19"
    assert table.top["frame"].slots["turning"]["assumption"] == "A6.13"


def test_the_force_slots_are_a_name_per_body_a_body_a_vector_and_optional_times(table):
    slots = table.top["force"].slots
    assert set(slots) == {"name", "body", "value", "start", "end"}
    assert slots["name"]["type"] == "name force per body" and slots["name"]["required"] is True
    assert slots["body"]["type"] == "ref body" and slots["body"]["required"] is True
    assert slots["value"]["type"] == "vector N" and slots["value"]["required"] is True
    assert slots["start"]["type"] == slots["end"]["type"] == "quantity s"
    assert slots["start"]["required"] is False and slots["end"]["required"] is False


def test_the_pair_slots_name_two_bodies_and_the_frame_defaults_to_turning_off(table):
    pair = table.top["pair"].slots
    assert pair["first"]["type"] == pair["second"]["type"] == "ref body"
    assert pair["value"]["type"] == "vector N"
    frame = table.top["frame"].slots
    assert frame["turning"]["type"] == "switch" and frame["turning"]["default"] == "off"


def test_the_switch_row_takes_on_or_off(table):
    assert table.top["third_law"].slots["switch"]["required"] is True
    assert table.top["third_law"].slots["switch"]["type"] == "switch"


@pytest.mark.parametrize("word", TIER2_WORDS)
def test_each_example_matches_its_form_through_the_matcher(table, word):
    [construct] = _program(table.top[word].example)
    assert construct.word.text == word
    assert signatures.check(construct, table, "example.scene") == []


@pytest.mark.parametrize("word", TIER2_WORDS)
def test_every_call_names_a_scene_method_with_the_parameters_it_takes(table, word):
    row = table.top[word]
    assert row.calls, word
    for call in row.calls:
        method = getattr(Scene, call["method"], None)
        assert callable(method), call["method"]
        parameters = dict(inspect.signature(method).parameters)
        parameters.pop("self")
        args = call.get("args", {})
        assert set(args) <= set(parameters), (call["method"], sorted(set(args) - set(parameters)))
        required = {name for name, p in parameters.items()
                    if p.default is inspect.Parameter.empty and p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)}
        assert required <= set(args), (call["method"], sorted(required - set(args)))
        named = set(row.slots)
        for value in args.values():
            assert value == "none" or value in named, (word, value)


def test_the_schedules_are_phase_5_and_the_set_calls_the_row_s_phase(table):
    assert [(c["method"], c.get("phase", ROW_PHASE["force"])) for c in table.top["force"].calls] == [
        ("set_force", 4), ("schedule_force", SCHEDULE_PHASE), ("schedule_force", SCHEDULE_PHASE)]
    assert [(c["method"], c.get("phase", ROW_PHASE["pair"])) for c in table.top["pair"].calls] == [
        ("set_force_pair", 4), ("schedule_force_pair", SCHEDULE_PHASE), ("schedule_force_pair", SCHEDULE_PHASE)]


def test_the_force_and_the_pair_end_their_span_with_none_at_the_end_time(table):
    for word in ("force", "pair"):
        end = [c for c in table.top[word].calls if c.get("when") == "end"]
        assert len(end) == 1 and end[0]["args"]["force"] == "none", word
        assert end[0]["args"]["time"] == "end", word


def test_a_program_with_the_four_words_checks_and_lowers_to_the_rows_calls():
    checked = pipeline.check(PROGRAM, file="pushed_cart.scene")
    assert checked.errors == (), checked.errors
    calls = [(c.method, c.phase, c.word) for c in checked.form.calls if c.word in TIER2_WORDS]
    assert calls == [
        ("set_third_law", 1, "third_law"),  # phase 1: a bend (A0.43)
        ("set_force", 4, "force"),  # a force with no span: set, from the start
        ("set_frame", 4, "frame"),  # the rider's body is declared, so the frame is phase 4
        ("schedule_force", 5, "force"),  # a span: its start, then its end (none)
        ("schedule_force", 5, "force"),
        ("schedule_force_pair", 5, "pair"),
        ("schedule_force_pair", 5, "pair"),
    ]


def test_the_third_law_is_made_in_phase_1_before_any_body_and_the_frame_after_the_bodies():
    checked = pipeline.check(PROGRAM, file="pushed_cart.scene")
    assert checked.errors == (), checked.errors
    order = [c.method for c in checked.form.calls]
    assert order.index("set_third_law") < order.index("add_body")
    assert order.index("set_frame") > order.index("add_body")


def _tier2_constructs():
    """The top-level constructs of the four words in the Tier 2 corpus, as the parser reads them (the stand-in reader of
    tests/test_language_tier00.py splits a call such as polar(...) into tokens the matcher does not take as one value)."""
    for path in sorted(CORPUS.glob("*.scene")):
        for statement in parser.parse(path.read_text(encoding="utf-8")).body.statements:
            node = statement.alternative
            if isinstance(node, S.Construct) and node.word.text in TIER2_WORDS:
                yield path.name, node


def test_every_tier2_corpus_line_of_the_four_words_matches_its_row(table):
    matched = {word: 0 for word in TIER2_WORDS}
    for name, node in _tier2_constructs():
        matched[node.word.text] += 1
        assert signatures.check(node, table, name) == [], (name, node.word.text)
    assert matched == CORPUS_LINES, matched
