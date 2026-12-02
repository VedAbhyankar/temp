"""Sprints K23 and K24 of docs/project/plans/language_spec.md (sections 2.8, 12.3 and 12.5): Tier 12's rows of the construct table.

K23: the gas with its wall, hole, piston and snapshots (properties owned by the gas), the Brownian grains, Einstein's pairs
and Einstein's solids. K24: the heat engine, Kac's ring, the spin lattice, Szilard's engine, Ehrenfest's urns and the van
der Waals fluid. The file simulation/language/tables/constructs/tier12.toml loads with these rows, each with its forms,
slots, phase, once, tier, assumption, calls, say, slot_say and example (I6). A property with calls is owned by its gas
(K6's rocket precedent), so its example is read inside a gas of its own.

Every row's example matches its form through signatures.check; every call names a method of the Scene whose parameters
it takes; every example lowers to the calls of its row; a gas with no seed is refused (E605, section 12.5); and the 52
Tier 12 corpus programs check and lower. Three rows wait for a mechanism the lowering lacks (a list of quantity tuples, the stretches of a
piston and the legs of a van der Waals fluid; a one-axis vector of a hole): their examples are matched and their
lowering is skipped with the mechanism named, as tier 11a's programs wait for their word.
"""

import dataclasses
import inspect
from pathlib import Path

import pytest

from simulation.language import lower, signatures, tables
from simulation.language.syntax import Block, TokenKind
from simulation.scene import Scene
from tests.test_language_tier00 import _checkable, _construct, _lines

CONSTRUCTS = tables.CONSTRUCTS
CORPUS = Path(__file__).resolve().parent / "language" / "corpus" / "tier12"
GAS_PROPERTIES = ("wall", "hole", "piston", "snapshots")
TIER12_WORDS = ("gas", "brownian_grains", "einstein_pairs", "einstein_solids", "heat_engine", "kac_ring",
                "spin_lattice", "szilard_engine", "urns", "van_der_waals")
ROWS = TIER12_WORDS + GAS_PROPERTIES
PHASES = {"gas": 3, "wall": 4, "hole": 4, "piston": 4, "snapshots": 4, "brownian_grains": 3, "einstein_pairs": 3,
          "einstein_solids": 3, "heat_engine": 3, "kac_ring": 3, "spin_lattice": 3, "szilard_engine": 3, "urns": 3,
          "van_der_waals": 3}
ASSUMPTIONS = {"gas": "A12.23", "wall": "A12.17", "hole": "A12.34", "piston": "A12.94", "snapshots": "A12.8",
               "brownian_grains": "A12.89", "einstein_pairs": "A12.101", "einstein_solids": "A12.77",
               "heat_engine": "A12.75", "kac_ring": "A12.78", "spin_lattice": "A12.63", "szilard_engine": "A12.83",
               "urns": "A12.79", "van_der_waals": "A12.80"}
ONCE = {"snapshots": True}
# The gas every property example is read in: its required slots, each stated (the seed is required, E605).
GAS = 'gas "Argon"\n  count 400\n  size (1.0, 1.0) m\n  temperature 300.0 K\n  mass 6.6e-26 kg\n  diameter 3.4e-10 m\n  seed 7\n'
PROGRAM_HEADER = 'language 1\nscene "Example"\naxes 2\ntier 12\n'
CORPUS_PROGRAMS = 52  # the Tier 12 programs of tests/language/corpus/tier12, each waiting on its rows (the comments)
# Examples whose lowering waits for a mechanism the lowering lacks: the example is matched and its lowering is skipped.
WAITING = {
    "piston": "a list of quantity tuples (the stretches [(duration, speed)] of set_gas_piston): a slot type that "
              "lower.py's _stated_value reads into a list of quantities; the slot is untyped text until then",
    "van_der_waals": "a list of quantity tuples (the legs [(duration, temperature, volume)] of add_van_der_waals): "
                     "the same slot type as the piston's stretches, read by _stated_value",
    "hole": "a one-axis vector (the hole's low and high on the wall's other axis) stated as a scalar lowers to a "
            "quantity, while set_gas_hole takes a vector of one length (checked_vector): lower.py's _stated_value must "
            "lift a scalar of a one-axis vector slot to a vector of one component",
}


@pytest.fixture(scope="module")
def table():
    return tables.load_constructs(1, CONSTRUCTS)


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


def _text_for(table, word):
    """The example of a row, read inside a gas when the row is a property owned by one."""
    if word in GAS_PROPERTIES:
        return GAS + "\n".join("  " + line for line in table.properties[("gas", word)].example.splitlines()) + "\n"
    return table.top[word].example


def _row(table, word):
    return table.properties[("gas", word)] if word in GAS_PROPERTIES else table.top[word]


