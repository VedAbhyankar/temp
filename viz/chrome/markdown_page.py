"""The notes' and the explainers' Markdown, turned into HTML that a text browser shows well.

It handles what the notes use: headings, each with an anchor for the contents; paragraphs;
bold, italic, code and links; lists; tables; fenced code; mathematics written $...$ inline, set in a
serif, and a display block between lines $$ (or $$ ... $$ on one line), set on its own lines,
centred, a derivation of several lines aligned at its relation signs (=, ≤, ⇔). A paragraph that is a formula alone
("φ(x) = −G M / |x − x_M|,") is set apart, centred, in a serif; a one-letter name with a
subscript written x_M or v_y is set as x with a lowered M. A link to preset:KEY is drawn as a
button that loads the preset. A page is read at a comfortable width: Reader keeps its column of
text near MEASURE pixels wide, whatever the window's width.
"""

import html
import re

from PySide6.QtWidgets import QTextBrowser

from viz.chrome.latex_text import DISPLAY
from viz.chrome.paper import ACCENT, ACCENT_SOFT, CHROME, LINE, QUIET

MEASURE = 700  # pixels: the widest the column of text grows, about 75 characters
SERIF = "'STIX Two Text', 'STIX Two Math', 'Cambria Math', 'Times New Roman', 'DejaVu Serif', serif"
CSS = f"""
body {{ line-height: 150%; }}
h1 {{ font-size: x-large; font-weight: 600; margin-top: 4px; margin-bottom: 10px; }}
h2 {{ font-size: large; font-weight: 600; margin-top: 22px; margin-bottom: 6px; }}
h3 {{ font-weight: 600; margin-top: 16px; margin-bottom: 4px; }}
p {{ margin-top: 0px; margin-bottom: 10px; }}
li {{ margin-bottom: 3px; }}
code {{ font-family: monospace; background-color: {CHROME}; }}
a {{ color: {ACCENT}; text-decoration: none; }}
th {{ background-color: {CHROME}; color: {QUIET}; font-weight: 600; }}
"""
_CODE = re.compile(r"`([^`]+)`")
_SPAN = re.compile(r"`([^`]+)`|<(https?://[^\s>]+)>|(?<!\\)\$([^$\n]+)\$")
_RELATION = re.compile(r"[=≤≥<>≈≠⇔⇒∝≡]")
_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_BOLD = re.compile(r"\*\*(.+?)\*\*")
_ITALIC = re.compile(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])")
_SUBSCRIPT = re.compile(r"(?<![\w_])([A-Za-zα-ωΑ-Ω∇φ])_([A-Za-z0-9]{1,3})(?![\w_])")
_ORDERED = re.compile(r"^(\d+)\.\s+(.*)")
_LONG_WORD = re.compile(r"[A-Za-z]{4,}")
_SHORT_WORDS = re.compile(r"\b(?!(?:ln|log|sin|cos|tan|exp)\b)[a-z]{2,3}\s+(?!(?:ln|log|sin|cos|tan|exp)\b)[a-z]{2,3}\b")  # "it is", "m up at": a sentence's words


def _inline_text(text):
    """Text outside code: escaped, then links, bold, italic and subscripts."""
    text = html.escape(text, quote=False)
    text = _LINK.sub(_link, text)
    text = _BOLD.sub(r"<b>\1</b>", text)
    text = _ITALIC.sub(r"<i>\1</i>", text)
    return _SUBSCRIPT.sub(r"\1<sub>\2</sub>", text)


def _link(found):
    label, target = found.group(1), found.group(2)
    if target.startswith("preset:"):
        return (
            f'<a href="{target}" style="background-color: {ACCENT_SOFT}; color: {ACCENT};">'
            f"&nbsp;▶&nbsp;{label}&nbsp;</a>"
        )
    return f'<a href="{target}">{label}</a>'


def inline(text):
    """A line of Markdown as HTML: code spans and <https://...> addresses kept as typed, the
    addresses as links; the rest marked up."""
    parts, last = [], 0
    for found in _SPAN.finditer(text):
        parts.append(_inline_text(text[last : found.start()]))
        if found.group(1) is not None:
            parts.append(f"<code>&nbsp;{html.escape(found.group(1), quote=False)}&nbsp;</code>")
        elif found.group(3) is not None:
            parts.append(_math(found.group(3)))
        else:
            address = html.escape(found.group(2))
            parts.append(f'<a href="{address}">{address}</a>')
        last = found.end()
    parts.append(_inline_text(text[last:]))
    return "".join(parts)


