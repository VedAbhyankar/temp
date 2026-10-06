"""The lessons app: each tier's notes, docs/tier_notes/tier<N>.md, read beside a live scene.

On the left, the contents: every tier's lesson, titled by its notes' first heading, with the
lesson's sections beneath it, and below them the lesson's presets. In the middle, the lesson,
rendered with its tables and formulas at a comfortable width; a link written [text](preset:KEY)
is a button that loads that preset, and the text stays where it is. On the right, the scene,
shown and driven by the sandbox's own window: the view, the run bar, and a drawer with the
Guide, the Body, the graphs, the readings, the events and Compare. Loading, playing, stepping,
resetting and running to the stop behave exactly as in the sandbox.

A lesson's presets are the only scenes offered here; building a scene by hand stays in the
sandbox, python3 -m viz, which Open in the sandbox starts on the scene shown.

python3 -m viz.lessons [--lesson N] [--preset KEY] [--run] [--screenshot PATH]
"""

import argparse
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
    QToolButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from simulation import presets
from viz.__main__ import configure_logging
from viz.app import SandboxWindow
from viz.drawer import Drawer
from viz.gallery import tier_title
from viz.markdown_page import Reader, to_html
from viz.top_bar import TopBar, menu_button
from viz.widgets import sized

ROOT = Path(__file__).resolve().parents[1]
NOTES = ROOT / "docs" / "tier_notes"
TITLE = "Physics engine lessons"
PRESET_SCHEME = "preset"  # a link [text](preset:KEY) loads the preset KEY
_NOTE = re.compile(r"tier(\d+)\.md")
_ENTRY = Qt.ItemDataRole.UserRole  # a contents item's ("lesson", tier) or ("section", anchor)


class Lesson(NamedTuple):
    """A tier's notes read as a lesson: the tier, the notes' first heading as its title, the
    notes' file, and the tier's presets."""

    tier: int
    title: str
    path: Path
    presets: list


def find_lessons():
    """A lesson for each tier's notes, in tier order, each with the presets of its tier in the
    order presets.ALL lists them."""
    found = []
    for path in NOTES.glob("tier*.md"):
        named = _NOTE.fullmatch(path.name)
        if named is not None:
            tier = int(named.group(1))
            offered = [preset for preset in presets.ALL if preset.tier == tier]
            found.append(Lesson(tier, _first_heading(path), path, offered))
    return sorted(found, key=lambda lesson: lesson.tier)


def _first_heading(path):
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            return line.lstrip("#").strip()
    return path.stem


