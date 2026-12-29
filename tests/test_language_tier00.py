"""Sprints K1 and K2 of docs/project/plans/language_spec.md (sections 12.3 and 12.5): Tier 0's rows in the construct table.

The check: the file simulation/language/tables/constructs/tier00.toml loads with the seven rows of Tier 0 (axes,
step, integrator, planet, accelerate, clock of K1; body of K2), each with its forms, slots, phase, once, tier,
assumption, calls, say and example (I6); every row's example matches its form through signatures.check; every call
names a method of the Scene whose parameters it takes (inspect.signature), and every required parameter of that method
is given; the integrator's words and the planet's words are the engine's (stepping.METHODS, uniform_field's PLANETS),
and the integrator's words of tier 5 are listed with their tier (K2); every setting line and every body line of the
Tiers 0 and 1 programs matches its row.

The body's properties are slots of its row (I6), and signatures.check reads a block's properties only against the
rows of their own (B17). The tests check a body's properties by their names against the row's slots, and pass the
matcher the body without them; the open point is in the file's header. The one pending slot, shape (K8), is named by the
template of add_rigid_body and is not a slot until K8 adds it, so a body with a shape gives E222.

The examples and the corpus are lexed by lexer.lex. Their phrases are read into items by _items below, a stand-in
for the parser of B10 and B11, which build the same items from the grammar; the matcher then runs on them unchanged.
"""

import dataclasses
import inspect
from pathlib import Path

import pytest

from physics.gravitation import laws as stepping
from physics.gravitation.units import PLANETS
from simulation.language.frontend import lexer, spelling, tables
from simulation.language.checker import signatures
from simulation.language.frontend.syntax import (
    Block,
    Construct,
    Expr,
    Item,
    Phrase,
    Span,
    TokenKind,
)
from simulation.scene import Scene

CONSTRUCTS = tables.CONSTRUCTS
WORLDS = Path(__file__).resolve().parents[1] / "worlds"
CORPUS = WORLDS / "tier0"
CORPUS_TIER1 = WORLDS / "tier1"
TIER0_WORDS = ("axes", "step", "integrator", "planet", "accelerate", "clock", "body")
PHASES = {"axes": 2, "step": 2, "integrator": 2, "planet": 2, "accelerate": 5, "clock": 2, "body": 3}
BODY_SLOTS = ("name", "x", "v", "a", "mass", "gm", "radius", "rate")
PENDING_SLOTS = {"body": {"shape"}}  # K8 adds the slot shape; add_rigid_body names it until then
BODY_BODIES_IN_CORPUS = 192  # the body lines of the Tier 0 and Tier 1 programs, counted by the last test of this file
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
    constants = spelling.load().constants
    if word.text == "bend" and rest and rest[0].text in constants:  # a constant of nature, bent (design review D12)
        word, rest = dataclasses.replace(rest[0], text=constants[rest[0].text], written=f"bend {rest[0].text}"), rest[1:]
    phrase_span = _join(rest) if rest else word.span
    block = None
    if children:
        block = Block(constructs=tuple(children), comments=(), span=_join([children[0].word, children[-1].word]))
    node = Construct(word=word, phrase=Phrase(items=_items(rest), comments=(), span=phrase_span), block=block,
                     comments=(), span=_join(tokens))
    return spelling._construct(node, None, []) if children else node  # the words of the language to keys (annex A)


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
    lines = _lines(text + "\n")
    tops = []
    for depth, tokens in lines:
        if depth == 0:
            tops.append([tokens, []])
        else:
            assert depth == 1, tokens
            tops[-1][1].append(tokens)
    return tuple(_construct(tokens, [_construct(child) for child in children]) for tokens, children in tops)


@pytest.fixture(scope="module")
def table():
    return tables.load_constructs(CONSTRUCTS)