def _math(text):
    """Mathematics written in Unicode, set in the serif, its x_M subscripts lowered."""
    shown = re.sub(r"_\{([^}]*)\}", r"<sub>\1</sub>", html.escape(text.strip(), quote=False))
    shown = _SUBSCRIPT.sub(r"\1<sub>\2</sub>", shown)
    shown = re.sub(r"\^\{([^}]*)\}|\^([−\-]?\w+)", lambda m: f"<sup>{m.group(1) or m.group(2)}</sup>", shown)
    return f'<span style="font-family: {SERIF};">{shown}</span>'


def _split_at_relation(line):
    """(left side, the relation and what follows) of a derivation's line, split at its first relation sign outside
    brackets; a line that opens with a relation has an empty left side."""
    depth = 0
    for i, char in enumerate(line):
        depth += 1 if char in "([{" else -1 if char in ")]}" else 0
        if depth == 0 and _RELATION.match(char):
            return line[:i].strip(), line[i:].strip()
    return "", line.strip()


def display_math(lines):
    """A display block: one line centred on its own; several lines a derivation, aligned at their relation signs. No
    shading: the block is set apart by its lines and the serif."""
    lines = [line.strip() for line in lines if line.strip()]
    if len(lines) == 1:
        return (
            f'<p align="center" style="font-family: {SERIF}; font-size: large; margin-top: 6px; '
            f'margin-bottom: 12px;">{_math(lines[0])}</p>'
        )
    rows = "".join(
        f'<tr><td align="right">{_math(left)}</td><td align="left">&nbsp;{_math(right)}</td></tr>'
        for left, right in map(_split_at_relation, lines)
    )
    return (
        f'<table align="center" cellspacing="0" cellpadding="1" border="0" '
        f'style="font-family: {SERIF}; font-size: large; margin-top: 6px; margin-bottom: 12px;">{rows}</table>'
    )


def is_formula(text):
    """Whether a paragraph is a formula alone: short, with an equals sign, no word of four
    letters or more, and no two short words in a row ("At t = 4.5 s, it is 7.3 m up" is a sentence)."""
    return (
        len(text) < 140
        and "=" in text
        and "$" not in text  # a paragraph that marks its mathematics is prose with math in it
        and not _LONG_WORD.search(text)
        and not _SHORT_WORDS.search(text)
    )


_CELL_DIVIDER = re.compile(r"(?<!\\)\|")  # a pipe not escaped by a backslash


def _cells(line):
    """The cells of one table row. An unescaped pipe divides cells; an escaped \\| is a pipe
    inside its cell, as GitHub reads it, so a note may write a bar there."""
    body = line.strip()
    body = body[1:] if body.startswith("|") else body
    body = body[:-1] if body.endswith("|") and not body.endswith("\\|") else body
    return [cell.strip().replace("\\|", "|") for cell in _CELL_DIVIDER.split(body)]


def _table(lines):
    """A Markdown table, its second line the rule under the headings."""
    cells = [_cells(line) for line in lines]
    head, body = cells[0], cells[2:]
    out = [
        f'<table cellspacing="0" cellpadding="5" border="1" width="100%" '
        f'style="border-collapse: collapse; border-color: {LINE}; margin-bottom: 12px;">',
        "<tr>" + "".join(f"<th align=left>{inline(cell)}</th>" for cell in head) + "</tr>",
    ]
    for row in body:
        out.append("<tr>" + "".join(f"<td>{inline(cell)}</td>" for cell in row) + "</tr>")
    out.append("</table>")
    return "\n".join(out)


def _code_block(lines):
    code = html.escape("\n".join(lines), quote=False)
    return (
        f'<table width="100%" cellpadding="8" cellspacing="0" style="background-color: {CHROME};'
        f' margin-bottom: 12px;"><tr><td><pre style="margin: 0px; white-space: pre-wrap;">{code}</pre></td></tr></table>'
    )


