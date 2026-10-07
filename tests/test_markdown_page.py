"""The Markdown reader of the lessons window: a page it cannot make into HTML hangs the window.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os
import signal

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PySide6.QtWidgets")

from viz import markdown_page  # noqa: E402

PAGE = "# Title\n\n|a| = 5.\n\nThen a table:\n\n|x|y|\n|-|-|\n|1|2|\n"


def test_a_line_opening_with_a_bar_that_is_no_table_is_a_paragraph():
    # Tier 1's notes write the length of a vector as |a| = sqrt(a_x^2 + a_y^2) on a line of
    # its own; the reader once made no progress on a line that opens with "|" and heads no
    # table, and filled the memory with empty paragraphs. An alarm ends such a loop.
    def hung(*_):
        raise TimeoutError("to_html made no progress")

    before = signal.signal(signal.SIGALRM, hung)
    signal.alarm(20)
    try:
        page, headings = markdown_page.to_html(PAGE)
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, before)
    assert page.count("<p") == 2 and "|a| = 5." in page and "<table" in page
    assert headings == [(1, "Title", "section-0")]
