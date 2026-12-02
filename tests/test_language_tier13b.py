"""Sprint K10 of docs/project/plans/language_spec.md (sections 2.8, 12.3 and 12.5): Tier 13b's rows of the construct table.

The file simulation/language/tables/constructs/tier13b.toml loads with four rows: relativity (Einstein's or Newton's
mechanics), gravity_at_light_speed (each pull carried at c), event (a named point of spacetime) and light_clock (two
mirrors with a flash between them). Each row carries its forms, slots, phase, once, tier, assumption, calls, say,
slot_say and example (I6). Every row's example matches its form through signatures.check; every call names a method of
the Scene whose parameters it takes; every example lowers to the calls of its row. The readings proper_time and lifetime
are rows of readings.toml already, and this module checks that they are there.

The waiting case is a strict xfail that names its mechanism: the watch of proper time (W3, A13.20), which lower.py refuses
as not lowered until the integrator lane builds it. The corpus of tests/language/corpus/tier13b checks program by program;
its "# not yet:" lines name the K10 calls that the words will make.
"""

import inspect
import re
import tomllib
from pathlib import Path

import pytest

from simulation.language import defaults, lower, run, signatures, tables
from simulation.language.syntax import TokenKind
from simulation.scene import Scene
from tests.test_language_defaults import parse
from tests.test_language_tier00 import _checkable, _construct, _lines

CONSTRUCTS = tables.CONSTRUCTS
ROOT = Path(__file__).resolve().parent.parent
CORPUS = Path(__file__).resolve().parent / "language" / "corpus" / "tier13b"
READINGS = ROOT / "simulation" / "language" / "tables" / "readings.toml"
TIER13B_WORDS = ("relativity", "gravity_at_light_speed", "event", "light_clock")
PHASES = {"relativity": 2, "gravity_at_light_speed": 2, "event": 3, "light_clock": 3}
ONCE = {"relativity": True, "gravity_at_light_speed": True}
ASSUMPTIONS = {"relativity": "A13.19", "gravity_at_light_speed": "A13.30", "event": "A13.21", "light_clock": "A13.28"}
CORPUS_PROGRAMS = 16
# The Scene calls that the corpus's "# not yet:" lines name for the K10 words (the lines are comments until the words land).
K10_CORPUS_METHODS = {"add_event", "add_light_clock", "set_gravity_at_light_speed"}

HEADER = 'language 1\nscene "Example"\naxes 2\ntier 13b\n'


@pytest.fixture(scope="module")
def table():
    return tables.load_constructs(1, CONSTRUCTS)


def _program(text):
    """The top-level constructs of an example (its own header is added), each with its property lines as its block."""
    lines = _lines("language 1\n" + text + "\n")
    tops = []
    for depth, tokens in lines[1:]:
        if depth == 0:
            tops.append([tokens, []])
        else:
            tops[-1][1].append(tokens)
    return tuple(_construct(tokens, [_construct(child) for child in children]) for tokens, children in tops)


def _lowered(example):
    return lower.lower(HEADER + example + "\nstop at 1e-3 s\n", file="example.scene")


def test_the_tier13b_rows_are_in_the_tier13b_file_with_their_fields(table):
    for word in TIER13B_WORDS:
        row = table.top[word]
        assert "tier13b.toml" in row.where, (word, row.where)
        assert row.tier == "13b" and row.assumption == ASSUMPTIONS[word] and row.since == 1, word
        assert row.phase == PHASES[word] and row.once is ONCE.get(word, False), word
        assert row.built and row.say and row.example, word
        assert row.calls, word
        assert row.block == (), word


def test_every_block_slot_has_its_slot_say(table):
    for word in TIER13B_WORDS:
        row = table.top[word]
        block_slots = set(row.slots) - set(signatures.hole_names(row))
        assert block_slots <= set(row.slot_say), (word, sorted(block_slots - set(row.slot_say)))


def test_the_settings_default_to_off_and_the_default_makes_no_call(table):
    for word, method in (("relativity", "set_relativity"), ("gravity_at_light_speed", "set_gravity_at_light_speed")):
        slot = table.top[word].slots[word]
        assert slot["default"] == "off" and slot["assumption"] == ASSUMPTIONS[word], word
        made = [call.method for call in _lowered("").calls if call.word == word]
        assert made == [], (word, made)
        assert method not in [call.method for call in _lowered("").calls]


