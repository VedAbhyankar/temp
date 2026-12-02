"""Sprints K13 and K14 of docs/project/plans/language_spec.md (sections 2.8 and 12.3): Tier 10's rows of the construct table.

K13: the system (add_lagrangian_system with set_system_integrator, A10.17, A10.7 to A10.9), its twin (add_twin, A10.20).
K14: the phase cloud (add_phase_cloud, A10.19), the Poincare section (add_section, A10.14), and the watch of arrival
(W3's watch_arrival, A9.22; a statement, so it has no row).

The check: the file simulation/language/tables/constructs/tier10.toml loads with the four rows, each with its forms,
slots, phase, once, tier, assumption, calls, say and example (I6); the kind words are the catalogue's KINDS and the
integrator words the Scene's METHODS, each with its engine string; every example matches its form through
signatures.check (its properties read as the row's slots, as test_language_tier00 does) and checks as a program; every
call names a method of the Scene whose parameters it takes; the start of a system lowers to the builder's pair (q,
q_dot); and the programs run where the engine takes their values.

The examples are read as in test_language_tier00.py, through the same stand-in for the parser (B10, B11).
"""

import inspect
from pathlib import Path

import pytest

from physics.analytical.catalog import KINDS
from simulation import lagrangian_systems
from simulation.language import form as F
from simulation.language import lower, pipeline, run, signatures, tables
from simulation.scene import Scene
from tests.test_language_tier00 import _checkable, _construct, _lines

CONSTRUCTS = tables.CONSTRUCTS
CORPUS = Path(__file__).resolve().parent / "language" / "corpus" / "tier10"
TIER10_WORDS = ("system", "twin", "phase_cloud", "section")
PHASE = 3
CALLS = {  # the Scene method each row's calls name, and the parameters it takes
    "system": ("add_lagrangian_system", "set_system_integrator"),
    "twin": ("add_twin",),
    "phase_cloud": ("add_phase_cloud",),
    "section": ("add_section",),
}
SYSTEM_CONTEXT = "system Pendulum pendulum\n  start 0.5 rad\n  start_rate 0.0 rad/s\n  integrator rk4\n"
HEADER = 'language 1\nscene "Tier 10 check"\naxes 1\ntier 10\nstep 0.01 s\n'
STOP = "stop at 1 s\n"  # every program states its stop (E604); the arrival's own program stops at its watch


def _stopped(text):
    return text if "\nstop " in text else text + STOP


@pytest.fixture(scope="module")
def table():
    return tables.load_constructs(10, CONSTRUCTS)


def _program(text):
    """The top-level constructs of an example, each with its property lines as its block."""
    lines = _lines("language 1\n" + text + "\n")
    tops = []
    for depth, tokens in lines[1:]:
        if depth == 0:
            tops.append([tokens, []])
        else:
            tops[-1][1].append(tokens)
    return tuple(_construct(tokens, [_construct(child) for child in children]) for tokens, children in tops)


def _rows(table):
    return [table.top[word] for word in TIER10_WORDS]


def test_the_four_rows_are_in_the_tier10_file_with_their_tier_assumption_phase_and_once(table):
    for word in TIER10_WORDS:
        row = table.top[word]
        assert "tier10.toml" in row.where, (word, row.where)
        assert row.tier == "10" and row.since == 1, word
        assert row.assumption.startswith("A10."), (word, row.assumption)
        assert row.phase == PHASE, word
        assert row.once is False, word
        assert row.built and row.say and row.example, word


def test_the_forms_are_the_signatures_of_section_2_8(table):
    assert table.top["system"].forms == ("system <name> <kind>",)
    assert table.top["twin"].forms == ("twin <name> of <system>",)
    assert table.top["phase_cloud"].forms == ("phase_cloud <name> of <system>",)
    assert table.top["section"].forms == ("section <name> of <system>",)


