"""The syntax tree of the scene language (build sprint B5): a node for each production of sections 2.2 to 2.6 that has one.

The productions are read from the specification file itself, so the tree and the grammar cannot drift apart without
a test failing. The two left-factored forms of section 2.5 are parser-only and have no node. Spans are left out of
equality (K2); comments are compared (K2, L3).
"""

import dataclasses
import re
from pathlib import Path

import pytest

from simulation.language.frontend import syntax
from simulation.language.frontend.syntax import Span, Token, TokenKind

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "docs" / "project" / "plans" / "language_spec.md"
PRODUCTION = re.compile(r"^([a-z][a-z_]*)\s*=")
PARSER_ONLY_MARKER = "(* The left-factored forms"
# ValueNoCause (B22b, section 12.5) has no source text, so the parser never makes it: no production.
NON_NODE_CLASSES = {"Span", "Token", "TokenKind", "ValueNoCause"}
SPAN = Span(1, 1, 1, 1)


def _productions():
    """All productions in the EBNF blocks of sections 2.2 to 2.6, as (name, parser_only) in the order the spec gives."""
    text = SPEC.read_text(encoding="utf-8")
    section = text[text.index("### 2.2 Programs") : text.index("### 2.7 The header")]
    found = []
    for block in re.findall(r"```ebnf\n(.*?)```", section, re.S):
        parser_only = False
        for line in block.splitlines():
            if line.startswith(PARSER_ONLY_MARKER):
                parser_only = True
            match = PRODUCTION.match(line)
            if match:
                found.append((match.group(1), parser_only))
    return found


def _node_productions():
    return [name for name, parser_only in _productions() if not parser_only]


def _class_name(production):
    return "".join(part.capitalize() for part in production.split("_"))


def test_the_spec_gives_52_productions_of_which_50_have_nodes():
    productions = _productions()
    assert len(productions) == 53  # 52, the film's four (section 3.9), less the version line, sweep and find
    assert len({name for name, _ in productions}) == 53
    assert [name for name, parser_only in productions if parser_only] == ["expr_after_name", "expr_not_name"]
    assert len(_node_productions()) == 51


def test_every_node_production_has_a_frozen_dataclass_node():
    for production in _node_productions():
        node = getattr(syntax, _class_name(production), None)
        assert node is not None, f"no node class for production {production}"
        assert dataclasses.is_dataclass(node), production
        assert node.__dataclass_params__.frozen, production


def test_the_left_factored_forms_have_no_node():
    assert not hasattr(syntax, "ExprAfterName")
    assert not hasattr(syntax, "ExprNotName")


def test_no_node_class_without_a_production():
    names = {_class_name(p) for p in _node_productions()}
    defined = {
        name
        for name, value in vars(syntax).items()
        if isinstance(value, type) and dataclasses.is_dataclass(value) and value.__module__ == syntax.__name__
    }
    assert defined - NON_NODE_CLASSES == names


def test_node_count_equals_node_production_count():
    nodes = [p for p in _node_productions() if hasattr(syntax, _class_name(p))]
    assert len(nodes) == len(_node_productions()) == 51


def test_every_node_carries_its_comments():
    for production in _node_productions():
        node = getattr(syntax, _class_name(production))
        names = {f.name for f in dataclasses.fields(node)}
        assert "comments" in names, production
        assert "span" in names, production


def test_spans_are_left_out_of_equality():
    tier_a = syntax.Tier(label=Token(TokenKind.NUMBER, "5", Span(4, 6, 4, 6)), comments=(), span=Span(4, 1, 4, 6))
    tier_b = syntax.Tier(label=Token(TokenKind.NUMBER, "5", Span(9, 6, 9, 6)), comments=(), span=Span(9, 1, 9, 6))
    assert tier_a == tier_b


def test_comments_are_compared():
    label = Token(TokenKind.NUMBER, "5", SPAN)
    plain = syntax.Tier(label=label, comments=(), span=SPAN)
    noted = syntax.Tier(label=label, comments=("# the first tier",), span=SPAN)
    assert plain != noted
    assert noted == syntax.Tier(label=label, comments=("# the first tier",), span=Span(7, 1, 7, 9))


def test_token_text_is_compared():
    assert Token(TokenKind.NAME, "Ball", SPAN) != Token(TokenKind.NAME, "Cart", SPAN)
    assert Token(TokenKind.NUMBER, "20", SPAN) != Token(TokenKind.NUMBER, "20.0", SPAN)


def test_nodes_are_frozen():
    tier = syntax.Tier(label=Token(TokenKind.NUMBER, "5", SPAN), comments=(), span=SPAN)
    with pytest.raises(dataclasses.FrozenInstanceError):
        tier.label = None


def test_a_tier_label_keeps_its_text_as_written():
    tier = syntax.Tier(label=Token(TokenKind.LABEL, "13b", SPAN), comments=(), span=SPAN)
    assert tier.label.text == "13b"
    assert tier != syntax.Tier(label=Token(TokenKind.NUMBER, "13", SPAN), comments=(), span=SPAN)
