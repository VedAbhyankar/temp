"""The lessons app: each tier's lesson read beside a live scene, with the book a click away.

On the left, the contents: every tier's lesson, titled by its notes' first heading, with the
lesson's sections beneath it, and below them the lesson's presets. In the middle, the lesson:
the tier's notes, docs/notes/tier_notes/tier<N>.md, rendered at a comfortable width. The bar above
it links to the book, docs/book/, a book in its own right: where it is built and QtWebEngine
runs, Book shows it in place of the lesson (viz.book_view), and Open the book in the browser
opens it there. In either, a link to preset:KEY loads that preset, as does a preset's card in
the book, and the text stays where it is. On the right, the scene, shown and driven by the
sandbox's own window: the view, the run bar, and a drawer with the Guide, the Body, the graphs,
the readings, the events, the evidence and Compare.

A lesson's presets are the only scenes offered here; building a scene by hand stays in the
sandbox, python3 -m viz, which Open in the sandbox starts on the scene shown.

python3 -m viz.lessons [--lesson N] [--preset KEY] [--run] [--screenshot PATH]
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import NamedTuple

from PySide6.QtCore import QProcess, Qt
from PySide6.QtGui import QAction, QDesktopServices
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QSplitter,
    QStackedWidget,
    QToolButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from simulation import presets
from simulation.scene import Scene
from viz.views import book_view
from viz.__main__ import configure_logging
from viz.app import SandboxWindow
from viz.chrome.drawer import Drawer
from viz.chrome.latex_text import convert as unicode_math
from viz.chrome.markdown_page import Reader, to_html
from viz.chrome.reading_bar import ReadingBar
from viz.tiers import tier_key, tier_order, tier_title
from viz.chrome.top_bar import TopBar, menu_button
from viz.chrome.widgets import sized

ROOT = Path(__file__).resolve().parents[1]
NOTES = ROOT / "docs" / "notes" / "tier_notes"
BOOK = ROOT / "docs" / "book"
NUMBERS = ROOT / "docs" / "notes" / "tier_notes" / "numbers.json"  # the lessons' figure and equation numbers
TITLE = "Physics engine lessons"
PRESET_SCHEME = book_view.PRESET_SCHEME
_NOTE = re.compile(r"tier(\d+[a-z]?)\.md")
_ENTRY = Qt.ItemDataRole.UserRole  # a contents item's ("lesson", tier) or ("section", tier, …)


class Lesson(NamedTuple):
    """A tier's notes read as a lesson: the tier, the notes' first heading as its title, the
    notes' file, and the tier's presets."""

    tier: object  # 7, or "11a" for a sub-tier
    title: str
    path: Path
    presets: list


def book_page():
    """The book's first page, docs/book/index.html, whether or not it has been built."""
    return BOOK / "index.html"


def find_lessons():
    """A lesson for each tier's notes, in tier order, each with the presets of its tier in the
    order presets.ALL lists them."""
    found = []
    for path in NOTES.glob("tier*.md"):
        named = _NOTE.fullmatch(path.name)
        if named is not None:
            name = named.group(1)
            tier = int(name) if name.isdigit() else name
            offered = [preset for preset in presets.ALL if tier_key(preset.tier) == name]
            found.append(Lesson(tier, _first_heading(path), path, offered))
    return sorted(found, key=lambda lesson: tier_order(lesson.tier))


def _first_heading(path):
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            return line.lstrip("#").strip()
    return path.stem


_FIGURE = re.compile(r"^:::\s*figure\s+([\w-]+)\s*\n(.*?)^:::\s*$", re.M | re.S)
_DIRECTIVE_LINE = re.compile(r"^\{\{(?:svg|applet|code):[^{}]*\}\}\s*$\n?", re.M)
_SESSION = re.compile(r"^\{\{session\}\}\n(.*?)^\{\{/session\}\}\s*$", re.M | re.S)
_EQUATION_LABEL = re.compile(r"\s*\{#eq:([\w-]+)\}\s*$", re.M)
_DISPLAY_LABEL = re.compile(  # a display's number, set inside its formula
    r"\$\$(?P<body>(?:(?!\$\$).)*)\$\$[ \t]*\{#eq:(?P<label>[\w-]+)\}", re.S)