def test_the_kind_words_are_the_catalogue_s_kinds_with_their_engine_strings(table):
    slot = table.top["system"].slots["kind"]
    words = {alternative[0] for alternative in signatures.word_alternatives(slot["type"])}
    assert words == {key.replace(" ", "_") for key in KINDS}, "one identifier per catalogue kind"
    assert {spec["engine"] for spec in slot["words"].values()} == set(KINDS), "the engine strings are the keys"


def test_the_integrator_words_are_the_scene_s_methods_with_their_tiers(table):
    slot = table.top["system"].slots["integrator"]
    engines = {spec["engine"] for spec in slot["words"].values()}
    assert engines == set(lagrangian_systems.METHODS)
    assert slot["words"]["stormer_verlet"]["assumption"] == "A10.9"
    assert slot["words"]["implicit_midpoint"]["assumption"] == "A10.8"


def test_the_integrator_and_the_start_are_required_and_the_step_is_not(table):
    row = table.top["system"]
    assert row.slots["integrator"]["required"] is True, "the Scene's default depends on H, so the author states it"
    assert row.slots["start"]["required"] is True and row.slots["start_rate"]["required"] is True
    assert row.slots["step"]["required"] is False


@pytest.mark.parametrize("word", TIER10_WORDS)
def test_the_example_matches_its_form_through_the_matcher(table, word):
    row = table.top[word]
    constructs = _program(row.example)
    assert [construct.word.text for construct in constructs] == [word]
    assert signatures.check(_checkable(constructs[0], row), table, "example.scene") == []


@pytest.mark.parametrize("word", TIER10_WORDS)
def test_the_example_checks_as_a_program(table, word):
    row = table.top[word]
    context = "" if word == "system" else SYSTEM_CONTEXT
    checked = pipeline.check(HEADER + context + row.example + "\n" + STOP, file="example.scene")
    assert [error.code for error in checked.errors] == [], (word, checked.errors)


@pytest.mark.parametrize("word", TIER10_WORDS)
def test_each_call_names_a_method_of_the_scene_and_takes_its_arguments(table, word):
    row = table.top[word]
    assert tuple(call["method"] for call in row.calls) == CALLS[word]
    for call in row.calls:
        parameters = inspect.signature(getattr(Scene, call["method"])).parameters
        given = set(call["args"]) | ({call["build_as"]} if "build_as" in call else set())
        assert given <= set(parameters) - {"self"}, (call["method"], given)
        required = {name for name, p in parameters.items()
                    if name != "self" and p.default is inspect.Parameter.empty}
        assert required <= given, (call["method"], required - given)


def test_the_system_s_start_is_the_builder_s_pair_of_its_two_properties(table):
    call = table.top["system"].calls[0]
    assert call["build"] == "simulation.language.builders.start_state"
    assert call["build_args"] == {"q": "start", "rate": "start_rate"}
    assert call["build_as"] == "start" and call["args"] == {"name": "name", "kind": "kind"}


def test_a_system_lowers_to_its_pair_and_its_integrator(table):
    form = lower.lower(HEADER + SYSTEM_CONTEXT + STOP, file="example.scene")
    system = [call for call in form.calls if call.method == "add_lagrangian_system"][0]
    assert isinstance(system.args["start"].value, F.Build)
    assert system.args["start"].value.builder == "simulation.language.builders.start_state"
    integrator = [call for call in form.calls if call.method == "set_system_integrator"][0]
    assert integrator.args["method"].value.word == "rk4"


def test_a_system_is_named_for_its_references_and_the_twin_follows_it(table):
    text = HEADER + SYSTEM_CONTEXT + "twin Twin of Pendulum\n  coordinate 0\n  offset 0\n"
    form = lower.lower(_stopped(text), file="example.scene")
    methods = [call.method for call in form.calls]
    assert methods.index("add_lagrangian_system") < methods.index("add_twin")
    result = run.run(form)
    assert result.errors == ()
    assert ("system", "Pendulum") in result.names
    assert result.scene.lagrangian_component().get("Twin").offset == (0, 0.0)


