"""Sprint K9 of docs/project/plans/language_spec.md (sections 12.3 and 12.5): the construct rows of Tier 7.

The file simulation/language/tables/constructs/tier07.toml loads with the rows static (A7.1), friction (A8.3, the
engine's Tier 8: its row states tier 8) and solver (A7.5, A8.20), and with the collisions row of K6 placed here as the
brief allows (its four words, their tiers from section 2.8). Each row has its forms, slots, phase, once, tier and
assumption, its calls, say and example; each example matches its form through signatures.check; each call names a
Scene method whose parameters it takes; each word's tier and engine are the engine's (SOLVERS, COLLISIONS).

The lowering: `collisions contact` lowers to set_collisions, the solver word to set_solver with the engine's string,
and friction between two declared bodies to set_friction with the two references and the two coefficients. A static
body waits on its shape (K8): the lowering refuses it as NotLowered, and the matcher reads its shape as E222 until K8
adds the row. The corpus's collisions and static lines are checked against their rows, the shape pending as the body
row's is (test_language_tier00.py).
"""

import dataclasses
import inspect
from pathlib import Path

import pytest

from simulation.mechanics import constraints
from simulation.language.lowering import lower
from simulation.language import pipeline
from simulation.language.checker import signatures
from simulation.language.frontend import tables
from simulation.language.frontend.syntax import Block, TokenKind
from simulation.scene import COLLISIONS, Scene
from tests.test_language_tier00 import _construct, _lines, _program

CONSTRUCTS = tables.CONSTRUCTS
CORPUS = Path(__file__).resolve().parents[1] / "worlds" / "tier7"
K9_WORDS = ("static", "friction", "solver")
PHASES = {"static": 3, "friction": 4, "solver": 2, "collisions": 2}
TIERS = {"static": "7", "friction": "8", "solver": "7", "collisions": "4"}
ASSUMPTIONS = {"static": "A7.1", "friction": "A8.3", "solver": "A7.5", "collisions": "A4.8"}
PENDING_SLOTS = {}  # the static body's shape is a property row of its own (owner static), built by the template
STATIC_LINES_IN_CORPUS = 17  # the static lines of the Tier 7 programs, counted by the last test of this file
COLLISION_LINES_IN_CORPUS = 22  #the collisions lines of the Tier 7 programs, all of `collisions contact`
WORDS = {  # the collisions words with their tiers: the one row is Tier 4's (K6), its word contact Tier 7's (A7.1)
    "elastic": ("4", "A4.6"), "stick": ("4", "A4.7"), "contact": ("7", "A7.1"), "none": ("4", "A4.4"),
}


@pytest.fixture(scope="module")
def table():
    return tables.load_constructs(CONSTRUCTS)


def _without(construct, names):
    """The construct with its block's children named in `names` removed: the matcher reads a block's properties against
    rows of their own (I6, B17), so a block's slots are checked by name, as test_language_tier00.py does."""
    if construct.block is None:
        return construct
    kept = tuple(child for child in construct.block.constructs if child.word.text not in names)
    block = Block(constructs=kept, comments=construct.block.comments, span=construct.block.span) if kept else None
    return dataclasses.replace(construct, block=block)


def _block_words(construct):
    return () if construct.block is None else tuple(child.word.text for child in construct.block.constructs)


def _checked(text):
    return pipeline.check(text, file="example.scene")


def _lowered(text):
    return lower.lower(text, file="example.scene")


# ---- the rows ----------------------------------------------------------------------------------------------------

def test_the_tier7_rows_are_in_the_tier07_file_with_their_tier_assumption_phase_and_once(table):
    for word in K9_WORDS:
        row = table.top[word]
        assert "tier07.toml" in row.where, (word, row.where)
        assert row.tier == TIERS[word], word
        assert row.assumption == ASSUMPTIONS[word], word
        assert row.phase == PHASES[word], word
        assert row.built and row.example, word
    assert table.top["static"].once is False and table.top["friction"].once is False
    assert table.top["solver"].once is True and table.top["collisions"].once is True
    assert {word for word, row in table.top.items() if "tier07.toml" in row.where} == {"static", "friction", "solver"}
    assert "tier04.toml" in table.top["collisions"].where  # one collisions row, at its earliest tier (D28)


