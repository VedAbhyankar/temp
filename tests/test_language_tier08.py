"""Sprint K11 of docs/project/plans/language_spec.md (sections 2.8 and 12.3): Tier 8's rows of the construct table.

The rows are the joint in its two forms (distance and hinge), the rope, the pulley, and the solver's settings
(iterations, warm_starting, position_correction, error_frame) with rest_age; file simulation/language/tables/constructs/
tier08.toml. Each loads with its forms, phase, once, tier, assumption, say and example (I6); each example matches its form
through signatures.check; each call names a method of the Scene whose parameters it takes, and every required parameter
is given; each example lowers, in a program that declares its bodies, to the calls of its row; an anchor is a body's
place as it was made plus the offset (I4, A8.15), checked on the engine's Vector through a recording Scene; and every
program of the Tier 8 corpus either checks or waits on a named word of a later tier.

The examples are read through the stand-in for the parser that test_language_tier00.py and test_language_tier01.py use;
the corpus and the lowering run through the real pipeline.
"""

import inspect
from pathlib import Path

import pytest

from simulation import scene as scene_module
from simulation.language.lowering import form as F
from simulation.language.lowering import lower
from simulation.language import pipeline
from simulation.language.analysis import run
from simulation.language.checker import signatures
from simulation.language.frontend import tables
from simulation.scene import Scene
from tests.test_language_tier00 import _checkable, _lines
from tests.test_language_tier01 import _program

CONSTRUCTS = tables.CONSTRUCTS
CORPUS = Path(__file__).resolve().parent / "language" / "corpus" / "tier8"
JOINT_WORDS = ("joint", "rope", "pulley")
SETTING_WORDS = ("iterations", "warm_starting", "position_correction", "error_frame", "rest_age")
K11_WORDS = JOINT_WORDS + SETTING_WORDS
PHASES = {"joint": 3, "rope": 3, "pulley": 3, "iterations": 2, "warm_starting": 2, "position_correction": 2,
          "error_frame": 2, "rest_age": 4}
ONCE = {"joint": False, "rope": False, "pulley": False, "iterations": True, "warm_starting": True,
        "position_correction": True, "error_frame": True, "rest_age": False}
ASSUMPTIONS = {"joint": "A8.15", "rope": "A8.13", "pulley": "A8.26", "iterations": "A7.7", "warm_starting": "A8.6",
               "position_correction": "A8.7", "error_frame": "A8.22", "rest_age": "A8.24"}
CALLS = {  # the Scene method each row's calls name (the joint's two templates, by its form)
    "joint": {"add_distance_joint", "add_revolute_joint"},
    "rope": {"add_rope"},
    "pulley": {"add_pulley"},
    "iterations": {"set_iterations"},
    "warm_starting": {"set_warm_starting"},
    "position_correction": {"set_position_correction"},
    "error_frame": {"set_error_frame"},
    "rest_age": {"set_rest_age"},
}
# The bodies every example's program declares (the examples name them; the lowering needs them made).
BODIES = ("Link 1", "Link 2", "Link 3", "Link 4", "Link 5", "Mass 1", "Mass 2", "Block", "Floor")
# The words of the Tier 3 to 11 corpus programs' missing constructs, the waiting list the corpus test checks against:
# word -> the tier that builds it (the build branches of K4 to K9 and K8).
WAITING_WORDS = {"collisions": 4, "restitution": 4, "static": 7, "force": 2, "shape": 6, "angle": 6}
CORPUS_PROGRAMS = 23  # the Tier 8 corpus, counted by the last test of this file (decision A8.5: every preset)
ENGINE_ANCHOR_CASES = ((0.0, 0.1), (-0.25, 0.0))


@pytest.fixture(scope="module")
def table():
    return tables.load_constructs(CONSTRUCTS)


def _example_program(example):
    """A program that declares the bodies of the examples and then the example's constructs."""
    header = ['scene "K11 example"', "axes 2", "tier 8", "step 0.001 s", "planet earth"]
    bodies = []
    for name in BODIES:
        bodies.append(f'body "{name}"\n  mass 1.0 kg\n  place (0.0, 0.0) m\n  velocity (0.0, 0.0) m/s')
    return "\n".join(header) + "\n\n" + "\n\n".join(bodies) + "\n\n" + example + "\n\nstop at 1.0 s\n"


