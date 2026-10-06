"""Build the book: each tier's notes, docs/tier_notes/tierN.md, the single source,
become a chapter, docs/book/chapterN.html; docs/book/index.html lists the chapters
with their sections; docs/book/numbers.json records each chapter's figure and
equation numbers.

The Markdown is tools/book_markdown.py's, the equations tools/book_math.py's. The
directives are tools/build_guide.py's, imported from it, and the book's own:

- {{code:FILE:NAME}}, {{session}} … {{/session}}, {{eval:EXPR}}, {{repr:EXPR}},
  {{assumption:ID}}: as in the guide, run in one namespace per chapter;
- {{svg:tierN.NAME}}: the drawing tools/book_figures/tierN.py's NAME() makes from the
  engine's numbers as the chapter is built; {{svg:guide.NAME}} one of the guide's;
- {{applet:tierN.NAME}}: an applet that runs in the reader's browser, defined in
  docs/book/applets/tierN.js on the port of the engine's arithmetic;
- ::: figure LABEL … ::: a numbered figure with its caption; an equation line ending
  in {#eq:LABEL} is labelled; {{ref:fig:LABEL}} and {{ref:eq:LABEL}} give their
  numbers, {{ref:fig:N/LABEL}} one in chapter N;
- [Name](preset:KEY): the preset KEY, with a card naming the sandbox's command.

docs/book/README.md says how to write a chapter.

    python tools/build_book.py           # write every chapter, the index and the numbers
    python tools/build_book.py --check   # exit 1 if a page on disk is stale

tests/test_book.py checks that the book on disk is what this makes.
"""

import argparse
import html
import importlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
for place in (ROOT, TOOLS):
    if str(place) not in sys.path:
        sys.path.insert(0, str(place))

import book_markdown  # noqa: E402
import book_math  # noqa: E402
import build_guide  # noqa: E402

NOTES = ROOT / "docs" / "tier_notes"
BOOK = ROOT / "docs" / "book"
APPLETS = BOOK / "applets"
PORTS = BOOK / "port"
INDEX = BOOK / "index.html"
NUMBERS = BOOK / "numbers.json"
PREFACE = BOOK / "preface.md"
TITLE = "Physics From Scratch"
COMMAND = "python -m viz --preset {key}"
AID = re.compile(r"\bA(\d+)\.(\d+)\b")
ASSUMPTION_ROW = re.compile(r"^\*\*(A\d+\.\d+)\*\*$")
REF = re.compile("\x01ref:(fig|eq):(?:(\\d+)/)?([A-Za-z0-9_-]+)\x01")
APPLET_DEFINED = re.compile(r"""\.define\(\s*["'](tier\d+\.\w+)["']""")
NOTE_NAME = re.compile(r"tier(\d+)\.md")


def notes():
    """{tier: path} for every tier's notes, in tier order."""
    found = {}
    for path in NOTES.glob("tier*.md"):
        named = NOTE_NAME.fullmatch(path.name)
        if named:
            found[int(named.group(1))] = path
    return dict(sorted(found.items()))


def slug(words):
    plain = re.sub(r"<[^>]+>", "", words).lower()
    return re.sub(r"[^a-z0-9]+", "-", plain).strip("-") or "section"


def defined_applets(tier):
    """The names docs/book/applets/tierN.js defines, "tier0.euler_dt"."""
    path = APPLETS / f"tier{tier}.js"
    return set(APPLET_DEFINED.findall(path.read_text(encoding="utf-8"))) if path.exists() else set()


def figure_svg(name):
    """The drawing a figure function makes: "tier0.NAME" from tools/book_figures/tier0.py,
    "guide.NAME" from the guide's tools/guide_figures.py."""
    module, _, function = name.partition(".")
    if module == "guide":
        return build_guide.figure_svg(function)
    if not re.fullmatch(r"tier\d+", module) or not function:
        raise ValueError(f"a figure is named tierN.NAME or guide.NAME, not {name!r}")
    return getattr(importlib.import_module(f"book_figures.{module}"), function)()


