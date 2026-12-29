"""The Lessons window sets the notes' LaTeX as Unicode text (viz/chrome/latex_text.py)."""

import re

import pytest

from registry_checks import ROOT
from viz.chrome.latex_text import DISPLAY, convert, text_of

CASES = [
    (r"a_{n+1} = \frac{a_n + b_n}{2}", "aₙ₊₁ = (aₙ + bₙ)/2"),
    (r"\ddot\theta = -\frac{g}{L}\sin\theta", "θ̈ = −(g/L) sin θ"),
    (r"\omega_0^2 = \sqrt{k/m}", "ω₀² = √(k/m)"),
    (r"T = \frac{2T_0}{\pi}\,K\bigl(x\bigr)", "T = (2T₀/π)\u2009K(x)"),
    (r"t_c = \sqrt{\frac{M}{3k}}", "t_c = √(M/(3k))"),
    (r"3.75\times10^{-5}", "3.75 × 10⁻⁵"),
    (r"x \le \frac{1}{2}", "x ≤ ½"),
    (r"m\frac{dv}{dt}", "m dv/dt"),
    (r"4k\sin^2\frac{qa}{2}", "4k sin²(qa/2)"),
    (r"\unknown{x}", "unknown x"),
    (r"\sqrt{E-1}", "√(E−1)"),  # a braced radicand with a minus sign is one group, not √E−1
    (r"\sqrt{\frac{2E}{m}}", "√(2E/m)"),
]


@pytest.mark.parametrize(("latex", "text"), CASES)
def test_a_span_becomes_unicode(latex, text):
    assert text_of(latex) == text


def test_a_display_is_a_paragraph_of_its_own_and_an_inline_span_stays_in_its_line():
    shown = convert("Before $x^2$ after.\n\n$$\ny = \\frac{a}{b}\n$$\n\nEnd.")
    assert "Before x² after." in shown
    assert f"\n\n{DISPLAY}y = a/b\n\n" in shown
    assert "$" not in shown


def test_code_and_escaped_dollars_stay_as_typed():
    shown = convert("`$x$` costs \\$5 and $y$.\n\n```\n$z$\n```\n")
    assert "`$x$`" in shown and "$5" in shown and "$z$" in shown and "and y." in shown


def test_no_note_keeps_a_dollar_or_a_backslash_after_conversion():
    for note in sorted((ROOT / "docs" / "notes" / "tier_notes").glob("tier*.md")):
        shown = convert(note.read_text(encoding="utf-8"))
        prose = re.sub(r"```.*?```|`[^`\n]*`", "", shown, flags=re.S)
        # a table row escapes its pipes (\|), which the window reads as a pipe in the cell
        prose = "\n".join(
            line.replace("\\|", "|") if line.lstrip().startswith("|") else line
            for line in prose.split("\n")
        )
        assert "$" not in prose.replace("\\$", ""), note.name
        assert "\\" not in prose, note.name


def table_rows(source):
    """The rows of each Markdown table: a block of pipe lines with a separator row."""
    rows, block = [], []
    for line in source.split("\n") + [""]:
        if line.lstrip().startswith("|"):
            block.append(line)
            continue
        if any(re.fullmatch(r"\s*\|[\s|:-]+\|\s*", row) for row in block):
            rows.extend(block)
        block = []
    return rows


def test_each_table_row_keeps_its_cells_after_conversion():
    for note in sorted((ROOT / "docs" / "notes" / "tier_notes").glob("tier*.md")):
        source = note.read_text(encoding="utf-8")
        before, after = table_rows(source), table_rows(convert(source))
        assert len(before) == len(after), note.name
        for raw, shown in zip(before, after):
            outside = re.sub(r"\$[^$\n]*\$", "", raw)  # a pipe in maths is escaped after
            assert len(re.findall(r"(?<!\\)\|", outside)) == len(re.findall(r"(?<!\\)\|", shown)), (
                note.name, raw[:80])