class LessonsWindow(SandboxWindow):
    """The sandbox's window laid out for reading: the contents, the lesson and the scene.

    Every control kept is the sandbox's own, making the same Scene calls; loading a preset is
    the sandbox's load_preset, which here also shows the preset's lesson and marks it. The
    Inspector is in the drawer: each body of a lesson's scene can be changed on its own.
    """

    builds_scenes = False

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
        self.top_bar = TopBar()
        self.sandbox_action = QAction("Open in the sandbox", self)
        self.sandbox_action.setToolTip(
            "Change this scene, its bodies, watches and scheduled changes, in the sandbox"
        )
        self.sandbox_action.triggered.connect(self.open_in_sandbox)
        self.top_bar.add_right(menu_button("Show", self.show_menu, "What the views draw"))
        for item in (self.fit_action, self.sandbox_action):
            self.top_bar.add_right(QToolButton()).setDefaultAction(item)
        self.contents = QTreeWidget()
        self.contents.setHeaderHidden(True)
        self.contents.setIndentation(14)
        self.lesson_presets = QListWidget()
        self.lesson_presets.setWordWrap(True)
        self.lesson_text = Reader()
        self._fill_contents()
        sidebar = QWidget()
        column = QVBoxLayout(sidebar)
        column.setContentsMargins(8, 8, 4, 8)
        column.addWidget(sized(QLabel("Lessons"), bold=True))
        column.addWidget(self.contents, 3)
        column.addWidget(sized(QLabel("Presets in this lesson"), bold=True))
        column.addWidget(self.lesson_presets, 2)
        self.drawer = Drawer()
        for page, title in ((self.explainer, "Guide"), (self.body_page, "Body"),
                            (self.graphs_page, "Graphs"), (self.readings_page, "Readings"),
                            (self.events_page, "Events"), (self.compare_panel, "Compare")):
            self.drawer.addTab(page, title)  # fmt: skip
        self.drawer.folded.connect(self._drawer_folded)
        scene_top = QWidget()
        scene_column = QVBoxLayout(scene_top)
        scene_column.setContentsMargins(0, 0, 0, 0)
        scene_column.setSpacing(0)
        scene_column.addWidget(self.views, 1)
        scene_column.addWidget(self.time_bar)
        self.scene_split = QSplitter(Qt.Orientation.Vertical)
        self.scene_split.addWidget(scene_top)
        self.scene_split.addWidget(self.drawer)
        self.scene_split.setSizes([460, 420])
        self.split = QSplitter(Qt.Orientation.Horizontal)
        for widget in (sidebar, self.lesson_text, self.scene_split):
            self.split.addWidget(widget)
        self.split.setStretchFactor(1, 1)
        self.split.setStretchFactor(2, 1)
        self.split.setSizes([260, 640, 700])
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.top_bar)
        layout.addWidget(self.split, 1)
        self.setCentralWidget(central)
        self.contents.currentItemChanged.connect(self._picked)
        self.lesson_presets.itemClicked.connect(self._preset_picked)
        self.lesson_text.anchorClicked.connect(self.follow_link)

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
                    item.setData(0, _ENTRY, ("section", lesson.tier, anchor))
                    heading.addChild(item)

    def _raise_panel(self, title):
        """The drawer holds the Guide and the Body here."""
        if title in self.drawer.titles():
            self.drawer.set_folded(False)
            self.drawer.setCurrentWidget(self.drawer.page(title))

    def show_gallery(self, shown=True):
        """The lessons offer their own presets: no gallery."""

    def _retitle(self):
        lesson = self.lesson.title if self.lesson else TITLE
        shown = f"{self.preset.name} · {tier_title(self.preset.tier)}" if self.preset else ""
        self.top_bar.set_title(lesson, shown)

    # --- lessons and their presets ----------------------------------------------------

    def open_lesson(self, tier):
        """Show tier `tier`'s lesson, and load its first preset unless the scene shown is
        already one of its own."""
        lesson = next((each for each in self.lessons if each.tier == tier), None)
        if lesson is None:
            self._fail(f"No lesson for Tier {tier}: docs/tier_notes/tier{tier}.md does not exist.")
            return False
        self._show_text(lesson)
        self._mark(lesson, None)
        if lesson.presets and self.preset not in lesson.presets:
            self.load_preset(lesson.presets[0].key)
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
        """A link clicked in the lesson: a preset loads into the scene, a web address opens in
        the web browser, and the lesson stays as it is."""
        if url.scheme() == PRESET_SCHEME:
            self.load_preset(url.path())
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
        self.open_lesson(entry[1])
        if entry[0] == "section":
            self.lesson_text.scrollToAnchor(entry[2])

    def _preset_picked(self, item):
        self.load_preset(item.data(_ENTRY))

    def _show_text(self, lesson):
        if lesson is self.lesson:
            return
        self.lesson = lesson
        self.lesson_text.show_markdown(lesson.path.read_text(encoding="utf-8"))
        self.lesson_text.verticalScrollBar().setValue(0)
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
            if mine and (self.contents.currentItem() is None
                         or self.contents.currentItem().data(0, _ENTRY)[1] != lesson.tier):
                self.contents.blockSignals(True)
                self.contents.setCurrentItem(heading)
                self.contents.blockSignals(False)  # fmt: skip
        for row in range(self.lesson_presets.count()):
            item = self.lesson_presets.item(row)
            if item.data(_ENTRY) == key:
                self.lesson_presets.setCurrentItem(item)
        self._retitle()


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="python3 -m viz.lessons", description="Each tier's notes beside its presets."
    )
    parser.add_argument("--lesson", type=int, help="open tier N's lesson, e.g. 0")
    parser.add_argument("--preset", help="load a preset by key, e.g. BALL_DROP, in its lesson")
    parser.add_argument("--run", action="store_true", help="run the scene to its stop")
    parser.add_argument("--screenshot", help="render the window to this PNG file and exit")
    args, qt_args = parser.parse_known_args(argv)
    lessons = find_lessons()
    if args.lesson is not None and args.lesson not in [lesson.tier for lesson in lessons]:
        parser.error(f"no lesson for tier {args.lesson}")
    if args.preset and args.preset not in [p.key for lesson in lessons for p in lesson.presets]:
        parser.error(f"no lesson offers a preset {args.preset!r}")
    configure_logging()
    app = QApplication([sys.argv[0], *qt_args])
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