_REFERENCE = re.compile(r"\{\{ref:(fig|eq):(?:(\d+)/)?([\w-]+)\}\}")
_INLINE = re.compile(r"\{\{(?:eval|repr|assumption):([^{}]*)\}\}")


def readable(text, tier):
    """A lesson's notes as Qt's Markdown can show them. A figure keeps its number and
    caption and names the module that draws it (tools/book_figures/tierN.py), an
    equation keeps its number, and a reference gives the number it names, from
    docs/notes/tier_notes/numbers.json, which tools/build_book.py writes. LaTeX in $...$ and $$...$$
    is set as Unicode (viz/chrome/latex_text.py)."""
    numbers = {}
    found = NUMBERS if NUMBERS.exists() else None
    if found:
        numbers = json.loads(found.read_text(encoding="utf-8"))
    own = numbers.get(str(tier), {})

    def figure(match):
        number = own.get(f"fig:{match.group(1)}", "")
        caption = " ".join(_DIRECTIVE_LINE.sub("", match.group(2)).split())
        if "{{applet:" in match.group(2):
            where = (
                f"an applet on the port of the engine's arithmetic, docs/book/applets/tier{tier}.js"
            )
        else:
            where = f"drawn from the engine's numbers by tools/book_figures/tier{tier}.py"
        return f"*Figure {number}* ({where}). {caption}"

    def reference(match):
        kind, other, label = match.groups()
        number = numbers.get(other or str(tier), {}).get(f"{kind}:{label}", label)
        return f"Figure {number}" if kind == "fig" else f"({number})"

    def equation(match):
        number = own.get(f"eq:{match.group(1)}")
        return f"    ({number})" if number else ""

    text = _FIGURE.sub(figure, text)
    text = _SESSION.sub(lambda m: "```\n" + m.group(1) + "```", text)
    text = _DIRECTIVE_LINE.sub("", text)
    text = _DISPLAY_LABEL.sub(
        lambda m: f"$${m.group('body')}\\qquad ({own.get('eq:' + m.group('label'), '')})$$"
        if own.get("eq:" + m.group("label")) else f"$${m.group('body')}$$", text)
    text = _EQUATION_LABEL.sub(equation, text)
    text = _REFERENCE.sub(reference, text)
    return unicode_math(_INLINE.sub(lambda m: f"`{m.group(1)}`", text))