def test_the_light_clock_across_is_the_vector_the_scene_takes(table):
    assert table.top["light_clock"].slots["across"]["type"] == "vector m"


def test_the_default_records_of_relativity_name_its_assumption(table):
    text = HEADER + "stop at 1e-3 s\n"
    found = defaults.defaults_of(parse(text), file="example.scene", source=text, table=table)
    records = [record for record in found if record.construct == "relativity"]
    assert [(r.slot, r.value, r.assumption) for r in records] == [("relativity", "off", "A13.19")], records
    assert records[0].sentence.startswith("relativity off"), records[0].sentence


@pytest.mark.parametrize("word", TIER13B_WORDS)
def test_each_example_matches_its_form_through_the_matcher(table, word):
    row = table.top[word]
    constructs = _program(row.example)
    assert word in {construct.word.text for construct in constructs}, row.example
    for construct in constructs:
        if construct.word.text == word:
            assert signatures.check(_checkable(construct, row), table, "example.scene") == [], (word, row.example)


@pytest.mark.parametrize("word", TIER13B_WORDS)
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


@pytest.mark.parametrize("word", TIER13B_WORDS)
def test_each_example_lowers_to_the_calls_of_its_row(table, word):
    row = table.top[word]
    form = _lowered(row.example)
    made = [call.method for call in form.calls if call.word == word]
    assert made == [call["method"] for call in row.calls], (word, made)


@pytest.mark.xfail(strict=True, reason="waits on lower.py: the watch of proper time, `watch W: B.proper_time reaches T`, "
                                       "lowers to watch_proper_time(B, T) (W3, A13.20), and lower.py refuses it as not "
                                       "lowered until the integrator lane builds that lowering")
def test_the_watch_of_proper_time_lowers_to_watch_proper_time_with_the_body_and_the_time():
    text = (HEADER + 'body "Clock"\n  x (0.0, 0.0) m\n'
            'watch tau: "Clock".proper_time reaches 1.0 s\nstop at 1e-3 s\n')
    form = lower.lower(text, file="example.scene")
    calls = [call for call in form.calls if call.method == "watch_proper_time"]
    assert len(calls) == 1 and set(calls[0].args) == {"object_id", "tau"}, calls


@pytest.mark.parametrize("member", ("proper_time", "lifetime"))
def test_the_readings_proper_time_and_lifetime_are_rows_of_readings_toml(member):
    rows = tomllib.loads(READINGS.read_text(encoding="utf-8"))["reading"]
    found = [row for row in rows if row["owner"] == "body" and row["member"] == member]
    assert len(found) == 1, found
    assert found[0]["tier"] == "13b" and found[0]["dimension"] == {"time": 1}, found[0]


def test_the_corpus_has_its_16_programs():
    assert len(sorted(CORPUS.glob("*.scene"))) == CORPUS_PROGRAMS


@pytest.mark.parametrize("path", sorted(CORPUS.glob("*.scene")), ids=lambda p: p.name)
def test_each_tier13b_program_checks_and_lowers(table, path):
    form = lower.lower(path.read_text(encoding="utf-8"), file=path.name, table=table)
    assert form.calls


def test_the_corpus_not_yet_lines_name_the_k10_calls_and_nothing_else_of_them():
    named = set()
    for path in sorted(CORPUS.glob("*.scene")):
        for line in path.read_text(encoding="utf-8").splitlines():
            match = re.match(r"# not yet: (\w+)\(", line)
            if match and match.group(1) in K10_CORPUS_METHODS:
                named.add(match.group(1))
    assert named == K10_CORPUS_METHODS, sorted(K10_CORPUS_METHODS - named)


def test_the_corpus_lines_of_the_tier13b_words_match_their_rows(table):
    found = []
    for path in sorted(CORPUS.glob("*.scene")):
        for depth, tokens in _lines(path.read_text(encoding="utf-8")):
            if depth == 0 and tokens[0].kind is TokenKind.NAME and tokens[0].text in TIER13B_WORDS:
                found.append((path.name, tokens[0].text))
                assert signatures.check(_construct(tokens), table, path.name) == [], (path.name, tokens)
    assert found, "the corpus holds no line of a Tier 13b word"