def assumption_rows():
    """{assumption id: tier} for every row of every chapter's assumptions table."""
    rows = {}
    for tier, path in notes().items():
        for match in re.finditer(
            r"^\| \*\*(A\d+\.\d+)\*\* \|", path.read_text(encoding="utf-8"), re.M
        ):
            rows[match.group(1)] = tier
    return rows


# --- one chapter ---------------------------------------------------------------------------------


class Chapter:
    """One tier's notes as they are rendered: the numbers given out so far, the
    headings for the contents, the presets carded, the applets used. Its methods are
    what tools/book_markdown.py calls for each block."""

    def __init__(self, tier, path, rows):
        self.tier, self.path, self.rows = tier, path, rows
        self.python = build_guide.Session()  # one namespace for the chapter's sessions
        self.title = f"Tier {tier}"
        self.labels = {}  # "fig:spacetime" -> "0.1"
        self.counts = {"fig": 0, "eq": 0}
        self.headings = []  # (level, id, number, words)
        self.ids = set()
        self.pending, self.carded = [], set()
        self.applet_tiers = set()
        self.figures = []  # (number, label, kind, caption text)
        self.in_reference = False

    # --- numbering

    def _number(self, kind, label):
        self.counts[kind] += 1
        number = f"{self.tier}.{self.counts[kind]}"
        if label:
            key = f"{kind}:{label}"
            if key in self.labels:
                raise ValueError(f"chapter {self.tier}: the label {key} is used twice")
            self.labels[key] = number
        return number

    def _unique(self, wanted):
        made, n = wanted, 2
        while made in self.ids:
            made, n = f"{wanted}-{n}", n + 1
        self.ids.add(made)
        return made

    # --- blocks

    def heading(self, level, words):
        if level == 1:
            self.title = re.sub(r"^Tier \d+:\s*", "", words)
            self.title = self.title[:1].upper() + self.title[1:]
            return ""
        shown = book_markdown.inline(words, self)
        numbered = re.match(r"^(\d+)\.\s+(.*)$", words) if level == 2 else None
        number = ""
        if level == 2:
            self.in_reference = words.strip() == "Reference"
        if numbered:
            number = f"{self.tier}.{numbered.group(1)}"
            shown = book_markdown.inline(numbered.group(2), self)
            anchor = self._unique(f"s{numbered.group(1)}")
        else:
            anchor = self._unique(slug(shown))
        self.headings.append((level, anchor, number, shown, self.in_reference))
        mark = f'<span class="secno">{number}</span>' if number else ""
        return f'<h{level} id="{anchor}">{mark}{shown}</h{level}>'

    def paragraph(self, raw, words):
        lead = re.match(r"\*\*([^*]+)\*\*", raw)
        css = ' class="lead-in"' if lead and lead.group(1).endswith(".") else ""
        return f"<p{css}>{words}</p>"

    def equation(self, text, label):
        number = self._number("eq", label)
        anchor = f' id="eq-{label}"' if label else ""
        return (
            f'<div class="equation"{anchor}>{book_math.mathml(text)}'
            f'<span class="eq-no">({number})</span></div>'
        )

    def figure(self, label, lines):
        directives = []
        while lines and book_markdown.DIRECTIVE_LINE.match(lines[0].strip()):
            directives.append(lines.pop(0).strip())
        if not directives:
            raise ValueError(f"chapter {self.tier}: figure {label} draws nothing")
        caption = " ".join(line.strip() for line in lines if line.strip())
        if not caption:
            raise ValueError(f"chapter {self.tier}: figure {label} has no caption")
        number = self._number("fig", label)
        panels = "".join(self._panel(directive) for directive in directives)
        interactive = any("{{applet:" in d for d in directives)
        self.figures.append((number, label, "applet" if interactive else "svg", caption))
        tag = '<span class="fig-tag">Interactive</span>' if interactive else ""
        css = "figure interactive" if interactive else "figure"
        return (
            f'<figure class="{css}" id="fig-{label}"><div class="figure-body">{panels}</div>'
            f'<figcaption><span class="fig-no">Figure {number}</span>{tag} '
            f"{book_markdown.inline(caption, self)}</figcaption></figure>"
        )

    def _panel(self, directive):
        kind, _, name = directive[2:-2].partition(":")
        if kind == "svg":
            return f'<div class="panel">{figure_svg(name)}</div>'
        if kind == "applet":
            tier = re.fullmatch(r"tier(\d+)\.\w+", name)
            if not tier or name not in defined_applets(int(tier.group(1))):
                raise ValueError(f"no applet {name}: define it in docs/book/applets/tierN.js")
            self.applet_tiers.add(int(tier.group(1)))
            anchor = "applet-" + name.replace(".", "-")
            return (
                f'<div class="applet" id="{anchor}" data-applet="{html.escape(name)}">'
                '<p class="applet-wait">This figure runs in the browser, on the engine\'s '
                "arithmetic ported to JavaScript; it needs JavaScript.</p></div>"
            )
        raise ValueError(f"{directive} belongs on a line of its own, outside a figure")

    def directive(self, line):
        kind, _, arg = line[2:-2].partition(":")
        if kind == "code":
            file_key, _, spec = arg.rpartition(":") if "/" in arg else arg.partition(":")
            return build_guide.code_figure(file_key, spec)
        raise ValueError(f"chapter {self.tier}: {line} needs a ::: figure with a caption")

    def session(self, text):
        return (
            '<div class="session"><pre><code>' f"{self.python.transcript(text)}</code></pre></div>"
        )

    def footnote(self, mark, words):
        return (
            f'<p class="footnote" id="fn-{html.escape(mark)}"><sup>{html.escape(mark)}</sup> '
            f'{words} <a href="#fnref-{html.escape(mark)}" aria-label="back">↩</a></p>'
        )

    def row_anchor(self, cells):
        found = ASSUMPTION_ROW.match(cells[0].strip()) if cells else None
        return f"assumption-{found.group(1)}" if found else None

    def after(self, block):
        if block[0] == "heading" or not self.pending:
            self.pending = []
            return ""
        cards = [self._card(key) for key in self.pending if key not in self.carded]
        self.carded.update(self.pending)
        self.pending = []
        return f'<div class="preset-cards">{"".join(cards)}</div>' if cards else ""

    def _card(self, key):
        from simulation import presets

        preset = presets.find_preset(key)
        return (
            f'<aside class="preset-card" id="preset-{key}" title="{html.escape(preset.description)}">'
            f'<p class="preset-kicker">Preset · Tier {preset.tier}</p>'
            f'<p class="preset-name">{html.escape(preset.name)}</p>'
            f'<p class="preset-what">{html.escape(preset.description)}</p>'
            f'<p class="preset-run"><code>{html.escape(COMMAND.format(key=key))}</code></p></aside>'
        )

    # --- inline

    def inline(self, kind, arg):
        if kind in ("eval", "repr"):
            return self.python.text(arg, kind)
        if kind == "assumption":
            return build_guide.assumption_statement(arg)
        return f"\x01ref:{arg}\x01"  # resolved when every chapter is numbered

    def link(self, words, url):
        if url.startswith("preset:"):
            from simulation import presets

            key = url[len("preset:") :]
            presets.find_preset(key)  # KeyError for a preset that does not exist
            self.pending.append(key)
            command = html.escape(COMMAND.format(key=key))
            return f'<a class="preset" href="#preset-{key}" title="{command}">{words}</a>'
        note = re.fullmatch(r"(?:\.\./tier_notes/)?tier(\d+)\.md(#.*)?", url)
        if note:
            url = f"chapter{note.group(1)}.html{note.group(2) or ''}"
        return f'<a href="{html.escape(url)}">{words}</a>'

    def footnote_mark(self, mark):
        mark = html.escape(mark)
        return f'<sup class="fn" id="fnref-{mark}"><a href="#fn-{mark}">{mark}</a></sup>'

    def text(self, words):
        """Assumption ids in running text, linked to their row in a chapter's table."""
        pieces = re.split(r"(<[^>]+>)", words)
        for i, piece in enumerate(pieces):
            if piece.startswith("<"):
                continue
            pieces[i] = AID.sub(self._aid, piece)
        return "".join(pieces)

    def _aid(self, match):
        found = match.group(0)
        tier = self.rows.get(found)
        if tier is None:
            return found
        where = "" if tier == self.tier else f"chapter{tier}.html"
        return f'<a class="aid" href="{where}#assumption-{found}">{found}</a>'


