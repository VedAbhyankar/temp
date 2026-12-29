"""Sprints K12 and K13 of docs/project/plans/language_spec.md (sections 2.8, 12.3, 12.5): the Tier 9 rows of the construct
table, the part that tests/test_language_tier08.py does not hold.

The file simulation/language/tables/constructs/tier09.toml loads with the seven rows chain, slinky, contact_spring and
dashpot (K12), and drive, string and pluck (K13). Each row carries its phase, once, tier and assumption, each assumption is
an id of the Tier 9 registers (physics/assumptions/tier9.py, simulation/tier_assumptions/tier9.py), and each example
matches its form through signatures.check (the slots of a block are checked by name, as test_language_tier00 does).
Each example, put in a program with the bodies it names, lowers to the calls of its row; the second body of a contact
spring or a dashpot makes the call with second_id, and an anchor makes the call with anchor. The string's ends are the
pair the Scene takes (engine_values.word_pair), its courant the float it takes (engine_values.plain); a range on courant
is refused. Each program of Tier 9's corpus checks with no error, and the calls it still waits on (its "# not yet:" lines) are
named in WAITING.

spring (K7's word) is not a row of this file: the programs that use it wait on K7's branch.
"""

import inspect
import re
from pathlib import Path
from types import SimpleNamespace

import pytest

from physics.assumptions import tier9 as physics_tier9
from simulation.tier_assumptions import tier9 as simulation_tier9
from simulation.language.checker import check, signatures
from simulation.language.lowering import engine_values, lower
from simulation.language import pipeline
from simulation.language.analysis import run
from simulation.language.frontend import tables
from simulation.language.lowering import form as F
from simulation.scene import Scene
from tests.test_language_tier00 import _checkable, _construct, _lines

CONSTRUCTS = tables.CONSTRUCTS
CORPUS = Path(__file__).resolve().parent / "language" / "corpus" / "tier9"
TIER9_WORDS = ("chain", "slinky", "contact_spring", "dashpot", "drive", "string", "pluck")
PHASES = {"chain": 3, "slinky": 3, "contact_spring": 3, "dashpot": 3, "drive": 4, "string": 3, "pluck": 4}
ASSUMPTIONS = {"chain": "A9.13", "slinky": "A9.13", "contact_spring": "A9.12", "dashpot": "A9.3", "drive": "A9.4",
               "string": "A9.8", "pluck": "A9.8"}
CALLS = {"chain": ["add_chain"], "slinky": ["add_slinky"], "contact_spring": ["add_contact_spring"],
         "dashpot": ["add_dashpot"], "drive": ["set_driving_force"], "string": ["add_string"], "pluck": ["pluck"]}
PAIRS = ("fixed and fixed", "fixed and free", "free and fixed", "free and free", "periodic and periodic")
FILE = "example.scene"
HEADER = 'scene "Tier 9 example"\naxes 2\ntier 9\nstep 0.001 s\nintegrator velocity_verlet\n'
BODIES = 'body Ball\n  mass 1.0 kg\n  place (0.0, 1.0) m\n\nbody Pin\n  mass 1.0 kg\n  place (1.0, 1.0) m\n\n'
REGISTERED = {entry.id for module in (physics_tier9, simulation_tier9) for entry in module.ASSUMPTIONS}


@pytest.fixture(scope="module")
def table():
    return tables.load_constructs(CONSTRUCTS)


def _program(text):
    """The top-level constructs of an example, each with its property lines as its block (as test_language_tier00)."""
    lines = _lines(text + "\n")
    tops = []
    for depth, tokens in lines:
        if depth == 0:
            tops.append([tokens, []])
        else:
            tops[-1][1].append(tokens)
    return tuple(_construct(tokens, [_construct(child) for child in children]) for tokens, children in tops)


# A string steps the scene at its own step, Courant x cell / wave speed (A9.8): 0.65 m in 65 cells at 143 m/s.
STRING_STEP = "step 0.65 m / 65 / 143 m/s\n"
STRING = 'string "String"\n  length 0.65 m\n  cells 65\n  wave_speed 143.0 m/s\n\n'


def _string_header():
    return HEADER.replace("step 0.001 s\n", STRING_STEP)