def test_the_table_loads_with_the_tier0_rows(table):
    assert {word for word, row in table.top.items() if "tier00.toml" in row.where} == set(TIER0_WORDS) | {"rest"}  # rest: A0.50
    # K8 re-opens the body row (logged): its properties shape, angle and omega are rows of tier06.toml, and K15's
    # charge a row of tier11a.toml
    assert {key for key in table.properties if key[0] in TIER0_WORDS} == {("body", "shape"), ("body", "angle"),
                                                                          ("body", "omega"), ("body", "charge"), ("body", "lifetime"), ("body", "drag"), ("body", "surface"), ("body", "stokes_drag"),
                                                                          ("body", "colour")}
    for word in TIER0_WORDS:
        row = table.top[word]
        assert row.tier == "0", word
        assert row.built, word
        assert row.phase == PHASES[word], word
        assert row.example, word
        assert "tier00.toml" in row.where, row.where


def test_the_body_row_has_its_seven_slots_with_their_types_and_defaults(table):
    row = table.top["body"]
    assert set(row.slots) == set(BODY_SLOTS)
    assert row.slots["name"]["type"] == "text" and row.slots["name"]["required"] is True
    for word in ("x", "v", "a"):
        assert row.slots[word]["default"] == "zero", word
        assert row.slots[word]["type"].startswith("vector "), word
    for word in ("mass", "gm", "radius", "rate"):
        assert "default" not in row.slots[word], word
        assert row.slots[word]["required"] is False, word
    assert row.block == ("shape", "angle", "omega", "charge", "lifetime", "drag", "colour") and row.owner is None  # re-openings of K8, K15, K10, K3


@pytest.mark.parametrize(("word", "tier", "assumption"), [
    ("mass", "2", "A2.2"), ("gm", "5", "A5.43"), ("radius", "4", "A4.8"), ("rate", "0", "A0.45"),
])
def test_each_body_property_carries_the_tier_and_assumption_that_introduce_it(table, word, tier, assumption):
    slot = table.top["body"].slots[word]
    assert slot["tier"] == tier and slot["assumption"] == assumption, word


def test_the_integrator_words_of_tier_5_are_listed_with_their_tier(table):
    words = table.top["integrator"].slots["integrator"]["words"]
    assert words == {
        "explicit_euler": {"tier": "0", "assumption": "A5.7", "engine": "explicit euler"},
        "symplectic_euler": {"tier": "5", "assumption": "A5.7", "engine": "symplectic euler"},
        "velocity_verlet": {"tier": "5", "assumption": "A5.7", "engine": "velocity verlet"}}
    assert set(words) == {alt[0] for alt in signatures.word_alternatives(
        table.top["integrator"].slots["integrator"]["type"])}


def test_a_body_with_a_shape_is_accepted_from_K8_on(table):
    constructs = _program("body Ball\n  mass 1 kg\n  shape disc 1 m")
    errors = signatures.check(_checkable(constructs[0], table.top["body"]), table, "example.scene")
    assert errors == []


def _checkable(construct, row):
    """The construct without its slot properties: the matcher reads a block's properties against rows of their own
    (I6, B17), so a body's x, v, a and the rest are checked by name against the row's slots below."""
    if construct.block is None:
        return construct
    kept = tuple(child for child in construct.block.constructs if child.word.text not in row.slots)
    block = Block(constructs=kept, comments=construct.block.comments, span=construct.block.span) if kept else None
    return dataclasses.replace(construct, block=block)


def _slot_properties_are_slots(construct, row, table=None):
    if construct.block is None:
        return True
    return all(
        child.word.text in row.slots
        or (table is not None and (row.word, child.word.text) in table.properties)
        for child in construct.block.constructs
    )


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
        assert _slot_properties_are_slots(construct, row), (word, row.example)
        assert signatures.check(_checkable(construct, row), table, "example.scene") == [], (word, row.example)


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
        passed = set(args) | ({call["build_param"]} if "build_param" in call else set())  # K8: a builder's argument
        assert passed <= set(parameters), (call["method"], sorted(passed - set(parameters)))
        required = {name for name, p in parameters.items()
                    if p.default is inspect.Parameter.empty and p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)}
        assert required <= passed, (call["method"], sorted(required - passed))
        named = set(row.slots) | PENDING_SLOTS.get(word, set())
        named |= {name for (owner, _), prop in table.properties.items() if owner == word for name in prop.slots}
        for value in args.values():
            assert value == "none" or value in named, (word, value)
        for condition in ("when", "unless", "if"):
            if condition == "if":
                assert set(call.get("if", {})) <= named, word
            elif condition in call:
                assert call[condition] in named, (word, call[condition])


