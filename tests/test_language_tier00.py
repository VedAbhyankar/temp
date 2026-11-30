"""Sprint K1 of docs/project/plans/language_spec.md (section 12.3): Tier 0's settings in the construct table.

The check: the file simulation/language_next/tables/constructs/tier00.toml loads with the six rows of Tier 0 (axes,
step, integrator, planet, accelerate, clock), each with its forms, slots, phase, once, tier, assumption, calls, say
and example (I6); every row's example matches its form through signatures.check; every call names a method of the
Scene whose parameters it takes (inspect.signature), and every required parameter of that method is given; the
integrator's words and the planet's words are the engine's (stepping.METHODS, uniform_field's PLANETS); every
setting line of the Tier 0 corpus matches its row.

The examples and the corpus are lexed by lexer.lex. Their phrases are read into items by _items below, a stand-in
for the parser of B10 and B11, which build the same items from the grammar; the matcher then runs on them unchanged.
"""

import inspect
from pathlib import Path

import pytest

from physics.gravitation import laws as stepping
from physics.gravitation.units import PLANETS
from simulation.language_next import lexer, signatures, tables
from simulation.language_next.syntax import Block, Construct, Expr, Item, Phrase, Span, TokenKind
from simulation.scene import Scene

CONSTRUCTS = tables.CONSTRUCTS
CORPUS = Path(__file__).resolve().parent / "language" / "corpus" / "tier0"
TIER0_WORDS = ("axes", "step", "integrator", "planet", "accelerate", "clock")
PHASES = {"axes": 2, "step": 2, "integrator": 2, "planet": 2, "accelerate": 5, "clock": 2}
OPERATORS_OPEN_AN_EXPRESSION = (
    TokenKind.MINUS, TokenKind.PLUS, TokenKind.STAR, TokenKind.SLASH, TokenKind.CARET, TokenKind.LPAREN, TokenKind.DOT,
)


def _join(tokens):
    first, last = tokens[0].span, tokens[-1].span
    return Span(first.start_line, first.start_col, last.end_line, last.end_col)


def _items(tokens):
    """The items of a phrase: a keyword, a comma or an equals sign at depth zero is a connective; a name is a word
    alone, unless an operator or an open bracket holds it inside an expression; every other token joins an
    expression item, which runs to the next connective or word."""
    items, run, depth = [], [], 0

    def close():
        if run:
            span = _join(run)
            items.append(Item(word=None, expression=Expr(first=None, rest=(), comments=(), span=span),
                              connective=None, comments=(), span=span))
            run.clear()

    for token in tokens:
        if depth == 0 and token.kind in (TokenKind.KEYWORD, TokenKind.COMMA, TokenKind.EQUALS):
            close()
            items.append(Item(word=None, expression=None, connective=token, comments=(), span=token.span))
            continue
        if token.kind is TokenKind.NAME and not (run and (depth > 0 or run[-1].kind in OPERATORS_OPEN_AN_EXPRESSION)):
            close()
            items.append(Item(word=token, expression=None, connective=None, comments=(), span=token.span))
            continue
        if token.kind is TokenKind.LPAREN:
            depth += 1
        elif token.kind is TokenKind.RPAREN:
            depth -= 1
        run.append(token)
    close()
    return tuple(items)


def _construct(tokens, children=()):
    """A construct from its line's tokens, the word first, and its property lines as the block."""
    word, rest = tokens[0], tokens[1:]
    phrase_span = _join(rest) if rest else word.span
    block = None
    if children:
        block = Block(constructs=tuple(children), comments=(), span=_join([children[0].word, children[-1].word]))
    return Construct(word=word, phrase=Phrase(items=_items(rest), comments=(), span=phrase_span), block=block,
                     comments=(), span=_join(tokens))


