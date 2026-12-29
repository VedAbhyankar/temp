"""Sprints K15 and K16 of docs/project/plans/language_spec.md (sections 2.8, 12.3 and 12.5): Tier 11a's rows of the construct table.

K15: the electrostatics and charge_magnetism switches, share_charge between two bodies, the body's charge (a property row
of the body, owner body), and the uniform electric_field and magnetic_field. K16: the sources point_charge, shell, wire,
loop, magnet and monopole. The file simulation/language/tables/constructs/tier11a.toml loads with these rows, each with
its forms, slots, phase, once, tier, assumption, calls, say and example (I6); the body's row in tier00.toml lists the
charge in its block, as the loader requires. Every row's example matches its form through signatures.check; every call
names a method of the Scene whose parameters it takes; every example lowers to the calls of its row; and the Tier 11a
corpus checks and lowers, except the programs the corpus itself refuses (listed below with their reasons).

The examples and the corpus are read as in test_language_tier00.py, through the same stand-in for the parser (B10, B11).
"""

import inspect
from pathlib import Path

import dataclasses

import pytest

from simulation.language.lowering import lower
from simulation.language.checker import signatures
from simulation.language.frontend import tables
from simulation.language.frontend.syntax import TokenKind
from simulation.scene import Scene
from tests.test_language_tier00 import _checkable, _construct, _lines

CONSTRUCTS = tables.CONSTRUCTS
CORPUS = Path(__file__).resolve().parent / "language" / "corpus" / "tier11a"
TIER11A_WORDS = ("electrostatics", "charge_magnetism", "share_charge", "electric_field", "magnetic_field",
                 "point_charge", "shell", "wire", "loop", "magnet", "monopole")
PHASES = {"electrostatics": 2, "charge_magnetism": 2, "share_charge": 4, "electric_field": 3, "magnetic_field": 3,
          "point_charge": 3, "shell": 3, "wire": 3, "loop": 3, "magnet": 3, "monopole": 3}
ASSUMPTIONS = {"electrostatics": "A11.3", "charge_magnetism": "A11.13", "share_charge": "A11.1",
               "electric_field": "A11.4", "magnetic_field": "A11.4", "point_charge": "A11.3", "shell": "A11.3",
               "wire": "A11.9", "loop": "A11.9", "magnet": "A11.11", "monopole": "A11.18"}
# The examples that need bodies declared before them (the matcher and the lowering read names, D9).
PREREQUISITES = {"share_charge": "body Ball\n  mass 1.0 kg\nbody Plate\n  mass 1.0 kg\n"}
# The Scene calls of each row, by the method each row's template names (W1), with the parameters the Scene takes.
PROGRAM_HEADER = 'scene "Example"\naxes 2\ntier 11a\n'
CORPUS_PROGRAMS = 24  # the Tier 11a programs of tests/language/corpus/tier11a
CORPUS_WORD_LINES = 38  # the lines of the Tier 11a words in those programs (decision A9.2: tools/bench/migrate.py writes
# every source and switch since the corpus was made again), counted by the last test of this file
# Programs the corpus refuses on its own account: none since the corpus was made again (decision A9.2).
REFUSED_BY_CORPUS: dict = {}
# Programs waiting on a construct of a later tier: the word is named (tier 2's force is not built on this branch).
WAITING: dict = {}  # Millikan's drop waited on Tier 2's force (K4), which is built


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


def test_the_tier11a_rows_are_in_the_tier11a_file_with_their_fields(table):
    for word in TIER11A_WORDS:
        row = table.top[word]
        assert "tier11a.toml" in row.where, (word, row.where)
        assert row.tier == "11a" and row.assumption == ASSUMPTIONS[word], word
        assert row.phase == PHASES[word], word
        assert row.built and row.example, word
        assert row.calls, word
        assert row.block == (), word


def test_the_body_lists_its_charge_and_the_charge_is_a_property_of_the_body(table):
    body = table.top["body"]
    assert "charge" in body.block  # beside Tier 6's shape, angle and omega (K8)
    prop = table.properties[("body", "charge")]
    assert "tier11a.toml" in prop.where
    assert prop.tier == "11a" and prop.assumption == "A11.1" and prop.phase == 4 and prop.once is True
    assert prop.forms == ("charge <charge>",)
    assert list(prop.slots) == ["charge"]
    assert [call["method"] for call in prop.calls] == ["set_charge"]
    assert prop.calls[0]["args"] == {"object_id": "owner", "charge": "charge"}