def _example_program(row):
    """A whole program around a row's example: its header, the bodies the example names, the string a pluck names,
    and a stop. A string's or a pluck's program steps at the string's own step (A9.8)."""
    if row.word in ("string", "pluck"):
        context = STRING if row.word == "pluck" else ""
        return _string_header() + BODIES + context + row.example.strip() + "\n\nstop at 0.0007 s\n"
    return HEADER + BODIES + row.example.strip() + "\n\nstop at 0.001 s\n"


def _calls(form, word):
    return [call for call in form.calls if call.word == word]


# ---- the rows --------------------------------------------------------------------------------------------------------

def test_the_tier09_file_holds_the_seven_rows_of_sprints_k12_and_k13(table):
    assert {word for word, row in table.top.items() if "tier09.toml" in row.where} == set(TIER9_WORDS) | {"strike"}


@pytest.mark.parametrize("word", TIER9_WORDS)
def test_each_row_carries_its_phase_tier_assumption_and_once(table, word):
    row = table.top[word]
    assert row.phase == PHASES[word], word
    assert row.tier == "9" and row.assumption == ASSUMPTIONS[word], word
    assert row.once is False and row.built
    assert row.example and row.forms and row.calls


@pytest.mark.parametrize("word", TIER9_WORDS)
def test_each_row_assumption_and_slot_assumption_is_a_registered_id(table, word):
    row = table.top[word]
    assert row.assumption in REGISTERED, row.assumption
    for slot in row.slots.values():
        if slot.get("assumption", "none") != "none":
            assert slot["assumption"] in REGISTERED, (word, slot)


def test_the_word_slots_list_their_words_with_tier_and_assumption(table):
    ends = table.top["chain"].slots["ends"]
    assert ends["default"] == "free" and ends["words"]["fixed_free"]["engine"] == "fixed-free"
    assert {word: w["tier"] for word, w in ends["words"].items()} == {"free": "9", "fixed": "9", "fixed_free": "9"}
    law = table.top["contact_spring"].slots["law"]
    assert law["default"] == "hooke" and set(law["words"]) == {"hooke", "hertz"}
    source = table.top["dashpot"].slots["source"]
    assert set(source["words"]) == {"wind", "walkers"}


def test_the_string_ends_are_a_word_pair_of_the_five_pairs_of_a_string(table):
    slot = check.slot_type(table.top["string"].slots["ends"]["type"], {})
    assert slot.kind == "wordpair"
    assert tuple(" ".join(alt) for alt in slot.words) == PAIRS


def test_the_courant_slot_is_a_number_with_default_one(table):
    slot = table.top["string"].slots["courant"]
    assert slot["type"] == "number" and slot["default"] == "1"


# ---- the examples -----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("word", TIER9_WORDS)
def test_each_example_matches_its_form_through_the_matcher(table, word):
    row = table.top[word]
    constructs = _program(row.example)
    assert [construct.word.text for construct in constructs] == [word]
    assert signatures.check(_checkable(constructs[0], row), table, FILE) == [], word


@pytest.mark.parametrize("text", ["chain", "slinky Slinky with mass 1 kg", "dashpot D", "drive Drive"])
def test_a_phrase_no_form_derives_is_refused_by_the_matcher(table, text):
    errors = signatures.check(_program(text)[0], table, FILE)
    assert [error.code for error in errors] == ["E220"]


@pytest.mark.parametrize("word", TIER9_WORDS)
def test_every_call_names_a_scene_method_with_the_parameters_it_takes(table, word):
    row = table.top[word]
    named = set(row.slots)
    for call in row.calls:
        method = getattr(Scene, call["method"], None)
        assert callable(method), call["method"]
        parameters = dict(inspect.signature(method).parameters)
        parameters.pop("self")
        args = call.get("args", {})
        assert set(args) <= set(parameters), (call["method"], sorted(set(args) - set(parameters)))
        required = {name for name, p in parameters.items()
                    if p.default is inspect.Parameter.empty}
        assert required <= set(args), (call["method"], sorted(required - set(args)))
        for value in args.values():
            assert value == "none" or value in named, (word, value)
        for condition in ("when", "unless"):
            if condition in call:
                assert call[condition] in named, (word, call[condition])


