"""Sprint K8 of docs/project/plans/language_spec.md (sections 2.8, 12.3 and 12.5): Tier 6's construct rows.

The rows of tier06.toml: the body's shape (four forms, owner body), its angle and omega (property rows, owner body), the
torque, and body_in_space. Each row loads with its tier, assumption and phase; each form matches its example through the
matcher; each call names the Scene method with the parameters it takes, and each shape's builder is the class of
physics.rotation.shapes with the parameters it takes. The Tier 6 corpus is read through the lowering: every program
checks and lowers, except the one that uses a word of a later sprint (force, Tier 2, K4), which is listed as waiting.
"""

import inspect
from pathlib import Path

import pytest

from physics.rotation import shapes
from simulation.language.lowering import lower
from simulation.language import pipeline
from simulation.language.checker import signatures
from simulation.language.frontend import tables
from simulation.scene import Scene
from tests.test_language_tier00 import _checkable, _construct, _lines

CONSTRUCTS = tables.CONSTRUCTS
CORPUS = Path(__file__).resolve().parents[1] / "worlds" / "tier6"
SHAPES = {  # kind: (its form, its slots, its class in physics.rotation.shapes)
    "disc": ("shape disc <disc_radius>", ("disc_radius",), shapes.Disc),
    "box": ("shape box <box_width> by <box_height>", ("box_width", "box_height"), shapes.Box),
    "dumbbell": ("shape dumbbell <dumbbell_length>", ("dumbbell_length",), shapes.Dumbbell),
    "ring": ("shape ring <ring_radius>", ("ring_radius",), shapes.Ring),
    "ball": ("shape ball <ball_radius>", ("ball_radius",), shapes.Ball),
    "lumped_rod": ("shape lumped_rod <rod_length> with <rod_count>", ("rod_length", "rod_count"), shapes.LumpedRod),
}
SIZES = {"disc": "1.0 m", "box": "1.0 m by 0.5 m", "dumbbell": "1.0 m", "ring": "1.0 m", "ball": "1.0 m", "lumped_rod": "1.0 m with 8"}
WAITING: dict = {}  # every program lowers: ROD_FROM_LUMPS waited on the LumpedRod row (A6.22), which is built
FILE = "probe.scene"
PROBE = """scene "probe"
axes 2
tier 6
step 0.001 s

body Baton
  mass 0.5 kg
  shape box 0.8 m by 0.0 m
  angle 0.5 rad
  angular_velocity 12.566 rad/s
  place (0.0, 1.5) m
  velocity (2.0, 9.8) m/s

body Disc
  mass 6.0 kg
  shape disc 0.5 m

torque motor on Baton = 0.2 N m

stop at 2.0 s
"""
SPACE = """scene "space"
axes 3
tier 6
step 0.001 s

body_in_space Racket
  mass 0.1 kg
  moments (1.0e-3, 2.0e-3, 2.5e-3) kg m^2
  angular_velocity (0.0, 0.0, 30.0) rad/s
  sub_step 0.001 s

stop at 2.0 s
"""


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


def _program_of(text):
    return "scene \"t\"\naxes 2\ntier 6\n\n" + text + "\n\nstop at 2.0 s\n"


def _calls(form, method):
    return [call for call in form.calls if call.method == method]


# ---- the rows ---------------------------------------------------------------------------------------------------------


def test_the_tier6_rows_are_in_the_tier06_file_with_their_tier_assumption_and_phase(table):
    for word, phase, assumption in (("torque", 4, "A6.4"), ("body_in_space", 3, "A6.15")):
        row = table.top[word]
        assert "tier06.toml" in row.where, (word, row.where)
        assert row.tier == "6" and row.phase == phase and row.assumption == assumption, word
    for word in ("shape", "angle", "omega"):
        row = table.properties[("body", word)]
        assert "tier06.toml" in row.where and row.tier == "6" and row.phase == 3 and row.once, word
    assert table.properties[("body", "shape")].assumption == "A6.2"


def test_the_body_block_lists_the_three_properties_of_tier_6(table):
    assert table.top["body"].block[:3] == ("shape", "angle", "omega")  # then Tier 11a's charge (K15)


def test_the_shape_row_has_the_four_forms_of_section_2_8_each_with_its_own_slots(table):
    row = table.properties[("body", "shape")]
    assert set(row.forms) == {form for form, _, _ in SHAPES.values()}
    for kind, (_, slots, _) in SHAPES.items():
        for slot in slots:
            assert row.slots[slot]["kinds"] == [kind], (kind, slot)
            assert row.slots[slot]["type"] == ("count" if slot == "rod_count" else "quantity m")


def test_the_angle_and_omega_rows_hold_their_quantities_with_the_assumption_of_their_units(table):
    angle = table.properties[("body", "angle")]
    omega = table.properties[("body", "omega")]
    assert angle.slots["angle"]["type"] == "quantity rad" and angle.slots["angle"]["default"] == "zero"
    assert omega.slots["omega"]["type"] == "quantity rad/s" and omega.slots["omega"]["default"] == "zero"
    assert angle.slots["angle"]["assumption"] == omega.slots["omega"]["assumption"] == "A6.1"
    assert angle.calls == () and omega.calls == ()


def test_each_shape_phrase_is_derived_by_its_own_form_and_no_other(table):
    row = table.properties[("body", "shape")]
    for kind, (form, _, _) in SHAPES.items():
        phrase = _program("shape " + kind + " " + SIZES[kind])[0].phrase.items
        matched = signatures._match_forms(row, phrase)
        assert matched is not None and matched[0].text == form, kind


