"""The lessons app: each tier's notes, docs/tier_notes/tier<N>.md, read beside a
live scene. On the left, the contents: every tier's lesson, titled by its
notes' first heading, with the tier's presets beneath it. In the middle, the
lesson's text, in which a link written [text](preset:KEY) loads that preset
into the scene; the text stays where it is. On the right, the scene, shown
and driven by the sandbox's own window: the track, the graphs, the time bar,
the Explainer, Events, Compare and Readings, so loading, playing, stepping,
resetting and running to the stop behave exactly as they do in the sandbox.

A lesson's presets are the only scenes offered here. Building a scene by
hand, its bodies, watches and scheduled changes, stays in the sandbox,
python3 -m viz; Open in the sandbox starts it on the scene shown.

python3 -m viz.lessons [--lesson N] [--preset KEY] [--run] [--screenshot PATH]
opens at tier N's lesson (the first by default) and its first preset, or at a
preset in its tier's lesson; --run runs the scene to its stop; --screenshot
renders the window to a PNG file and exits, which works offscreen
(QT_QPA_PLATFORM=offscreen).
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import NamedTuple

from PySide6.QtCore import QProcess, Qt
from PySide6.QtGui import QAction, QDesktopServices
from PySide6.QtWidgets import QApplication, QTextBrowser, QTreeWidget, QTreeWidgetItem

from simulation import presets
from viz.__main__ import configure_logging
from viz.app import SandboxWindow

ROOT = Path(__file__).resolve().parents[1]
NOTES = ROOT / "docs" / "tier_notes"
NUMBERS = ROOT / "docs" / "tier_notes" / "numbers.json"  # the lessons' figure and equation numbers
TITLE = "Physics engine lessons"
PRESET_SCHEME = "preset"  # a link [text](preset:KEY) loads the preset KEY
_NOTE = re.compile(r"tier(\d+)([a-z]?)\.md")  # a sub-tier is tier11c.md
_ENTRY = Qt.ItemDataRole.UserRole  # a contents item's ("lesson", tier) or ("preset", key)


class Lesson(NamedTuple):
    """A tier's notes read as a lesson: the tier, the notes' first heading as
    its title, the notes' file, and the tier's presets."""

    tier: int
    title: str
    path: Path
    presets: list


def find_lessons():
    """A lesson for each tier's notes, docs/tier_notes/tier<N>.md, in tier
    order, each with the presets of its tier in the order presets.ALL lists
    them."""
    found = []
    for path in NOTES.glob("tier*.md"):
        named = _NOTE.fullmatch(path.name)
        if named is not None:
            tier = tier_of_name(named.group(1), named.group(2))
            offered = [preset for preset in presets.ALL if preset.tier == tier]
            found.append(Lesson(tier, _first_heading(path), path, offered))
    return sorted(found, key=lambda lesson: tier_order(lesson.tier))


def tier_of_name(number, letter=""):
    """A tier as the presets name it: 7 for Tier 7, "11c" for the sub-tier 11c."""
    return f"{number}{letter}" if letter else int(number)


def tier_order(tier):
    """A tier's place in the order of the lessons: 11c after 11 and before 12."""
    text = str(tier)
    digits = text.rstrip("abcdefghijklmnopqrstuvwxyz")
    return int(digits), text[len(digits) :]


def _first_heading(path):
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            return line.lstrip("#").strip()
    return path.stem


_FIGURE = re.compile(r"^:::\s*figure\s+([\w-]+)\s*\n(.*?)^:::\s*$", re.M | re.S)
_DIRECTIVE_LINE = re.compile(r"^\{\{(?:svg|applet|code):[^{}]*\}\}\s*$\n?", re.M)
_SESSION = re.compile(r"^\{\{session\}\}\n(.*?)^\{\{/session\}\}\s*$", re.M | re.S)
_EQUATION_LABEL = re.compile(r"\s*\{#eq:([\w-]+)\}\s*$", re.M)
_REFERENCE = re.compile(r"\{\{ref:(fig|eq):(?:(\d+)/)?([\w-]+)\}\}")
_INLINE = re.compile(r"\{\{(?:eval|repr|assumption):([^{}]*)\}\}")


