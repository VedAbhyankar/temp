"""The book's Markdown, read into blocks and written as HTML, standard library only.

Blocks: headings (#), paragraphs, lists (- and 1., nested by indentation, items of
several paragraphs), pipe tables (a cell's own | escaped \\|, or set between
non-spaces, 0.5*|a|*dt), fenced code (```), block quotes (>), rules (---), footnote
definitions ([^1]: …), and the book's own fences, closed by a line ::: alone:

    ::: figure LABEL            a numbered figure: its directive lines, then its caption
    {{svg:ch02.NAME}}
    The caption, in Markdown.
    :::

    ::: example LABEL Title     a numbered worked example, its body in Markdown
    ::: problem LABEL KIND      a numbered problem; a line "::: shows" opens what a
                                correct answer must show
    ::: margin                  a note set in the margin beside the text
    ::: proof SUMMARY           a proof or a long working, closed, its summary line given
    ::: forms                   a passage as its source wrote it, then a line ::: modern and the
                                same in modern form; the page shows one, a switch the other
    ::: sim                     "In the simulation": how the passage is implemented, set
                                in a closed <details> beside it (docs/book/README.md)

    {{session}} … {{/session}}  lines of Python run as the page is built
    {{code:FILE:NAME}}          code cut from a file, on a line of its own

A paragraph that is one line set apart and holds an equation is a display equation
(tools/book/book_math.py's display_equation). Inline: $v_a + r_a$ set as mathematics (a
backslash before $ for a dollar sign), **bold**, *italic*, `code`, links [text](url),
note marks [^1] and citations [@key, locus], each set after the punctuation that follows
it where it makes a note at the foot (the chapter's notes_at_foot()), backslash escapes,
and the directives {{ref:…}}, {{num:…}}, {{eval:…}}, {{repr:…}}, {{refusal:…}}, {{assumption:…}},
and the apparatus's marks {{index:…}}, {{define:…}}, {{experiment:…}},
{{chronology:…}}.

What a block becomes is the chapter's to say: render() calls the chapter's methods
(heading, equation, figure, directive, session, inline, link, citation, footnote_mark,
footnote, text, after) and joins what they return. A footnote block, [^1]: words, is
passed to footnote() as written.
"""

import html
import re

from tools.book import book_math

HEADING = re.compile(r"^(#{1,6}) +(.*?)\s*$")
FENCE = re.compile(r"^```\s*([\w-]*)\s*$")
FIGURE = re.compile(r"^:::\s*figure\s+([A-Za-z0-9_-]+)\s*$")
BOX = re.compile(r"^:::\s*(example|problem|margin|sim|proof|forms)\b\s*(.*?)\s*$")
SHOWS = re.compile(r"^:::\s*shows\s*$")
MODERN = re.compile(r"^:::\s*modern\s*$")
LIST_ITEM = re.compile(r"^( *)([-*+]|\d+[.)]) +(.*)$")
TABLE_RULE = re.compile(r"^\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)*\|?\s*$")
DIRECTIVE_LINE = re.compile(r"^\{\{(?:code|svg|applet):[^{}]+\}\}$")
FOOTNOTE = re.compile(r"^\[\^([^\]]+)\]:\s+(.*)$")
CELL_EDGE = re.compile(r"(?:^|(?<=\s))(?<!\\)\|(?=\s|$)")


# --- blocks ------------------------------------------------------------------------------------


def _indent(line):
    return len(line) - len(line.lstrip(" "))


def _starts_block(line):
    stripped = line.strip()
    return bool(
        HEADING.match(line) or FENCE.match(line) or FIGURE.match(line) or BOX.match(line)
        or LIST_ITEM.match(line) or stripped == "{{session}}" or DIRECTIVE_LINE.match(stripped)
        or line.startswith(">") or stripped in ("---", "***")
    )  # fmt: skip