def test_each_body_call_is_chosen_by_its_deciding_property(table):
    """S32's choice as the templates of the row give it (W1: one condition a template; K8 adds the shape's four and the
    `unless` of the two add_body templates, which a shape takes instead)."""
    found = []
    for call in table.top["body"].calls:
        if "unless_any" in call:
            condition = ("unless_any", tuple(call["unless_any"]))
        else:
            condition = ("unless", call["unless"]) if "unless" in call else ("when", call["when"])
        found.append((call["method"], *condition))
    assert found == [("add_object", "unless_any", ("mass", "gm", "rate")), ("add_rate_object", "when", "rate"),
                     ("add_body", "unless", "shape"), ("add_body", "unless", "shape"),
                     *[("add_rigid_body", "when", "shape")] * 6]  # disc, box, dumbbell, ring, ball, lumped_rod


def test_the_integrator_words_are_one_identifier_each_and_the_engine_s_methods(table):
    """Note 161: each word is one identifier; its engine column is the Scene's string (stepping.METHODS)."""
    words = table.top["integrator"].slots["integrator"]["words"]
    assert all(len(alt) == 1 for alt in
               signatures.word_alternatives(table.top["integrator"].slots["integrator"]["type"]))
    assert {entry["engine"] for entry in words.values()} == set(stepping.METHODS)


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


def _body_constructs(text):
    """The top-level body constructs of a program, each with its property lines (depth one) as its block."""
    tops = []
    for depth, tokens in _lines(text):
        if depth == 0:
            tops.append([tokens, []])
        elif depth == 1 and tops:
            tops[-1][1].append(tokens)
    return [_construct(tokens, [_construct(child) for child in children])
            for tokens, children in tops if tokens[0].text == "body"]


def _tier0_and_tier1_programs():
    for directory in (CORPUS, CORPUS_TIER1):
        for path in sorted(directory.glob("*.scene")):
            yield path.name, path.read_text(encoding="utf-8")


def test_every_body_line_of_the_tier0_and_tier1_programs_matches_its_row(table):
    row = table.top["body"]
    found = 0
    for name, text in _tier0_and_tier1_programs():
        for construct in _body_constructs(text):
            assert _slot_properties_are_slots(construct, row, table), (name, construct.word.text)
            assert signatures.check(_checkable(construct, row), table, name) == [], (name, construct.word.text)
            found += 1
    assert found == BODY_BODIES_IN_CORPUS, found


# Sprint B33 (section 12.2): a watch extreme lowers to watch_extremum (W3, D26). The thrown ball's top, read by
# `watch top: Ball.y max`, holds v0^2 / (2 g_R) (Tier 1's program of a throw on two axes, a copy of THROWN_UP's line).

THROWN_TOP = """scene "Ball thrown straight up, its top read"
axes 2
tier 1
step 0.001 s

body Ball
  place (0.0, 0.0) m
  velocity (0.0, 14.7) m/s
  acceleration (0.0 m/s^2, -surface_pull(earth))

watch top: Ball.y max
watch w2: Ball.y reaches 0.0 m
ask peak = Ball.y at top
stop when w2
"""


def test_a_watch_extreme_lowers_to_watch_extremum_and_the_top_holds_v0_squared_over_2_g():
    from simulation.mechanics import uniform_field
    from simulation.language.analysis import answers, run as runner
    from simulation.language import pipeline

    checked = pipeline.check(THROWN_TOP, file="thrown_top.scene")
    assert checked.errors == () and checked.form is not None
    assert [call.method for call in checked.form.calls if call.word == "watch"][0] == "watch_extremum"
    result = runner.run(checked.form)
    assert result.ok and result.stopped
    g = uniform_field.surface_pull("earth").value
    closed = 14.7 * 14.7 / (2.0 * g)  # v0^2 / (2 g_R), the top of the throw (A0.15)
    [event] = result.scene.occurrences(result.names[("watch", "top")])
    assert event.value.lower <= closed <= event.value.upper
    [peak] = answers.answer_questions(result, checked.form)
    assert peak.ok and peak.value.lower <= closed <= peak.value.upper
