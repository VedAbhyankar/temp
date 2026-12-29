"""Sprint B17 of docs/project/plans/language_spec.md (section 12.2): the matcher of the construct table.

The check: a form of the table's file is read into a production over words and holes; each hole names its slot; a
phrase is matched against a word's forms and each hole is bound to the slot it names, with the items it took; a
slot whose type lists words takes one of those word sequences; no type is checked (B18a). E220 for a phrase no form
derives, E221 with the nearest word, E222 with the word's properties. The tests run on the fixture table of four rows
in tests/language/fixtures/constructs/.
"""

import shutil
from pathlib import Path

import pytest

from simulation.language.checker import signatures
from simulation.language.frontend import tables
from simulation.language.frontend.syntax import (
    Block,
    Construct,
    Expr,
    Item,
    Phrase,
    Span,
    Token,
    TokenKind,
)

FIXTURES = Path(__file__).resolve().parent / "language" / "fixtures" / "constructs"
INTEGRATOR_WORDS = {"method": (("explicit_euler",), ("symplectic_euler",), ("velocity_verlet",))}


def _span(col, width=1):
    return Span(1, col, 1, col + width - 1)


def _items(*specs):
    """Items from (kind, text): "w" a word, "c" a connective, "=" or "," punctuation, "e" an expression; columns
    run left to right, one space apart."""
    items = []
    col = 1
    for kind, text in specs:
        width = len(text)
        if kind == "w":
            item = Item(word=Token(TokenKind.NAME, text, _span(col, width)), expression=None, connective=None,
                        comments=(), span=_span(col, width))
        elif kind == "c":
            item = Item(word=None, expression=None,
                        connective=Token(TokenKind.KEYWORD, text, _span(col, width)), comments=(),
                        span=_span(col, width))
        elif kind in ("=", ","):
            token_kind = TokenKind.EQUALS if kind == "=" else TokenKind.COMMA
            item = Item(word=None, expression=None, connective=Token(token_kind, kind, _span(col)), comments=(),
                        span=_span(col))
        elif kind == "e":
            item = Item(word=None, expression=Expr(first=None, rest=(), comments=(), span=_span(col, width)),
                        connective=None, comments=(), span=_span(col, width))
        else:
            raise ValueError(kind)
        items.append(item)
        col += width + 1
    return tuple(items)


def _phrase(items):
    last = items[-1].span.end_col if items else 1
    return Phrase(items=items, comments=(), span=Span(1, 1 if not items else items[0].span.start_col, 1, last))


def _construct(word, items, block=None, col=1):
    token = Token(TokenKind.NAME, word, _span(col, len(word)))
    return Construct(word=token, phrase=_phrase(items), block=block, comments=(),
                     span=Span(1, col, 1, col + len(word) + 1))


def _block(*constructs):
    return Block(constructs=tuple(constructs), comments=(), span=Span(2, 1, 2, 1))


@pytest.fixture(scope="module")
def table():
    return tables.load_constructs(FIXTURES)


def _force_form():
    return signatures.parse_form("force <name> on <body> = <value> [ from <start> [ to <end> ] ]")


# ---- The form reader ---------------------------------------------------------------------------------------------


def test_form_reads_its_word_literals_and_slot_holes_in_order():
    form = _force_form()
    assert form.word == "force"
    kinds = [type(element).__name__ for element in form.elements]
    assert kinds == ["Literal", "Hole", "Literal", "Hole", "Literal", "Hole", "Option"]
    assert [element.name for element in form.elements if isinstance(element, signatures.Hole)] == \
        ["name", "body", "value"]
    option = form.elements[-1]
    assert [type(element).__name__ for element in option.elements] == ["Literal", "Hole", "Option"]


def test_a_word_slot_type_lists_its_word_sequences():
    assert signatures.word_alternatives(
        "word: explicit_euler | symplectic_euler | velocity_verlet") == INTEGRATOR_WORDS["method"]
    assert signatures.word_alternatives("quantity s") is None


def test_repeat_braces_read_zero_or_more_times():
    form = signatures.parse_form("pluck <string> { <place> }")
    assert len(signatures.derive(form, _items(("w", "s1")))) == 1
    assert len(signatures.derive(form, _items(("w", "s1"), ("e", "1 m"), ("e", "2 m")))) == 3