def _list(items, ordered):
    tag = "ol" if ordered else "ul"
    return f"<{tag}>" + "".join(f"<li>{inline(item)}</li>" for item in items) + f"</{tag}>"


def _paragraph(lines):
    text = " ".join(line.strip() for line in lines)
    shown = text.startswith(DISPLAY)  # a $$ display, converted by viz.latex_text
    text = text.removeprefix(DISPLAY)
    if shown or is_formula(text):
        return (
            f'<p align="center" style="font-family: {SERIF}; font-size: large; '
            f'margin-top: 4px; margin-bottom: 14px;">{inline(text)}</p>'
        )
    return f"<p>{inline(text)}</p>"


def to_html(markdown):
    """(the page as HTML, its headings as [(level, title, anchor)])."""
    lines = markdown.splitlines()
    out, headings, i = [], [], 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
        elif stripped.startswith("::: figure"):  # a figure of the lab page (tools/build_lab.py); the sandbox draws the run
            j = i + 1
            while j < len(lines) and lines[j].strip() != ":::":
                j += 1
            i = j + 1
        elif stripped.startswith("$$"):
            if len(stripped) > 4 and stripped.endswith("$$"):  # $$ an equation $$ on one line
                out.append(display_math([stripped[2:-2]]))
                i += 1
                continue
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith("$$"):
                j += 1
            out.append(display_math(lines[i + 1 : j]))
            i = j + 1
        elif stripped.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith("```"):
                j += 1
            out.append(_code_block(lines[i + 1 : j]))
            i = j + 1
        elif stripped.startswith("#"):
            level = len(stripped) - len(stripped.lstrip("#"))
            title = stripped[level:].strip()
            anchor = f"section-{len(headings)}"
            headings.append((level, title, anchor))
            out.append(f'<a name="{anchor}"></a><h{level}>{inline(title)}</h{level}>')
            i += 1
        elif (
            stripped.startswith("|")
            and i + 1 < len(lines)
            and "-" in lines[i + 1]
            and set(lines[i + 1].strip()) <= set("|-: ")
        ):
            j = i
            while j < len(lines) and lines[j].strip().startswith("|"):
                j += 1
            out.append(_table(lines[i:j]))
            i = j
        elif stripped.startswith(("- ", "* ")) or _ORDERED.match(stripped):
            ordered = bool(_ORDERED.match(stripped))
            items = []
            while i < len(lines) and lines[i].strip():
                item = lines[i].strip()
                found = _ORDERED.match(item)
                if found and ordered:
                    items.append(found.group(2))
                elif item.startswith(("- ", "* ")) and not ordered:
                    items.append(item[2:])
                elif items:
                    items[-1] += " " + item  # a line continuing the item above
                else:
                    break
                i += 1
            out.append(_list(items, ordered))
        else:
            j = i + 1  # the line met is the paragraph's first, even one that opens with "|"
            while (
                j < len(lines)
                and lines[j].strip()
                and not lines[j].strip().startswith(("#", "```", "|", "$$", "::: "))
            ):
                j += 1
            out.append(_paragraph(lines[i:j]))
            i = j
    return "\n".join(out), headings


class Reader(QTextBrowser):
    """A page of Markdown, its column of text kept near MEASURE pixels wide."""

    def __init__(self):
        super().__init__()
        self.setOpenLinks(False)  # a link is followed by the window; the browser navigates nowhere
        self.document().setDefaultStyleSheet(CSS)
        self.headings = []

    def show_markdown(self, markdown):
        """Show `markdown`, rendered; its headings are kept for a contents list."""
        page, self.headings = to_html(markdown)
        self.setHtml(page)
        self._fit_measure()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._fit_measure()

    def _fit_measure(self):
        """Margins either side, so the text is MEASURE wide at most and at least 16 px from
        the edges."""
        room = self.viewport().width()
        side = max(16, (room - MEASURE) // 2)
        frame = self.document().rootFrame()
        found = frame.frameFormat()
        if found.leftMargin() != side or found.topMargin() != 18:
            found.setLeftMargin(side)
            found.setRightMargin(side)
            found.setTopMargin(18)
            found.setBottomMargin(28)
            frame.setFrameFormat(found)
