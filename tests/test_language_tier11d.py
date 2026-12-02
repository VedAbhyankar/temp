"""Sprints K19 to K22 of docs/project/plans/language_spec.md (sections 2.8, 12.3 and 12.5): Tier 11d's rows of the construct
table, optics.

K19: the optical table with its ray, beam, lens and mirror, and the driven charge. K20: the prism, slab, drop, hot road,
Fermat's path and the what-if. K21: the wave bench with its slit, double slit, disc, gap and plates. K22: the film wedge,
Newton's rings and the coating. The file simulation/language/tables/constructs/tier11d.toml loads with these rows, each
with its forms, slots, phase, once, tier, assumption, calls, say, slot_say and example (I6).

The elements are top-level constructs on their table or bench (`ray <name> on <table>`, the K18 precedent of field_source):
a block element's own name would be overwritten by its owner's in lower.py's _owned. Only what_if is a block line of its
table, as it has no name of its own. Five rows state a list of wavelengths or frequencies (the Scene takes a tuple); their
lowering builds the one-value tuple by engine_values.one_list, which the engine does not have yet, so a strict xfail
names it. The corpus of tests/language/corpus/tier11d has 23 programs whose header says `tier 11day`; the ladder's label
is `11d` (physics/tiers.py), so the header tests are strict xfails naming that defect.
"""

import dataclasses
import inspect
from pathlib import Path

import pytest

from physics import tiers
from simulation.language import engine_values, lower, signatures, tables
from simulation.language.syntax import Block, TokenKind
from simulation.scene import Scene
from tests.test_language_tier00 import _checkable, _construct, _lines

CONSTRUCTS = tables.CONSTRUCTS
CORPUS = Path(__file__).resolve().parent / "language" / "corpus" / "tier11d"
TOP = ("optical_table", "driven_charge", "wave_bench")
OPTICS = ("ray", "beam", "lens", "mirror", "prism", "slab", "drop", "hot_road", "fermat_path")
BENCH = ("slit", "double_slit", "disc", "gap", "plates", "film_wedge", "newtons_rings", "coating")
ROWS = TOP + OPTICS + BENCH + ("what_if",)
PROPERTY_OWNER = {"what_if": "optical_table"}  # a block line of its table, with no name of its own
ON = {**{word: "table" for word in OPTICS}, **{word: "bench" for word in BENCH}}  # the slot that names the owner
LIST_BUILT = ("double_slit", "gap", "plates", "film_wedge", "newtons_rings")  # the Scene's tuples, one value stated
CORPUS_PROGRAMS = 23
PROGRAM_HEADER = 'language 1\nscene "Example"\naxes 2\ntier 11d\n'


@pytest.fixture(scope="module")
def table():
    return tables.load_constructs(1, CONSTRUCTS)


def _program(text):
    """The top-level constructs of an example, each with its block lines as its block."""
    lines = _lines("language 1\n" + text + "\n")
    tops = []
    for depth, tokens in lines[1:]:
        if depth == 0:
            tops.append([tokens, []])
        else:
            tops[-1][1].append(tokens)
    return tuple(_construct(tokens, [_construct(child) for child in children]) for tokens, children in tops)


def _row(table, word):
    return table.properties[(PROPERTY_OWNER[word], word)] if word in PROPERTY_OWNER else table.top[word]


def _owner_text(table, word):
    """The example of a row as a program: its own example, or for a block line, the line in its table's block."""
    if word not in PROPERTY_OWNER:
        return table.top[word].example
    indented = "\n".join("  " + line for line in table.properties[(PROPERTY_OWNER[word], word)].example.splitlines())
    return f'{PROPERTY_OWNER[word]} "Bench"\n{indented}\n'


def _lowered(table, word):
    text = _owner_text(table, word)
    return lower.lower(PROGRAM_HEADER + text.rstrip("\n") + "\nstop at 1e-3 s\n", file="example.scene", table=table)


def test_the_tier11d_rows_are_in_the_tier11d_file_with_their_fields(table):
    for word in ROWS:
        row = _row(table, word)
        assert "tier11d.toml" in row.where, (word, row.where)
        assert row.tier == "11d" and row.since == 1, word
        assert row.phase == (4 if word == "what_if" else 3), word
        assert row.once is False, word
        assert row.built and row.say and row.example and row.calls, word
        assert row.assumption.startswith("A11."), word