def test_a_twin_takes_a_coordinate_index_on_a_two_coordinate_system(table):
    text = (HEADER + "system Regular double_pendulum\n  start 0.5 rad and 0.5 rad\n"
            "  start_rate 0.0 rad/s and 0.0 rad/s\n  integrator rk4\n"
            "twin Twin of Regular\n  coordinate 1\n  offset 0\n")
    result = run.run(lower.lower(_stopped(text), file="example.scene"))
    assert result.errors == ()
    assert result.scene.lagrangian_component().get("Twin").offset == (1, 0.0)


def test_a_twin_coordinate_outside_the_system_is_refused_by_the_scene(table):
    text = (HEADER + "system Regular double_pendulum\n  start 0.5 rad and 0.5 rad\n"
            "  start_rate 0.0 rad/s and 0.0 rad/s\n  integrator rk4\n"
            "twin Twin of Regular\n  coordinate 2\n  offset 0\n")
    result = run.run(lower.lower(_stopped(text), file="example.scene"))
    assert [error.code for error in result.errors] == ["E801"]


def test_a_section_without_a_period_runs_with_the_scene_s_defaults(table):
    text = HEADER + SYSTEM_CONTEXT + "section Cut of Pendulum\n  coordinate 0\n  value 0\n  upward on\n"
    result = run.run(lower.lower(_stopped(text), file="example.scene"))
    assert result.errors == ()
    assert ("system", "Pendulum") in result.names


def test_a_decimal_spread_is_refused_by_the_range_rule_until_the_scene_takes_ranges(table):
    """The Scene's cloud takes floats (A0.48): a decimal such as 0.2 is a range, and the run refuses it. The owner's
    decision on ranged inputs to the cloud, the section and the twin is open (the sprint's report)."""
    text = HEADER + SYSTEM_CONTEXT + "phase_cloud Cloud of Pendulum\n  spread_q 0.2\n  spread_p 0.6\n  count 64\n"
    result = run.run(lower.lower(_stopped(text), file="example.scene"))
    assert [error.code for error in result.errors] == ["E801"]
    assert "A0.48" in result.errors[0].help


def test_a_phase_cloud_with_exact_spreads_runs(table):
    text = HEADER + SYSTEM_CONTEXT + "phase_cloud Cloud of Pendulum\n  spread_q 0\n  spread_p 0\n  count 8\n"
    result = run.run(lower.lower(_stopped(text), file="example.scene"))
    assert result.errors == ()


def test_the_watch_of_arrival_lowers_to_watch_arrival_on_a_line(table):
    """A9.22: `watch W: B.displacement reaches D` is the moment the body first passes its place now moved by D."""
    text = (HEADER + "body Bead\n  x 0 m\n  v 1 m/s\n"
            "watch arrive: Bead.displacement reaches 0.5 m\n" + STOP)
    form = lower.lower(_stopped(text), file="example.scene")
    calls = [call for call in form.calls if call.method == "watch_arrival"]
    assert len(calls) == 1
    assert set(calls[0].args) == {"object_id", "displacement", "axis"}
    assert calls[0].args["axis"].value.word == "none", "on a line the axis is None (W3)"


def test_the_watch_of_arrival_finds_the_moment_the_body_passes_its_moved_place(table):
    text = (HEADER + "body Bead\n  x 0 m\n  v 1 m/s\n"
            "watch arrive: Bead.displacement reaches 0.5 m\nstop when arrive\n")
    result = run.run(lower.lower(_stopped(text), file="example.scene"))
    assert result.errors == ()
    watch = result.names[("watch", "arrive")]
    occurrences = result.scene.occurrences(watch)
    assert len(occurrences) == 1, occurrences
    window = occurrences[0].window  # the moment proven to hold the arrival: x = 0.5 m at 1 m/s, so t = 0.5 s
    assert window is not None and window.lower <= 0.5 <= window.upper, occurrences[0]


def test_every_tier10_corpus_program_checks(table):
    for path in sorted(CORPUS.glob("*.scene")):
        checked = pipeline.check(path.read_text(encoding="utf-8"), file=path.name)
        assert [error.code for error in checked.errors] == [], path.name
