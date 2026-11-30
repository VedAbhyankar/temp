"""Sprint K2 of docs/project/plans/language_spec.md (sections 12.3 and 12.5): Tier 1's row of the construct table, metric.

The check: the file simulation/language_next/tables/constructs/tier01.toml loads with the metric row (its tier 1, its
assumption A1.3, phase 1 as a bend of I3, once), and its form matches its example through signatures.check; its words
are the engine's (physics.analytical.central.METRICS), and each word carries the tier and assumption of its registry
entry (K1 ruling: slots.metric.words); its two calls name Scene.set_metric with the parameter it takes, and are made
only for the words that bend A1.3; the Tier 0 and Tier 1 corpus holds the metric lines the row must match.

The examples and the corpus are read as in test_language_tier00.py, through the same stand-in for the parser (B10, B11).
"""

import inspect
from pathlib import Path

import pytest

from physics.analytical.central import METRICS
from simulation.language_next import signatures, tables
from simulation.language_next.syntax import TokenKind
from simulation.scene import Scene
from tests.test_language_tier00 import _construct, _lines

CONSTRUCTS = tables.CONSTRUCTS
CORPORA = (
    Path(__file__).resolve().parent / "language" / "corpus" / "tier0",
    Path(__file__).resolve().parent / "language" / "corpus" / "tier1",
)
METRIC_WORDS = {"euclidean": ("1", "A1.3"), "manhattan": ("5", "A5.14"), "chebyshev": ("5", "A5.14")}
METRIC_CORPUS_LINES = 0  # the metric lines of the Tier 0 and Tier 1 programs, counted by the last test of this file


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


def test_the_metric_row_is_in_the_tier1_file_with_its_tier_assumption_and_phase(table):
    row = table.top["metric"]
    assert "tier01.toml" in row.where, row.where
    assert row.tier == "1" and row.assumption == "A1.3" and row.since == 1
    assert row.phase == 1, "set_metric is a bend (A0.43), phase 1 of I3"
    assert row.once is True
    assert row.built and row.say and row.example
    assert row.forms == ("metric <metric>",)
    assert row.block == () and row.owner is None
    assert {word for word, r in table.top.items() if "tier01.toml" in r.where} == {"metric"}


def test_the_metric_slot_defaults_to_euclidean_and_lists_the_words_with_their_tiers(table):
    slot = table.top["metric"].slots["metric"]
    assert slot["default"] == "euclidean" and slot["assumption"] == "A1.3" and slot["required"] is False
    assert {word: (w["tier"], w["assumption"]) for word, w in slot["words"].items()} == METRIC_WORDS


def test_the_metric_words_are_the_engine_s_metrics(table):
    words = signatures.word_alternatives(table.top["metric"].slots["metric"]["type"])
    assert {" ".join(alternative) for alternative in words} == set(METRICS)
    assert set(METRIC_WORDS) == set(METRICS)


def test_the_example_matches_its_form_through_the_matcher(table):
    row = table.top["metric"]
    constructs = _program(row.example)
    assert [construct.word.text for construct in constructs] == ["metric"]
    assert signatures.check(constructs[0], table, "example.scene") == []


@pytest.mark.parametrize("text", ["metric", "metric taxicab"])
def test_a_phrase_no_form_derives_is_refused_by_the_matcher(table, text):
    errors = signatures.check(_program(text)[0], table, "example.scene")
    assert [error.code for error in errors] == ["E220"]


def test_each_call_names_set_metric_and_its_parameter(table):
    row = table.top["metric"]
    parameters = [name for name in inspect.signature(Scene.set_metric).parameters if name != "self"]
    assert parameters == ["name"]
    found = []
    for call in row.calls:
        assert call["method"] == "set_metric"
        assert call["args"] == {"name": "metric"}
        assert set(call["if"]) == {"metric"}
        found.append(call["if"]["metric"])
    assert found == ["manhattan", "chebyshev"], "euclidean is the scene's own metric and makes no bend"


def test_the_calls_bend_only_the_words_of_tier_5(table):
    for call in table.top["metric"].calls:
        word = call["if"]["metric"]
        assert METRIC_WORDS[word] == ("5", "A5.14"), word


def _metric_lines():
    for directory in CORPORA:
        for path in sorted(directory.glob("*.scene")):
            for depth, tokens in _lines(path.read_text(encoding="utf-8")):
                if depth == 0 and tokens[0].kind is TokenKind.NAME and tokens[0].text == "metric":
                    yield path.name, tokens


def test_every_metric_line_of_the_tier0_and_tier1_corpus_matches_the_row(table):
    matched = 0
    for name, tokens in _metric_lines():
        matched += 1
        assert signatures.check(_construct(tokens), table, name) == [], (name, tokens)
    assert matched == METRIC_CORPUS_LINES, matched