def readable(text, tier):
    """A lesson's notes as Qt's Markdown can show them. A figure keeps its number and
    caption and names the module that draws it (tools/book_figures/tierN.py), an
    equation keeps its number, and a reference gives the number it names, from
    docs/tier_notes/numbers.json, which tools/build_book.py writes."""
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
    text = _EQUATION_LABEL.sub(equation, text)
    text = _REFERENCE.sub(reference, text)
    return _INLINE.sub(lambda m: f"`{m.group(1)}`", text)


class LessonsWindow(SandboxWindow):
    """The sandbox's window with the lessons docked in place of the panels that
    build a scene by hand: Objects, Watches, Presets and Assumptions are made by
    SandboxWindow but never docked, so never shown. The Inspector is docked,
    beside the Explainer: each body of a lesson's scene can be changed on its
    own, its position, velocity, acceleration, mass or forces, as in the
    sandbox. Every control
    kept is the sandbox's own, making the same Scene calls; loading a preset is
    the sandbox's load_preset, which here also shows the preset's lesson and
    marks its place in the contents. A preset of two or three axes is drawn
    in the plane or the solid view, as in the sandbox; File offers no new
    scene, which is the sandbox's to build."""

    builds_scenes = False

    def __init__(self):
        super().__init__()  # builds the docks with _build_docks below
        self._fill_contents()
        self.contents.currentItemChanged.connect(self._picked)
        self.lesson_text.anchorClicked.connect(self.follow_link)
        self.sandbox_action = QAction("Open in the sandbox", self)
        self.sandbox_action.setToolTip(
            "Change this scene, its bodies, watches and scheduled changes, in the sandbox"
        )
        self.sandbox_action.triggered.connect(self.open_in_sandbox)
        self.time_toolbar.addAction(self.sandbox_action)
        self.setWindowTitle(TITLE)
        if self.lessons:
            self.open_lesson(self.lessons[0].tier)
        else:
            self._fail(f"No tier notes in {NOTES}.")

    # --- layout -----------------------------------------------------------------------

    def _build_docks(self):
        """The contents and the lesson on the left, the Explainer over Events and
        Compare on the right, the Readings below the scene. SandboxWindow's
        __init__ calls this in place of its own."""
        self.lessons = find_lessons()
        self.lesson = None  # the lesson shown
        self.contents = QTreeWidget()
        self.contents.setHeaderHidden(True)
        self.contents.setIndentation(14)
        self.lesson_text = QTextBrowser()
        self.lesson_text.setOpenLinks(
            False
        )  # a link is followed here; the browser navigates nowhere
        self.lesson_text.document().setDocumentMargin(10)
        left, right, bottom = (
            Qt.DockWidgetArea.LeftDockWidgetArea,
            Qt.DockWidgetArea.RightDockWidgetArea,
            Qt.DockWidgetArea.BottomDockWidgetArea,
        )
        self.setCorner(Qt.Corner.TopLeftCorner, left)
        self.setCorner(Qt.Corner.BottomLeftCorner, left)
        for title, widget, area in (
            ("Contents", self.contents, left),
            ("Lesson", self.lesson_text, left),
            ("Explainer", self.explainer, right),
            ("Inspector", self.inspector, right),
            ("Events", self.events_panel, right),
            ("Compare", self.compare_panel, right),
            ("Readings", self.readings_tabs, bottom),
        ):
            self._add_dock(title, widget, area)
        self.splitDockWidget(
            self.docks["Contents"], self.docks["Lesson"], Qt.Orientation.Horizontal
        )
        self.tabifyDockWidget(self.docks["Explainer"], self.docks["Inspector"])
        self.docks["Explainer"].raise_()
        self.tabifyDockWidget(self.docks["Events"], self.docks["Compare"])
        self.docks["Events"].raise_()
        self.resizeDocks(
            [self.docks["Contents"], self.docks["Lesson"], self.docks["Explainer"]],
            [270, 430, 380],
            Qt.Orientation.Horizontal,
        )
        self.resizeDocks(
            [self.docks["Explainer"], self.docks["Events"]], [520, 260], Qt.Orientation.Vertical
        )
        self.resizeDocks([self.docks["Readings"]], [150], Qt.Orientation.Vertical)

    def _fill_contents(self):
        for lesson in self.lessons:
            heading = QTreeWidgetItem([lesson.title])
            heading.setData(0, _ENTRY, ("lesson", lesson.tier))
            heading.setToolTip(0, f"Read {lesson.path.relative_to(ROOT)}")
            font = heading.font(0)
            font.setBold(True)
            heading.setFont(0, font)
            self.contents.addTopLevelItem(heading)
            for preset in lesson.presets:
                item = QTreeWidgetItem([preset.name])
                item.setData(0, _ENTRY, ("preset", preset.key))
                item.setToolTip(0, preset.description)
                heading.addChild(item)
            heading.setExpanded(True)

    # --- lessons and their presets ----------------------------------------------------

    def open_lesson(self, tier):
        """Show tier `tier`'s lesson, and load its first preset unless the scene
        shown is already one of its own."""
        lesson = next((each for each in self.lessons if each.tier == tier), None)
        if lesson is None:
            self._fail(f"No lesson for Tier {tier}: docs/tier_notes/tier{tier}.md does not exist.")
            return False
        self._show_text(lesson)
        self._mark(("lesson", tier))
        if lesson.presets and self.preset not in lesson.presets:
            self.load_preset(lesson.presets[0].key)
        return True

    def load_preset(self, key):
        """Load a lesson's preset as the sandbox does, show its lesson beside it
        and mark it in the contents. A preset no lesson offers is refused."""
        lesson = next((each for each in self.lessons if key in [p.key for p in each.presets]), None)
        if lesson is None:
            self._fail(f"No lesson offers a preset {key!r}.")
            return False
        super().load_preset(key)
        self._show_text(lesson)
        self._mark(("preset", key))
        self.setWindowTitle(f"{TITLE}: {self.preset.name}")
        return True

    def follow_link(self, url):
        """A link clicked in the lesson: a preset loads into the scene, a web
        address opens in the web browser, and the lesson stays as it is."""
        if url.scheme() == PRESET_SCHEME:
            self.load_preset(url.path())
        elif url.scheme() in ("http", "https"):
            QDesktopServices.openUrl(url)
        else:
            self._fail(f"Not a link the lessons follow: {url.toString()}")

    def open_in_sandbox(self):
        """Start the sandbox, python3 -m viz, on the preset shown, as a process
        of its own."""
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
        kind, value = item.data(0, _ENTRY)
        if kind == "lesson":
            self.open_lesson(value)
        else:
            self.load_preset(value)

    def _show_text(self, lesson):
        if lesson is self.lesson:
            return
        self.lesson = lesson
        self.lesson_text.setMarkdown(readable(lesson.path.read_text(encoding="utf-8"), lesson.tier))
        self.lesson_text.verticalScrollBar().setValue(0)

    def _mark(self, entry):
        """Make the contents item for `entry` current, without acting on it."""
        for i in range(self.contents.topLevelItemCount()):
            heading = self.contents.topLevelItem(i)
            for item in [heading] + [heading.child(k) for k in range(heading.childCount())]:
                if item.data(0, _ENTRY) == entry:
                    self.contents.blockSignals(True)
                    self.contents.setCurrentItem(item)
                    self.contents.blockSignals(False)
                    return


def _tier_argument(text):
    named = re.fullmatch(r"(\d+)([a-z]?)", text)
    if named is None:
        raise argparse.ArgumentTypeError(f"a tier is a number, with a sub-tier's letter: {text!r}")
    return tier_of_name(named.group(1), named.group(2))


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="python3 -m viz.lessons", description="Each tier's notes beside its presets."
    )
    parser.add_argument("--lesson", type=_tier_argument, help="open tier N's lesson, e.g. 0 or 11c")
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
