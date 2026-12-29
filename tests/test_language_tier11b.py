"""Sprint K17 of docs/project/plans/language_spec.md (sections 2.8, 12.3 and 12.5): Tier 11b's rows of the construct table.

K17: bar_on_rails (a bar sliding on rails, A11.20), copper_tube (a tube of eddy rings, A11.29), ring (a closed round
wire, A11.22), carry_magnet (a point magnet carried by a body, A11.11) and lenz_sign (the sign of Lenz's law, A11.21).
The file simulation/language/tables/constructs/tier11b.toml loads with these rows, each with its forms, slots, phase,
once, tier, assumption, calls and example (I6). Every row's example matches its form through
signatures.check; every call names a method of the Scene whose parameters it takes; every example lowers to the calls of
its row; and the Tier 11b corpus checks and lowers. The corpus's K17 lines are comments ("not yet"), so the corpus
programs lower without them; the same lines written as real constructs are tested below.

The examples and the corpus are read as in test_language_tier11a.py, through the same stand-in for the parser (B10, B11).
"""

import inspect
import re
from pathlib import Path

import pytest

from simulation.language.lowering import lower
from simulation.language.checker import signatures
from simulation.language.frontend import tables
from simulation.language.frontend.syntax import TokenKind
from simulation.scene import Scene
from tests.test_language_tier00 import _checkable, _construct, _lines

CONSTRUCTS = tables.CONSTRUCTS
CORPUS = Path(__file__).resolve().parent / "language" / "corpus" / "tier11b"
TIER11B_WORDS = ("bar_on_rails", "copper_tube", "ring", "carry_magnet", "lenz_sign")
PHASES = {"bar_on_rails": 3, "copper_tube": 3, "ring": 3, "carry_magnet": 3, "lenz_sign": 2}
ASSUMPTIONS = {"bar_on_rails": "A11.20", "copper_tube": "A11.29", "ring": "A11.22", "carry_magnet": "A11.11",
               "lenz_sign": "A11.21"}
# The rows that name a thing before them (the matcher and the lowering read names, D9).
PREREQUISITES = {
    "bar_on_rails": "body Bar\n  mass 0.1 kg\n",
    "carry_magnet": "body Magnet\n  mass 0.006 kg\n",
    "copper_tube": ("body Magnet\n  mass 0.006 kg\n"
                    "carry_magnet Moment\n  moment 2.2e5 A m^2\n  carried_by Magnet\n"),
}
PROGRAM_HEADER = 'scene "Example"\naxes 2\ntier 11b\n'
CORPUS_PROGRAMS = 6
# The K17 words the corpus names in its comments (its "not yet" lines); each comment's first word is one of these.
CORPUS_NOT_YET = {"bar_on_rails", "carry_magnet", "add_bar_on_rails", "add_copper_tube", "add_ring", "drive_ring",
                  "set_lenz_sign"}
# Programs waiting on a mechanism the lowering lacks: the word is named with the mechanism (none on this branch yet).
WAITING: dict = {}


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


def test_the_tier11b_rows_are_in_the_tier11b_file_with_their_fields(table):
    for word in TIER11B_WORDS:
        row = table.top[word]
        assert "tier11b.toml" in row.where, (word, row.where)
        assert row.tier == "11b" and row.assumption == ASSUMPTIONS[word], word
        assert row.phase == PHASES[word], word
        assert row.built and row.example, word
        assert row.calls, word
        assert row.block == (), word


def test_the_setting_and_the_declarations_have_their_phases_and_switches_of_their_kind(table):
    assert table.top["lenz_sign"].once is True
    assert table.top["lenz_sign"].slots["sign"]["type"] == "number"
    assert [c["method"] for c in table.top["lenz_sign"].calls] == ["set_lenz_sign"]
    for word in ("bar_on_rails", "copper_tube", "ring", "carry_magnet"):
        assert table.top[word].once is False, word


def test_carry_magnet_declares_the_magnet_that_copper_tube_refers_to(table):
    assert table.top["carry_magnet"].declares == "magnet"
    assert table.top["copper_tube"].slots["magnet"]["type"] == "ref magnet"
    assert table.top["ring"].declares is None  # a ring is named by its word


@pytest.mark.parametrize("word", TIER11B_WORDS)
def test_each_example_matches_its_form_through_the_matcher(table, word):
    row = table.top[word]
    text = PREREQUISITES.get(word, "") + row.example
    constructs = _program(text)
    assert word in {construct.word.text for construct in constructs}, row.example
    for construct in constructs:
        if construct.word.text == word:
            assert signatures.check(_checkable(construct, row), table, "example.scene") == [], (word, row.example)


@pytest.mark.parametrize("text", ["lenz_sign"])
def test_a_phrase_no_form_derives_is_refused_by_the_matcher(table, text):
    errors = signatures.check(_program(text)[0], table, "example.scene")
    assert [error.code for error in errors] == ["E220"]


@pytest.mark.parametrize("word", TIER11B_WORDS)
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