def test_the_optical_table_holds_the_what_if_as_its_block_line(table):
    assert set(table.top["optical_table"].block) == {"what_if"}
    assert ("optical_table", "what_if") in table.properties


@pytest.mark.parametrize("word", OPTICS + BENCH)
def test_each_element_is_a_top_level_construct_on_its_owner(table, word):
    row = table.top[word]
    owner = "optical_table" if word in OPTICS else "wave_bench"
    assert row.slots["name"]["required"] is True and row.slots["name"]["type"] == "text", word
    assert row.slots[ON[word]]["type"] == f"ref {owner}", word
    assert list(row.forms) == [f"{word} <name> on <{ON[word]}>"], word


@pytest.mark.parametrize("word", ROWS)
def test_each_example_matches_its_form_through_the_matcher(table, word):
    text = _owner_text(table, word)
    owner_word = PROPERTY_OWNER.get(word, word)
    owner = next(construct for construct in _program(text) if construct.word.text == owner_word)
    assert signatures.check(_checkable(owner, table.top[owner_word]), table, "example.scene") == [], (word, text)


@pytest.mark.parametrize("word", ROWS)
def test_every_call_names_a_scene_method_with_the_parameters_it_takes(table, word):
    row = _row(table, word)
    named = set(row.slots)
    for call in row.calls:
        method = getattr(Scene, call["method"], None)
        assert callable(method), call["method"]
        parameters = dict(inspect.signature(method).parameters)
        parameters.pop("self")
        args = call.get("args", {})
        given = set(args) | ({call["build_param"]} if "build" in call else set())
        assert given <= set(parameters), (call["method"], sorted(given - set(parameters)))
        required = {name for name, p in parameters.items()
                    if p.default is inspect.Parameter.empty and p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)}
        assert required <= given, (call["method"], sorted(required - given))
        for value in args.values():
            assert value == "none" or value in named or value == "owner", (word, value)
        if "build" in call:
            assert call["build"].startswith("simulation.language.engine_values."), word


@pytest.mark.parametrize("word", ROWS)
def test_each_example_lowers_to_the_calls_of_its_row(table, word):
    form = _lowered(table, word)
    made = [call.method for call in form.calls if call.word == word]
    assert made == [call["method"] for call in _row(table, word).calls], (word, made)


@pytest.mark.xfail(strict=True, reason="the list builder engine_values.one_list (a tuple of one value for the Scene's "
                   "wavelengths, frequencies and gaps) is not in simulation/language/engine_values.py yet")
def test_the_list_builder_the_rows_name_exists():
    assert hasattr(engine_values, "one_list")


def test_the_list_built_rows_name_the_same_builder(table):
    for word in LIST_BUILT:
        built = [call for call in _row(table, word).calls if "build" in call]
        assert built and all(call["build"] == "simulation.language.engine_values.one_list" for call in built), word


def test_the_ladder_takes_the_label_11d():
    assert tiers.position("11d") == tiers.LABELS.index("11d")


def _corpus():
    return sorted(CORPUS.glob("*.scene"))


def test_the_tier11d_corpus_has_its_23_programs():
    assert len(_corpus()) == CORPUS_PROGRAMS


@pytest.mark.xfail(strict=True, reason="the 23 corpus headers say `tier 11day`; the ladder's label is `11d` (physics/"
                   "tiers.py), so the checker gives E501 on each. A one-line fix per file, in the corpus (not in this "
                   "sprint's edit list)")
@pytest.mark.parametrize("path", _corpus(), ids=lambda p: p.name)
def test_each_corpus_header_names_the_ladder_label(path):
    assert "\ntier 11d\n" in path.read_text(encoding="utf-8"), path.name


@pytest.mark.parametrize("path", _corpus(), ids=lambda p: p.name)
def test_each_tier11d_program_lowers_once_its_header_names_the_ladder_label(table, path):
    text = path.read_text(encoding="utf-8").replace("\ntier 11day\n", "\ntier 11d\n")
    lower.lower(text, file=path.name, table=table)


def test_the_corpus_states_no_tier11d_construct_yet_except_as_a_comment(table):
    found = []
    for path in _corpus():
        for depth, tokens in _lines(path.read_text(encoding="utf-8")):
            if depth == 0 and tokens[0].kind is TokenKind.NAME and tokens[0].text in ROWS:
                found.append((path.name, tokens[0].text))
    assert found == [], found