# --- the pages -------------------------------------------------------------------------------------


def _head(title, description):
    return (
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{html.escape(title)}</title>\n"
        f'<meta name="description" content="{html.escape(description)}">\n'
        '<link rel="stylesheet" href="book.css">\n</head>\n'
    )


def _chapter_list(chapters, current=None):
    items = []
    for tier, chapter in chapters.items():
        here = ' aria-current="page"' if tier == current else ""
        items.append(
            f'<li><a href="chapter{tier}.html"{here}><span class="chno">{tier}</span>'
            f"{chapter.title}</a></li>"
        )
    return '<ol class="chapters">' + "".join(items) + "</ol>"


def _contents(chapter):
    rows = []
    for level, anchor, number, words, reference in chapter.headings:
        if level == 2 or (level == 3 and reference):
            mark = f'<span class="secno">{number}</span>' if number else ""
            rows.append(f'<li class="toc-{level}"><a href="#{anchor}">{mark}{words}</a></li>')
    return '<ol class="toc">' + "".join(rows) + "</ol>"


def _scripts(chapter):
    if not chapter.applet_tiers:
        return ""
    sources = ["../guide/quantity.js"]
    sources += [f"port/{path.name}" for path in sorted(PORTS.glob("*.js"))]
    sources += ["applets/kit.js"] + [f"applets/tier{t}.js" for t in sorted(chapter.applet_tiers)]
    return "".join(f'<script src="{source}"></script>\n' for source in sources)