def test_the_optional_slots_of_the_calls_are_the_scene_keywords(table):
    """A slot the Scene takes with a default is optional in its row, so a program may leave it out (A11.22, A11.29)."""
    for word in ("copper_tube", "ring"):
        for slot in ("conductivity", "resistivity", "axis"):
            if slot in table.top[word].slots:
                assert table.top[word].slots[slot]["required"] is False, (word, slot)


def _lowered(table, word, example):
    text = PREREQUISITES.get(word, "") + example + "\nstop at 1e-3 s\n"
    return lower.lower(PROGRAM_HEADER + text, file="example.scene", table=table)


@pytest.mark.parametrize("word", TIER11B_WORDS)
def test_each_example_lowers_to_the_calls_of_its_row(table, word):
    row = table.top[word]
    form = _lowered(table, word, row.example)
    made = [call.method for call in form.calls if call.word == word]
    assert made == [call["method"] for call in row.calls], (word, made)


@pytest.mark.parametrize("word", TIER11B_WORDS)
def test_each_example_lowers_in_its_phase(table, word):
    form = _lowered(table, word, table.top[word].example)
    phases = {call.phase for call in form.calls if call.word == word}
    assert phases == {PHASES[word]}, (word, phases)


def _corpus():
    return sorted(CORPUS.glob("*.scene"))


def test_the_tier11b_corpus_has_its_6_programs():
    assert len(_corpus()) == CORPUS_PROGRAMS


@pytest.mark.parametrize("path", _corpus(), ids=lambda p: p.name)
def test_each_tier11b_program_checks_and_lowers_or_waits_for_its_mechanism(table, path):
    text = path.read_text(encoding="utf-8")
    if path.name in WAITING:
        with pytest.raises(lower.LowerError) as refused:
            lower.lower(text, file=path.name, table=table)
        assert WAITING[path.name] in str(refused.value)
        return
    form = lower.lower(text, file=path.name, table=table)
    assert form.calls


def test_the_corpus_not_yet_lines_name_the_tier11b_words_and_their_scene_calls():
    """Each comment that stands for a construct of this sprint names a word of its rows or the Scene call it lowers to."""
    found = set()
    for path in _corpus():
        for line in path.read_text(encoding="utf-8").splitlines():
            match = re.match(r"# not yet: ([a-z_]+)\(", line)
            if match:
                found.add(match.group(1))
    assert found <= CORPUS_NOT_YET, sorted(found - CORPUS_NOT_YET)


def test_the_corpus_lines_of_the_tier11b_words_match_their_rows(table):
    found = []
    for path in _corpus():
        for depth, tokens in _lines(path.read_text(encoding="utf-8")):
            if depth == 0 and tokens[0].kind is TokenKind.NAME and tokens[0].text in TIER11B_WORDS:
                found.append((path.name, tokens[0].text))
                assert signatures.check(_construct(tokens), table, path.name) == [], (path.name, tokens)
    # decision A10.3: tools/bench/migrate.py writes the rows of Tier 11b; four programs hold them
    assert {name for name, _word in found} >= {"BAR_ON_RAILS.scene", "MAGNET_THROUGH_A_RING.scene"}, found


# ---- the integrator's mechanisms (2026-12-02): the named things and the pair slot -------------------------------------

from simulation.language.analysis import run  # noqa: E402


def _made(table, text):
    form = lower.lower(PROGRAM_HEADER + text + "\nstop at 1 s\n", file="example.scene", table=table)
    return run.make_calls(form)


@pytest.mark.parametrize("word,kind", [("bar_on_rails", "bar_on_rails"), ("carry_magnet", "magnet"),
                                       ("copper_tube", "copper_tube"), ("ring", "ring")])
def test_each_example_runs_in_a_scene_and_is_named_by_the_kind_its_references_hold(table, word, kind):
    row = table.top[word]
    made = _made(table, PREREQUISITES.get(word, "") + "\n" + row.example)
    assert made.failed is None, made.failed
    assert any(key[0] == kind for key in made.names), made.names


def test_a_copper_tube_takes_its_extent_as_the_pair_the_scene_takes(table):
    text = PREREQUISITES["copper_tube"] + (
        "\ncopper_tube Pipe\n  magnet Moment\n  inner 0.01 m\n  outer 0.012 m\n  extent -0.5 m and 0.5 m\n")
    made = _made(table, text)
    assert made.failed is None, made.failed
    [(low, high)] = [tube["extent"] for tube in made.scene.induction().tubes.values()]
    assert (low.value, high.value) == (-0.5, 0.5)


def test_a_pair_slot_refuses_one_value_and_a_wrong_unit():
    from simulation.language import pipeline

    base = 'scene "T"\naxes 2\ntier 11b\nbody Magnet\n  mass 0.006 kg\n  place (0.0, 1.0) m\n'
    base += "carry_magnet Moment\n  moment 2.2e5 A m^2\n  carried_by Magnet\n"
    tube = "copper_tube Pipe\n  magnet Moment\n  inner 0.01 m\n  outer 0.012 m\n  extent {}\nstop at 1 s\n"
    for written in ("0.5 m", "0.5 s and 1 s"):
        codes = [e.code for e in pipeline.check(base + tube.format(written), file="t.scene").errors]
        assert codes and set(codes) == {"E401"}, (written, codes)