@pytest.mark.parametrize("text", [
    "force <name",            # a hole never closed
    "force <>",               # an empty hole
    "force ] x",              # a closing bracket with nothing open
    "force [ x",              # an option never closed
    "force <a | b>",          # a bar in a hole: a hole names its slot
    "force <word: a | b>",    # the manual's notation; in the table a hole names its slot
    "force @",                # a character no form has
    "<name> on <body>",       # a form that does not begin with its word
    "force <a> <a>",          # a slot named twice
])
def test_a_notation_the_table_does_not_give_is_refused(text):
    with pytest.raises(signatures.FormError):
        signatures.parse_form(text)


# ---- The matcher and the binding -----------------------------------------------------------------------------------


def test_a_phrase_binds_each_hole_by_slot_name_to_the_items_it_took():
    items = _items(("w", "push"), ("c", "on"), ("w", "Cart"), ("=", "="), ("e", "(200,0) N"),
                   ("c", "from"), ("e", "0 s"), ("c", "to"), ("e", "2 s"))
    bound = signatures.derive(_force_form(), items)
    assert bound is not None
    assert [(b.name, len(b.items)) for b in bound] == \
        [("name", 1), ("body", 1), ("value", 1), ("start", 1), ("end", 1)]
    assert bound[0].items[0].word.text == "push"
    assert bound[4].items[0].expression is not None


def test_an_option_is_taken_or_left_out():
    short = _items(("w", "push"), ("c", "on"), ("w", "Cart"), ("=", "="), ("e", "(200,0) N"))
    assert [b.name for b in signatures.derive(_force_form(), short)] == ["name", "body", "value"]


def test_a_literal_the_phrase_lacks_derives_nothing():
    assert signatures.derive(_force_form(), _items(("w", "push"), ("w", "Cart"), ("=", "="), ("e", "1 N"))) is None


def test_extra_items_and_a_missing_connective_derive_nothing():
    extra = _items(("w", "push"), ("c", "on"), ("w", "Cart"), ("=", "="), ("e", "1 N"), ("e", "2 s"))
    assert signatures.derive(_force_form(), extra) is None
    missing = _items(("w", "push"), ("w", "Cart"), ("=", "="), ("e", "1 N"))
    assert signatures.derive(_force_form(), missing) is None


def test_a_word_slot_takes_one_identifier_as_its_word(): # note 161
    form = signatures.parse_form("integrator <method>")
    word_slots = {"method": INTEGRATOR_WORDS["method"]}
    bound = signatures.derive(form, _items(("w", "velocity_verlet")), word_slots)
    assert bound is not None and [b.name for b in bound] == ["method"] and len(bound[0].items) == 1
    assert signatures.derive(form, _items(("w", "velocity"), ("w", "verlet")), word_slots) is None
    assert signatures.derive(form, _items(("w", "euler")), word_slots) is None


def test_a_slot_takes_one_item_whatever_its_type_says():
    # No type is checked here: a word fills a slot of type `vector length` (B18a refuses it there).
    bound = signatures.derive(signatures.parse_form("x <value>"), _items(("w", "here")))
    assert [(b.name, len(b.items)) for b in bound] == [("value", 1)]


def test_nearest_word_is_least_in_edits_then_alphabetical():
    assert signatures.nearest_word("integrater", ["integrator", "body"]) == "integrator"
    assert signatures.nearest_word("bod", ["body", "bold"]) == "body"
    assert signatures.nearest_word("x", []) is None


# ---- The construct table and its checks --------------------------------------------------------------------------


def test_the_fixture_table_holds_its_four_rows_across_two_tier_files(table):
    assert len(table.rows) == 4
    assert set(table.top) == {"integrator", "body", "force"}
    assert set(table.properties) == {("body", "x")}
    assert table.top["force"].tier == "2"
    assert table.top["force"].where.endswith("tier02.toml:3")


def test_a_clean_construct_gives_no_error(table):
    assert signatures.check(_construct("body", _items(("w", "Cart"))), table, "scene.scene") == []
    assert signatures.check(_construct("integrator", _items(("w", "velocity_verlet"))), table, "s") == []


def test_E220_a_phrase_no_form_derives_lists_the_forms(table):
    construct = _construct("force", _items(("w", "push"), ("w", "Cart")))
    (error,) = signatures.check(construct, table, "scene.scene")
    assert error.code == "E220"
    assert error.message == "the phrase matches no form of force"
    assert error.help == "force's forms: force <name> on <body> = <value> [ from <start> [ to <end> ] ]"
    assert error.primary.file == "scene.scene" and error.primary.line == 1


def test_E220_a_word_slot_takes_no_word_outside_its_list(table):
    (error,) = signatures.check(_construct("integrator", _items(("w", "velocity"))), table, "s")
    assert error.code == "E220" and error.help == "integrator's forms: integrator <method>"


