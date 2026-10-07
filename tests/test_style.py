"""The project's word style, docs/STYLE.md, held by tools/style.py.

The scan reads every tracked text file (code, docstrings, comments, notes, explainers, README) and lists each
phrase that docs/STYLE.md bans: the negative definitions, the intensifiers and the foil "never"; bold anywhere,
tables included; a run-in label in italics; italics around lowercase words with no definition beside them; and a
callout ("Note:", "Important:") opening a line. The one test here holds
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


def test_the_scan_finds_bold_run_in_labels_and_italic_emphasis():
    """Each kind of emphasis docs/STYLE.md bans is found; a definition, a title and a symbol stay."""
    found = lambda text: [kind for _, _, kind, _ in style()._emphasis("x.md", text)]  # noqa: E731
    assert found("| **A0.1** | One clock |\n") == ["bold"]
    assert found("The ball lands **here**.\n") == ["bold"]
    assert found("*t = 2.021.* The ball lands.\n") == ["run-in label"]
    assert found("- *Steady motion:* x grows.\n") == ["run-in label"]
    assert found("The Laws table reads *kept* for energy.\n") == ["italic emphasis"]
    assert found("A *range* is the interval a number carries.\n") == []
    assert found("Galileo's *Two New Sciences* (1638), and *dt*, the step.\n") == []
    assert found("At t = 2.021 s, the ball lands; the table reads \"kept\".\n") == []
    assert found("```\nx = a**2  # *kept*\n```\n") == []


def test_the_scan_finds_bold_in_html_and_applet_markup():
    """<b> and <strong> are emphasis in a page's template or an applet; <em> for a title is not."""
    found = lambda name, text: [kind for _, _, kind, _ in style()._emphasis(name, text)]  # noqa: E731
    assert found("x.html", "<p>The ball lands <strong>here</strong>.</p>\n") == ["bold"]
    assert found("x.js", "label.innerHTML = '<b>kept</b>';\n") == ["bold"]
    assert found("x.html", "<p>See <em>Two New Sciences</em>.</p>\n") == []
