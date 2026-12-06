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