class LessonsWindow(SandboxWindow):
    """The sandbox's window laid out for reading: the contents, the lesson and the scene.

    Every control kept is the sandbox's own, making the same Scene calls; loading a preset is
    the sandbox's load_preset, which here also shows the preset's lesson and marks it. The
    Body is in the drawer: each body of a lesson's scene can be changed on its own.
    """

    builds_scenes = False
    drawer_titles = ("Guide", "Body", "Graphs", "Readings", "Events", "Evidence", "Compare")

    def __init__(self):
        super().__init__()  # builds the layout with _build_layout below
        self.setWindowTitle(TITLE)
        if self.lessons:
            self.open_lesson(self.lessons[0].tier)
        else:
            self._fail(f"No tier notes in {NOTES}.")

    # --- layout -----------------------------------------------------------------------

    def _build_layout(self):
        """The contents and the lesson's presets on the left, the lesson in the middle, the
        scene over its drawer on the right. SandboxWindow's __init__ calls this in place of its
        own."""
        self.lessons = find_lessons()
        self.lesson = None  # the lesson shown
        self.book = None  # the book's view, made when the book is first shown
        self.reads_book = False  # the lesson shown; the book once Book is chosen
        self._build_top_bar()
        sidebar = self._build_sidebar()
        reading = self._build_reading()
        self.drawer = Drawer()
        pages = (self.explainer, self.body_page, self.graphs_page, self.readings_page,
                 self.events_page, self.evidence_panel, self.compare_panel)  # fmt: skip
        for page, title in zip(pages, self.drawer_titles):
            self.drawer.add_page(page, title)
        self.drawer.folded.connect(self._drawer_folded)
        self.drawer.currentChanged.connect(lambda _: self.refresh())
        scene_top = QWidget()
        scene_column = QVBoxLayout(scene_top)
        scene_column.setContentsMargins(0, 0, 0, 0)
        scene_column.setSpacing(0)
        self._fill_scene_column(scene_column)
        self.scene_split = QSplitter(Qt.Orientation.Vertical)
        self.scene_split.addWidget(scene_top)
        self.scene_split.addWidget(self.drawer)
        self.scene_split.setSizes([460, 420])
        self.split = QSplitter(Qt.Orientation.Horizontal)
        for widget in (sidebar, reading, self.scene_split):
            self.split.addWidget(widget)
        self.split.setStretchFactor(1, 1)
        self.split.setStretchFactor(2, 1)
        self.split.setSizes([240, 520, 840])
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.top_bar)
        layout.addWidget(self.split, 1)
        self.setCentralWidget(central)

    def _build_top_bar(self):
        self.top_bar = TopBar()
        self.sandbox_action = QAction("Open in the sandbox", self)
        self.sandbox_action.setToolTip(
            "Change this scene, its bodies, watches and scheduled changes, in the sandbox"
        )
        self.sandbox_action.triggered.connect(self.open_in_sandbox)
        self.top_bar.add_right(menu_button("Show", self.show_menu, "What the views draw"))
        for item in (self.fit_action, self.sandbox_action):
            self.top_bar.add_right(QToolButton()).setDefaultAction(item)

    def _build_sidebar(self):
        """The lessons with their sections, and the presets of the lesson shown."""
        self.contents = QTreeWidget()
        self.contents.setHeaderHidden(True)
        self.contents.setIndentation(14)
        self.lesson_presets = QListWidget()
        self.lesson_presets.setWordWrap(True)
        self.lesson_presets.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._fill_contents()
        sidebar = QWidget()
        column = QVBoxLayout(sidebar)
        column.setContentsMargins(8, 8, 4, 8)
        column.addWidget(sized(QLabel("Lessons"), bold=True))
        column.addWidget(self.contents, 3)
        column.addWidget(sized(QLabel("Presets in this lesson"), bold=True))
        column.addWidget(self.lesson_presets, 2)
        self.contents.currentItemChanged.connect(self._picked)
        self.lesson_presets.itemClicked.connect(self._preset_picked)
        return sidebar

    def _build_reading(self):
        """The lesson: the bar naming what is read and linking to the book, over the lesson
        or the book."""
        self.lesson_text = Reader()
        self.lesson_text.anchorClicked.connect(self.follow_link)
        self.reading = QStackedWidget()
        self.reading.addWidget(self.lesson_text)
        self.reading_bar = ReadingBar()
        self.reading_bar.switched.connect(self.read_book)
        self.reading_bar.browser_button.clicked.connect(self.open_book_in_browser)
        page = QWidget()
        column = QVBoxLayout(page)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(0)
        column.addWidget(self.reading_bar)
        column.addWidget(self.reading, 1)
        return page

    def _fill_contents(self):
        """Each lesson, bold, with its sections beneath it."""
        for lesson in self.lessons:
            heading = QTreeWidgetItem([lesson.title])
            heading.setData(0, _ENTRY, ("lesson", lesson.tier))
            heading.setToolTip(0, f"Read {lesson.path.relative_to(ROOT)}")
            font = heading.font(0)
            font.setBold(True)
            heading.setFont(0, font)
            self.contents.addTopLevelItem(heading)
            _, headings = to_html(lesson.path.read_text(encoding="utf-8"))
            for level, title, anchor in headings:
                if level == 2:
                    item = QTreeWidgetItem([title])
                    item.setData(0, _ENTRY, ("section", lesson.tier, anchor, title))
                    heading.addChild(item)

    def _raise_panel(self, title):
        """The drawer holds the Guide and the Body here."""
        if title in self.drawer.titles():
            self.drawer.set_folded(False)
            self.drawer.setCurrentWidget(self.drawer.page(title))

    def show_laws(self):
        """The laws are read in the sandbox's Environment, which this window leaves out."""
        self._say("The laws are read in the sandbox's Environment: press Open in the sandbox.")

    def show_gallery(self, shown=True):
        """The lessons offer their own presets: no gallery."""

    def _retitle(self):
        lesson = self.lesson.title if self.lesson else TITLE
        shown = f"{self.preset.name} · {tier_title(self.preset.tier)}" if self.preset else ""
        self.top_bar.set_title(lesson, shown)

    # --- the lesson or the book ------------------------------------------------------

    def shows_book(self):
        """Whether the book is shown in place of the lesson."""
        return self.book is not None and self.reading.currentWidget() is self.book

    def read_book(self, on):
        """Show the book (on), where it is built and can be shown, or the lesson."""
        self.reads_book = bool(on)
        if self.lesson is not None:
            self._show_reading(self.lesson)

    def _show_reading(self, lesson):
        """The book when it is asked for, built and can be shown; the lesson else."""
        built = book_page().exists()
        can_show = built and book_view.available()
        if can_show and self.reads_book:
            if self.book is None:
                self.book = book_view.make_view()
                self.book.preset_asked.connect(self.load_preset)
                self.reading.addWidget(self.book)
                self.book.show_page(book_page())
            self.reading.setCurrentWidget(self.book)
        else:
            self.reading.setCurrentWidget(self.lesson_text)
        self.reading_bar.show_lesson(lesson, built, can_show, self.shows_book())

    def open_book_in_browser(self):
        """Open the book in the system's browser."""
        if not book_page().exists():
            self._fail("The book is not built yet: python tools/build_book.py writes docs/book/.")
            return False
        book_view.open_in_browser(book_page())
        self._say(f"Opened {book_page().relative_to(ROOT)} in the browser.")
        return True

    # --- lessons and their presets ----------------------------------------------------

    def open_lesson(self, tier):
        """Show tier `tier`'s lesson, and load its first preset unless the scene shown is
        already one of its own."""
        lesson = next(
            (each for each in self.lessons if tier_key(each.tier) == tier_key(tier)), None
        )
        if lesson is None:
            self._fail(f"No lesson for Tier {tier}: docs/notes/tier_notes/tier{tier}.md does not exist.")
            return False
        self._show_text(lesson)
        self._mark(lesson, None)
        if lesson.presets and self.preset not in lesson.presets:
            self.load_preset(lesson.presets[0].key)
        elif not lesson.presets:  # no other lesson's scene left beside this one
            self._show_scene(Scene(), None)
            self.explainer.clear()
            self.refresh()
            self._retitle()
            self._say(f"Tier {lesson.tier} has no presets in the scene yet; "
                      "its lesson reads on its own.")
        return True

    def load_preset(self, key):
        """Load a lesson's preset as the sandbox does, show its lesson beside it and mark it.
        A preset no lesson offers is refused."""
        lesson = next((each for each in self.lessons if key in [p.key for p in each.presets]), None)
        if lesson is None:
            self._fail(f"No lesson offers a preset {key!r}.")
            return False
        self._show_text(lesson)
        super().load_preset(key)
        self._mark(lesson, key)
        self.setWindowTitle(f"{TITLE}: {self.preset.name}")
        return True

    def follow_link(self, url):
        """A link clicked in the notes: a preset loads into the scene, a web address opens in
        the web browser, and the lesson stays as it is."""
        if url.scheme() == PRESET_SCHEME:
            try:
                self.load_preset(url.path())
            except ValueError as refusal:  # a preset that shows a refusal: say it, with its assumption, and keep the scene
                self._fail(f"{url.path()} refused: {refusal}", refusal)
        elif url.scheme() in ("http", "https"):
            QDesktopServices.openUrl(url)
        else:
            self._fail(f"Not a link the lessons follow: {url.toString()}")

    def open_in_sandbox(self):
        """Start the sandbox, python3 -m viz, on the preset shown, as a process of its own."""
        arguments = ["-m", "viz"] + (["--preset", self.preset.key] if self.preset else [])
        started, _ = QProcess.startDetached(sys.executable, arguments, str(ROOT))
        shown = f" on {self.preset.name}" if self.preset else ""
        if started:
            self._say(f"Opened the sandbox{shown}.")
        else:
            self._fail("The sandbox could not be started.")
        return started

    def _picked(self, item, _previous):
        if item is None:
            return
        entry = item.data(0, _ENTRY)
        if self.reads_book:  # a lesson or a section picked: the lesson is shown
            self.reading_bar.switch.set_current(False)
            self.read_book(False)
        self.open_lesson(entry[1])
        if entry[0] == "section":
            self.lesson_text.scrollToAnchor(entry[2])

    def _preset_picked(self, item):
        self.load_preset(item.data(_ENTRY))

    def _show_text(self, lesson):
        if lesson is self.lesson:
            return
        self.lesson = lesson
        self.lesson_text.show_markdown(
            readable(lesson.path.read_text(encoding="utf-8"), lesson.tier)
        )
        self.lesson_text.verticalScrollBar().setValue(0)
        self._show_reading(lesson)
        self.lesson_presets.clear()
        for preset in lesson.presets:
            item = QListWidgetItem(preset.name)
            item.setData(_ENTRY, preset.key)
            item.setToolTip(f"{preset.description}\nClick to load it.")
            self.lesson_presets.addItem(item)

    def _mark(self, lesson, key):
        """Make the lesson current in the contents, and the preset `key` in its list, without
        acting on either."""
        for i in range(self.contents.topLevelItemCount()):
            heading = self.contents.topLevelItem(i)
            mine = heading.data(0, _ENTRY) == ("lesson", lesson.tier)
            heading.setExpanded(mine)
            current = self.contents.currentItem()
            if mine and (current is None or current.data(0, _ENTRY)[1] != lesson.tier):
                self.contents.blockSignals(True)
                self.contents.setCurrentItem(heading)
                self.contents.blockSignals(False)
        for row in range(self.lesson_presets.count()):
            item = self.lesson_presets.item(row)
            if item.data(_ENTRY) == key:
                self.lesson_presets.setCurrentItem(item)
        self._retitle()


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="python3 -m viz.lessons", description="Each tier's lesson beside its presets."
    )
    parser.add_argument("--lesson", help="open tier N's lesson, e.g. 0 or 11a")
    parser.add_argument("--preset", help="load a preset by key, e.g. BALL_DROP, in its lesson")
    parser.add_argument("--run", action="store_true", help="run the scene to its stop")
    parser.add_argument("--screenshot", help="render the window to this PNG file and exit")
    args, qt_args = parser.parse_known_args(argv)
    lessons = find_lessons()
    if args.lesson is not None and tier_key(args.lesson) not in [
        tier_key(lesson.tier) for lesson in lessons
    ]:
        parser.error(f"no lesson for tier {args.lesson}")
    if args.preset and args.preset not in [p.key for lesson in lessons for p in lesson.presets]:
        parser.error(f"no lesson offers a preset {args.preset!r}")
    configure_logging()
    if book_view.available():
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
        book_view.register_scheme()  # before the application, as QtWebEngine asks
    app = QApplication([sys.argv[0], *qt_args])
    if not args.screenshot:  # a click never waits on a run
        LessonsWindow.previews_in_background()
    window = LessonsWindow()
    window.resize(1600, 980)
    if args.lesson is not None:
        window.open_lesson(args.lesson)
    if args.preset:
        window.load_preset(args.preset)
    if args.run:
        window.run_to_stop()
    window.show()
    if args.screenshot:
        app.processEvents()
        window.grab().save(args.screenshot)
        return 0
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