def _lines(text):
    """(depth, tokens) of each line of a program: the depth is the block's, one for a property line."""
    lexed = lexer.lex(text, "example.scene")
    assert lexed.errors == (), lexed.errors
    lines, depth, line = [], 0, []
    for token in lexed.tokens:
        if token.kind is TokenKind.INDENT:
            depth += 1
        elif token.kind is TokenKind.DEDENT:
            depth -= 1
        elif token.kind is TokenKind.NEWLINE:
            if line:
                lines.append((depth, tuple(line)))
                line = []
        elif token.kind is TokenKind.EOF:
            break
        else:
            line.append(token)
    return lines


def _program(text):
    """The top-level constructs of an example, each with its property lines as its block."""
    lines = _lines("language 1\n" + text + "\n")
    assert lines[0][1][0].text == "language", lines[0]
    tops = []
    for depth, tokens in lines[1:]:
        if depth == 0:
            tops.append([tokens, []])
        else:
            assert depth == 1, tokens
            tops[-1][1].append(tokens)
    return tuple(_construct(tokens, [_construct(child) for child in children]) for tokens, children in tops)


@pytest.fixture(scope="module")
def table():
    return tables.load_constructs(1, CONSTRUCTS)


def test_the_table_loads_with_the_tier0_rows(table):
    assert set(table.top) == set(TIER0_WORDS)
    assert table.properties == {}
    for word in TIER0_WORDS:
        row = table.top[word]
        assert row.tier == "0", word
        assert row.since == 1, word
        assert row.built, word
        assert row.phase == PHASES[word], word
        assert row.say and row.example, word
        assert "tier00.toml" in row.where, row.where


def test_every_form_is_a_signature_whose_holes_name_slots(table):
    for word in TIER0_WORDS:
        row = table.top[word]
        for text in row.forms:
            form = signatures.parse_form(text)
            assert form.word == word
        assert row.forms


@pytest.mark.parametrize("word", TIER0_WORDS)
def test_each_example_matches_its_form_through_the_matcher(table, word):
    row = table.top[word]
    constructs = _program(row.example)
    assert word in {construct.word.text for construct in constructs}, row.example
    for construct in constructs:
        assert signatures.check(construct, table, "example.scene") == [], (word, row.example)


@pytest.mark.parametrize("text", ["step", "axes 2 on 3", "integrator explicit"])
def test_a_phrase_no_form_derives_is_refused_by_the_matcher(table, text):
    refused = _program(text)
    errors = signatures.check(refused[0], table, "example.scene")
    assert [error.code for error in errors] == ["E220"]


@pytest.mark.parametrize("word", TIER0_WORDS)
def test_every_call_names_a_scene_method_with_the_parameters_it_takes(table, word):
    row = table.top[word]
    assert row.calls, word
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
            assert value == "none" or value in row.slots, (word, value)
        for condition in ("when", "unless", "if"):
            if condition == "if":
                assert set(call.get("if", {})) <= set(row.slots), word
            elif condition in call:
                assert call[condition] in row.slots, (word, call[condition])


def test_the_integrator_words_are_the_engine_s_methods(table):
    words = signatures.word_alternatives(table.top["integrator"].slots["integrator"]["type"])
    assert {" ".join(alternative) for alternative in words} == set(stepping.METHODS)


def test_the_planet_words_are_the_engine_s_planets(table):
    words = signatures.word_alternatives(table.top["planet"].slots["planet"]["type"])
    assert {" ".join(alternative) for alternative in words} == set(PLANETS) | {"none"}


def _corpus_setting_lines():
    for path in sorted(CORPUS.glob("*.scene")):
        for depth, tokens in _lines(path.read_text(encoding="utf-8")):
            if depth == 0 and tokens[0].kind is TokenKind.NAME and tokens[0].text in TIER0_WORDS:
                yield path.name, _construct(tokens)


def test_every_corpus_setting_line_matches_its_row(table):
    found = list(_corpus_setting_lines())
    assert found, "the Tier 0 corpus holds setting lines"
    words = {construct.word.text for _, construct in found}
    assert {"axes", "step", "accelerate", "clock", "planet"} <= words
    for name, construct in found:
        assert signatures.check(construct, table, name) == [], (name, construct.word.text)