def chapter_page(chapter, body, chapters):
    tiers = list(chapters)
    at = tiers.index(chapter.tier)
    turn = []
    if at > 0:
        before = chapters[tiers[at - 1]]
        turn.append(
            f'<a class="prev" href="chapter{before.tier}.html">← Chapter {before.tier}. {before.title}</a>'
        )
    if at + 1 < len(tiers):
        after = chapters[tiers[at + 1]]
        turn.append(
            f'<a class="next" href="chapter{after.tier}.html">Chapter {after.tier}. {after.title} →</a>'
        )
    title = f"Chapter {chapter.tier}. {re.sub(r'<[^>]+>', '', chapter.title)}"
    return (
        _head(f"{title} · {TITLE}", f"{TITLE}, chapter {chapter.tier}: {chapter.title}")
        + '<body>\n<div class="book">\n<nav class="sidebar" aria-label="Contents">\n'
        f'<p class="book-title"><a href="index.html">{TITLE}</a></p>\n'
        f'<details class="toc-box" open><summary>Chapter {chapter.tier}</summary>{_contents(chapter)}</details>\n'
        f'<details class="toc-box"><summary>Every chapter</summary>{_chapter_list(chapters, chapter.tier)}</details>\n'
        '</nav>\n<main class="chapter">\n<header class="chapter-head">'
        f'<p class="kicker">Chapter {chapter.tier} · Tier {chapter.tier} of the engine</p>'
        f"<h1>{chapter.title}</h1></header>\n{body}\n"
        f'<nav class="turn">{"".join(turn)}</nav>\n</main>\n</div>\n'
        + _scripts(chapter)
        + "</body>\n</html>\n"
    )


