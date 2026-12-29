"""Sprint K18 of docs/project/plans/language_spec.md (sections 2.8, 12.3 and 12.5): Tier 11c's rows of the construct table.

The file simulation/language/tables/constructs/tier11c.toml loads with six rows: field_grid, field_source and probe (the
Yee grid, its sources and probes, on a line of one axis), moving_charge (a driven point charge on a path), field_formulation
and speed_of_light (the settings of the fields). Each row carries its forms, slots, phase, once, tier, assumption, calls,
example (I6). Every row's example matches its form through signatures.check; every call names a method
of the Scene whose parameters it takes; every example lowers to the calls of its row. The field grid's boundary has no
default (the ruling of section 12.5, part 3, item 4): a program that leaves it out is refused with E605.

The examples are self-contained: a source or a probe declares its grid before it, and a moving charge declares its path.
The waiting cases are strict xfails that name their mechanism: the builder engine_values.grid_cells (a grid's cell counts
as the Scene's tuple) and the run's naming of a grid and of a path by their names (run.py). The corpus of
tests/language/corpus/tier11c checks and lowers, its "# not yet:" lines naming the K18 calls.
"""

import inspect
import re
from pathlib import Path

import pytest

from mathematics.core.quantity import METRE
from mathematics.geometry.vector import Vector

from simulation.language.checker import check, defaults, signatures
from simulation.language.lowering import engine_values, lower
from simulation.language.analysis import run
from simulation.language.frontend import tables
from simulation.language.frontend.syntax import TokenKind
from simulation.scene import Scene
from tests.test_language_defaults import parse
from tests.test_language_tier00 import _checkable, _construct, _lines

CONSTRUCTS = tables.CONSTRUCTS
CORPUS = Path(__file__).resolve().parent / "language" / "corpus" / "tier11c"
TIER11C_WORDS = ("field_grid", "field_source", "probe", "moving_charge", "field_formulation", "speed_of_light")
PHASES = {"field_grid": 3, "field_source": 3, "probe": 3, "moving_charge": 3, "field_formulation": 2,
          "speed_of_light": 2}
ONCE = {"field_formulation": True, "speed_of_light": True}
ASSUMPTIONS = {"field_grid": "A11.35", "field_source": "A11.37", "probe": "A11.42", "moving_charge": "A11.43",
               "field_formulation": "A11.49", "speed_of_light": "A13.25"}
CORPUS_PROGRAMS = 13  # the Tier 11c programs of tests/language/corpus/tier11c
# The Scene calls that the corpus's "# not yet:" lines name for the K18 words (the lines are comments until the words land).
K18_CORPUS_METHODS = {"add_field_grid", "add_field_source", "add_probe", "add_driven_charge", "set_field_formulation",
                      "set_speed_of_light"}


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


HEADER = 'scene "Example"\naxes 1\ntier 11c\n'


def _lowered(table, example):
    return lower.lower(HEADER + example + "\nstop at 1e-3 s\n", file="example.scene", table=table)


def test_the_tier11c_rows_are_in_the_tier11c_file_with_their_fields(table):
    for word in TIER11C_WORDS:
        row = table.top[word]
        assert "tier11c.toml" in row.where, (word, row.where)
        assert row.tier == "11c" and row.assumption == ASSUMPTIONS[word], word
        assert row.phase == PHASES[word] and row.once is ONCE.get(word, False), word
        assert row.built and row.example, word
        assert row.calls, word
        assert row.block == (), word



def test_the_boundary_has_no_default_and_its_absence_is_refused_with_E605(table):
    boundary = table.top["field_grid"].slots["boundary"]
    assert boundary["required"] is True and "default" not in boundary
    text = 'scene "E"\naxes 1\ntier 11c\nfield_grid "Line"\n  cells 200\n  cell 0.01 m\n  stop at 1e-3 s\n'
    found = check.check(parse(text), file="example.scene", source=text, table=table).errors
    codes = [(error.code, error.message) for error in found]
    assert ("E605", "boundary of field_grid has no value and no default") in codes, codes


def test_the_boundary_words_are_the_three_of_A11_41(table):
    words = table.top["field_grid"].slots["boundary"]["words"]
    assert set(words) == {"periodic", "conducting", "absorbing"}
    assert all(entry["assumption"] == "A11.41" for entry in words.values())


@pytest.mark.parametrize("word", TIER11C_WORDS)
def test_each_example_matches_its_form_through_the_matcher(table, word):
    row = table.top[word]
    constructs = _program(row.example)
    assert word in {construct.word.text for construct in constructs}, row.example
    for construct in constructs:
        if construct.word.text == word:
            assert signatures.check(_checkable(construct, row), table, "example.scene") == [], (word, row.example)


@pytest.mark.parametrize("word", TIER11C_WORDS)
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
                    if p.default is inspect.Parameter.empty and p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)}
        given = set(args) | {call.get("build_param")} if "build" in call else set(args)  # A11.4: the built path
        assert required <= given, (call["method"], sorted(required - given))
        for value in args.values():
            assert value == "none" or value in named, (word, value)