def test_only_the_static_row_declares_a_body(table):
    assert table.top["static"].declares == "body"
    assert all(table.top[word].declares is None for word in ("friction", "solver", "collisions"))


def test_the_static_row_has_the_slots_of_add_static_body(table):
    row = table.top["static"]
    assert row.forms == ("static <name>",)
    assert row.slots["name"]["type"] == "text" and row.slots["name"]["required"] is True
    assert row.slots["x"]["type"] == "vector m" and row.slots["x"]["required"] is True
    assert row.slots["angle"]["type"] == "quantity angle" and row.slots["angle"]["default"] == "zero"
    assert row.block == ("shape", "surface")  # decision A8.5: a static floor's surface (tier08.toml)


def test_the_friction_row_states_tier_8_because_the_engine_takes_tier_8s_solver(table):
    """set_friction calls self._tier8('friction'): a scene with friction runs Tier 8's solver (scene.py). A8.3 is in
    physics/assumptions/tier8.py. The row's tier is the engine's, and a Tier 7 program with friction is refused (E502)."""
    assert "_tier8(\"friction\")" in inspect.getsource(Scene.set_friction)
    assert table.top["friction"].tier == "8" and table.top["friction"].assumption == "A8.3"


def test_the_friction_coefficients_are_dimensionless_quantities(table):
    row = table.top["friction"]
    assert row.slots["static"]["type"] == row.slots["kinetic"]["type"] == "quantity 1"
    assert row.slots["static"]["required"] is True and row.slots["kinetic"]["required"] is True


def test_the_friction_row_has_no_repose_until_the_owner_settles_its_type(table):
    """set_friction's repose is None, Dieterich's three numbers or a SaturatingRepose (A8.24): none an angle."""
    row = table.top["friction"]
    assert "repose" not in row.slots
    parameters = list(inspect.signature(Scene.set_friction).parameters)
    assert parameters[-1] == "repose"


def test_the_solver_words_are_the_engine_s_solvers_with_their_tiers(table):
    words = table.top["solver"].slots["solver"]["words"]
    assert {entry["engine"] for entry in words.values()} == set(constraints.SOLVERS)
    assert {word: (entry["tier"], entry["assumption"]) for word, entry in words.items()} == {
        "tier_7": ("7", "A7.5"), "tier_8": ("8", "A8.20")}
    assert all(len(alt) == 1 for alt in signatures.word_alternatives(table.top["solver"].slots["solver"]["type"]))


def test_the_collisions_words_are_the_engine_s_with_their_tiers(table):
    words = table.top["collisions"].slots["kind"]["words"]
    assert {word: (entry["tier"], entry["assumption"]) for word, entry in words.items()} == WORDS
    engine = {None if entry["engine"] == "none" else entry["engine"] for entry in words.values()}
    assert engine == set(COLLISIONS)


# ---- the examples and the phrases the matcher refuses ------------------------------------------------------------

def test_each_example_matches_its_form_through_the_matcher(table):
    static = table.top["static"]
    [construct] = _program(static.example)
    assert _block_words(construct) == ("shape", "x")
    assert signatures.check(_without(construct, set(static.slots)), table, "example.scene") == []

    friction = table.top["friction"]
    [construct] = _program(friction.example)
    assert _block_words(construct) == ("static", "kinetic")
    assert signatures.check(_without(construct, set(friction.slots)), table, "example.scene") == []

    for word in ("solver", "collisions"):
        [construct] = _program(table.top[word].example)
        assert construct.word.text == word
        assert signatures.check(construct, table, "example.scene") == [], word


@pytest.mark.parametrize("text", ["static", "friction Floor", "solver", "solver tier_9", "collisions bouncy"])
def test_a_phrase_no_form_derives_is_refused_by_the_matcher(table, text):
    errors = signatures.check(_program(text)[0], table, "example.scene")
    assert errors and errors[0].code in ("E220", "E413", "E221", "E222"), (text, errors)