def blocks(lines):
    """The lines as a list of blocks, each a tuple whose first item names its kind."""
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
        elif HEADING.match(line):
            marks, words = HEADING.match(line).groups()
            out.append(("heading", len(marks), words))
            i += 1
        elif FENCE.match(line):
            end = _closing(lines, i, lambda text: text.strip() == "```")
            out.append(("code", FENCE.match(line).group(1), "\n".join(lines[i + 1 : end])))
            i = end + 1
        elif FIGURE.match(line):
            end = _closing(lines, i, lambda text: text.strip() == ":::")
            _no_inner_fence(lines, i, end)
            out.append(("figure", FIGURE.match(line).group(1), lines[i + 1 : end]))
            i = end + 1
        elif BOX.match(line):
            end = _closing(lines, i, lambda text: text.strip() == ":::")
            kind, rest = BOX.match(line).groups()
            _no_inner_fence(lines, i, end)
            if kind in ("margin", "sim") and rest:
                raise ValueError(f"line {i + 1}: '::: {kind}' takes no words after it: {rest!r}")
            body = lines[i + 1 : end]
            if kind == "problem":
                split = next((k for k, text in enumerate(body) if SHOWS.match(text)), len(body))
                out.append(("problem", rest, blocks(body[:split]), blocks(body[split + 1 :])))
            elif kind == "forms":
                split = next((k for k, text in enumerate(body) if MODERN.match(text)), None)
                if split is None:
                    raise ValueError(f"line {i + 1}: '::: forms' needs a line '::: modern' between its two forms")
                out.append(("forms", rest, blocks(body[:split]), blocks(body[split + 1 :])))
            else:
                out.append((kind, rest, blocks(body)))
            i = end + 1
        elif stripped == "{{session}}":
            end = _closing(lines, i, lambda text: text.strip() == "{{/session}}")
            out.append(("session", "\n".join(lines[i + 1 : end]) + "\n"))
            i = end + 1
        elif DIRECTIVE_LINE.match(stripped):
            out.append(("directive", stripped))
            i += 1
        elif line.startswith("|") and i + 1 < len(lines) and TABLE_RULE.match(lines[i + 1]):
            end = i + 2
            while end < len(lines) and lines[end].startswith("|"):
                end += 1
            out.append(("table", _cells(line), [_cells(row) for row in lines[i + 2 : end]]))
            i = end
        elif LIST_ITEM.match(line):
            block, i = _list(lines, i)
            out.append(block)
        elif line.startswith(">"):
            end = i
            while end < len(lines) and lines[end].startswith(">"):
                end += 1
            quoted = [re.sub(r"^> ?", "", text) for text in lines[i:end]]
            out.append(("quote", blocks(quoted)))
            i = end
        elif stripped in ("---", "***"):
            out.append(("rule",))
            i += 1
        elif FOOTNOTE.match(line):
            mark, words = FOOTNOTE.match(line).groups()
            out.append(("footnote", mark, words))
            i += 1
        else:
            end = i + 1
            while end < len(lines) and lines[end].strip() and not _starts_block(lines[end]):
                end += 1
            out.append(("paragraph", "\n".join(text.strip() for text in lines[i:end])))
            i = end
    return out


def _closing(lines, start, closes):
    for end in range(start + 1, len(lines)):
        if closes(lines[end]):
            return end
    raise ValueError(f"unclosed block from line {start + 1}: {lines[start]!r}")


def _no_inner_fence(lines, start, end):
    """Fences do not nest: the first ::: closes a fence, so a fence opened inside one would
    close it early. Raise an error naming the lines, and build no wrong page."""
    for k in range(start + 1, end):
        if FIGURE.match(lines[k]) or BOX.match(lines[k]):
            raise ValueError(
                f"line {k + 1}: '{lines[k].strip()}' opens inside '{lines[start].strip()}' "
                f"(line {start + 1}); fences do not nest, so close the first with ::: or "
                "move the second beside it"
            )


def _cells(row):
    """A table row's cells. A | is a cell's edge with a space (or the line's end) on each
    side; one written \\| or set between other characters (|a|) belongs to the cell."""
    text = row.strip()
    parts = CELL_EDGE.split(text)
    if parts and not parts[0].strip():
        parts = parts[1:]
    if parts and not parts[-1].strip():
        parts = parts[:-1]
    return [part.strip().replace("\\|", "|") for part in parts]