def _row(table, word):
    return table.top[word]


def test_the_k11_rows_are_in_the_tier8_file_with_their_tier_phase_once_and_assumption(table):
    assert {word for word, row in table.top.items() if "tier08.toml" in row.where} == set(K11_WORDS)
    for word in K11_WORDS:
        row = _row(table, word)
        assert row.owner is None and row.tier == "8", word
        assert row.built and row.example, word
        assert row.phase == PHASES[word], (word, row.phase)
        assert row.once is ONCE[word], word
        assert row.assumption == ASSUMPTIONS[word], (word, row.assumption)


def test_the_joint_has_its_two_forms_one_for_each_kind_and_each_begins_with_the_word(table):
    row = _row(table, "joint")
    assert row.forms == (
        "joint <name> distance between <first> [ on <first_offset> ] and <second> [ on <second_offset> ]",
        "joint <name> hinge between <first> [ on <first_offset> ] and <second>",
        "joint <name> distance from <first> [ on <first_offset> ]",  # decision A8.5: to a fixed point
    )
    kinds = [lower._form_kind(signatures.parse_form(text)) for text in row.forms]
    assert kinds == ["distance", "hinge", "distance"]


def test_the_hinge_has_no_second_offset_for_its_pivot_is_the_first_anchor(table):
    hinge = signatures.parse_form(_row(table, "joint").forms[1])
    names = {hole.name for hole in _holes(hinge.elements)}
    assert "second_offset" not in names, "the revolute joint's one pivot takes the first anchor's place"


def _holes(elements):
    for element in elements:
        if isinstance(element, signatures.Hole):
            yield element
        elif isinstance(element, (signatures.Option, signatures.Repeat)):
            yield from _holes(element.elements)


def test_every_form_is_a_signature_whose_holes_name_slots(table):
    for word in K11_WORDS:
        row = _row(table, word)
        for text in row.forms:
            form = signatures.parse_form(text)
            assert form.word == word
            for hole in _holes(form.elements):
                assert hole.name in row.slots, (word, hole.name)


@pytest.mark.parametrize("word", K11_WORDS)
def test_the_example_matches_its_form_through_the_matcher(table, word):
    row = _row(table, word)
    constructs = _program(row.example)
    assert [construct.word.text for construct in constructs] == [word] * len(constructs)
    for construct in constructs:
        assert signatures.check(_checkable(construct, row), table, "example.scene") == [], word


def test_the_joint_example_holds_one_construct_per_form(table):
    row = _row(table, "joint")
    constructs = _program(row.example)
    kinds = [lower._form_kind(signatures._match_forms(row, c.phrase.items)[0]) for c in constructs]
    assert kinds == ["distance", "hinge", "distance"]


def test_a_joint_to_a_fixed_point_lowers_with_no_second_body(table):
    """Decision A8.5: `joint <name> distance from <body>` with `anchor` holds the body at its length from a place."""
    text = ("scene \"pin\"\naxes 2\ntier 8\nstep 0.001 s\nplanet earth\n"
            "body Bob\n  mass 1.0 kg\n  place (1.0, 0.0) m\n  velocity (0.0, 0.0) m/s\n"
            "joint Rod distance from Bob\n  anchor (0.0, 0.0) m\nstop at 0.01 s\n")
    checked = pipeline.check(text, file="pin.scene")
    assert checked.errors == ()
    call = next(c for c in checked.form.calls if c.method == "add_distance_joint")
    assert "second_id" not in call.args and "anchor_second" in call.args


@pytest.mark.parametrize("word", K11_WORDS)
def test_each_call_names_a_scene_method_and_its_parameters(table, word):
    row = _row(table, word)
    assert row.calls, word
    for call in row.calls:
        assert call["method"] in CALLS[word], (word, call["method"])
        method = getattr(Scene, call["method"])
        parameters = inspect.signature(method).parameters
        assert set(call["args"]) <= set(parameters) - {"self"}, (word, call["args"])
        required = {
            name for name, p in parameters.items()
            if name != "self" and p.default is inspect.Parameter.empty
        }
        assert required <= set(call["args"]), (word, required - set(call["args"]))