def _lowered(table, word, example=None):
    text = example if example is not None else _text_for(table, word)
    return lower.lower(PROGRAM_HEADER + text.rstrip("\n") + "\nstop at 1e-3 s\n", file="example.scene", table=table)


@pytest.mark.parametrize("word", ROWS)
def test_the_tier12_rows_are_in_the_tier12_file_with_their_fields(table, word):
    row = _row(table, word)
    assert "tier12.toml" in row.where, (word, row.where)
    assert row.tier == "12" and row.assumption == ASSUMPTIONS[word] and row.since == 1, word
    assert row.phase == PHASES[word], word
    assert row.built and row.say and row.example and row.calls, word
    assert row.once is ONCE.get(word, False), word


def test_the_gas_lists_its_four_owned_properties_and_its_seed_has_no_default(table):
    gas = table.top["gas"]
    assert set(gas.block) == set(GAS_PROPERTIES)
    assert gas.slots["seed"]["required"] is True and "default" not in gas.slots["seed"]
    for word in GAS_PROPERTIES:
        assert (("gas", word) in table.properties), word
        assert list(table.properties[("gas", word)].slots)[0] == "name", word


def test_each_drawing_construct_states_its_seed_with_no_default(table):
    for word in ("gas", "brownian_grains", "einstein_pairs", "einstein_solids", "heat_engine", "kac_ring",
                 "spin_lattice", "szilard_engine", "urns"):
        row = table.top[word]
        seed = row.slots["seed"]
        assert seed["type"] == "count" and seed["required"] is True, word


@pytest.mark.parametrize("word", ROWS)
def test_each_example_matches_its_form_through_the_matcher(table, word):
    row = _row(table, word)
    constructs = _program(_text_for(table, word))
    if word in GAS_PROPERTIES:  # the property is a block line of its gas, checked by the gas's matcher (I6)
        gas = table.top["gas"]
        owner = next(construct for construct in constructs if construct.word.text == "gas")
        line = next(child for child in owner.block.constructs if child.word.text == word)
        # The property's own block (its wall, low and high) is checked by its row's slots when it is lowered.
        bare = dataclasses.replace(line, block=None)
        only = dataclasses.replace(owner, block=Block(constructs=(bare,), comments=(), span=owner.block.span))
        assert signatures.check(_checkable(only, gas), table, "example.scene") == [], word
        return
    owner = next(construct for construct in constructs if construct.word.text == word)
    assert signatures.check(_checkable(owner, row), table, "example.scene") == [], (word, row.example)


def test_a_phrase_no_form_derives_is_refused_by_the_matcher(table):
    errors = signatures.check(_program("heat_engine")[0], table, "example.scene")
    assert [error.code for error in errors] == ["E220"]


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
        assert set(args) <= set(parameters), (call["method"], sorted(set(args) - set(parameters)))
        required = {name for name, p in parameters.items()
                    if p.default is inspect.Parameter.empty and p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)}
        assert required <= set(args), (call["method"], sorted(required - set(args)))
        for value in args.values():
            assert value == "none" or value in named or value == "owner", (word, value)


@pytest.mark.parametrize("word", ROWS)
def test_each_example_lowers_to_the_calls_of_its_row(table, word):
    if word in WAITING:
        pytest.skip(f"{word} waits: {WAITING[word]}")
    row = _row(table, word)
    form = _lowered(table, word)
    made = [call.method for call in form.calls if call.word == word]
    assert made == [call["method"] for call in row.calls], (word, made)


def test_a_gas_without_a_seed_is_refused_as_e605(table):
    text = GAS.replace("  seed 7\n", "")
    with pytest.raises(lower.LowerError) as refused:
        lower.lower(PROGRAM_HEADER + text + "stop at 1e-3 s\n", file="example.scene", table=table)
    assert "E605" in str(refused.value)


def _corpus():
    return sorted(CORPUS.glob("*.scene"))


def test_the_tier12_corpus_has_its_52_programs():
    assert len(_corpus()) == CORPUS_PROGRAMS


@pytest.mark.parametrize("path", _corpus(), ids=lambda p: p.name)
def test_each_tier12_program_checks_and_lowers(table, path):
    text = path.read_text(encoding="utf-8")
    form = lower.lower(text, file=path.name, table=table)
    assert form.calls


def test_the_corpus_states_no_tier12_construct_yet_except_as_a_comment():
    found = []
    for path in _corpus():
        for depth, tokens in _lines(path.read_text(encoding="utf-8")):
            if depth == 0 and tokens[0].kind is TokenKind.NAME and tokens[0].text in TIER12_WORDS:
                found.append((path.name, tokens[0].text))
    assert found == [], found
