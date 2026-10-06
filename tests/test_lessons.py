"""The lessons app: each tier's notes read beside a live scene.

Every preset a lesson links to, written [name](preset:KEY), exists and builds,
and every preset is linked from its own tier's lesson, so the notes and the
presets stay one tutorial. The window opens with a lesson for each tier's
notes, titled by the notes' first heading, with the tier's presets beneath it.
Clicking a preset's link in the lesson loads that very scene beside it and
leaves the lesson as it was; picking a preset in the contents loads it too. A
scene loaded from a lesson runs to its stop with its events validated and its
explainer following the clock, as in the sandbox. Only a lesson's presets are
offered; building a scene by hand is the sandbox's, which the window starts on
the scene shown. The command line renders a screenshot.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os
import re
import subprocess
import sys

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtCore import Qt, QUrl  # noqa: E402
from PySide6.QtGui import QTextCursor  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from registry_checks import ROOT  # noqa: E402
from simulation import presets, readings  # noqa: E402

PRESET_LINK = re.compile(r"\]\(preset:([^)\s]*)\)")


def tier_of(note):
    number, letter = re.fullmatch(r"tier(\d+)([a-z]?)\.md", note.name).groups()
    return f"{number}{letter}" if letter else int(number)


def tier_order(note):
    tier = str(tier_of(note))
    digits = tier.rstrip("abcdefghijklmnopqrstuvwxyz")
    return int(digits), tier[len(digits) :]


NOTES = sorted((ROOT / "docs" / "tier_notes").glob("tier*.md"), key=tier_order)


def links_in(note):
    return PRESET_LINK.findall(note.read_text(encoding="utf-8"))


LINKED = sorted({key for note in NOTES for key in links_in(note)})


def first_heading(note):
    lines = note.read_text(encoding="utf-8").splitlines()
    return next(line for line in lines if line.startswith("#")).lstrip("#").strip()


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def window(app):
    from viz.lessons import LessonsWindow

    lessons = LessonsWindow()
    lessons.resize(1600, 980)
    lessons.show()
    app.processEvents()
    yield lessons
    lessons.pause()
    lessons.close()


def click_link(browser, key):
    """Click the link to preset:KEY where the lesson's text draws it, scrolled
    into view; the lesson's scroll position at the click."""
    document = browser.document()
    block = document.begin()
    while block.isValid():
        fragments = block.begin()
        while not fragments.atEnd():
            fragment = fragments.fragment()
            if fragment.charFormat().anchorHref() == f"preset:{key}":
                cursor = QTextCursor(document)
                cursor.setPosition(fragment.position() + fragment.length() // 2)
                browser.setTextCursor(cursor)
                browser.ensureCursorVisible()
                place = browser.cursorRect(cursor).center()
                scrolled = browser.verticalScrollBar().value()
                QTest.mouseClick(browser.viewport(), Qt.MouseButton.LeftButton, pos=place)
                return scrolled
            fragments += 1
        block = block.next()
    raise AssertionError(f"the lesson draws no link to preset:{key}")


def contents_item(window, name):
    tree = window.contents
    for i in range(tree.topLevelItemCount()):
        heading = tree.topLevelItem(i)
        for item in [heading] + [heading.child(k) for k in range(heading.childCount())]:
            if item.text(0) == name:
                return item
    raise AssertionError(f"no {name!r} in the contents")


def click_item(tree, item):
    tree.scrollToItem(item)
    place = tree.visualItemRect(item).center()
    QTest.mouseClick(tree.viewport(), Qt.MouseButton.LeftButton, pos=place)


def shows_the_presets_scene(window, preset):
    """The scene shown is the preset's, as presets.load builds it, at its start."""
    built = presets.load(preset)
    return (
        window.preset is preset
        and readings.snapshot(window.scene) == readings.snapshot(built)
        and [row["label"] for row in readings.watch_rows(window.scene)]
        == [row["label"] for row in readings.watch_rows(built)]
    )


@pytest.mark.parametrize("key", LINKED)
def test_every_preset_a_lesson_links_to_exists_and_builds(key):
    scene = presets.load(presets.find_preset(key))
    assert (scene.objects() or scene.systems()) and scene.stop is not None


def test_every_preset_is_linked_from_its_own_tiers_lesson():
    assert NOTES and LINKED
    linked = {tier_of(note): set(links_in(note)) for note in NOTES}
    assert [p.key for p in presets.ALL if p.key not in linked.get(p.tier, set())] == []


def test_the_window_opens_with_a_lesson_for_each_tier_note_its_presets_beneath(window):
    tree = window.contents
    assert tree.topLevelItemCount() == len(NOTES)
    for index, note in enumerate(NOTES):
        heading = tree.topLevelItem(index)
        assert heading.text(0) == first_heading(note)
        beneath = [heading.child(k).text(0) for k in range(heading.childCount())]
        assert beneath == [p.name for p in presets.ALL if p.tier == tier_of(note)]

    first = [p for p in presets.ALL if p.tier == tier_of(NOTES[0])][0]
    assert window.lesson_text.toPlainText().startswith(first_heading(NOTES[0]))
    assert shows_the_presets_scene(window, first)
    assert tree.currentItem().text(0) == first.name


@pytest.mark.parametrize("key", LINKED)
def test_clicking_a_preset_link_loads_that_very_scene_beside_the_lesson(window, key):
    preset = presets.find_preset(key)
    window.open_lesson(preset.tier)  # the lesson whose notes link it
    lesson = window.lesson_text.toPlainText()
    before = window.scene

    scrolled = click_link(window.lesson_text, key)

    assert window.scene is not before and shows_the_presets_scene(window, preset)
    assert window.contents.currentItem().text(0) == preset.name
    assert window.explainer.browser.toPlainText().startswith(preset.name)
    assert window.lesson_text.source().isEmpty()  # the browser did not navigate
    assert window.lesson_text.toPlainText() == lesson
    assert window.lesson_text.verticalScrollBar().value() == scrolled > 0


def test_a_linked_scene_runs_to_its_stop_its_events_validated_its_explainer_following(window):
    click_link(window.lesson_text, "THROWN_UP")
    assert window.explainer.marked_text() == ""

    window.time_bar.run_button.click()

    assert window.scene.stopped
    rows = window.events_panel.rows()
    assert len(rows) == len(readings.event_rows(window.scene)) == 2
    assert all(row[5] == "validated" for row in rows)
    assert all(row[6] == "yes" for row in window.readings_panel.rows())
    assert window.explainer.marked_text().startswith("t = 3.001.")
    window.time_bar.reset_button.click()
    assert window.explainer.marked_text() == ""


def test_picking_a_preset_in_the_contents_loads_it_and_its_lesson_keeps_it(window):
    chase = presets.find_preset("CHASE")
    click_item(window.contents, contents_item(window, chase.name))
    assert shows_the_presets_scene(window, chase)

    click_item(window.contents, window.contents.topLevelItem(0))  # the lesson itself
    assert window.preset is chase  # the scene shown is already one of the lesson's own


def test_only_a_lessons_presets_are_offered(window):
    assert set(window.docks) == {
        "Contents", "Lesson", "Explainer", "Inspector", "Events", "Compare", "Readings",
    }  # fmt: skip
    before = window.scene

    assert window.load_preset("NO_SUCH_PRESET") is False
    assert window.scene is before and "NO_SUCH_PRESET" in window.last_error
    window.follow_link(QUrl("file:///etc/hosts"))
    assert window.scene is before and window.lesson_text.source().isEmpty()


def test_open_in_the_sandbox_starts_the_sandbox_on_the_scene_shown(window, monkeypatch):
    import viz.lessons

    started = []

    class Process:
        @staticmethod
        def startDetached(program, arguments, directory):
            started.append((program, arguments, directory))
            return True, 1

    monkeypatch.setattr(viz.lessons, "QProcess", Process)
    click_link(window.lesson_text, "ROCKET")
    window.sandbox_action.trigger()
    assert started == [(sys.executable, ["-m", "viz", "--preset", "ROCKET"], str(ROOT))]


def test_the_command_line_renders_a_screenshot(tmp_path):
    shot = tmp_path / "lessons.png"
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
    done = subprocess.run(
        [sys.executable, "-m", "viz.lessons", "--lesson", "0", "--preset", "CHASE", "--run",
         "--screenshot", str(shot)],
        cwd=ROOT, env=env, capture_output=True, text=True, timeout=120,
    )  # fmt: skip
    assert done.returncode == 0, done.stderr
    assert shot.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_each_body_of_a_lessons_scene_is_changed_on_its_own_in_the_inspector(window):
    # The Inspector is docked beside the Explainer: setting one body's acceleration
    # leaves every other body's as it was, on a line and in a plane.
    for key in ("CHASE", "SAME_UPWARD_SPEED"):
        window.load_preset(key)
        first, second = window.scene.objects()
        others = readings.snapshot(window.scene)["objects"][1]["a"]
        if window.scene.axes == 1:
            window.apply_field(first.id, "acceleration", "5")
        else:
            window.apply_component(first.id, "acceleration", 0, "3")
        bodies = readings.snapshot(window.scene)["objects"]
        assert bodies[1]["a"] == others
        changed = bodies[0]["a"]
        value = changed["value"] if "value" in changed else changed["components"][0]["value"]
        assert value == (5.0 if window.scene.axes == 1 else 3.0)