def test_the_switches_are_settings_and_the_fields_and_sources_declarations(table):
    assert table.top["electrostatics"].slots["electrostatics"]["type"] == "switch"
    assert table.top["charge_magnetism"].slots["charge_magnetism"]["type"] == "switch"
    assert [c["method"] for c in table.top["electrostatics"].calls] == ["set_electrostatics"]
    assert [c["method"] for c in table.top["charge_magnetism"].calls] == ["set_magnetism_between_charges"]
    assert [c["method"] for c in table.top["share_charge"].calls] == ["share_charge"]
    assert [c["method"] for c in table.top["electric_field"].calls] == ["add_uniform_electric_field"]
    assert [c["method"] for c in table.top["magnetic_field"].calls] == ["add_uniform_magnetic_field"]
    assert {word: [c["method"] for c in table.top[word].calls] for word in ("point_charge", "shell", "wire", "loop",
                                                                             "magnet", "monopole")} == {
        "point_charge": ["add_point_charge"], "shell": ["add_shell"], "wire": ["add_wire"], "loop": ["add_loop"],
        "magnet": ["add_magnet"], "monopole": ["add_monopole"]}


@pytest.mark.parametrize("word", TIER11A_WORDS)
def test_each_example_matches_its_form_through_the_matcher(table, word):
    row = table.top[word]
    text = PREREQUISITES.get(word, "") + row.example
    constructs = _program(text)
    assert word in {construct.word.text for construct in constructs}, row.example
    for construct in constructs:
        if construct.word.text == word:
            assert signatures.check(_checkable(construct, row), table, "example.scene") == [], (word, row.example)


def test_the_body_charge_example_matches_through_the_matcher(table):
    body = _program(table.properties[("body", "charge")].example)[0]
    assert [child.word.text for child in body.block.constructs] == ["charge"]
    assert signatures.check(body, table, "example.scene") == []


@pytest.mark.parametrize("text", ["electrostatics", "electrostatics on off", "shell Cap radius 0.5 m"])
def test_a_phrase_no_form_derives_is_refused_by_the_matcher(table, text):
    errors = signatures.check(_program(text)[0], table, "example.scene")
    assert [error.code for error in errors] == ["E220"]


@pytest.mark.parametrize("word", TIER11A_WORDS)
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
        assert required <= set(args), (call["method"], sorted(required - set(args)))
        for value in args.values():
            assert value == "none" or value in named, (word, value)


def test_the_body_charge_calls_name_the_scene_method_and_the_owner_reference(table):
    prop = table.properties[("body", "charge")]
    method = getattr(Scene, "set_charge")
    parameters = [name for name in inspect.signature(method).parameters if name != "self"]
    assert parameters == ["object_id", "charge"]
    assert set(prop.calls[0]["args"]) == set(parameters)


def _lowered(table, word, example):
    text = PREREQUISITES.get(word, "") + example + "\nstop at 1e-3 s\n"
    return lower.lower(PROGRAM_HEADER + text, file="example.scene", table=table)


@pytest.mark.parametrize("word", TIER11A_WORDS)
def test_each_example_lowers_to_the_calls_of_its_row(table, word):
    row = table.top[word]
    form = _lowered(table, word, row.example)
    made = [call.method for call in form.calls if call.word == word]
    assert made == [call["method"] for call in row.calls], (word, made)


def test_the_body_charge_example_lowers_to_set_charge_in_phase_4(table):
    form = _lowered(table, "charge", table.properties[("body", "charge")].example)
    calls = [call for call in form.calls if call.method == "set_charge"]
    assert len(calls) == 1 and calls[0].phase == 4
    assert calls[0].args["object_id"].value.kind == "body"


def _corpus():
    return sorted(CORPUS.glob("*.scene"))


def test_the_tier11a_corpus_has_its_24_programs():
    assert len(_corpus()) == CORPUS_PROGRAMS


@pytest.mark.parametrize("path", _corpus(), ids=lambda p: p.name)
def test_each_tier11a_program_checks_and_lowers_or_waits_for_its_word(table, path):
    text = path.read_text(encoding="utf-8")
    if path.name in REFUSED_BY_CORPUS:
        with pytest.raises(lower.LowerError) as refused:
            lower.lower(text, file=path.name, table=table)
        assert REFUSED_BY_CORPUS[path.name] in str(refused.value)
        return
    if path.name in WAITING:
        with pytest.raises(lower.LowerError) as refused:
            lower.lower(text, file=path.name, table=table)
        assert WAITING[path.name] in str(refused.value)
        return
    form = lower.lower(text, file=path.name, table=table)
    assert form.calls


def test_the_corpus_lines_of_the_tier11a_words_match_their_rows(table):
    found = []
    for path in _corpus():
        for depth, tokens in _lines(path.read_text(encoding="utf-8")):
            if depth == 0 and tokens[0].kind is TokenKind.NAME and tokens[0].text == "anchor":  # a charged anchor (D12)
                tokens = (dataclasses.replace(tokens[0], text="point_charge"), *tokens[1:])
            if depth == 0 and tokens[0].kind is TokenKind.NAME and tokens[0].text in TIER11A_WORDS:
                found.append((path.name, tokens[0].text))
                assert signatures.check(_construct(tokens), table, path.name) == [], (path.name, tokens)
    assert {word for _, word in found} == set(TIER11A_WORDS), found
    assert len(found) == CORPUS_WORD_LINES, len(found)