def test_a_friction_repose_is_refused_as_a_property_the_row_has_not(table):
    row = table.top["friction"]
    [construct] = _program("friction between Floor and Ball\n  static 0.5\n  kinetic 0.4\n  repose 0.2 rad")
    errors = signatures.check(_without(construct, set(row.slots)), table, "example.scene")
    assert [error.code for error in errors] == ["E222"]
    assert "repose" in errors[0].message


def test_a_static_body_takes_a_disc_or_a_box_for_its_shape(table):
    for line in ("shape box 4.0 m by 1.0 m", "shape disc 0.5 m"):
        [construct] = _program(f"static Floor\n  {line}")
        assert signatures.check(_without(construct, {"x", "angle"}), table, "example.scene") == [], line


# ---- the calls ---------------------------------------------------------------------------------------------------

@pytest.mark.parametrize(("word", "method"), [
    ("static", "add_static_body"), ("friction", "set_friction"), ("solver", "set_solver"),
    ("collisions", "set_collisions"),
])
def test_each_call_names_a_scene_method_with_the_parameters_it_takes(table, word, method):
    row = table.top[word]
    assert row.calls and {call["method"] for call in row.calls} == {method}
    scene_method = getattr(Scene, method)
    parameters = dict(inspect.signature(scene_method).parameters)
    parameters.pop("self")
    named = set(row.slots) | PENDING_SLOTS.get(word, set()) | set(row.block)  # a block property is a name a condition reads
    for call in row.calls:
        args = call.get("args", {})
        assert set(args) <= set(parameters), sorted(set(args) - set(parameters))
        required = {name for name, p in parameters.items()
                    if p.default is inspect.Parameter.empty and p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)}
        built = {call["build_param"]} if "build" in call else set()  # a shape the template builds is the argument
        assert required <= set(args) | built, sorted(required - set(args) - built)
        for value in args.values():
            assert value == "none" or value in named, value
        for condition in ("when", "unless"):
            if condition in call:
                assert call[condition] in named, call[condition]


def test_the_friction_call_passes_both_surfaces_and_both_coefficients(table):
    """Decision A8.5: two templates, with and without Coulomb's saturating law at rest (A8.24)."""
    plain, rest = table.top["friction"].calls
    expected = {"first": "first", "second": "second", "static": "static", "kinetic": "kinetic"}
    assert plain["args"] == rest["args"] == expected
    assert rest["build"] == "physics.constraints.friction.SaturatingRepose" and rest["build_param"] == "repose"


# ---- the lowering ------------------------------------------------------------------------------------------------

def _args(call):
    return {name: argument.value for name, argument in call.args.items()}


def test_collisions_contact_lowers_to_set_collisions_with_the_word_as_the_engine_s_string():
    form = _lowered("scene \"c\"\naxes 2\ntier 7\nstep 0.001 s\ncollisions contact\nstop at 0.1 s\n")
    [call] = [c for c in form.calls if c.method == "set_collisions"]
    assert _args(call)["kind"].word == "contact"


def test_the_solver_word_lowers_to_set_solver_with_the_engine_s_string():
    form = _lowered("scene \"s\"\naxes 2\ntier 8\nstep 0.001 s\nsolver tier_8\nstop at 0.1 s\n")
    [call] = [c for c in form.calls if c.method == "set_solver"]
    assert _args(call)["kind"].word == "tier 8"


def test_friction_between_two_surfaces_lowers_to_set_friction_with_their_names_and_coefficients():
    """Decision A8.5: the Scene's table is of surfaces (A8.16); a body's `surface` names its own."""
    text = ("scene \"f\"\naxes 2\ntier 8\nstep 0.001 s\n"
            "body Ball\n  place (0.0, 1.0) m\n  mass 1.0 kg\n  surface rubber\n"
            "body Floor\n  place (0.0, 0.0) m\n  mass 1.0 kg\n  surface \"mild steel\"\n"
            "friction between \"mild steel\" and rubber\n  static 0.5\n  kinetic 0.4\nstop at 0.1 s\n")
    form = _lowered(text)
    [call] = [c for c in form.calls if c.method == "set_friction"]
    args = _args(call)
    assert (args["first"].text, args["second"].text) == ("mild steel", "rubber")
    surfaces = [_args(c)["surface"].text for c in form.calls if c.method == "set_surface"]
    assert surfaces == ["rubber", "mild steel"]
    assert args["static"].value == 0.5 and args["kinetic"].value == 0.4
    assert args["static"].dimension == (0, 0, 0, 0, 0)