def test_the_contact_spring_and_dashpot_choose_the_second_body_or_the_anchor(table):
    for word, method in (("contact_spring", "add_contact_spring"), ("dashpot", "add_dashpot")):
        calls = table.top[word].calls
        assert [call["method"] for call in calls] == [method, method]
        assert calls[0]["when"] == "second" and "second_id" in calls[0]["args"]
        assert calls[1]["when"] == "anchor" and calls[1]["unless"] == "second" and "anchor" in calls[1]["args"]


# ---- the lowering -----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("word", TIER9_WORDS)
def test_each_example_lowers_to_the_calls_of_its_row(table, word):
    row = table.top[word]
    form = lower.lower(_example_program(row), file=FILE, table=table)
    assert [call.method for call in _calls(form, word)] == CALLS[word], word


def test_the_second_body_makes_the_call_with_second_id(table):
    text = HEADER + BODIES + 'contact_spring Bar on Ball and Pin\n  reach 0.1 m\n  stiffness 5.0 N/m\n\nstop at 0.001 s\n'
    (call,) = _calls(lower.lower(text, file=FILE, table=table), "contact_spring")
    assert call.method == "add_contact_spring" and "second_id" in call.args and "anchor" not in call.args


def test_the_string_ends_lower_to_the_pair_the_scene_takes(table):
    form = lower.lower(_example_program(table.top["string"]), file=FILE, table=table)
    (call,) = _calls(form, "string")
    ends = call.args["ends"].value
    assert isinstance(ends, F.Build) and ends.builder == "simulation.language.lowering.engine_values.word_pair"
    assert ends.args == {"first": F.Word("fixed"), "second": F.Word("fixed")}
    assert engine_values.word_pair("fixed", "fixed") == ("fixed", "fixed")


def test_the_courant_lowers_to_a_plain_float_builder(table):
    form = lower.lower(_example_program(table.top["string"]), file=FILE, table=table)
    (call,) = _calls(form, "string")
    courant = call.args["courant"].value
    assert isinstance(courant, F.Build) and courant.builder == "simulation.language.lowering.engine_values.plain"


def test_a_courant_with_a_range_is_refused_by_the_builder():
    with pytest.raises(ValueError):
        engine_values.plain(_quantity(0.9, 0.89, 0.91))
    assert engine_values.plain(_quantity(1.0, 1.0, 1.0)) == 1.0


def _quantity(value, lower_end, upper_end):
    """A stand-in for a quantity's three ends, which the builder reads."""
    return SimpleNamespace(value=value, lower=lower_end, upper=upper_end)


def test_the_string_runs_with_the_ends_and_courant_the_scene_takes(table):
    result = run.run(lower.lower(_example_program(table.top["string"]), file=FILE, table=table))
    assert result.ok, result.errors
    string = result.scene.strings()["String"]
    assert string.ends == ("fixed", "fixed")
    assert isinstance(string.courant, float) and string.courant == 1.0


def test_the_pluck_runs_on_the_string_the_program_declared(table):
    text = (_string_header() + STRING +
            'pluck "String"\n  place 0.13 m\n  width 0.13 m\n  height 0.003 m\n\nstop at 0.0007 s\n')
    result = run.run(lower.lower(text, file=FILE, table=table))
    assert result.ok, result.errors


def test_a_pluck_of_an_undeclared_string_is_refused(table):
    text = HEADER + 'pluck "Nope"\n  place 0.13 m\n  width 0.13 m\n  height 0.003 m\n\nstop at 0.0001 s\n'
    errors = pipeline.check(text, file=FILE).errors
    assert [error.code for error in errors] == ["E305"]


def test_an_unknown_end_of_a_string_is_refused_by_the_checker():
    text = HEADER + 'string "String"\n  length 0.65 m\n  cells 65\n  wave_speed 143.0 m/s\n  ends fixed and bouncy\n\n' \
                    'stop at 0.0001 s\n'
    codes = [error.code for error in pipeline.check(text, file=FILE).errors]
    assert codes and codes[0] in ("E413", "E225", "E414"), codes


# ---- the corpus ------------------------------------------------------------------------------------------------------