def test_E221_an_unknown_word_names_the_nearest_construct(table):
    construct = _construct("integrater", _items(("w", "euler")), col=3)
    (error,) = signatures.check(construct, table, "scene.scene")
    assert error.code == "E221"
    assert error.message == "integrater is no construct of the language"
    assert error.help == "the nearest construct word is integrator"
    assert (error.primary.first, error.primary.last) == (3, 3 + len("integrater") - 1)


def test_E222_a_property_the_word_does_not_have_lists_the_properties(table):
    mass = _construct("mass", _items(("e", "2 kg")), col=3)
    construct = _construct("body", _items(("w", "Cart")), block=_block(mass))
    (error,) = signatures.check(construct, table, "scene.scene")
    assert error.code == "E222"
    assert error.message == "a body has no property mass"
    assert error.help == "body's properties: x"
    assert (error.primary.line, error.primary.first) == (1, 3)


def test_a_property_with_its_own_phrase_is_checked_against_its_forms(table):
    good = _construct("x", _items(("e", "(1, 0) m")), col=3)
    bad = _construct("x", _items(("e", "1 m"), ("e", "2 m")), col=3)
    assert signatures.check(_construct("body", _items(("w", "Cart")), block=_block(good)), table, "s") == []
    (error,) = signatures.check(_construct("body", _items(("w", "Cart")), block=_block(bad)), table, "s")
    assert error.code == "E220" and error.message == "the phrase matches no form of x"


def test_a_construct_whose_phrase_fails_is_not_checked_further(table):
    mass = _construct("mass", _items(("e", "2 kg")), col=3)
    construct = _construct("body", _items(("w", "Cart"), ("w", "Dog")), block=_block(mass))
    assert [error.code for error in signatures.check(construct, table, "s")] == ["E220"]


def test_a_form_whose_hole_names_no_slot_of_its_row_is_refused():
    row = tables.ConstructRow(word="body", owner=None, forms=("body <name>",), slots={}, block=(), phase=1,
                              once=False, tier="0", assumption="none", calls=(), built=True,
                              example=None, where="x.toml:1")
    table = tables.ConstructTable(rows=(row,), top={"body": row}, properties={})
    with pytest.raises(signatures.FormError, match="the slot 'name', which the row's slots do not name"):
        signatures.check(_construct("body", _items(("w", "Cart"))), table, "s")


# ---- The loader of the construct table ---------------------------------------------------------------------------


def _copy(tmp_path):
    target = tmp_path / "constructs"
    shutil.copytree(FIXTURES, target)
    return target


def test_a_row_with_a_field_missing_is_refused_with_its_file_and_line(tmp_path):
    folder = _copy(tmp_path)
    path = folder / "tier00.toml"
    text = path.read_text()
    path.write_text(text.replace("phase = 1\nonce = true\ntier = \"0\"\nassumption = \"none\"\n"
                                 "calls = [ { method = \"set_integrator\"",
                                 "once = true\ntier = \"0\"\nassumption = \"none\"\n"
                                 "calls = [ { method = \"set_integrator\"", 1))
    with pytest.raises(tables.TableError, match=r"tier00\.toml:\d+: construct 'integrator' has no field 'phase'"):
        tables.load_constructs(folder)


def test_a_form_that_does_not_begin_with_its_word_is_refused(tmp_path):
    folder = _copy(tmp_path)
    path = folder / "tier02.toml"
    path.write_text(path.read_text().replace('forms = ["force', 'forms = ["step'))
    with pytest.raises(tables.TableError, match="does not begin with the word 'force'"):
        tables.load_constructs(folder)


def test_a_property_whose_owner_does_not_list_it_is_refused(tmp_path):
    folder = _copy(tmp_path)
    path = folder / "tier00.toml"
    path.write_text(path.read_text().replace('block = ["x"]', "block = []"))
    with pytest.raises(tables.TableError, match="names the owner 'body', which does not list it"):
        tables.load_constructs(folder)


def test_a_block_word_without_a_property_row_is_refused(tmp_path):
    folder = _copy(tmp_path)
    path = folder / "tier00.toml"
    path.write_text(path.read_text().replace('block = ["x"]', 'block = ["y"]'))
    with pytest.raises(tables.TableError, match="lists the property 'y', which has no row"):
        tables.load_constructs(folder)


def test_two_rows_of_one_word_are_refused(tmp_path):
    folder = _copy(tmp_path)
    path = folder / "tier02.toml"
    original = path.read_text()
    path.write_text(original + "\n" + original)
    with pytest.raises(tables.TableError, match="the construct 'force' is already listed"):
        tables.load_constructs(folder)
