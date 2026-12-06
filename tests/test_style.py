"""The project's word style, docs/guides/project-style.md, held by tools/style.py.

The scan reads every tracked text file (code, docstrings, comments, notes, explainers, README) and lists each
phrase that docs/guides/project-style.md bans: the negative definitions, the intensifiers and the foil "never". The one test here
holds the list at empty. A banned phrase, added anywhere, fails the build, unless the ALLOW table in
tools/style.py names it with its reason.
"""

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def style():
    """tools/style.py, loaded by its path: tools/ is not a package."""
    spec = importlib.util.spec_from_file_location("style", ROOT / "tools" / "style.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_no_file_holds_a_phrase_the_word_style_bans():
    assert style().hits() == []


def test_ste_flags_passive_filler_word_and_length():
    ste = style()
    text = "The force is applied by the wall.\n\nWe simply utilize the rule.\n\n" + "word " * 30 + ".\n"
    rules = {r.split(":")[0] for _, r, _ in ste.ste_file("x.md", text)}
    assert {"passive", "filler", "word", "length"} <= rules


def test_ste_skips_code_math_tables_quotes_and_front_matter():
    ste = style()
    text = "---\ntitle: is done\n---\n```\nsimply utilize\n```\n$$\nsimply\n$$\n| simply utilize |\n> simply utilize\n"
    assert ste.ste_file("x.md", text) == []


def test_ste_each_list_item_is_its_own_paragraph():
    ste = style()
    items = "\n".join(f"{i}. Item {i} is short." for i in range(1, 12)) + "\n"
    assert ste.ste_file("x.md", items) == []
    long_items = "- " + "The body moves. " * 7 + "\n- " + "The body moves. " * 7 + "\n"
    assert [r for _, r, _ in ste.ste_file("x.md", long_items)] == ["paragraph", "paragraph"]


def test_ste_apply_replaces_every_occurrence(tmp_path):
    ste = style()
    doc = tmp_path / "doc.md"
    doc.write_text("The wall pushes the body. Then it stops.\n\nThe wall pushes the body.\n", encoding="utf-8")
    pairs = tmp_path / "pairs.json"
    pairs.write_text(json.dumps({"doc.md": [["The wall pushes the body.", "The wall pushes the cart."]]}), encoding="utf-8")
    assert ste.ste_apply(str(pairs), str(tmp_path)) == 0
    assert doc.read_text(encoding="utf-8").count("The wall pushes the cart.") == 2
    assert "body" not in doc.read_text(encoding="utf-8")


def test_ste_long_paragraph_and_clean_text():
    ste = style()
    assert [r for _, r, _ in ste.ste_file("x.md", "The mass is closed. " * 7)] == ["paragraph"]
    assert ste.ste_file("x.md", "The body moves. The force acts.\n") == []


def test_ste_initials_and_abbreviations_do_not_end_a_sentence():
    ste = style()
    assert ste._ste_sentences("R. A. Hulse found the pulsar. The orbit shrinks.") == [
        "R. A. Hulse found the pulsar.", "The orbit shrinks."]
    assert ste._ste_sentences("See eq. (3) and fig. 2 for the drop. The body moves.") == [
        "See eq. (3) and fig. 2 for the drop.", "The body moves."]
    assert ste._ste_sentences("Proc. R. Soc. is the journal. The body moves.") == [
        "Proc. R. Soc. is the journal.", "The body moves."]
    assert ste._ste_sentences("Noether et al. proved it. The rule holds.") == [
        "Noether et al. proved it.", "The rule holds."]
    assert ste._ste_sentences("The mass is m. The force acts.") == ["The mass is m.", "The force acts."]


def test_ste_skips_reference_entries():
    ste = style()
    cite = ('- R. A. Hulse and J. H. Taylor, "Discovery of a pulsar in a binary system with a long title that keeps '
            'going well past the limit of the rule", *The Astrophysical Journal* 195, L51 (1975): PSR B1913+16, '
            'the pair of neutron stars whose orbit shrinks.\n')
    assert ste.ste_file("x.md", cite) == []
    prose = "- The pulsar orbit shrinks as gravitational waves carry its energy away over many long and slow years of the orbit that keeps shrinking step by step.\n"
    assert [r for _, r, _ in ste.ste_file("x.md", prose)] == ["length"]


def test_ste_a_unit_symbol_after_a_number_ends_the_sentence():
    ste = style()
    # A single capital after a number is a unit symbol, so the full stop ends the sentence.
    assert ste._ste_sentences("A force of 10 N. The body moves.") == [
        "A force of 10 N.", "The body moves."]
    assert ste._ste_sentences("The field is 3 T. The coil turns.") == [
        "The field is 3 T.", "The coil turns."]
    assert ste._ste_sentences("The current is 2 A. The wire heats.") == [
        "The current is 2 A.", "The wire heats."]
    # A unit prefix written as its own word, after a number, is still a unit: "10 k N."
    assert ste._ste_sentences("The load is 10 k N. The beam bends.") == [
        "The load is 10 k N.", "The beam bends."]
    # A capital with no number before it is still an initial, and does not end the sentence.
    assert ste._ste_sentences("Hulse and A. Taylor found it. The orbit shrinks.") == [
        "Hulse and A. Taylor found it.", "The orbit shrinks."]
    assert ste._ste_sentences("The force is a N. The body moves.") == [
        "The force is a N. The body moves."]