# The calls each Tier 9 program still waits on: each is a `# not yet: CALL(...)` line the program holds because the
# construct that makes the call has no row yet (a later sprint). Every program checks with no error, the waiting lines
# being comments. When a row lands, the program's lines are replaced by its construct and its entry here shrinks, so a
# program that gains a waiting call no one named, or loses one with no entry changed, fails the test.
# Refreshed by tools/bench/migrate.py --tier 9 on 2026-12-06 (decision A8.4): the rows of K12 and K13 have landed, so the
# programs hold their springs, dashpots, drives and contact springs, and ten more presets have programs.
WAITING = {
    "A_MILLION_BEADS": ["set_velocity"],
    "BALL_STACK": [],
    "CAPTURE_BY_DRAG": [],
    "CHAIN_WAVE_SPEED": ["set_velocity", "watch_arrival"],
    "CRUMPLE_ZONE": [],
    "DAMPED_THREE_WAYS": [],
    "FALLING_SLINKY": ["watch_arrival"],
    "FOUCAULT_PENDULUM_AT_BLUMENAU": [],
    "FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE": [],
    "FOUCAULT_PENDULUM_ON_A_TURNTABLE": [],
    "GALILEO_AT_EIGHTY_DEGREES": [],
    "HANGING_SLINKY_WITH_WEIGHT": ["set_mass", "set_position", "watch_arrival"],
    "JOULES_PADDLE": [],
    "MILLENNIUM_BRIDGE_AS_MEASURED": [],
    "MILLENNIUM_BRIDGE_CROWD": [],
    "NEGATIVE_MASS_ON_A_SPRING": [],
    "NEWTONS_BLADDERS_FROM_THE_LANTERN": ["set_air_drag", "watch_arrival"],
    "NEWTONS_DROPS_FROM_ST_PAULS": ["set_air_drag", "watch_arrival"],
    "PHASE_PATCH_EULER": [],
    "PHASE_PATCH_LEAPFROG": [],
    "PHASE_PATCH_RK4": [],
    "PHASE_PATCH_STIFFENING_SPRING": [],
    "PHASE_PATCH_SYMPLECTIC_EULER": [],
    "PLUCKED_AT_A_FIFTH": ["add_string", "pluck"],
    "RESONANCE": ["add_spring", "set_driving_force"],
    "RIGID_AGAINST_DEFORMABLE": [],
    "SKYDIVER_REACHES_TERMINAL_SPEED": ["set_air_drag"],
    "SLINKY_ON_THE_MOON": ["watch_arrival"],
    "SOFT_FLOOR": [],
    "SPRINGY_NEWTONS_CRADLE": [],
    "SPRING_AND_MASS": [],
    "STEEL_CRADLE": [],
    "TACOMA_TWIST": [],
}


def _waiting_calls(text):
    return sorted(set(re.findall(r"# not yet: (\w+)", text)))


def test_the_tier9_corpus_is_the_programs_the_waiting_list_names():
    assert sorted(path.stem for path in CORPUS.glob("*.scene")) == sorted(WAITING)


@pytest.mark.parametrize("name", sorted(WAITING))
def test_a_tier9_program_checks_with_no_error_and_waits_on_the_calls_named_for_it(name):
    path = CORPUS / f"{name}.scene"
    text = path.read_text(encoding="utf-8")
    report = pipeline.check(text, file=str(path))
    assert not report.errors, (name, [error.code for error in report.errors])
    assert _waiting_calls(text) == WAITING[name], name


def test_a_strike_gives_the_numbered_mass_of_a_chain_its_velocity(table):
    """Decision A11.15: `strike` lowers to set_velocity on the chain's mass by its number, and the run sets it."""
    text = HEADER + table.top["strike"].example + "\nstop at 0.001 s\n"
    form = lower.lower(text, file=FILE, table=table)
    (call,) = _calls(form, "strike")
    assert call.method == "set_velocity" and call.args["object_id"].value.builder.endswith("engine_values.member")
    made = run.make_calls(form)
    assert made.failed is None
    first = made.names[("chain", "Ten")][0]
    assert made.scene.objects()[0].id == first and made.scene.objects()[0].particle.v.components[0].value == 0.05
