"""Strip typographic emphasis from the project's prose (docs/guides/project-style.md, "Emphasis"), deterministically.

    python3 tools/book/strip_emphasis.py            rewrite every file the style scan reads
    python3 tools/book/strip_emphasis.py --check    list what would change, rewrite nothing; exit 1 if any
    python3 tools/book/strip_emphasis.py PATH...    only the files under these paths

The rules, applied in this order to a Markdown file:

1. A bold label opening a paragraph ("**The question.** Two chains ...") becomes a heading, one level
   below the last heading of the file (### when the file has none), and the rest of the paragraph follows
   it: "### The question", a blank line, "Two chains ...". A label is a bold phrase that ends in ".", ":" or
   "?" (inside or just after the markers) or stands alone on its line.
2. An italic moment opening a paragraph or a list item ("*t = 0.194.* Ten's third mass ...") becomes a
   sentence opening on its time: "At t = 0.194 s, Ten's third mass ...". A moment without a unit is in
   seconds, so " s" is added; a leading function word ("The", "A") drops to lower case. A moment given as
   a number with a unit but no "t =" ("*1.66 ns, step 100.*") gains the "t =".
3. Any other italic label opening a paragraph ("*The evidence.* ...") becomes a heading one level below
   the label before it. In an explainer a one-word adverb ("*Throughout.*") opens the sentence instead:
   "Throughout, the ...".
4. A bold or italic label opening a list item, a table cell, and every remaining bold phrase lose their
   markers; so does an italic phrase around lowercase words that tools/style.py finds with no definition
   beside it. The book's italics (a term at its definition, a title, a symbol) stay, as docs/book/STYLE.md
   holds them, and so do code spans, code blocks, headings' text, math, list bullets and table syntax.

In a guide page's template or a book applet, <strong>X</strong> becomes <em>X</em> (a term at its
definition), or plain X at the head of a list item or around an equation.

The rule is tools/style.py's: it is imported here, so what the scan finds this script removes, and the
scan reports 0 hits afterwards. Running the script on a file it has rewritten changes nothing.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import style  # noqa: E402

ROOT = style.ROOT
EXPLAINERS = "simulation/presets/explainers/"

BOLD_LABEL = re.compile(r"\*\*(?=\S)([^*\n]+?)(?<=\S)\*\*([.:?]?)(?=\s|$)")
ITALIC_LABEL = re.compile(r"\*(?=[^\s*])([^*\n]+?)(?<=[^\s*])\*([.:?]?)(?=\s|$)")
LIST_ITEM = re.compile(r"^([ \t]*(?:[-*+]|\d+[.)])[ \t]+)")
HEADING = re.compile(r"^(#{1,6})[ \t]+\S")
SUPER = "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"
NUMBER = r"\d+(?:\.\d+)?(?:e-?\d+|[" + SUPER + r"]+| ?× ?10[" + SUPER + r"]+)?(?: \d{3})*"
NUMBERS = re.compile(NUMBER + r"(?:(?:, | and | to |, and )(?:t = )?" + NUMBER + ")*")
UNIT = re.compile(r"\s*(?:ns|µs|μs|ms|s|min|h|hours?|days?|years?)\b")
# A moment given as a time with a unit but without "t =": "1.66782 ns, step 100".
UNITED = re.compile(NUMBER + r"\s*(?:ns|µs|μs|ms|min|days?|years?)\b")
# A word that opens a sentence only for being first; after "At t = X s," it drops to lower case.
FUNCTION_WORDS = frozenset(
    "The A An It Its This That These Those Both Each Every All No Now Then Here There In At On By From With "
    "Without As After Before When While Once Since Still Neither Either Nothing Everything Because Under Over "
    "Near Between Across Along For To Of And But So Yet Again Also Only Just Almost Nearly Another Other Some "
    "Any Most Many Several".split()
)
STRONG = re.compile(r"<strong>(.*?)</strong>", re.S)


def _moment(inner):
    """The words "At t = X s" for an italic label that is a moment, or None."""
    words = inner.rstrip(".:")
    if words.startswith("t = "):
        body = words[4:]
    elif UNITED.match(words):
        body = words
    else:
        return None
    found = NUMBERS.match(body)
    if found and not UNIT.match(body, found.end()):
        body = body[: found.end()] + " s" + body[found.end() :]
    return "At t = " + body


def _opening(rest):
    """`rest`, the words after a moment, as the continuation of a sentence."""
    first = rest.split(" ", 1)[0]
    return rest[0].lower() + rest[1:] if first in FUNCTION_WORDS else rest


def _label_lines(name, text):
    """`text` with its paragraph-opening labels and its moments rewritten (rules 1 to 3)."""
    lines = text.split("\n")
    out, fence, last, current = [], None, None, None
    explainer = name.startswith(EXPLAINERS)
    for i, line in enumerate(lines):
        opened = style.FENCE.match(line)
        if fence or opened:
            if fence and line.strip().startswith(fence):
                fence = None
            elif not fence:
                fence = opened.group(1)
            out.append(line)
            continue
        heading = HEADING.match(line)
        if heading:
            last = current = len(heading.group(1))
            out.append(line)
            continue
        item = LIST_ITEM.match(line)
        opens = i == 0 or not lines[i - 1].strip() or HEADING.match(lines[i - 1])
        body = line[item.end() :] if item else line
        prefix = item.group(1) if item else ""
        bold = None if item or not opens else BOLD_LABEL.match(body)
        italic = ITALIC_LABEL.match(body) if (opens or item) and not bold else None
        if bold:
            inner, tail = bold.group(1), bold.group(2)
            if inner[-1] in ".:?" or tail or not body[bold.end() :].strip():
                label = (inner + tail).rstrip()
                label = label[:-1] if label[-1] in ".:" else label
                level = min((last or 2) + 1, 6)
                current = level
                out += _heading(out, "#" * level + " " + label, body[bold.end() :].strip(), lines, i)
                continue
        if italic:
            inner, tail = italic.group(1), italic.group(2)
            label = (inner + tail).rstrip()
            if label[-1] in ".:?" or tail:
                moment = _moment(label)
                rest = body[italic.end() :].strip()
                if moment:
                    sentence = moment + (", " + _opening(rest) if rest else ".")
                    out.append(prefix + sentence)
                    continue
                if not item and opens and explainer and " " not in label.rstrip(".:?") and rest:
                    out.append(label.rstrip(".:?") + ", " + _opening(rest))
                    continue
                if not item and opens:
                    level = min((current or last or 2) + 1, 6)
                    out += _heading(out, "#" * level + " " + label.rstrip(".:"), rest, lines, i)
                    continue
        out.append(line)
    return "\n".join(out)


def _heading(out, heading, rest, lines, i):
    """The lines for a label turned heading: a blank line before, the heading, the rest after a blank."""
    made = [""] if out and out[-1].strip() else []
    made.append(heading)
    if rest:
        made += ["", rest]
    elif i + 1 < len(lines) and lines[i + 1].strip():
        made.append("")
    return made


def _replace(text, spans):
    """`text` with each (start, end, new) of `spans` put in place, last first."""
    for start, end, new in sorted(spans, reverse=True):
        text = text[:start] + new + text[end:]
    return text


def _inside(text, match):
    """The words a bold or italic match holds, read from `text`, where code spans are still there."""
    group = 1 if match.group(1) is not None else 2
    return text[match.start(group) : match.end(group)]


def _bold(text):
    prose = style._prose(text)
    spans = [(m.start(), m.end(), _inside(text, m)) for m in style.BOLD.finditer(prose)]
    text = _replace(text, spans)
    out, fence = [], None
    for line in text.split("\n"):  # a heading's bold goes too, which the scan does not read
        opened = style.FENCE.match(line)
        if fence or opened:
            fence = None if fence and line.strip().startswith(fence) else (fence or opened.group(1))
        elif HEADING.match(line):
            line = style.BOLD.sub(lambda m: m.group(1) or m.group(2), line)
        out.append(line)
    return "\n".join(out)


def _run_in(text):
    """Strip the markers of an italic label opening a list item, a cell or a line."""
    prose = style._prose(text)
    spans = []
    for match in style.RUN_IN.finditer(prose):
        found = style.ITALIC.search(prose, match.start(), match.end())
        if found:
            spans.append((found.start(), found.end(), _inside(text, found)))
    return _replace(text, spans)


def _italic(name, text):
    """Strip the markers of the italics the scan reads as emphasis (not in the book)."""
    if name.startswith(style.BOOK):
        return text
    prose = style._prose(text)
    spans = []
    for match in style.ITALIC.finditer(prose):
        inner = match.group(1) or match.group(2)
        if not inner[0].islower() or len(inner) <= 3:
            continue
        if style.DEFINED_AFTER.match(prose, match.end()) or style.DEFINED_BEFORE.search(prose, 0, match.start()):
            continue
        spans.append((match.start(), match.end(), _inside(text, match)))
    return _replace(text, spans)


def _html(text):
    """<strong> in a template: <em> in a sentence, plain at the head of an item or around an equation."""

    def swap(match):
        before = text[: match.start()].rstrip()
        plain = before.endswith("<li>") or "=" in match.group(1)
        return match.group(1) if plain else "<em>" + match.group(1) + "</em>"

    return STRONG.sub(swap, text)


def strip(name, text):
    """`text`, the contents of the file `name` (relative to the repository), without emphasis."""
    if name.endswith(".md"):
        text = _label_lines(name, text)
        for step in (_bold, _run_in):
            text = step(text)
        return _italic(name, text)
    if name.endswith((".html", ".js")):
        return _html(text)
    return text


def main(argv):
    """Rewrite (or, with --check, list) every file the scan reads; the exit code."""
    check = "--check" in argv
    only = tuple(a for a in argv[1:] if not a.startswith("--"))
    changed = 0
    for name in style._files():
        if only and not name.startswith(only):
            continue
        path = ROOT / name
        text = path.read_text(encoding="utf-8")
        new = strip(name, text)
        if new != text:
            changed += 1
            print(name)
            if not check:
                path.write_text(new, encoding="utf-8")
    print(f"{changed} files {'would change' if check else 'rewritten'}")
    return 1 if check and changed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
