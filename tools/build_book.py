"""Build the book: the chapters, interludes and appendices written in docs/book/src/
become pages of docs/book/, numbered across the book, with a contents page by parts and
a list of figures. docs/book/README.md says how to write a chapter.

The plan of the book is docs/book/src/book.md: its title, its opening words, and its
parts, each with the chapters, interludes and appendices it holds. A document is
written as docs/book/src/NN-name.md (Chapter NN), interlude-x-name.md (Interlude X),
appendix-x-name.md (Appendix X), epilogue-name.md or preface-name.md, and built into
docs/book/<the same name>.html. A planned document not yet written is listed in the
contents as in preparation.

The Markdown is tools/book/book_markdown.py's, the equations tools/book/book_math.py's. The
directives are tools/build_guide.py's, imported from it, and the book's own:

- {{code:FILE:NAME}}, {{session}} … {{/session}}, {{eval:EXPR}}, {{repr:EXPR}}, {{refusal:EXPR}},
  {{assumption:ID}}: as in the guide, run in one namespace per document;
- {{svg:chNN.NAME}}: the drawing tools/book_figures/chNN.py's NAME() makes from the
  engine's numbers as the book is built ({{svg:tierN.NAME}} reuses a lesson's figure,
  {{svg:guide.NAME}} one of the guide's);
- {{applet:chNN.NAME}}: an applet that runs in the reader's browser, defined in
  docs/book/applets/chNN.js on the port of the engine's arithmetic;
- ::: figure, ::: example, ::: problem, ::: margin: numbered figures, worked examples
  and problems, and margin notes; ::: sim: a closed "In the simulation" block holding
  how the simulation implements the passage beside it (docs/book/README.md); an equation line ending in {#eq:LABEL} and a heading
  ending in {#sec:LABEL} are labelled;
- {{ref:KIND:LABEL}} for fig, eq, sec, ex and prob, {{ref:KIND:DOC/LABEL}} in another
  document (DOC is 3, IA, A, Ep), {{ref:ch:DOC}} and {{ref:part:II}}: numbers, linked;
- [Name](preset:KEY): the preset KEY, with a card naming the sandbox's command;
- [@key, locus]: a citation, set as a footnote in Chicago's shortened form, and [^label]
  a note the author writes, numbered with the citations;
- {{define:TERM}}, {{index:TERM!SUB}}, {{experiment:ID}}, {{chronology:ID}}: marks that
  the glossary, the general index, the index of experiments and data sets and the
  chronology point to.

The apparatus, docs/book/*.json checked against docs/book/schemas/ by
tools/book/book_apparatus.py, becomes the pages after the documents: the chronology, the
glossary, the bibliography and the two indexes.

The per-tier lessons, docs/notes/tier_notes/tierN.md, are no part of the book. The build
numbers their figures and equations for the lessons window, docs/notes/tier_notes/numbers.json.

    python tools/build_book.py           # write every page, the numbers, the lessons' numbers
    python tools/build_book.py --check   # exit 1 if a page on disk is stale
    python tools/build_book.py --jobs 8  # the documents rendered in 8 processes, the same pages
    python tools/build_book.py --cache   # documents rendered before from the same inputs read from
                                         # .cache/book/; a build cut short goes on where it stopped
    python tools/build_book.py --check --jobs 8 --cache --budget 150   # a check in calls of 150 s
    python tools/build_book.py --math    # check the pages on disk for leaked $ and broken equations

Every build and every check fails (exit 1, the pages still written) on a leaked `$`, on TeX or a
raw ^{...} or _{...} left in the text, or on an equation whose brackets do not balance (math_faults);
each fault is listed with the words around it.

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

from tools.book import book_apparatus  # noqa: E402
from tools.book import book_markdown  # noqa: E402
from tools.book import book_math  # noqa: E402
import build_guide  # noqa: E402
from tools.book import book_checks  # noqa: E402

book_checks.install()  # the language's check of each preset's program, read from .cache/book/checks/

BOOK = ROOT / "docs" / "book"
SRC = BOOK / "src"
PLAN = SRC / "book.md"
APPLETS = BOOK / "applets"
PORTS = BOOK / "port"
INDEX = BOOK / "index.html"
FIGURES = BOOK / "figures.html"
BIBLIOGRAPHY = BOOK / "bibliography.html"
GLOSSARY = BOOK / "glossary.html"
CHRONOLOGY = BOOK / "chronology.html"
EXPERIMENTS = BOOK / "experiments.html"
GENERAL_INDEX = BOOK / "general-index.html"
MARKS = ("index", "define", "experiment", "chronology")
NUMBERS = BOOK / "numbers.json"
NOTES = ROOT / "docs" / "notes" / "tier_notes"
LESSON_NUMBERS = NOTES / "numbers.json"
WORLDS = ROOT / "worlds"
WORLD_COMMAND = "python tools/world.py open {path}"  # a preset written as a world file (tools/README.md)
COMMAND = "python -m viz --preset {key}"  # the preset by its key, written as a world file or not
AID = re.compile(r"\bA(\d+)\.(\d+)\b")
REF = re.compile(
    "\x01(ref|num):(fig|eq|sec|ex|prob|ch|part):(?:([0-9]+|[A-Z][A-Za-z0-9]?)/)?([A-Za-z0-9_-]+)\x01"
)
MODULES = r"ch\d\d|qm\d\d|pro\d|int[a-f]|app[a-e]|epilogue|preface|tier\d+"
APPLET_DEFINED = re.compile(rf"""\.define\(\s*["']((?:{MODULES})\.\w+)["']""")
MODULE = re.compile(MODULES)
NOTE_NAME = re.compile(r"tier(\d+)\.md")
ENTRY = re.compile(r"^(Chapter|Prologue|Interlude|Appendix|Epilogue|Preface)(?:\s+(\d+|[A-Z]))?\.\s+(.+)$")
SOURCE = {
    "chapter": re.compile(r"(\d{2})-[a-z0-9-]+\.md"),
    "prologue": re.compile(r"prologue-(\d)-[a-z0-9-]+\.md"),
    "interlude": re.compile(r"interlude-([a-z])-[a-z0-9-]+\.md"),
    "appendix": re.compile(r"appendix-([a-z])-[a-z0-9-]+\.md"),
    "epilogue": re.compile(r"epilogue(?:-[a-z0-9-]+)?\.md"),
    "preface": re.compile(r"preface(?:-[a-z0-9-]+)?\.md"),
}
UNNUMBERED = {"Problems", "Further reading", "Notes", "Sources", "Summary"}
PROBLEM_KINDS = ("conceptual", "derivation", "estimate", "computational")
LABEL = re.compile(r"\s*\{#(sec):([A-Za-z0-9_-]+)\}\s*$")


def slug(words):
    plain = re.sub(r"<[^>]+>", "", words).lower()
    return re.sub(r"[^a-z0-9]+", "-", plain).strip("-") or "section"


def plain(words):
    """Rendered HTML as plain text, for a title attribute or a list."""
    return html.unescape(re.sub(r"<[^>]+>", "", words))


# --- the plan ----------------------------------------------------------------------------------


class Entry:
    """A planned document: Chapter 3, Interlude A, Appendix A, the Epilogue or the Preface;
    its source in docs/book/src/ once written."""

    def __init__(self, kind, mark, title, part):
        self.kind, self.mark, self.planned, self.part = kind, mark, title, part
        self.source = None

    @property
    def key(self):
        """The document's name in references and its numbers' prefix: 3, IA, A, Ep, P."""
        return {"chapter": self.mark, "prologue": f"P{self.mark}", "interlude": f"I{self.mark}", "appendix": self.mark,
                "epilogue": "Ep", "preface": "P"}[self.kind]  # fmt: skip

    @property
    def name(self):
        """ "Chapter 3", "Interlude A", "Appendix A", "Epilogue"."""
        word = self.kind.capitalize()
        return f"{word} {self.mark}" if self.mark else word

    @property
    def page(self):
        return f"{self.source.stem}.html" if self.source else None

    @property
    def module(self):
        """The name of its figures' and applets' files: ch03 (tools/book_figures/ch03.py,
        docs/book/applets/ch03.js), inta, appa, epilogue, preface."""
        if self.kind == "chapter":
            return f"ch{int(self.mark):02d}"
        if self.kind == "prologue":
            return f"pro{self.mark}"
        if self.kind in ("interlude", "appendix"):
            return f"{self.kind[:3]}{self.mark.lower()}"
        return self.kind

    def matches(self, path):
        found = SOURCE[self.kind].fullmatch(path.name)
        if not found:
            return False
        if self.kind in ("chapter", "prologue"):
            return int(found.group(1)) == int(self.mark)
        if self.kind in ("interlude", "appendix"):
            return found.group(1).upper() == self.mark
        return True


class Part:
    """A part of the book, Part I, or a group with no numeral (the Epilogue, the
    Appendices): its title, its opening words in Markdown, its entries."""

    def __init__(self, numeral, title):
        self.numeral, self.title, self.intro, self.entries = numeral, title, [], []

    @property
    def anchor(self):
        return f"part-{self.numeral}" if self.numeral else slug(self.title)

    @property
    def name(self):
        return f"Part {self.numeral}. {self.title}" if self.numeral else self.title


class Plan:
    """docs/book/src/book.md read: the title, the opening words, the parts and entries,
    each entry matched to its source."""

    def __init__(self, path=PLAN, src=SRC):
        self.title, self.opening, self.parts = "", [], []
        part = None
        for line in path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if line.startswith("# ") and not self.title:
                self.title = line[2:].strip()
            elif line.startswith("## "):
                heading = line[3:].strip()
                numbered = re.fullmatch(r"Part ([IVXLC]+)\.\s+(.+)", heading)
                part = Part(*numbered.groups()) if numbered else Part(None, heading)
                self.parts.append(part)
            elif stripped.startswith("- ") and part is not None:
                found = ENTRY.match(stripped[2:].strip())
                if not found:
                    raise ValueError(
                        f"book.md: {stripped!r} names no chapter, interlude or appendix"
                    )
                kind, mark, title = found.groups()
                part.entries.append(Entry(kind.lower(), mark, title.strip(), part))
            elif part is None:
                self.opening.append(line)
            else:
                part.intro.append(line)
        keys = [entry.key for entry in self.entries()]
        if len(keys) != len(set(keys)):
            raise ValueError(f"book.md: an entry is planned twice: {keys}")
        for found in sorted(src.glob("*.md")):
            if found.name == path.name:
                continue
            owners = [entry for entry in self.entries() if entry.matches(found)]
            if len(owners) != 1:
                raise ValueError(f"{found.name} is no document the plan (book.md) holds")
            if owners[0].source is not None:
                raise ValueError(
                    f"{found.name} and {owners[0].source.name} are both {owners[0].name}"
                )
            owners[0].source = found

    def entries(self):
        return [entry for part in self.parts for entry in part.entries]

    def written(self):
        return [entry for entry in self.entries() if entry.source]


# --- figures, applets and assumption ids ----------------------------------------------------------


def preset_command(key, tier):
    """The line that opens the preset KEY in the sandbox: its world file, worlds/tierN/KEY.scene, opened by
    tools/world.py where one is written, else the sandbox's --preset."""
    world = WORLDS / f"tier{tier}" / f"{key}.scene"
    if world.exists():
        return WORLD_COMMAND.format(path=world.relative_to(ROOT).as_posix())
    return COMMAND.format(key=key)


def defined_applets(module):
    """The names docs/book/applets/MODULE.js defines, "ch02.euler_dt"."""
    path = APPLETS / f"{module}.js"
    return set(APPLET_DEFINED.findall(path.read_text(encoding="utf-8"))) if path.exists() else set()


def figure_svg(name):
    """The drawing a figure function makes: "ch02.NAME" from tools/book_figures/ch02.py,
    "tier0.NAME" from a lesson's, "guide.NAME" from the guide's tools/figures_cli/guide_figures.py."""
    module, _, function = name.partition(".")
    if module == "guide":
        return build_guide.figure_svg(function)
    if not MODULE.fullmatch(module) or not function:
        raise ValueError(
            f"a figure is named chNN.NAME (inta, appa), tierN.NAME or guide.NAME, not {name!r}"
        )
    return getattr(importlib.import_module(f"book_figures.{module}"), function)()


VIEW_WIDTH = re.compile(r'<svg\b[^>]*?\bviewBox="[-0-9.]+ [-0-9.]+ ([0-9.]+) ')


def _view_width(drawing):
    """The drawing's width in its own units, as a style the stylesheet reads (--vb): on a
    phone it sizes the labels and the least width a drawing is shown at."""
    found = VIEW_WIDTH.search(drawing)
    return f' style="--vb:{float(found.group(1)):g}"' if found else ""


def assumption_rows():
    """{assumption id: tier} for every registered row of every lesson's assumptions table."""
    registered = {a["id"] for _, assumptions in build_guide.registries() for a in assumptions}
    rows = {}
    for path in NOTES.glob("tier*.md"):
        tier = NOTE_NAME.fullmatch(path.name)
        if not tier:
            continue
        text = path.read_text(encoding="utf-8")
        for match in re.finditer(r"^\| (A\d+\.\d+) \|", text, re.M):
            if match.group(1) in registered:
                rows[match.group(1)] = int(tier.group(1))
    return rows


# --- one document ---------------------------------------------------------------------------------


class Apparatus:
    """The book's apparatus, read once a build: the works cited (references.json), the
    terms (glossary.json), the events (chronology.json), the experiments and data sets
    (experiments.json)."""

    def __init__(self, references=None):
        self.references = references or book_apparatus.References()
        self.glossary = book_apparatus.Glossary()
        self.chronology = book_apparatus.Chronology(self.references)
        self.experiments = book_apparatus.Experiments(self.references)


class Document:
    """One document as it is rendered: the numbers given out so far, the headings for its
    contents, its notes, the presets carded, the applet files it needs. Its methods are
    what tools/book/book_markdown.py calls for each block. With `drawn` False it only numbers:
    no figure is drawn, no session run and no note made (the lessons' numbers).

    A document of the book (`apparatus` given) keeps the book's style sheet as it is
    rendered: no bold, every caption a full sentence, every citation a work in
    docs/book/references.json, every note mark with its note."""

    def __init__(self, key, rows, drawn=True, page="", apparatus=None):
        self.key, self.rows, self.drawn, self.page = key, rows, drawn, page
        self.apparatus = apparatus
        self.python = build_guide.Session() if drawn else None
        self.title = ""
        self.labels = {}  # "fig:spacetime" -> "3.1"
        self.counts = {"fig": 0, "eq": 0, "sec": 0, "ex": 0, "prob": 0, "note": 0}
        self.headings = []  # (level, id, number, words)
        self.ids = set()
        self.pending, self.carded = [], set()
        self.modules = set()  # the applet files the page loads
        self.figures = []  # (number, label, interactive, caption html)
        self.notes = {}  # note number -> its words, HTML
        self.marks = {}  # a written note's label -> its number
        self.written = {}  # a written note's label -> its words, HTML
        self.uses = {}  # note number -> how many marks point to it
        self.cited = []  # (key, note number, or a written note's label, or None in a list)
        self.section = ""  # the words of the ## heading the text is under
        self.locator = key  # where an index points: the section's number, or the document's
        self.places = []  # (kind, key, sub, anchor, locator) for each mark of the apparatus
        self.in_note = None  # the label of the written note being rendered
        self.in_sim = False  # inside a ::: sim block: no heading, no definition

    # --- numbering

    def _number(self, kind, label):
        self.counts[kind] += 1
        number = f"{self.key}.{self.counts[kind]}"
        if label:
            key = f"{kind}:{label}"
            if key in self.labels:
                raise ValueError(f"{self.key}: the label {key} is used twice")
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
        if self.in_sim:
            raise ValueError(
                f"{self.key}: a heading inside a '::: sim' block would enter the contents: {words!r}"
            )
        if book_markdown.CITATION.search(words) or "[^" in words:
            raise ValueError(f"{self.key}: a heading carries no note: {words!r}")
        labelled = LABEL.search(words)
        unnumbered = words.rstrip().endswith("{-}")
        words = LABEL.sub("", words).removesuffix("{-}").rstrip()
        shown = book_markdown.inline(words, self)
        if level == 1:
            self.title = shown
            return ""
        if level == 2:
            self.section = words
        number = ""
        if level == 2 and not unnumbered and words not in UNNUMBERED:
            number = self._number("sec", labelled.group(2) if labelled else None)
        if level == 2:
            self.locator = number or self.key
        anchor = self._unique(f"sec-{labelled.group(2)}" if labelled else slug(shown))
        self.headings.append((level, anchor, number, shown))
        mark = f'<span class="secno">{number}</span>' if number else ""
        return f'<h{level} id="{anchor}">{mark}{shown}</h{level}>'

    def paragraph(self, raw, words):
        return f"<p>{words}</p>"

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
            raise ValueError(f"{self.key}: figure {label} draws nothing")
        caption = " ".join(line.strip() for line in lines if line.strip())
        if not caption:
            raise ValueError(f"{self.key}: figure {label} has no caption")
        number = self._number("fig", label)
        if not self.drawn:
            return ""
        panels = "".join(self._panel(directive) for directive in directives)
        interactive = any("{{applet:" in d for d in directives)
        words = book_markdown.inline(caption, self)
        ending = plain(re.sub(r'(?:<sup class="fn"[^>]*>.*?</sup>)+$', "", words)).rstrip()
        if self.apparatus and not re.search(r"[.?!][”’)]*$", ending):
            raise ValueError(
                f"{self.key}: figure {label}'s caption is a full sentence (docs/book/STYLE.md): "
                f"end it with a period: {ending[-60:]!r}"
            )
        self.figures.append((number, label, interactive, words))
        tag = '<span class="fig-tag">Interactive</span>' if interactive else ""
        css = "figure interactive" if interactive else "figure"
        return (
            f'<figure class="{css}" id="fig-{label}"><div class="figure-body">{panels}</div>'
            f'<figcaption><span class="fig-no">Figure {number}</span>{tag} {words}</figcaption></figure>'
        )

    def _panel(self, directive):
        kind, _, name = directive[2:-2].partition(":")
        if kind == "svg":
            drawing = book_math.svg_text_math(figure_svg(name))
            return f'<div class="panel"{_view_width(drawing)}>{drawing}</div>'
        if kind == "applet":
            module = name.partition(".")[0]
            if not MODULE.fullmatch(module) or name not in defined_applets(module):
                raise ValueError(f"no applet {name}: define it in docs/book/applets/{module}.js")
            self.modules.add(module)
            anchor = "applet-" + name.replace(".", "-")
            return (
                f'<div class="applet" id="{anchor}" data-applet="{html.escape(name)}">'
                '<p class="applet-wait">This figure runs in the browser, on the engine\'s '
                "arithmetic ported to JavaScript; it needs JavaScript.</p></div>"
            )
        raise ValueError(f"{directive} belongs on a line of its own, outside a figure")

    def example(self, rest, body):
        label, _, title = rest.partition(" ")
        if not re.fullmatch(r"[A-Za-z0-9_-]+", label):
            raise ValueError(f"{self.key}: an example is opened '::: example LABEL Title'")
        number = self._number("ex", label)
        heading = book_markdown.inline(title, self) if title else ""
        return (
            f'<section class="example" id="ex-{label}"><p class="box-head"><span class="box-no">'
            f"Example {number}</span> {heading}</p>{book_markdown.render_blocks(body, self)}</section>"
        )

    def problem(self, rest, body, shows):
        label, _, kind = rest.partition(" ")
        if not re.fullmatch(r"[A-Za-z0-9_-]+", label) or kind.strip() not in PROBLEM_KINDS:
            raise ValueError(
                f"{self.key}: a problem is opened '::: problem LABEL KIND', KIND one of "
                f"{', '.join(PROBLEM_KINDS)}: {rest!r}"
            )
        number = self._number("prob", label)
        answer = ""
        if shows:
            answer = (
                '<details class="shows"><summary>What a correct answer shows</summary>'
                f"{book_markdown.render_blocks(shows, self)}</details>"
            )
        return (
            f'<section class="problem" id="prob-{label}"><p class="box-head"><span class="box-no">'
            f'Problem {number}</span> <span class="problem-kind">{kind.strip()}</span></p>'
            f"{book_markdown.render_blocks(body, self)}{answer}</section>"
        )

    def margin(self, body):
        return f'<aside class="marginnote">{book_markdown.render_blocks(body, self)}</aside>'

    def sim(self, body):
        """`::: sim`: how the passage beside it is implemented, in a closed <details>. The
        main text stands without it, so nothing the book gathers from the main text may
        come from here: no heading (the contents), no figure or example (fences do not
        nest, so the lists of figures and examples cannot see one), no {{define:}} (the
        glossary's "defined in"). An {{index:}} mark is allowed and points here."""
        self.in_sim = True
        try:
            made = book_markdown.render_blocks(body, self)
        finally:
            self.in_sim = False
        return f'<details class="sim"><summary>In the simulation</summary>{made}</details>'

    def proof(self, summary, body):
        """`::: proof SUMMARY`: a proof or a long working, closed until opened."""
        head = book_markdown.inline(summary, self) if summary else "Proof"
        return (f'<details class="proof"><summary>{head}</summary>'
                f"{book_markdown.render_blocks(body, self)}</details>")

    def forms(self, label, original, modern):
        """`::: forms`: a passage as its source wrote it and in modern form, one shown at a time,
        switched by a box (no script)."""
        self.form_count = getattr(self, "form_count", 0) + 1
        box = f"forms-{self.key}-{self.form_count}"
        caption = book_markdown.inline(label, self) if label else ""
        return (
            f'<div class="forms"><input type="checkbox" id="{box}" class="forms-switch">'
            f'<label for="{box}"><span class="as-written">As written</span> · '
            f'<span class="as-modern">Modern form</span>{" — " + caption if caption else ""}</label>'
            f'<div class="form-original">{book_markdown.render_blocks(original, self)}</div>'
            f'<div class="form-modern">{book_markdown.render_blocks(modern, self)}</div></div>'
        )

    def directive(self, line):
        kind, _, arg = line[2:-2].partition(":")
        if kind == "code":
            if not self.drawn:
                return ""
            file_key, _, spec = arg.rpartition(":") if "/" in arg else arg.partition(":")
            return build_guide.code_figure(file_key, spec)
        raise ValueError(f"{self.key}: {line} needs a ::: figure with a caption")

    def session(self, text):
        if not self.drawn:
            return ""
        return (
            '<div class="session"><pre><code>' f"{self.python.transcript(text)}</code></pre></div>"
        )

    def row_anchor(self, cells):
        return None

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
            f'<p class="preset-run"><code>{html.escape(preset_command(key, preset.tier))}</code></p>'
            + (f'<p class="preset-run preset-or">or <code>{html.escape(COMMAND.format(key=key))}</code></p>'
               if preset_command(key, preset.tier) != COMMAND.format(key=key) else "")
            + "</aside>"
        )  # fmt: skip

    # --- notes: citations and the notes an author writes, one series per document

    def _next_note(self):
        self.counts["note"] += 1
        return self.counts["note"]

    def _mark(self, number, tip):
        self.uses[number] = self.uses.get(number, 0) + 1
        anchor = f"fnref-{number}" + (f"-{self.uses[number]}" if self.uses[number] > 1 else "")
        return (
            f'<sup class="fn" id="{anchor}"><a href="#fn-{number}" title="{tip}">{number}</a></sup>'
        )

    def citation(self, raw):
        """A citation [@key, locus; …]: a note at the foot of the page in the shortened
        form; inside a note, the shortened form in parentheses; in Further reading, the
        full note in the line."""
        if not self.drawn:
            return ""
        if not self.apparatus:
            raise ValueError(f"{self.key}: a citation [{raw}] belongs in a document of the book")
        references = self.apparatus.references
        forms = []
        reading = self.section == "Further reading" and self.in_note is None
        for prefix, key, locus in book_apparatus.citations(raw):
            work = references.entry(key)
            if reading:
                words = book_apparatus.full_note(work, locus)
            else:
                short = book_apparatus.short_note(work, locus)
                words = f'<a class="cite" href="bibliography.html#ref-{key}">{short}</a>'
            forms.append(f"{html.escape(prefix)} {words}" if prefix else words)
        text = "; ".join(forms)
        if not self.notes_at_foot():
            where = self.in_note if self.in_note is not None else None
            self.cited += [(key, where) for _, key, _ in book_apparatus.citations(raw)]
            return text if reading else f"({text})"
        number = self._next_note()
        self.cited += [(key, number) for _, key, _ in book_apparatus.citations(raw)]
        text = book_apparatus.sentence_case(book_apparatus.closed(text))
        self.notes[number] = text
        return self._mark(number, html.escape(plain(text), quote=True))

    def notes_at_foot(self):
        """Whether a citation here makes a note at the foot of the page: everywhere but
        in Further reading, where it is the full note in the line, and inside a note, where
        it is the shortened note in parentheses."""
        return self.in_note is None and self.section != "Further reading"

    def footnote_mark(self, label):
        """A mark [^label] for a note the author writes: numbered in one series with the
        citations, its words given by the line [^label]: … anywhere in the document."""
        if not self.drawn:
            return ""
        if label not in self.marks:
            self.marks[label] = self._next_note()
        number = self.marks[label]
        return self._mark(number, f"\x02{number}\x02")

    def footnote(self, label, raw):
        if not self.drawn:
            return ""
        if label in self.written:
            raise ValueError(f"{self.key}: the note [^{label}] is written twice")
        self.in_note = label
        try:
            self.written[label] = book_markdown.inline(raw, self)
        finally:
            self.in_note = None
        return ""

    def finish(self):
        """Every written note given its number; ValueError for a mark with no note, or a
        note with no mark."""
        if not self.drawn:
            return
        missing = sorted(set(self.marks) - set(self.written))
        unused = sorted(set(self.written) - set(self.marks))
        if missing or unused:
            raise ValueError(
                f"{self.key}: notes marked with no words: {missing}; notes written with no "
                f"mark: {unused}"
            )
        for label, number in self.marks.items():
            self.notes[number] = self.written[label]
        self.cited = [
            (key, self.marks[where] if isinstance(where, str) else where)
            for key, where in self.cited
        ]

    def tips(self, body):
        """The body with each written note's words, plain, as its mark's tooltip; called
        once its cross-references are resolved."""
        return re.sub(
            "\x02(\\d+)\x02",
            lambda m: html.escape(plain(self.notes[int(m.group(1))]), quote=True),
            body,
        )

    def notes_html(self):
        """The notes at the foot of the page, in the order of their marks."""
        if not self.notes:
            return ""
        items = "".join(
            f'<li id="fn-{n}" value="{n}"><p>{self.notes[n]} <a class="fn-back" '
            f'href="#fnref-{n}" aria-label="Back to the text">↩</a></p></li>'
            for n in sorted(self.notes)
        )
        return (
            '<section class="notes" id="notes"><h2>Notes</h2>'
            f'<ol class="notes-list">{items}</ol></section>'
        )

    # --- inline

    def inline(self, kind, arg):
        if kind in MARKS:
            return self._place(kind, arg) if self.drawn else ""
        if kind in ("eval", "repr", "refusal"):
            return self._evaluated(kind, arg) if self.drawn else ""
        if kind == "assumption":
            return build_guide.assumption_statement(arg) if self.drawn else ""
        return f"\x01{kind}:{arg}\x01"  # resolved when every document is numbered

    def _evaluated(self, kind, arg):
        """{{eval:EXPR}} and {{repr:EXPR}} set the value EXPR gives; an error there stops
        the build; a page that means to show a refusal marks it. {{refusal:EXPR}} sets
        the error EXPR raises, and stops the build when EXPR raises none."""
        value, error = self.python.evaluate(arg)
        if kind == "refusal":
            if error is None:
                raise ValueError(
                    f"{self.key}: {{{{refusal:{arg}}}}} raises nothing: it gives {value!r}"
                )
            return html.escape(error, quote=False)
        if error is not None:
            raise ValueError(
                f"{self.key}: {{{{{kind}:{arg}}}}} renders an error, {error}; write "
                f"{{{{refusal:{arg}}}}} where the page means to show it"
            )
        return html.escape(repr(value) if kind == "repr" else str(value), quote=False)

    def _place(self, kind, arg):
        """A mark of the apparatus: {{index:TERM}} or {{index:TERM!SUB}} for the general
        index; {{define:TERM}} or {{define:TERM|words}} where a term of the glossary is
        defined, set as a definition; {{experiment:ID}}, {{chronology:ID}} where an entry of
        experiments.json or chronology.json is treated. Each is an anchor the apparatus's
        pages link to."""
        if not self.apparatus:
            raise ValueError(f"{self.key}: {{{{{kind}:{arg}}}}} belongs in a document of the book")
        self.counts.setdefault("place", 0)
        self.counts["place"] += 1
        anchor = f"ix-{self.counts['place']}"
        arg = arg.strip()
        if kind == "index":
            term, _, sub = (part.strip() for part in arg.partition("!"))
            if not term or "!" in sub:
                raise ValueError(
                    f"{self.key}: an index mark is {{{{index:TERM}}}} or {{{{index:TERM!SUB}}}}: {arg!r}"
                )
            self.places.append((kind, term, sub, anchor, self.locator))
            return f'<span class="ixm" id="{anchor}"></span>'
        if kind == "define":
            term, _, words = (part.strip() for part in arg.partition("|"))
            if self.in_sim:
                raise ValueError(
                    f"{self.key}: {{{{define:{term}}}}} inside a '::: sim' block; a term is "
                    "defined in the main text (the glossary's 'defined in' points there), "
                    "so move the mark to the passage beside the block"
                )
            found = self.apparatus.glossary.find(term)
            if found is None:
                raise ValueError(
                    f"{self.key}: {{{{define:{term}}}}} defines no term of docs/book/glossary.json"
                )
            self.places.append((kind, found, "", anchor, self.locator))
            tip = re.sub(
                r"\s*\[[^\[\]]*@[^\[\]]*\]|\$",
                "",
                self.apparatus.glossary.entries[found]["definition"],
            )
            return (
                f'<dfn id="{anchor}" title="{html.escape(tip, quote=True)}">'
                f"{html.escape(words or term, quote=False)}</dfn>"
            )
        table = getattr(self.apparatus, "experiments" if kind == "experiment" else "chronology")
        if arg not in table.entries:
            raise ValueError(f"{self.key}: {{{{{kind}:{arg}}}}} names no entry of {kind}.json")
        self.places.append((kind, arg, "", anchor, self.locator))
        return f'<span class="ixm" id="{anchor}"></span>'

    def _plain_style(self, words):
        if self.apparatus and "<strong>" in words:
            raise ValueError(
                f"{self.key}: bold is no part of the book (docs/book/STYLE.md, no emphasis "
                f"markers): {plain(words)[:80]!r}"
            )

    def link(self, words, url):
        self._plain_style(words)
        if url.startswith("preset:"):
            from simulation import presets

            key = url[len("preset:") :]
            preset = presets.find_preset(key)  # KeyError for a preset that does not exist
            self.pending.append(key)
            command = html.escape(preset_command(key, preset.tier))
            return f'<a class="preset" href="#preset-{key}" title="{command}">{words}</a>'
        written = re.fullmatch(r"([a-z0-9-]+)\.md(#.*)?", url)
        if written and (SRC / f"{written.group(1)}.md").exists():
            url = f"{written.group(1)}.html{written.group(2) or ''}"
        return f'<a href="{html.escape(url)}">{words}</a>'

    def text(self, words):
        """Running text: assumption ids, each with its statement as a tooltip."""
        self._plain_style(words)
        pieces = re.split(r"(<[^>]+>)", words)
        for i, piece in enumerate(pieces):
            if not piece.startswith("<"):
                pieces[i] = AID.sub(self._aid, piece)
        return "".join(pieces)

    def _aid(self, match):
        found = match.group(0)
        if not self.drawn or found not in self.rows:
            return found
        statement = plain(build_guide.assumption_statement(found))
        return f'<abbr class="aid" title="{html.escape(statement)}">{found}</abbr>'


# --- the pages -------------------------------------------------------------------------------------


def _head(title, description):
    return (
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{html.escape(title)}</title>\n"
        f'<meta name="description" content="{html.escape(description)}">\n'
        '<link rel="stylesheet" href="book.css">\n</head>\n'
    )


BACK_MATTER = (
    ("figures.html", "List of figures"),
    ("chronology.html", "Chronology"),
    ("glossary.html", "Glossary"),
    ("bibliography.html", "Bibliography"),
    ("experiments.html", "Index of experiments and data sets"),
    ("general-index.html", "General index"),
)


def _back_matter(current=None):
    """Links to the pages the build makes from the apparatus, after the documents."""
    items = []
    for page, name in BACK_MATTER:
        here = ' aria-current="page"' if page == current else ""
        items.append(f'<li><a href="{page}"{here}>{name}</a></li>')
    return "".join(items)


def _whole_book(plan, current=None):
    """The sidebar's list of the whole book: parts, and their documents, written or not."""
    rows = []
    for part in plan.parts:
        items = []
        for entry in part.entries:
            label = f'<span class="chno">{html.escape(entry.key if entry.kind == "chapter" else entry.name)}</span>'
            if entry.source:
                here = ' aria-current="page"' if entry is current else ""
                items.append(
                    f'<li><a href="{entry.page}"{here}>{label}{html.escape(entry.planned)}</a></li>'
                )
            else:
                items.append(
                    f'<li class="planned"><span>{label}{html.escape(entry.planned)}</span></li>'
                )
        rows.append(f'<li class="toc-part"><a href="index.html#{part.anchor}">{html.escape(part.name)}</a>'
                    f'<ol class="chapters">{"".join(items)}</ol></li>')  # fmt: skip
    rows.append(
        '<li class="toc-part"><a href="index.html#back-matter">The apparatus</a>'
        f'<ol class="chapters">{_back_matter()}</ol></li>'
    )
    return '<ol class="book-toc">' + "".join(rows) + "</ol>"


def _contents(document):
    rows = []
    for level, anchor, number, words in document.headings:
        if level in (2, 3):
            mark = f'<span class="secno">{number}</span>' if number else ""
            rows.append(f'<li class="toc-{level}"><a href="#{anchor}">{mark}{words}</a></li>')
    if document.notes:
        rows.append('<li class="toc-2"><a href="#notes">Notes</a></li>')
    return '<ol class="toc">' + "".join(rows) + "</ol>"


# On a narrow screen the sidebar sits above the text, and its chapter contents would fill the
# first screen; they start folded there (a reader opens them) and stay open beside the text.
FOLD_SIDEBAR = (
    '<script>if (matchMedia("(max-width: 1099px)").matches) '
    'for (const box of document.querySelectorAll("nav.sidebar details")) box.open = false;</script>\n'
)


# A closed "In the simulation" block opens when a link (an index entry, a preset link) points
# into it, and for printing, whatever the style sheet's ::details-content does.
REVEAL_SIM = """<script>
(function () {
  function reveal() {
    var id = decodeURIComponent(location.hash.slice(1));
    var target = id && document.getElementById(id);
    var block = target && target.closest("details.sim");
    if (block && !block.open) { block.open = true; target.scrollIntoView(); }
  }
  var opened = [];
  window.addEventListener("hashchange", reveal);
  window.addEventListener("beforeprint", function () {
    opened = Array.from(document.querySelectorAll("details.sim:not([open])"));
    opened.forEach(function (block) { block.open = true; });
  });
  window.addEventListener("afterprint", function () {
    opened.forEach(function (block) { block.open = false; });
  });
  reveal();
})();
</script>
"""


def _scripts(document, body=""):
    reveal = REVEAL_SIM if 'class="sim"' in body else ""
    return reveal + _scripts_for(document)


def _scripts_for(document):
    if not document.modules:
        return FOLD_SIDEBAR
    sources = ["../lab/guide/quantity.js"]
    sources += [f"port/{path.name}" for path in sorted(PORTS.glob("*.js"))]
    sources += ["applets/kit.js"] + [f"applets/{m}.js" for m in sorted(document.modules)]
    return FOLD_SIDEBAR + "".join(f'<script src="{source}"></script>\n' for source in sources)


def document_page(plan, entry, document, body):
    written = plan.written()
    at = written.index(entry)
    turn = []
    if at > 0:
        before = written[at - 1]
        turn.append(
            f'<a class="prev" href="{before.page}">← {before.name}. {html.escape(before.planned)}</a>'
        )
    if at + 1 < len(written):
        after = written[at + 1]
        turn.append(
            f'<a class="next" href="{after.page}">{after.name}. {html.escape(after.planned)} →</a>'
        )
    part = entry.part
    kicker = f'<a href="index.html#{part.anchor}">{html.escape(part.name)}</a>'
    title = f"{entry.name}. {plain(document.title)}"
    return (
        _head(f"{title} · {plan.title}", f"{plan.title}, {entry.name}: {plain(document.title)}")
        + f'<body>\n<div class="book">\n<nav class="sidebar" aria-label="Contents">\n'
        f'<p class="book-title"><a href="index.html">{html.escape(plan.title)}</a></p>\n'
        f'<details class="toc-box" open><summary>{entry.name}</summary>{_contents(document)}</details>\n'
        f'<details class="toc-box"><summary>The book</summary>{_whole_book(plan, entry)}</details>\n'
        f'</nav>\n<main class="chapter" id="{html.escape(entry.key)}">\n<header class="chapter-head">'
        f'<p class="kicker">{kicker}</p><h1><span class="chapter-no">{entry.name}</span>'
        f"{document.title}</h1></header>\n{body}\n{document.notes_html()}\n"
        f'<nav class="turn">{"".join(turn)}</nav>\n</main>\n</div>\n'
        + _scripts(document, body)
        + "</body>\n</html>\n"
    )


def index_page(plan, documents, opening, intros):
    parts = []
    for part in plan.parts:
        entries = []
        for entry in part.entries:
            if not entry.source:
                entries.append(
                    f'<li class="entry planned"><span class="entry-name">{entry.name}</span> '
                    f'<span class="entry-title">{html.escape(entry.planned)}</span> '
                    '<span class="in-preparation">in preparation</span></li>'
                )
                continue
            document = documents[entry.key]
            sections = "".join(
                f'<li><a href="{entry.page}#{anchor}"><span class="secno">{number}</span>{words}</a></li>'
                for level, anchor, number, words in document.headings
                if level == 2 and number
            )
            entries.append(
                f'<li class="entry"><a class="entry-link" href="{entry.page}"><span class="entry-name">'
                f'{entry.name}</span> <span class="entry-title">{document.title}</span></a>'
                + (f'<ol class="sections">{sections}</ol>' if sections else "")
                + "</li>"
            )
        numeral = f'<span class="part-no">Part {part.numeral}</span>' if part.numeral else ""
        title = html.escape(part.title)
        parts.append(
            f'<section class="part" id="{part.anchor}"><h2>{numeral}{title}</h2>'
            f'{intros[part.anchor]}<ol class="entries">{"".join(entries)}</ol></section>'
        )
    return (
        _head(plan.title, f"{plan.title}: the contents, part by part")
        + '<body>\n<div class="book index">\n<main class="chapter">\n'
        f'<header class="chapter-head title-page"><h1>{html.escape(plan.title)}</h1></header>\n'
        f"{opening}\n"
        f'<h2 id="contents" class="contents-head">Contents</h2>\n{"".join(parts)}\n'
        '<section class="part back-matter" id="back-matter"><h2>The apparatus</h2>'
        f'<ol class="entries back">{_back_matter()}</ol></section>\n</main>\n</div>\n'
        "</body>\n</html>\n"
    )


def back_page(plan, title, description, body):
    """A page of the apparatus: the list of figures, the bibliography."""
    return (
        _head(f"{title} · {plan.title}", f"{plan.title}: {description}")
        + '<body>\n<div class="book index">\n<main class="chapter">\n'
        f'<header class="chapter-head"><p class="kicker"><a href="index.html">{html.escape(plan.title)}'
        f"</a></p><h1>{title}</h1></header>\n{body}\n"
        '<nav class="turn"><a class="prev" href="index.html">← Contents</a></nav>\n'
        "</main>\n</div>\n</body>\n</html>\n"
    )


def bibliography_page(plan, documents, apparatus):
    """Every work in references.json in full, in Chicago's order, each with the notes that
    cite it."""
    by_key = {entry.key: entry for entry in plan.written()}
    citing = {}
    for key, document in documents.items():
        for work, where in document.cited:
            notes = citing.setdefault(work, {}).setdefault(key, [])
            if where is not None and where not in notes:
                notes.append(where)
    rows = []
    for work, made in apparatus.references.bibliography():
        back = []
        for key, notes in citing.get(work["id"], {}).items():
            entry = by_key[key]
            links = ", ".join(f'<a href="{entry.page}#fn-{n}">{n}</a>' for n in sorted(notes))
            words = f"{'n.' if len(notes) == 1 else 'nn.'} {links}" if notes else "further reading"
            back.append(f'<a href="{entry.page}">{entry.name}</a> ({words})')
        cited = f'<p class="cited-in">Cited in {"; ".join(back)}.</p>' if back else ""
        rows.append(f'<li class="work" id="ref-{work["id"]}"><p>{made}</p>{cited}</li>')
    body = (
        '<p class="back-lead">Every work the book cites, given in full in the form of '
        "<i>The Chicago Manual of Style</i>. A note in the text gives the author, a short title "
        "and the place cited; each entry here names the notes that cite it.</p>"
        f'<ol class="bibliography">{"".join(rows)}</ol>'
    )
    return back_page(plan, "Bibliography", "every work cited, in full", body)


def figures_page(plan, documents):
    groups = []
    for entry in plan.written():
        document = documents[entry.key]
        if not document.figures:
            continue
        rows = []
        for number, label, interactive, caption in document.figures:
            first = re.split(r"(?<=[.!?])\s", plain(caption), maxsplit=1)[0]
            tag = ' <span class="fig-tag">Interactive</span>' if interactive else ""
            rows.append(
                f'<li><a href="{entry.page}#fig-{label}"><span class="fig-no">Figure {number}</span></a>'
                f"{tag} {html.escape(first)}</li>"
            )
        groups.append(
            f'<section class="figure-list"><h2><a href="{entry.page}">{entry.name}. '
            f'{document.title}</a></h2><ol>{"".join(rows)}</ol></section>'
        )
    return (
        _head(
            f"Figures · {plan.title}", f"{plan.title}: every figure and applet, chapter by chapter"
        )
        + '<body>\n<div class="book index">\n<main class="chapter">\n'
        f'<header class="chapter-head"><p class="kicker"><a href="index.html">{html.escape(plan.title)}'
        f"</a></p><h1>Figures</h1></header>\n{''.join(groups)}\n</main>\n</div>\n</body>\n</html>\n"
    )


# --- the apparatus's pages: glossary, chronology, indexes ----------------------------------------


class BackText(Document):
    """The words of the apparatus's entries (a definition, an event, what an experiment
    measured) in the book's Markdown: a citation set in parentheses, no notes, no marks."""

    def __init__(self, rows, apparatus):
        super().__init__("P", rows, apparatus=apparatus)

    def notes_at_foot(self):
        return False

    def footnote_mark(self, label):
        raise ValueError(f"the apparatus's words carry no note [^{label}]; cite with [@key, locus]")

    def inline(self, kind, arg):
        if kind in MARKS:
            raise ValueError(f"the apparatus's words carry no mark {{{{{kind}:{arg}}}}}")
        return super().inline(kind, arg)


def _places(plan, documents):
    """[(kind, key, sub, entry, anchor, locator)] for every mark of the apparatus, in the
    order of the book."""
    found = []
    for entry in plan.written():
        for kind, key, sub, anchor, locator in documents[entry.key].places:
            found.append((kind, key, sub, entry, anchor, locator))
    return found


def _where(entry, anchor, locator):
    """A place, linked: Chapter 1, §3; Appendix A, where it falls before a section."""
    shown = entry.name
    if locator != entry.key:
        shown += f", §{locator.rpartition('.')[2]}"
    return f'<a href="{entry.page}#{anchor}">{shown}</a>'


def _locators(places):
    """1.2, 1.4, A.3: each section once, linked to the first mark in it; the place a term
    is defined set apart (class ix-def)."""
    seen = {}
    for entry, anchor, locator, defining in places:
        if (entry.page, locator) not in seen:
            seen[(entry.page, locator)] = [anchor, defining]
        elif defining:
            seen[(entry.page, locator)][1] = True
    return ", ".join(
        f'<a class="ix-loc{" ix-def" if defining else ""}" href="{page}#{anchor}">{locator}</a>'
        for (page, locator), (anchor, defining) in seen.items()
    )


def _cited(raw, apparatus):
    """The shortened notes of a citation's text, @key, locus; each linked to its work."""
    return "; ".join(
        f'<a class="cite" href="bibliography.html#ref-{key}">'
        f"{book_apparatus.short_note(apparatus.references.entry(key), locus)}</a>"
        for _, key, locus in book_apparatus.citations(raw)
    )


def glossary_page(plan, documents, apparatus, words):
    """Every term of glossary.json: its definition, symbol, unit and name in the engine,
    the place it is defined and the documents that use it."""
    glossary = apparatus.glossary
    defined, used = {}, {}
    for kind, key, sub, entry, anchor, locator in _places(plan, documents):
        term = key if kind == "define" else glossary.find(key) if kind == "index" else None
        if term is None:
            continue
        if kind == "define":
            defined.setdefault(term, (entry, anchor, locator))
        used.setdefault(term, {}).setdefault(entry.key, (entry, anchor, locator))
    rows = []
    for term in sorted(glossary.entries, key=book_apparatus.fold):
        item = glossary.entries[term]
        facts = []
        if item.get("symbol"):
            facts.append(f'symbol {book_math.mathml(item["symbol"], display=False)}')
        if item.get("unit"):
            facts.append(f'unit {html.escape(item["unit"])}')
        if item.get("engine"):
            facts.append(f'in the engine <code>{html.escape(item["engine"])}</code>')
        where = []
        if term in defined:
            where.append(f"Defined in {_where(*defined[term])}.")
        others = [_where(*place) for key, place in used.get(term, {}).items()]
        if others:
            where.append(f"Used in {', '.join(others)}.")
        if item.get("see"):
            links = ", ".join(
                f'<a href="#g-{slug(other)}">{html.escape(other)}</a>' for other in item["see"]
            )
            where.append(f"See also {links}.")
        rows.append(
            f'<dt id="g-{slug(term)}">{html.escape(term)}</dt><dd><p>{words(item["definition"])}</p>'
            + (f'<p class="gl-facts">{" · ".join(facts)}</p>' if facts else "")
            + (f'<p class="gl-where">{" ".join(where)}</p>' if where else "")
            + "</dd>"
        )
    body = (
        '<p class="back-lead">Every technical term of the book, once: its definition, its '
        "symbol and unit, the engine's name for it, where the book defines it and where it is "
        "used.</p>"
        f'<dl class="glossary">{"".join(rows)}</dl>'
    )
    return back_page(plan, "Glossary", "every technical term, defined once", body)


def chronology_page(plan, documents, apparatus, words):
    """The events of chronology.json in order of date, each with its source and the places
    that treat it."""
    treated = {}
    for kind, key, sub, entry, anchor, locator in _places(plan, documents):
        if kind == "chronology":
            treated.setdefault(key, []).append(_where(entry, anchor, locator))
    rows = []
    for item in apparatus.chronology.ordered():
        event = f"<p>{words(item['event'])}</p>"
        if item.get("note"):
            event += f'<p class="chron-note">{words(item["note"])}</p>'
        rows.append(
            f'<tr id="c-{item["id"]}"><td class="chron-date">'
            f'{html.escape(book_apparatus.date_text(item["date"]))}</td><td>{event}</td>'
            f'<td class="chron-source">{_cited(item["source"], apparatus)}</td>'
            f'<td class="chron-where">{", ".join(treated.get(item["id"], []))}</td></tr>'
        )
    body = (
        '<p class="back-lead">The people, experiments and publications the book treats, in '
        "order of date, each date as its source gives it. A range is a date the sources do "
        "not fix, with the positions in its note.</p>"
        '<div class="table-scroll"><table class="chronology"><thead><tr><th>Date</th>'
        "<th>Event</th><th>Source</th><th>In the book</th></tr></thead>"
        f'<tbody>{"".join(rows)}</tbody></table></div>'
    )
    return back_page(plan, "Chronology", "the events the book treats, by date", body)


def experiments_page(plan, documents, apparatus, words):
    """The experiments and data sets of experiments.json by name, each with what it
    measured, its result, its source, where its numbers are held and the places using it."""
    used = {}
    for kind, key, sub, entry, anchor, locator in _places(plan, documents):
        if kind == "experiment":
            used.setdefault(key, []).append((entry, anchor, locator, False))
    rows = []
    for item in apparatus.experiments.ordered():
        when = book_apparatus.date_text(item["date"])
        who = "; ".join(html.escape(name) for name in item.get("who", []))
        head = (
            f'<p class="x-head"><span class="x-name">{html.escape(item["name"])}</span> '
            f'<span class="x-kind">{item["kind"]}</span> {when}{"; " + who if who else ""}</p>'
        )
        body = f"<p>{words(item['measured'])}</p>"
        if item.get("result"):
            body += f'<p class="x-result">{words(item["result"])}</p>'
        facts = f"Source: {_cited(item['source'], apparatus)}."
        if item.get("data"):
            facts += f' Its numbers: <code>{html.escape(item["data"])}</code>.'
        where = _locators(used.get(item["id"], []))
        rows.append(
            f'<li class="x-entry" id="x-{item["id"]}">{head}{body}<p class="x-facts">{facts}</p>'
            + (f'<p class="x-where">{where}</p>' if where else "")
            + "</li>"
        )
    body = (
        '<p class="back-lead">Every experiment, observation and data set the book uses, by '
        "name: what it measured, its result as its source gives it, where the repository holds "
        "its numbers, and the sections that use it.</p>"
        f'<ol class="experiments">{"".join(rows)}</ol>'
    )
    return back_page(
        plan, "Index of experiments and data sets", "every experiment and data set used", body
    )


def general_index_page(plan, documents, apparatus):
    """The general index: every term marked {{index:…}} or {{define:…}} and every
    experiment marked, by letter, each with its sections; the section that defines a term
    set apart."""
    entries = {}
    for kind, key, sub, entry, anchor, locator in _places(plan, documents):
        if kind == "chronology":
            continue
        term = apparatus.experiments.entries[key]["name"] if kind == "experiment" else key
        term = apparatus.glossary.find(term) or term
        head = entries.setdefault(
            book_apparatus.fold(term), {"term": term, "places": [], "subs": {}}
        )
        place = (entry, anchor, locator, kind == "define")
        if sub:
            head["subs"].setdefault(book_apparatus.fold(sub), {"term": sub, "places": []})
            head["subs"][book_apparatus.fold(sub)]["places"].append(place)
        else:
            head["places"].append(place)
    letters = {}
    for folded in sorted(entries):
        first = folded[:1].upper()
        letters.setdefault(first if first.isalpha() else "Symbols and numbers", []).append(folded)
    groups = []
    for letter, keys in letters.items():
        items = []
        for folded in keys:
            head = entries[folded]
            term = html.escape(head["term"])
            if apparatus.glossary.find(head["term"]):
                term = f'<a href="glossary.html#g-{slug(head["term"])}">{term}</a>'
            subs = "".join(
                f'<li>{html.escape(head["subs"][key]["term"])}, {_locators(head["subs"][key]["places"])}</li>'
                for key in sorted(head["subs"])
            )
            places = _locators(head["places"])
            items.append(
                f"<li>{term}{', ' + places if places else ''}"
                + (f'<ul class="ix-subs">{subs}</ul>' if subs else "")
                + "</li>"
            )
        groups.append(
            f'<section class="ix-letter"><h2>{letter}</h2><ul class="ix">{"".join(items)}</ul></section>'
        )
    body = (
        '<p class="back-lead">The terms, names and experiments of the book, each with the '
        "sections that treat it; a section number in italics is where a term is defined. A "
        "term of the glossary links to its entry there.</p>" + "".join(groups)
    )
    return back_page(plan, "General index", "the terms and names, with their sections", body)


# --- the whole build -----------------------------------------------------------------------------------


def _resolver(plan, numbers, documents, here):
    """A function that writes one cross-reference, numbered and linked."""
    by_key = {entry.key: entry for entry in plan.entries()}
    parts = {part.numeral: part for part in plan.parts if part.numeral}
    words = {"fig": "Figure {}", "eq": "equation {}", "ex": "Example {}", "prob": "Problem {}"}

    def number(match):
        form, kind, other, label = match.groups()
        if kind == "part":
            if label not in parts:
                raise ValueError(f"{here}: no Part {label} in the plan")
            shown = f"Part {label}" if form == "ref" else label
            return f'<a class="ref" href="index.html#{parts[label].anchor}">{shown}</a>'
        if kind == "ch":
            entry = by_key.get(label)
            if entry is None:
                raise ValueError(f"{here}: no document {label} in the plan")
            shown = entry.name if form == "ref" else entry.mark or entry.name
            if not entry.source:
                return f'<span class="ref planned" title="in preparation">{shown}</span>'
            return f'<a class="ref" href="{entry.page}">{shown}</a>'
        where = other or here
        found = numbers.get(where, {}).get(f"{kind}:{label}")
        if found is None:
            raise ValueError(f"{here}: no {kind}:{label} in {by_key.get(where, where)}")
        page = "" if where == here else by_key[where].page
        if kind == "sec":  # §2 in its own document, Chapter 8, §3 from another (STYLE.md)
            local = found.rpartition(".")[2]
            shown = local if form == "num" else f"§{local}"
            if form == "ref" and where != here:
                shown = f"{by_key[where].name}, {shown}"
        else:
            shown = found if form == "num" else words[kind].format(found)
        return f'<a class="ref" href="{page}#{kind}-{label}">{shown}</a>'

    return number


def lesson_numbers():
    """{tier: {label: number}} for the lessons' figures and equations, numbered as the
    lessons window shows them: Figure 0.3, (0.7)."""
    found = {}
    for path in sorted(NOTES.glob("tier*.md")):
        tier = NOTE_NAME.fullmatch(path.name)
        if tier:
            counter = Document(tier.group(1), {}, drawn=False)
            book_markdown.render(path.read_text(encoding="utf-8"), counter)
            found[tier.group(1)] = dict(sorted(counter.labels.items()))
    return dict(sorted(found.items(), key=lambda item: int(item[0])))


def render_document(entry, rows, apparatus):
    """One written document rendered: (its Document, its body with references unresolved). Each
    document runs in a Python session of its own, so documents render apart, in any order."""
    document = Document(entry.key, rows, page=entry.page, apparatus=apparatus)
    made = book_markdown.render(entry.source.read_text(encoding="utf-8"), document)
    document.finish()
    if not document.title:
        raise ValueError(f"{entry.source.name} has no title: open it with '# Title'")
    return document, made


def document_state(document):
    """A rendered Document's attributes, less its Python session, its assumption rows and the
    apparatus: plain lists, dicts, sets and strings, which pickle under any module name."""
    return {name: value for name, value in vars(document).items() if name not in ("python", "rows", "apparatus")}


def document_from_state(state, rows, apparatus):
    """The Document document_state took apart, with this build's rows and apparatus put back."""
    document = Document.__new__(Document)
    vars(document).update(state, python=None, rows=rows, apparatus=apparatus)
    return document


CACHE = ROOT / ".cache" / "book"
FINGERPRINTED = ("mathematics", "physics", "simulation", "tools", "docs/book/applets", "docs/book/schemas")  # fmt: skip


def _common():
    """A digest of every input all documents share: the Python, the three packages, the tools (the
    figures, the Markdown, this file), the applets and the apparatus (docs/book/*.json less
    numbers.json, which this writes), and the names of the sources (a link to a document is
    made only if its source exists)."""
    import hashlib

    digest = hashlib.sha256(sys.version.encode())
    paths = [path for top in FINGERPRINTED for path in (ROOT / top).rglob("*")
             if path.is_file() and "__pycache__" not in path.parts]  # fmt: skip
    paths += [path for path in BOOK.glob("*.json") if path != NUMBERS]
    for path in sorted(paths):
        digest.update(path.relative_to(ROOT).as_posix().encode())
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    digest.update("\0".join(sorted(path.name for path in SRC.glob("*.md"))).encode())
    return digest.hexdigest()


def fingerprint(entry=None, common=None):
    """The digest of what rendering a document can read: the inputs all documents share
    (_common) and the document's own source, so that a change to one source leaves the other
    documents' cache whole. Without `entry`, the shared inputs alone."""
    import hashlib

    common = common or _common()
    if entry is None:
        return common[:20]
    return hashlib.sha256((common + hashlib.sha256(entry.source.read_bytes()).hexdigest()).encode()).hexdigest()[:20]


def _rendered(plan, rows, apparatus, jobs, cache=False, budget=None, only=None):
    """{key: (Document, body)} for every written document, in `jobs` processes (1: this one).
    The longest documents (by their source's size) are handed out first. With `cache`, a
    document rendered before from the same inputs (fingerprint) is read from .cache/book/, and
    each one rendered is saved there as it finishes, so a build cut short goes on where it
    stopped. With `budget` seconds and `jobs` above 1, the workers are stopped when it runs out
    (SystemExit)."""
    import pickle

    entries = [e for e in plan.written() if only is None or e.key in only]
    done, common = {}, _common() if cache else ""
    stamps = {entry.key: fingerprint(entry, common) for entry in entries} if cache else {}

    def saved(entry):
        return CACHE / f"{stamps[entry.key]}-{entry.key}.pickle"

    def keep(key, state, made):
        done[key] = (document_from_state(state, rows, apparatus), made)
        if cache:
            CACHE.mkdir(parents=True, exist_ok=True)
            saved(next(e for e in entries if e.key == key)).write_bytes(pickle.dumps((state, made)))

    if cache:
        current = {saved(entry) for entry in entries}
        for old in CACHE.glob("*.pickle"):  # documents rendered from other inputs are of no more use
            if old not in current:
                old.unlink()
        for entry in entries:
            if saved(entry).exists():
                state, made = pickle.loads(saved(entry).read_bytes())
                done[entry.key] = (document_from_state(state, rows, apparatus), made)
    left = sorted((e for e in entries if e.key not in done), key=lambda entry: -entry.source.stat().st_size)
    if jobs <= 1 or len(left) <= 1:
        for entry in left:
            document, made = render_document(entry, rows, apparatus)
            keep(entry.key, document_state(document), made)
    else:
        import multiprocessing
        from concurrent.futures import ProcessPoolExecutor, as_completed

        from tools.book import book_worker  # by its name, so that the worker processes find it however this module was loaded

        context = multiprocessing.get_context("spawn")
        pool = ProcessPoolExecutor(jobs, mp_context=context, initializer=book_worker.start)
        futures = {pool.submit(book_worker.render, entry.key): entry.key for entry in left}
        try:
            for future in as_completed(futures, timeout=budget):
                keep(futures[future], *future.result())
        except TimeoutError:
            for process in list(pool._processes.values()):  # the workers stopped with the build
                process.terminate()
            pool.shutdown(wait=True, cancel_futures=True)
            raise SystemExit(
                f"cut short after {budget} s: {len(done)} of {len(entries)} documents rendered"
                + (", saved; run again to go on" if cache else "")
            ) from None
        pool.shutdown(wait=True)
    return {entry.key: done[entry.key] for entry in entries}


def render_all(jobs=None, cache=None, budget=None, only=None):
    """{path: text} for every page of the book, its numbers and the lessons' numbers; the
    documents rendered in `jobs` processes, with the same text as in one, and with `cache`
    read from and saved to .cache/book/ (_rendered). Left unset, `jobs` is BOOK_JOBS (else 1)
    and `cache` is BOOK_CACHE=1, so that tests/test_book.py can be run in parallel and cached.
    With `only` (a set of document keys, "P1", "3", "IA"), those documents' pages alone, their
    references to the others read from numbers.json on disk."""
    import os

    jobs = int(os.environ.get("BOOK_JOBS", "1")) if jobs is None else jobs
    cache = os.environ.get("BOOK_CACHE") == "1" if cache is None else cache
    plan = Plan(PLAN, SRC)
    rows = assumption_rows()
    apparatus = Apparatus()
    documents, bodies = {}, {}
    for key, (document, made) in _rendered(plan, rows, apparatus, jobs, cache, budget, only).items():
        documents[key], bodies[key] = document, made
    numbers = {key: dict(sorted(d.labels.items())) for key, d in documents.items()}
    if only is not None:
        numbers = {**json.loads(NUMBERS.read_text(encoding="utf-8")), **numbers}

    def resolved(text, here):
        return REF.sub(_resolver(plan, numbers, documents, here), text)

    for document in documents.values():
        document.title = resolved(document.title, document.key)
        document.headings = [
            (lv, a, n, resolved(w, document.key)) for lv, a, n, w in document.headings
        ]
        document.figures = [
            (n, lb, i, resolved(c, document.key)) for n, lb, i, c in document.figures
        ]
        document.notes = {n: resolved(words, document.key) for n, words in document.notes.items()}
    front = Document("P", rows)
    opening = resolved(book_markdown.render("\n".join(plan.opening), front), "P")
    intros = {}
    for part in plan.parts:
        intros[part.anchor] = resolved(book_markdown.render("\n".join(part.intro), front), "P")
    built = {}
    for entry in plan.written():
        if entry.key not in documents:
            continue
        document = documents[entry.key]
        body = document.tips(resolved(bodies[entry.key], entry.key))
        built[BOOK / entry.page] = document_page(plan, entry, document, body)
    if only is not None:
        built[NUMBERS] = json.dumps(dict(sorted(numbers.items())), indent=1, ensure_ascii=False) + "\n"
        return built
    built[INDEX] = index_page(plan, documents, opening, intros)
    built[FIGURES] = figures_page(plan, documents)
    built[BIBLIOGRAPHY] = bibliography_page(plan, documents, apparatus)
    back = BackText(rows, apparatus)

    def words(text):
        return resolved(book_markdown.inline(text, back), "P")

    built[GLOSSARY] = glossary_page(plan, documents, apparatus, words)
    built[CHRONOLOGY] = chronology_page(plan, documents, apparatus, words)
    built[EXPERIMENTS] = experiments_page(plan, documents, apparatus, words)
    built[GENERAL_INDEX] = general_index_page(plan, documents, apparatus)
    built[NUMBERS] = json.dumps(numbers, indent=1, ensure_ascii=False) + "\n"
    if BOOK == ROOT / "docs" / "book":
        built[LESSON_NUMBERS] = json.dumps(lesson_numbers(), indent=1, ensure_ascii=False) + "\n"
    for path, text in built.items():
        left = re.search(r"\{\{[a-z/]|[\x01\x02]", text)
        if left:
            raise ValueError(
                f"{path.name}: an unfilled directive {text[left.start():left.start() + 60]!r}"
            )
    return built


# --- the check of leaked dollars and broken equations (owner note 175) ---------------------------

_SKIPPED = re.compile(r"<(script|style|pre|code|svg)\b.*?</\1>", re.S | re.I)
_MATH = re.compile(r"<math\b([^>]*)>(.*?)</math>", re.S)
_LABEL = re.compile(r'aria-label="([^"]*)"')
_TAG = re.compile(r"<[^>]+>")
_CURRENCY = re.compile(r"(?<![\w$])\$(?=\d)")
_TEX = re.compile(
    r"\\(?:frac|dfrac|sqrt|mathrm|mathbf|mathit|mathcal|operatorname|text|left|right|cdot|times|pm|mp|le|ge|"
    r"neq|approx|infty|alpha|beta|gamma|delta|epsilon|theta|lambda|mu|nu|pi|rho|sigma|tau|phi|psi|omega|Delta|"
    r"Gamma|Omega|sum|prod|int|oint|partial|nabla|hat|vec|bar|dot|begin|end|quad|over)\b|\\[()\[\]]|[\^_]\{"
)


def math_faults(page):
    """[(kind, where)] for one rendered page: a `$` left in the text or in an equation (a dollar sign
    written as currency, $5, is allowed), TeX or a raw ^{...} or _{...} left in the text, and an equation whose brackets do
    not balance. Code, scripts, styles and drawings are not read."""
    found = []
    body = _SKIPPED.sub(" ", page)
    for attrs, inner in _MATH.findall(body):
        labelled = _LABEL.search(attrs)
        label = html.unescape(labelled.group(1)) if labelled else ""
        shown = html.unescape(_TAG.sub("", inner))
        if "$" in shown or "\\" in shown:
            found.append(("broken equation", f"{'$' if '$' in shown else 'a backslash'} in {label or shown!r}"))
        if label.count("(") + label.count("[") != label.count(")") + label.count("]") or label.count(
            "{"
        ) != label.count("}"):
            found.append(("broken equation", f"brackets that do not balance in {label!r}"))
    text = html.unescape(_TAG.sub(" ", _MATH.sub(" ", body)))

    def near(i):
        return re.sub(r"\s+", " ", text[max(0, i - 60) : i + 60]).strip()

    found += [("leaked $", near(m.start())) for m in re.finditer(r"\$", text) if not _CURRENCY.match(text, m.start())]
    found += [("TeX or a raw script in the text", near(m.start())) for m in _TEX.finditer(text)]
    return found


def check_math(pages):
    """Raise ValueError naming every leaked `$` and broken equation of `pages` ({path: text})."""
    faults = [(path.name, kind, where) for path, text in pages.items() if path.suffix == ".html"
              for kind, where in math_faults(text)]
    if faults:
        lines = "\n".join(f"  {name}: {kind}: {where}" for name, kind, where in faults)
        raise ValueError(f"{len(faults)} leaked dollars or broken equations:\n{lines}")


def stale_pages(built):
    """Pages in docs/book/ the build no longer makes."""
    return sorted(path for path in BOOK.glob("*.html") if path not in built)


def configure_book_paths(src: Path | None = None, out: Path | None = None) -> None:
    """Optionally retarget the shared book compiler to a companion monograph (e.g. docs/book_qm/)."""
    global BOOK, SRC, PLAN, INDEX, FIGURES, BIBLIOGRAPHY, GLOSSARY, CHRONOLOGY, EXPERIMENTS, GENERAL_INDEX, NUMBERS
    if out is not None:
        BOOK = out.resolve()
    if src is not None:
        SRC = src.resolve()
    elif out is not None:
        SRC = BOOK / "src"
    PLAN = SRC / "book.md"
    INDEX = BOOK / "index.html"
    FIGURES = BOOK / "figures.html"
    BIBLIOGRAPHY = BOOK / "bibliography.html"
    GLOSSARY = BOOK / "glossary.html"
    CHRONOLOGY = BOOK / "chronology.html"
    EXPERIMENTS = BOOK / "experiments.html"
    GENERAL_INDEX = BOOK / "general-index.html"
    NUMBERS = BOOK / "numbers.json"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--src", type=Path, help="optional source directory (default: docs/book/src)")
    parser.add_argument("--out", type=Path, help="optional output directory (default: docs/book)")
    parser.add_argument("--check", action="store_true", help="fail if a page on disk is stale")
    parser.add_argument("--jobs", type=int, help="render the documents in this many processes")
    parser.add_argument(
        "--cache", action="store_true", default=None, help="reuse documents rendered from the same inputs"
    )
    parser.add_argument("--budget", type=float, help="with --jobs, stop the workers after this many seconds")
    parser.add_argument(
        "--math", action="store_true", help="only check the pages on disk for leaked $ and broken equations"
    )
    parser.add_argument("--only", nargs="+", help="build only these documents' pages, by key (P1 3 IA)")
    arguments = parser.parse_args(argv)
    if arguments.src is not None or arguments.out is not None:
        configure_book_paths(arguments.src, arguments.out)
        BOOK.mkdir(parents=True, exist_ok=True)
    if arguments.math:
        try:
            check_math({path: path.read_text(encoding="utf-8") for path in sorted(BOOK.glob("*.html"))})
        except ValueError as fault:
            print(fault)
            return 1
        print("no leaked $ and no broken equation in the pages on disk")
        return 0
    only = set(arguments.only) if arguments.only else None
    built = render_all(arguments.jobs, arguments.cache, arguments.budget, only)
    stale = []
    for out, page in built.items():
        if arguments.check:
            if not out.exists() or out.read_text(encoding="utf-8") != page:
                stale.append(out)
            continue
        out.write_text(page, encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)} ({len(page.encode('utf-8')) // 1024} KB)")
    for old in [] if only else stale_pages(built):
        if arguments.check:
            stale.append(old)
        else:
            old.unlink()
            print(f"removed {old.relative_to(ROOT)}, which the book no longer holds")
    try:
        check_math(built)
        faulty = False
    except ValueError as fault:
        print(fault)
        faulty = True
    if arguments.check:
        for out in stale:
            print(f"{out.relative_to(ROOT)} is stale")
        if not stale:
            print("every page of the book is up to date")
        return 1 if stale or faulty else 0
    return 1 if faulty else 0


if __name__ == "__main__":
    sys.exit(main())