def test_a_static_body_lowers_to_add_static_body_with_its_shape_built():
    text = ("scene \"w\"\naxes 2\ntier 7\nstep 0.001 s\n"
            "static Floor\n  shape box 4.0 m by 1.0 m\n  place (0.0, -0.5) m\nstop at 0.1 s\n")
    [call] = [c for c in _lowered(text).calls if c.method == "add_static_body"]
    assert call.args["shape"].value.builder == "physics.rotation.shapes.Box"


def test_a_static_body_is_registered_as_a_body_for_references():
    """run.py registers a call's name as ("body", name) for MAKERS (lower.py and run.py share the tuple)."""
    from simulation.language.analysis import run as run_module
    assert "add_static_body" in lower.MAKERS
    assert "add_static_body" in run_module.MAKERS


# ---- the tiers the checker gives ---------------------------------------------------------------------------------

@pytest.mark.parametrize(("text", "code"), [
    ("scene \"c\"\naxes 2\ntier 5\nstep 0.001 s\ncollisions contact\nstop at 0.1 s\n", "E502"),
    ("scene \"f\"\naxes 2\ntier 7\nstep 0.001 s\n"
     "body Ball\n  place (0.0, 1.0) m\n  mass 1.0 kg\n"
     "body Floor\n  place (0.0, 0.0) m\n  mass 1.0 kg\n"
     "friction between Floor and Ball\n  static 0.5\n  kinetic 0.4\nstop at 0.1 s\n", "E502"),
    ("scene \"s\"\naxes 2\ntier 7\nstep 0.001 s\nsolver tier_8\nstop at 0.1 s\n", "E502"),
])
def test_a_program_below_its_row_s_tier_is_refused(text, code):
    errors = _checked(text).errors
    assert code in [error.code for error in errors], [error.code for error in errors]


def test_a_friction_between_a_static_floor_and_a_body_is_a_body_reference():
    text = ("scene \"fl\"\naxes 2\ntier 8\nstep 0.001 s\n"
            "static Floor\n  shape box 4.0 m by 1.0 m\n  place (0.0, -0.5) m\n"
            "body Ball\n  place (0.0, 1.0) m\n  mass 1.0 kg\n"
            "friction between Floor and Ball\n  static 0.5\n  kinetic 0.4\nstop at 0.1 s\n")
    codes = [error.code for error in _checked(text).errors]
    assert "E306" not in codes, codes


# ---- the corpus --------------------------------------------------------------------------------------------------

def _corpus_constructs(word):
    """Each top-level line of the word with its property lines as its block, read from the program's depths."""
    for path in sorted(CORPUS.glob("*.scene")):
        tops = []
        for depth, tokens in _lines(path.read_text(encoding="utf-8")):
            if depth == 0:
                tops.append([tokens, []])
            elif tops:
                tops[-1][1].append(tokens)
        for tokens, children in tops:
            if tokens[0].kind is TokenKind.NAME and tokens[0].text == word:
                yield path.name, _construct(tokens, [_construct(child) for child in children])


def test_every_collisions_line_of_the_tier7_programs_matches_its_row(table):
    found = list(_corpus_constructs("collisions"))
    assert len(found) == COLLISION_LINES_IN_CORPUS, len(found)
    for name, construct in found:
        assert signatures.check(construct, table, name) == [], name


def test_every_static_line_of_the_tier7_programs_matches_its_row(table):
    found = list(_corpus_constructs("static"))
    assert len(found) == STATIC_LINES_IN_CORPUS, len(found)
    for name, construct in found:
        checkable = _without(construct, set(table.top["static"].slots))
        assert signatures.check(checkable, table, name) == [], name