def index_page(chapters):
    entries = []
    for tier, chapter in chapters.items():
        lesson = [h for h in chapter.headings if h[0] == 2 and not h[4]]
        reference = [h for h in chapter.headings if h[0] == 3 and h[4]]
        figures = "".join(
            f'<li><a href="chapter{tier}.html#fig-{label}">Figure {number}</a>'
            f'{" · interactive" if kind == "applet" else ""}</li>'
            for number, label, kind, _ in chapter.figures
        )
        sections = "".join(
            f'<li><a href="chapter{tier}.html#{anchor}"><span class="secno">{number}</span>{words}</a></li>'
            for _, anchor, number, words, _ in lesson
        )
        refs = " · ".join(
            f'<a href="chapter{tier}.html#{anchor}">{words}</a>'
            for _, anchor, _, words, _ in reference
        )
        entries.append(
            f'<section class="entry" id="chapter-{tier}"><h2><a href="chapter{tier}.html">'
            f'<span class="chno">Chapter {tier}</span>{chapter.title}</a></h2>'
            f'<ol class="sections">{sections}</ol>'
            + (f'<p class="refs"><span>Reference:</span> {refs}</p>' if refs else "")
            + (f'<ol class="figures">{figures}</ol>' if figures else "")
            + "</section>"
        )
    preface = Chapter(-1, PREFACE, {})
    words = book_markdown.render(PREFACE.read_text(encoding="utf-8"), preface)
    return (
        _head(TITLE, f"{TITLE}: the physics engine's lessons as a book, chapter by chapter")
        + '<body>\n<div class="book index">\n<main class="chapter">\n'
        f'<header class="chapter-head"><p class="kicker">A physics engine, built tier by tier</p>'
        f"<h1>{TITLE}</h1></header>\n{words}\n"
        f'<h2 id="contents">Contents</h2>\n{"".join(entries)}\n</main>\n</div>\n</body>\n</html>\n'
    )


def render_all():
    """{path: text} for every chapter, the index and the numbers."""
    rows = assumption_rows()
    chapters, bodies = {}, {}
    for tier, path in notes().items():
        chapter = Chapter(tier, path, rows)
        bodies[tier] = book_markdown.render(path.read_text(encoding="utf-8"), chapter)
        chapters[tier] = chapter
    numbers = {str(t): dict(sorted(c.labels.items())) for t, c in chapters.items()}

    def resolve(tier):
        def number(match):
            kind, other, label = match.groups()
            where = int(other) if other else tier
            found = numbers.get(str(where), {}).get(f"{kind}:{label}")
            if found is None:
                raise ValueError(f"chapter {tier}: no {kind}:{label} in chapter {where}")
            page = "" if where == tier else f"chapter{where}.html"
            shown = f"Figure {found}" if kind == "fig" else f"({found})"
            return f'<a class="ref" href="{page}#{kind}-{label}">{shown}</a>'

        return number

    built = {}
    for tier, chapter in chapters.items():
        body = REF.sub(resolve(tier), bodies[tier])
        built[BOOK / f"chapter{tier}.html"] = chapter_page(chapter, body, chapters)
    built[INDEX] = index_page(chapters)
    built[NUMBERS] = json.dumps(numbers, indent=1, ensure_ascii=False) + "\n"
    for path, text in built.items():
        left = re.search(r"\{\{[a-z/]|\x01", text)
        if left:
            raise ValueError(
                f"{path.name}: an unfilled directive {text[left.start():left.start() + 60]!r}"
            )
    return built


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if a page on disk is stale")
    arguments = parser.parse_args(argv)
    stale = []
    for out, page in render_all().items():
        if arguments.check:
            if not out.exists() or out.read_text(encoding="utf-8") != page:
                stale.append(out)
            continue
        out.write_text(page, encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)} ({len(page.encode('utf-8')) // 1024} KB)")
    if arguments.check:
        for out in stale:
            print(f"{out.relative_to(ROOT)} is stale")
        if not stale:
            print("every page of the book is up to date")
        return 1 if stale else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
