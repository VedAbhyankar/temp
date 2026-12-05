"""The project's word style, docs/guides/project-style.md, held by tools/style.py.

The scan reads every tracked text file (code, docstrings, comments, notes, explainers, README) and lists each
phrase that docs/guides/project-style.md bans: the negative definitions, the intensifiers and the foil "never". The one test here
holds the list at empty. A banned phrase, added anywhere, fails the build, unless the ALLOW table in
tools/style.py names it with its reason.
"""

import importlib.util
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


def test_ste_long_paragraph_and_clean_text():
    ste = style()
    assert [r for _, r, _ in ste.ste_file("x.md", "The mass is closed. " * 7)] == ["paragraph"]
    assert ste.ste_file("x.md", "The body moves. The force acts.\n") == []