def test_the_joint_templates_are_read_by_the_form(table):
    row = _row(table, "joint")
    by_method = {call["method"]: call["if"] for call in row.calls}
    assert by_method == {"add_distance_joint": {"form": "distance"}, "add_revolute_joint": {"form": "hinge"}}


def test_the_row_calls_have_no_condition_the_lowering_cannot_read(table):
    for word in K11_WORDS:
        for call in _row(table, word).calls:
            assert set(call) <= {"method", "args", "if", "when", "unless", "not_if", "unless_any"}, (word, call)


@pytest.mark.parametrize("word", K11_WORDS)
def test_each_example_lowers_to_the_calls_of_its_row(table, word):
    row = _row(table, word)
    checked = pipeline.check(_example_program(row.example), file="example.scene")
    assert not checked.errors, [error.message for error in checked.errors]
    methods = {call.method for call in checked.form.calls if call.word == word}
    assert methods, word
    assert methods <= CALLS[word], (word, methods)


def test_an_anchor_offset_names_its_body_and_its_place(table):
    checked = pipeline.check(_example_program(_row(table, "joint").example), file="example.scene")
    distance = next(c for c in checked.form.calls if c.method == "add_distance_joint")
    anchor = distance.args["anchor_second"].value
    assert isinstance(anchor, F.Anchor) and anchor.reference == F.Reference("body", "Link 2")
    assert anchor.offset is not None


def test_a_stated_anchor_round_trips_through_its_json_form(table):
    checked = pipeline.check(_example_program(_row(table, "joint").example), file="example.scene")
    for call in checked.form.calls:
        for argument in call.args.values():
            if isinstance(argument.value, F.Anchor):
                encoded = F.encode_value(argument.value)
                assert F.decode_value(encoded) == argument.value


class RecordingScene:
    """A Scene stand-in that records the calls it is made with (run.make_calls takes its factory)."""

    def __init__(self):
        self.made = []

    def __getattr__(self, method):
        def call(**kwargs):
            self.made.append((method, kwargs))
            return _Made(len(self.made))

        return call


class _Made:
    def __init__(self, number):
        self.id = f"object {number}"


@pytest.mark.parametrize("offset", ENGINE_ANCHOR_CASES)
def test_an_anchor_is_the_body_s_place_as_made_plus_the_offset(table, offset):
    text = (
        "scene \"anchor\"\naxes 2\ntier 8\nstep 0.001 s\nplanet earth\n"
        'body "Link 1"\n  mass 1.0 kg\n  place (1.0, 2.0) m\n  velocity (0.0, 0.0) m/s\n'
        'body "Link 2"\n  mass 1.0 kg\n  place (3.0, 4.0) m\n  velocity (0.0, 0.0) m/s\n'
        f'joint Rod distance between "Link 1" and "Link 2" on ({offset[0]}, {offset[1]}) m\n'
        "stop at 1.0 s\n"
    )
    form = pipeline.check(text, file="anchor.scene").form
    recorder = RecordingScene()
    made = run.make_calls(form, scene_factory=lambda: recorder)
    assert made.failed is None
    method, kwargs = next((m, k) for m, k in recorder.made if m == "add_distance_joint")
    assert method == "add_distance_joint"
    second = kwargs["anchor_second"]  # the body's place as made, (3, 4) m, plus the offset, at the engine's binary64
    assert second[0].value == pytest.approx(3.0 + offset[0], rel=1e-15)
    assert second[1].value == pytest.approx(4.0 + offset[1], rel=1e-15)
    first = kwargs["anchor_first"]  # no offset stated: the body's centre
    assert (first[0].value, first[1].value) == (1.0, 2.0)


def test_every_program_of_the_tier8_corpus_checks_or_waits_on_a_named_later_word():
    programs = sorted(CORPUS.glob("*.scene"))
    assert len(programs) == CORPUS_PROGRAMS, len(programs)
    for path in programs:
        checked = pipeline.check(path.read_text(encoding="utf-8"), file=path.name)
        missing = set()
        for error in checked.errors:
            text = error.message
            if "is no construct of the language" in text:
                missing.add(text.split()[0])
            elif "has no property" in text:
                missing.add(text.rsplit(" ", 1)[1])
            else:
                raise AssertionError(f"{path.name}: a refusal that is no waiting word: {text}")
        assert missing <= set(WAITING_WORDS), (path.name, missing - set(WAITING_WORDS))