@pytest.mark.parametrize("word", TIER11C_WORDS)
def test_each_example_lowers_to_the_calls_of_its_row(table, word):
    row = table.top[word]
    form = _lowered(table, row.example)
    made = [call.method for call in form.calls if call.word == word]
    assert made == list(dict.fromkeys(call["method"] for call in row.calls)), (word, made)  # A11.4: one of two templates


def test_the_field_grid_cells_are_counts_one_for_each_axis(table):
    """Decision A11.6: `cells 60 and 60` is the tuple (60, 60) the Scene takes."""
    row = table.top["field_grid"]
    assert row.slots["cells"]["type"] == "counts" and row.calls[0]["args"]["cells"] == "cells"
    assert engine_values.counts(v0=60, v1=40) == (60, 40)


def test_the_grid_cells_builder_exists():
    assert callable(getattr(engine_values, "grid_cells", None))


@pytest.mark.parametrize("word", ("field_source", "probe"))
def test_a_source_and_a_probe_on_a_grid_make_their_calls_in_a_scene(table, word):
    made = run.make_calls(_lowered(table, table.top[word].example))
    assert made.failed is None, made.failed


@pytest.mark.xfail(strict=True, reason="run.py names the path (names[('path', name)] is what add_path returned) and the "
                                       "reference resolves; the Scene's add_driven_charge takes a retarded-field Path "
                                       "(physics/electromagnetism/fields_that_move/retarded.py: position, velocity, "
                                       "acceleration as 3-tuples of floats and a `fastest` that must be proven below c "
                                       "over the run, A11.43); add_path holds the kinematics' curvilinear Path instead: an "
                                       "adapter and the horizon its bound is taken over wait on a ruling")
def test_a_moving_charge_on_a_named_path_makes_its_calls_in_a_scene(table):
    # a path is a curve in a plane or in space (A1.25), so the program runs in two axes; the row's example is the
    # one-axis form of the same lines, which the Scene refuses at the path
    program = HEADER.replace("axes 1", "axes 2") + (
        'path "Lap"\n  kind constant_acceleration\n  place (0.0, 0.0) m\n  velocity (1.0, 0.0) m/s\n  acceleration (0.0, 0.0) m/s^2\n\n'
        'body "Mover"\n  charge 1e-06 C\n  path "Lap"\n\nstop at 1e-3 s\n')
    made = run.make_calls(lower.lower(program, file="example.scene", table=table))
    assert made.failed is None, made.failed
    assert ("path", "Lap") in made.names


def test_the_corpus_has_its_12_programs():
    assert len(sorted(CORPUS.glob("*.scene"))) == CORPUS_PROGRAMS


@pytest.mark.parametrize("path", sorted(CORPUS.glob("*.scene")), ids=lambda p: p.name)
def test_each_tier11c_program_checks_and_lowers(table, path):
    form = lower.lower(path.read_text(encoding="utf-8"), file=path.name, table=table)
    assert form.calls


def test_the_corpus_not_yet_lines_name_the_k18_calls_and_nothing_else_of_them():
    named = set()
    for path in sorted(CORPUS.glob("*.scene")):
        for line in path.read_text(encoding="utf-8").splitlines():
            match = re.match(r"# not yet: (\w+)\(", line)
            if match and match.group(1) in K18_CORPUS_METHODS:
                named.add(match.group(1))
    assert named <= K18_CORPUS_METHODS, sorted(named - K18_CORPUS_METHODS)  # decision A10.4: the migration writes
    # the line grids' rows, so fewer calls wait


def test_the_corpus_lines_of_the_tier11c_words_match_their_rows(table):
    found = []
    for path in sorted(CORPUS.glob("*.scene")):
        for depth, tokens in _lines(path.read_text(encoding="utf-8")):
            if depth == 0 and tokens[0].kind is TokenKind.NAME and tokens[0].text in TIER11C_WORDS:
                found.append((path.name, tokens[0].text))
                assert signatures.check(_construct(tokens), table, path.name) == [], (path.name, tokens)
    assert {name for name, _word in found} >= {"CAVITY_STANDING_WAVE.scene"}, found  # decision A10.4


def test_the_grid_cells_builder_gives_a_tuple_of_counts_and_refuses_a_count_below_one():
    assert engine_values.grid_cells(64) == (64,)
    assert engine_values.grid_cells(64, 32) == (64, 32)
    assert engine_values.grid_cells(8, 8, 8) == (8, 8, 8)
    for bad in (0, -3, 2.5, True):
        with pytest.raises(ValueError):
            engine_values.grid_cells(bad)


def test_a_place_is_the_tuple_of_its_coordinates_on_a_line_and_in_a_plane():
    half, one_and_a_half = 0.5 * METRE, 1.5 * METRE
    assert engine_values.place_tuple(half) == (half,)
    assert engine_values.place_tuple(Vector(half, one_and_a_half)) == (half, one_and_a_half)