def test_the_examples_of_the_tier6_rows_match_their_forms_through_the_matcher(table):
    for row in (table.top["torque"], table.top["body_in_space"], table.top["body"]):
        for construct in _program(row.example):
            assert signatures.check(_checkable(construct, table.top[construct.word.text]), table, "example.scene") == [], row.word
    for construct in _program(table.properties[("body", "shape")].example):
        assert signatures.check(_checkable(construct, table.top["body"]), table, "example.scene") == []


def test_the_torque_and_body_in_space_calls_name_scene_methods_with_their_parameters(table):
    torque = set(inspect.signature(Scene.set_torque).parameters) - {"self"}
    (call,) = table.top["torque"].calls
    assert call["method"] == "set_torque" and set(call["args"]) == torque
    in_space = set(inspect.signature(Scene.add_body_in_space).parameters) - {"self"}
    calls = table.top["body_in_space"].calls  # with the moments given, and with a shape (moments None)
    assert len(calls) == 2
    for call in calls:
        assert call["method"] == "add_body_in_space"
        built = {call["build_param"]} if "build_param" in call else set()
        built |= {extra["build_param"] for extra in call["builds"]}
        assert set(call["args"]) | built <= in_space


@pytest.mark.parametrize("kind", sorted(SHAPES))
def test_each_shape_has_one_add_rigid_body_template_naming_its_builder_and_its_parameters(table, kind):
    _, slots, builder = SHAPES[kind]
    templates = [call for call in table.top["body"].calls
                 if call["method"] == "add_rigid_body" and call.get("if") == {"shape": kind}]
    assert len(templates) == 1, kind
    (template,) = templates
    assert template["build"] == f"{builder.__module__}.{builder.__name__}"
    assert template["build_param"] == "shape"
    assert set(template["build_args"]) == set(inspect.signature(builder).parameters)
    assert set(template["build_args"].values()) == set(slots)
    assert template["args"]["orientation"] == "angle" and template["args"]["omega"] == "omega"


# ---- the lowering -----------------------------------------------------------------------------------------------------


def test_a_body_with_a_shape_lowers_to_add_rigid_body_and_no_add_body():
    methods = [call.method for call in lower.lower(PROBE, file=FILE).calls]
    assert methods.count("add_rigid_body") == 2 and "add_body" not in methods


def test_a_body_in_space_lowers_to_add_body_in_space_in_three_axes():
    methods = [call.method for call in lower.lower(SPACE, file=FILE).calls]
    assert methods.count("add_body_in_space") == 1 and "set_axes" in methods


def test_each_shape_lowers_to_the_class_of_its_form_as_the_scene_s_shape(table):
    for kind, (_, _, builder) in SHAPES.items():
        form = lower.lower(_program_of("body B\n  mass 1.0 kg\n  shape " + kind + " " + SIZES[kind]), file=FILE)
        (call,) = _calls(form, "add_rigid_body")
        built = call.args["shape"].value
        assert built.builder == f"{builder.__module__}.{builder.__name__}", kind
        assert set(built.args) == set(inspect.signature(builder).parameters), kind


def test_the_torque_lowers_to_set_torque_on_its_body_at_phase_4():
    form = lower.lower(PROBE, file=FILE)
    (call,) = _calls(form, "set_torque")
    assert call.phase == 4 and set(call.args) == {"object_id", "name", "torque"}


def test_an_unstated_angle_and_omega_lower_to_zero_and_are_recorded_as_defaults():
    form = lower.lower(_program_of("body Disc\n  mass 6.0 kg\n  shape disc 0.5 m"), file=FILE)
    (call,) = _calls(form, "add_rigid_body")
    assert call.args["orientation"].value.value == 0.0 and call.args["omega"].value.value == 0.0
    sentences = [d.sentence for d in form.defaults]
    assert any("Disc's angle" in s for s in sentences) and any("Disc's omega" in s for s in sentences)


def test_a_body_without_a_shape_has_no_turning_default():
    form = lower.lower(_program_of("body Ball\n  mass 6.0 kg"), file=FILE)
    assert not any("angle" in d.sentence or "omega" in d.sentence for d in form.defaults)


def test_a_shape_without_a_mass_is_refused_with_e423_at_the_shape():
    errors = pipeline.check(_program_of("body Bare\n  shape ring 0.3 m"), file=FILE).errors
    assert [error.code for error in errors] == ["E423"], errors


def test_an_angle_without_a_shape_is_refused_with_e423():
    errors = pipeline.check(_program_of("body Dot\n  mass 1.0 kg\n  angle 0.5 rad"), file=FILE).errors
    assert [error.code for error in errors] == ["E423"], errors


# ---- the corpus -------------------------------------------------------------------------------------------------------


def test_each_tier6_corpus_program_lowers_or_waits_for_a_word_of_a_later_sprint():
    failing = {}
    for path in sorted(CORPUS.glob("*.scene")):
        try:
            lower.lower(path.read_text(encoding="utf-8"), file=path.name)
        except (lower.NotLowered, lower.LowerError):
            failing[path.name] = True
    assert set(failing) == set(WAITING), failing


def test_the_program_that_waited_on_force_checks_now():
    text = (CORPUS / "COUPLE_AND_PUSH.scene").read_text(encoding="utf-8")
    assert list(pipeline.check(text, file="COUPLE_AND_PUSH.scene").errors) == []