def _list(lines, i):
    """("list", ordered, start, items, loose), and the line after the list. Each item is
    a list of blocks."""
    first = LIST_ITEM.match(lines[i])
    indent, ordered = len(first.group(1)), first.group(2)[0].isdigit()
    start = int(first.group(2)[:-1]) if ordered else 1
    items, loose = [], False
    while i < len(lines):
        match = LIST_ITEM.match(lines[i])
        if not match or len(match.group(1)) != indent or match.group(2)[0].isdigit() != ordered:
            break
        offset = match.start(3)
        body, i = [match.group(3)], i + 1
        while i < len(lines):
            line = lines[i]
            if not line.strip():
                ahead = i
                while ahead < len(lines) and not lines[ahead].strip():
                    ahead += 1
                if ahead < len(lines) and _indent(lines[ahead]) > indent:
                    body.extend([""] * (ahead - i))
                    loose, i = True, ahead
                    continue
                break
            if _indent(line) <= indent:
                break
            body.append(line[min(_indent(line), offset) :])
            i += 1
        items.append(blocks(body))
        ahead = i
        while ahead < len(lines) and not lines[ahead].strip():
            ahead += 1
        following = LIST_ITEM.match(lines[ahead]) if ahead < len(lines) else None
        if not following or len(following.group(1)) != indent:
            break
        i = ahead
    return ("list", ordered, start, items, loose), i


# --- inline text ---------------------------------------------------------------------------------

ESCAPE = re.compile(r"\\([\\`*_{}\[\]()#+\-.!|<>$])")
CODE = re.compile(r"(`+)(.+?)\1")
MATH = re.compile(r"(?<![\\\w$])\$(?=\S)(.+?)(?<=\S)\$(?![\w$])([.,;:!?)’”]*)")
INLINE_DIRECTIVE = re.compile(
    r"\{\{(eval|repr|refusal|ref|num|assumption|index|define|experiment|chronology):(.+?)\}\}"
)
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
CITATION = re.compile(r"\[([^\[\]^]*@[A-Za-z0-9_][^\[\]]*)\](?!\()")
NOTE = re.compile(r"\[\^([^\]]+)\]|" + CITATION.pattern)
# A note's mark follows the punctuation after it (CMOS 14.26): "1798 [@key]." is set "1798.¹".
NOTE_BEFORE_MARK = re.compile(r"[ \t]*(\[\^[^\]]+\]|" + CITATION.pattern + r")([.,;:?!])")
BOLD = re.compile(r"\*\*(?=\S)(.+?)(?<=\S)\*\*")
ITALIC = re.compile(r"(?<![\w*\\])\*(?=[^\s*])(.+?)(?<=[^\s*])\*(?![\w*])")
SLOT = re.compile("\x00(\\d+)\x00")


def inline(text, chapter):
    """One block's text as HTML: code, directives, escapes, links, marks and emphasis."""
    kept = []

    def keep(made):
        kept.append(made)
        return f"\x00{len(kept) - 1}\x00"

    text = CODE.sub(
        lambda m: keep(f"<code>{html.escape(m.group(2).strip(), quote=False)}</code>"), text
    )
    text = MATH.sub(lambda m: keep(_nowrap(book_math.mathml(m.group(1), display=False), m.group(2))), text)
    text = INLINE_DIRECTIVE.sub(lambda m: keep(chapter.inline(m.group(1), m.group(2))), text)
    text = ESCAPE.sub(lambda m: keep(html.escape(m.group(1), quote=False)), text)
    text = _prose_math(text, keep)
    foot = getattr(chapter, "notes_at_foot", lambda: True)()
    text = NOTE_BEFORE_MARK.sub(
        lambda m: m.group(3) + m.group(1) if foot or m.group(1).startswith("[^") else m.group(0),
        text,
    )
    text = html.escape(text, quote=False)
    text = LINK.sub(
        lambda m: keep(chapter.link(_emphasis(m.group(1)), html.unescape(m.group(2)))), text
    )
    text = NOTE.sub(lambda m: keep(_note(m, chapter)), text)
    text = chapter.text(_emphasis(text))
    while SLOT.search(text):
        text = SLOT.sub(lambda m: kept[int(m.group(1))], text)
    return text


def _nowrap(made, stop):
    """Inline mathematics with the stop that follows it, kept on one line."""
    return f'<span class="nowrap">{made}{html.escape(stop, quote=False)}</span>' if stop else made


def _prose_math(text, keep):
    """The variables and short formulas of running prose set as inline mathematics, italic as in a
    display (book_math.prose_math); links, notes and what is already kept are left alone."""
    guarded = [m.span() for pattern in (LINK, NOTE, SLOT) for m in pattern.finditer(text)]
    out, last = [], 0
    for start, end in book_math.prose_math(text):
        if any(a < end and start < b for a, b in guarded):
            continue
        out.append(text[last:start])
        stop = re.match(r"[.,;:!?)’”]*", text[end:]).end()  # the stop after a formula stays on its line
        out.append(keep(_nowrap(book_math.mathml(text[start:end], display=False), text[end : end + stop])))
        last = end + stop
    out.append(text[last:])
    return "".join(out)


