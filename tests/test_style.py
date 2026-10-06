"""The project's word style, docs/STYLE.md, held by tools/style.py.

The scan reads every tracked text file (code, docstrings, comments, notes, explainers, README) and lists each
phrase that docs/STYLE.md bans: the negative definitions, the intensifiers and the foil "never"; bold in prose,
the bolded run-in labels among it; and a callout ("Note:", "Important:") opening a line. The one test here holds
the list at empty. A banned phrase, added anywhere, fails the build, unless the ALLOW table in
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