def _note(match, chapter):
    """A note's mark: one the author writes, [^label], or a citation, [@key, locus]."""
    if match.group(1) is not None:
        return chapter.footnote_mark(match.group(1))
    return chapter.citation(html.unescape(match.group(2)))


def _emphasis(text):
    text = BOLD.sub(r"<strong>\1</strong>", text)
    return ITALIC.sub(r"<em>\1</em>", text)


# --- writing HTML ----------------------------------------------------------------------------------


def render(text, chapter):
    """The Markdown text as HTML, block by block, through the chapter's methods."""
    return render_blocks(blocks(text.splitlines()), chapter)


def render_blocks(parsed, chapter, tight=False):
    """Each block's HTML, with what the chapter sets beside it (chapter.after: the cards
    of the presets the block names), in the margin of a paragraph, after anything else."""
    out = []
    for block in parsed:
        made = _block(block, chapter, tight)
        beside = chapter.after(block)
        if beside and block[0] == "paragraph" and made.startswith("<p"):
            out.append(f'<div class="aside-row">{made}{beside}</div>')
        else:
            out.extend([made, beside])
    return "\n".join(part for part in out if part)


def _block(block, chapter, tight):
    kind = block[0]
    if kind == "heading":
        return chapter.heading(block[1], block[2])
    if kind == "paragraph":
        equation = book_math.display_equation(block[1])
        if equation and tight and not equation[1]:
            equation = None  # a list item's line stays prose unless it is labelled
        if equation:
            return chapter.equation(*equation)
        words = inline(block[1], chapter)
        return words if tight else chapter.paragraph(block[1], words)
    if kind == "list":
        return _list_html(block, chapter)
    if kind == "table":
        return _table(block[1], block[2], chapter)
    if kind == "code":
        language = f' class="language-{block[1]}"' if block[1] else ""
        return f'<pre class="listing"><code{language}>{html.escape(block[2], quote=False)}</code></pre>'
    if kind == "figure":
        return chapter.figure(block[1], block[2])
    if kind == "session":
        return chapter.session(block[1])
    if kind == "example":
        return chapter.example(block[1], block[2])
    if kind == "problem":
        return chapter.problem(block[1], block[2], block[3])
    if kind == "margin":
        return chapter.margin(block[2])
    if kind == "sim":
        return chapter.sim(block[2])
    if kind == "proof":
        return chapter.proof(block[1], block[2])
    if kind == "forms":
        return chapter.forms(block[1], block[2], block[3])
    if kind == "directive":
        return chapter.directive(block[1])
    if kind == "quote":
        return f"<blockquote>{render_blocks(block[1], chapter)}</blockquote>"
    if kind == "rule":
        return "<hr>"
    if kind == "footnote":
        return chapter.footnote(block[1], block[2])
    raise ValueError(f"no HTML for a {kind} block")


def _list_html(block, chapter):
    _, ordered, start, items, loose = block
    tag = "ol" if ordered else "ul"
    begin = f' start="{start}"' if ordered and start != 1 else ""
    rows = []
    for item in items:
        tight = not loose and item and item[0][0] == "paragraph"
        if tight:
            first = _block(item[0], chapter, tight=True)
            rest = render_blocks(item[1:], chapter)
            rows.append(f"<li>{first}{rest}</li>")
        else:
            rows.append(f"<li>{render_blocks(item, chapter)}</li>")
    return f"<{tag}{begin}>{''.join(rows)}</{tag}>"


def _table(head, rows, chapter):
    heading = "".join(f"<th>{inline(cell, chapter)}</th>" for cell in head)
    body = []
    for row in rows:
        cells = row + [""] * (len(head) - len(row))
        anchor = chapter.row_anchor(cells)
        opening = f'<tr id="{anchor}">' if anchor else "<tr>"
        body.append(
            opening + "".join(f"<td>{inline(cell, chapter)}</td>" for cell in cells) + "</tr>"
        )
    return (
        f'<div class="table-scroll"><table><thead><tr>{heading}</tr></thead>'
        f"<tbody>{''.join(body)}</tbody></table></div>"
    )
