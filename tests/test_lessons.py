"""The lessons app: each tier's lesson read beside a live scene.

Every preset a lesson links to, written [name](preset:KEY), exists and builds,
and every preset is linked from its own tier's lesson, so the notes and the
presets stay one tutorial. The window opens with a lesson for each tier's
notes, titled by the notes' first heading, with the notes' sections beneath it
and the tier's presets in a list of their own. Clicking a preset's link in the
lesson loads that very scene beside it and leaves the lesson as it was; picking
a preset in the lesson's list loads it too, and picking a section scrolls the
lesson to it. A scene loaded from a lesson runs to its stop with its events
validated and its explainer following the clock, as in the sandbox. Only a
lesson's presets are offered; building a scene by hand is the sandbox's, which
the window starts on the scene shown. The command line renders a screenshot.

The lesson is the tier's notes; the book is a book of its own, one click away.
Where it is built, Book shows it in place of the lesson, by QtWebEngine, and a
link in it to preset:KEY, a link to a preset's card or the card itself loads
that scene; picking a lesson shows the lesson again, and the book opens in the
system's browser. Where it is not built, the window reports the book as not built. Every other test's
window is given an empty book.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import functools
import os
import re
import subprocess
import sys
import time

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
if hasattr(os, "geteuid") and os.geteuid() == 0:  # Chromium refuses root with its sandbox on
    os.environ.setdefault("QTWEBENGINE_DISABLE_SANDBOX", "1")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtCore import Qt, QUrl  # noqa: E402
from PySide6.QtGui import QTextCursor  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from registry_checks import ROOT  # noqa: E402
from simulation import presets  # noqa: E402
from simulation.observables import readings
from viz.chrome import markdown_page  # noqa: E402
from viz.tiers import tier_order  # noqa: E402

PRESET_LINK = re.compile(r"\]\(preset:([^)\s]*)\)")


def tier_of(note):
    name = re.fullmatch(r"tier(\d+[a-z]?)\.md", note.name).group(1)
    return int(name) if name.isdigit() else name  # a sub-tier, 13b, by its name


NOTES = sorted(
    [
        p
        for p in (ROOT / "docs" / "notes" / "tier_notes").glob("tier*.md")
        if re.fullmatch(r"tier(\d+[a-z]?)\.md", p.name)
    ],
    key=lambda note: tier_order(tier_of(note)),
)


@functools.cache
def text_of(note):
    """A note's text, read once for every test."""
    return note.read_text(encoding="utf-8")


def links_in(note):
    return PRESET_LINK.findall(text_of(note))


# Presets whose lesson is a refusal: the call is refused, naming the assumption that refuses it.
REFUSED_BY_DESIGN = {
    "TAYLOR_GREEN_COURANT_TWO": "A13a.1.1",
    "DYE_IN_A_STREAM_COURANT_TWO": "A13a.1.1",
    "CHANNEL_POISEUILLE_STEP_PAST_BOUND": "A13a.3.4",
}
# Presets whose Scene holds no stop: a Newtonian twin or a ray beside an evidence computed apart (the engine's run of
# the Schwarzschild orbit), shown to the run's limit (language E604 names the same gap).
RUN_TO_THE_LIMIT = ("BLACK_HOLE_ORBITS", "MERCURY_PERIHELION", "SHAPIRO_DELAY_CASSINI", "SUN_BENDS_LIGHT")


def holds_something(built, preset):
    """The scene a preset builds holds something to show: bodies, systems, strings, gases, prescribed paths (the
    kinematic and the expanding scenes), or, where the scene is a clock alone, the evidence the preset carries (the
    lattice presets of Tier 17c, whose figures come from their recorded runs)."""
    return bool(
        built.objects()
        or built.systems()
        or built.lagrangian_systems()
        or built.gases()
        or built.strings()
        or built.prescribed_paths()
        or preset.evidence is not None
    )
# by lesson, so that consecutive clicks keep the lesson shown and the window does not
# render its text again
LINKED = list(dict.fromkeys(key for note in NOTES for key in sorted(set(links_in(note)))))


def first_heading(note):
    lines = text_of(note).splitlines()
    return next(line for line in lines if line.startswith("#")).lstrip("#").strip()


def sections(note):
    """The notes' second-level headings, as written."""
    lines = text_of(note).splitlines()
    return [line[3:].strip() for line in lines if line.startswith("## ")]


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


def open_window(app):
    import viz.lessons

    lessons = viz.lessons.LessonsWindow()
    lessons.resize(1600, 980)
    lessons.show()
    app.processEvents()
    return lessons


def close_window(lessons):
    lessons.pause()
    lessons.close()


class SharedWindow:
    """The one lessons window the tests that only read and click it share, built when first
    asked for. A test that fails may leave it half-loaded (a preset's error inside a refresh),
    and every later test would then fail on that state: discard() closes it and the next
    get() builds a clean one."""

    def __init__(self, app, book):
        self.app, self.book, self.window = app, book, None

    def get(self):
        if self.window is None:
            import viz.lessons

            self.patch = pytest.MonkeyPatch()
            self.patch.setattr(viz.lessons, "BOOK", self.book)
            try:
                lessons = self.window = open_window(self.app)
            except BaseException:  # no window to discard, so the patch is undone here
                self.patch.undo()
                raise

            def no_preview(saved=None):
                # The window runs each scene it loads to its stop once to size the graphs'
                # time axis (viz.app._preview): minutes for the gravitating presets. The tests
                # that read and click this window skip that run;
                # test_every_linked_preset_previews_without_error below makes it for each
                # preset, in a window of its own.
                lessons.horizon, lessons.preview_extents = 1.0, {}

            lessons._preview = no_preview
        return self.window

    def discard(self):
        if self.window is not None:
            lessons, self.window = self.window, None
            try:
                close_window(lessons)
            except Exception:  # a window left mid-error may raise again as it closes
                lessons.close()
            finally:
                self.patch.undo()


@pytest.fixture(scope="module")
def shared_window(app, tmp_path_factory):
    holder = SharedWindow(app, tmp_path_factory.mktemp("no_book"))
    yield holder
    holder.discard()


@pytest.fixture
def shared(shared_window, request):
    """The shared window, closed and rebuilt for the next test when this one fails."""
    yield shared_window.get()
    call = getattr(request.node, "rep_call", None)
    if call is None or call.failed:
        shared_window.discard()


@pytest.fixture(scope="module")
def previewing(app, tmp_path_factory):
    """A window that runs each scene it loads to its stop, as the sandbox does."""
    import viz.lessons

    patch = pytest.MonkeyPatch()
    patch.setattr(viz.lessons, "BOOK", tmp_path_factory.mktemp("no_book_either"))
    lessons = open_window(app)
    yield lessons
    close_window(lessons)
    patch.undo()


@pytest.fixture
def window(shared, app):
    """The shared window as a test finds a new one: on the first lesson and its first
    preset, scrolled to the top."""
    shared.contents.setCurrentItem(shared.contents.topLevelItem(0))
    shared.load_preset(FIRST_PRESET.key)
    shared.lesson_text.verticalScrollBar().setValue(0)
    app.processEvents()
    return shared


@pytest.fixture
def fresh_window(app, tmp_path, monkeypatch):
    """A window of its own, for the test of how a window opens."""
    import viz.lessons

    monkeypatch.setattr(viz.lessons, "BOOK", tmp_path)  # no book built
    lessons = open_window(app)
    yield lessons
    close_window(lessons)


FIRST_PRESET = [p for p in presets.ALL if p.tier == tier_of(NOTES[0])][0]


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


def preset_item(window, name):
    found = window.lesson_presets.findItems(name, Qt.MatchFlag.MatchExactly)
    assert found, f"no {name!r} among the lesson's presets"
    return found[0]


def click_item(view, item):
    view.scrollToItem(item)
    place = view.visualItemRect(item).center()
    QTest.mouseClick(view.viewport(), Qt.MouseButton.LeftButton, pos=place)


def shows_the_presets_scene(window, preset, built=None):
    """The scene shown is the preset's, as presets.load builds it, at its start."""
    built = built if built is not None else presets.load(preset)
    return (
        window.preset is preset
        and readings.snapshot(window.scene) == readings.snapshot(built)
        and [row["label"] for row in readings.watch_rows(window.scene)]
        == [row["label"] for row in readings.watch_rows(built)]
    )


@pytest.mark.parametrize("preset", presets.ALL, ids=lambda p: p.key)
def test_every_preset_is_linked_from_its_own_tiers_lesson(preset):
    assert NOTES and LINKED
    linked = {tier_of(note): set(links_in(note)) for note in NOTES}
    assert preset.key in linked.get(preset.tier, set())


def listed_presets(window):
    return [window.lesson_presets.item(r).text() for r in range(window.lesson_presets.count())]


def test_the_window_opens_with_a_lesson_for_each_tier_note_its_sections_beneath(fresh_window):
    window = fresh_window
    tree = window.contents
    assert tree.topLevelItemCount() == len(NOTES)
    for index, note in enumerate(NOTES):
        heading = tree.topLevelItem(index)
        assert heading.text(0) == first_heading(note)
        beneath = [heading.child(k).text(0) for k in range(heading.childCount())]
        assert beneath == sections(note)

    first = [p for p in presets.ALL if p.tier == tier_of(NOTES[0])][0]
    assert window.lesson_text.toPlainText().startswith(first_heading(NOTES[0]))
    assert shows_the_presets_scene(window, first)
    assert tree.currentItem().text(0) == first_heading(NOTES[0])
    assert listed_presets(window) == [p.name for p in presets.ALL if p.tier == tier_of(NOTES[0])]
    assert window.lesson_presets.currentItem().text() == first.name


def test_picking_a_section_scrolls_the_lesson_to_it(window):
    note = NOTES[-1]
    heading = window.contents.topLevelItem(len(NOTES) - 1)
    window.contents.setCurrentItem(heading.child(heading.childCount() - 1))
    assert window.lesson.tier == tier_of(note)
    assert window.lesson_text.toPlainText().startswith(first_heading(note))
    assert window.lesson_text.verticalScrollBar().value() > 0
    assert listed_presets(window) == [p.name for p in presets.ALL if p.tier == tier_of(note)]


# --- the previews' cost ----------------------------------------------------------------------
# Each preset's preview runs its scene to its stop for the graphs' time axis. Most take under a
# few seconds; these take 20 s of CPU or more, measured on 2026-10-07 (the seconds, longest
# first), and run by night (pytest -m slow, in PREVIEW_SHARD shards), where the rest of
# the previews run in the files' shards with `-m "not slow"`: one preview in twelve, chosen by the
# preview's node id (tests/conftest.py, NIGHTLY_SAMPLE), and the rest by night too. Together they run every linked
# preset once. NOT_MEASURED are the presets whose preview had not finished when the
# measuring stopped after 25 minutes (or waited behind one): they are slow too, until
# measured. A preset that takes 20 s or more is added here. A preset with a saved run (decision 6:
# EUCLIDEAN_ORBIT and the two taxicab orbits) reads its preview from that run and is fast.
PREVIEW_SECONDS = {
    "SPRING_AND_NEAP_TIDES": 310,
    "MILLIKANS_DROP_FALLING_AND_RISING": 290,  # more than 290 s, measured 2026-10-08
    "INVERSE_CUBE_SPIRAL": 210,
    # FOUR_AXES_ORBITS: its run takes 97 s (timed 2026-10-09, 143 s before); the window draws it
    # as its projection on the x-y plane (viz/refresh.py, _show_scene_view). Over the 20 s line.
    "FOUR_AXES_ORBITS": 97,
    "ISING_ONSAGERS_TEMPERATURE": 169,
    "GALILEOS_MOONS_1610": 140,  # measured 2026-10-09
    "COUNTS_IN_HALF_A_BOX": 92,
    "GROWING_G": 85,  # measured 2026-10-09
    "TIDAL_FIELD_ROUND_THE_EARTH": 90,
    "TACOMA_TWIST": 73,
    "STACKED_BALL_DROP": 69,  # measured 2026-10-08 by tools/run_preset.py, at 0.1 ms
    "TIDES_WITH_THE_MOON_AT_HALF_THE_DISTANCE": 52,
    "MAGNETIC_BOTTLE": 49,
    "THROWN_AT_EACH_OTHER": 49,
    "FIGURE_EIGHT": 43,
    "SPINNING_BATON": 41,
    "DROP_ENERGY": 36,
    "PUSH_A_LONG_ROD": 36,
    "FOURIERS_LAW": 36,
    "STACK_RESTS": 32,
    "AIR_TABLE": 30,
    "KICKS_IN_SPACE": 28,
    "ROD_STRUCK_OFF_CENTRE": 26,
    "BALL_BOUNCES_HIGHER": 26,
    "DOMINOES_ON_ICE": 24,
    "RESONANCE": 23,
    "CORNER_SENDS_IT_BACK": 21,
}
NOT_MEASURED = (
    "BALLS_PULL_AS_THEY_FALL",
    "SATELLITE_EULER",
    "MOTOR_SPINS_A_WHEEL",
    "BALL_BOUNCES_BACK",
    "DISCS_MEET_OFF_CENTRE",
    "SUPERBALL_IN_A_BOX",
    "STACK_WITHOUT_MEMORY",
    "MILLENNIUM_BRIDGE_CROWD",
    "BEAD_ON_A_SPINNING_HOOP",
    "INVERSE_CUBE_UNIVERSE",
    "EARNSHAWS_SADDLE",
    "MAGNETIC_FORCE_DOES_NO_WORK",
    "THIRD_LAW_FAILS",
    "DIPOLE_RADIATES",
    "SHEETS_IN_ONE_DIMENSION",
    "ANDREWS_CARBON_DIOXIDE",
    "COUNTS_IN_SPACE",
    "DEMON_WHO_NEVER_FORGETS",
    "IDEAL_GAS_LAW",
    "ISING_FOUR_AXES",
    "KAC_RING_BACKWARDS",
    "OTTO_ENGINE",
    "VAN_DER_WAALS_ISOTHERM",
    "FAST_BALL_STICKS_TO_ONE_AT_REST",
    "ONE_G_FOR_A_YEAR",
)
# Presets whose run takes over 10 s, measured on 2026-10-08: MILLENNIUM_BRIDGE_AS_MEASURED runs in 26 s.
OVER_TEN_SECONDS = ("MILLENNIUM_BRIDGE_AS_MEASURED",)
SLOW_PREVIEWS = [*PREVIEW_SECONDS, *NOT_MEASURED, *OVER_TEN_SECONDS]


def _shard(keys):
    """The linked presets whose preview is not slow, and those whose is: the slow ones are
    marked slow and, when PREVIEW_SHARD is "i/n", dealt out among n processes by
    tests/conftest.py, which deals every slow test of the file the same way."""
    slow = [key for key in SLOW_PREVIEWS if key in keys]
    return [key for key in keys if key not in SLOW_PREVIEWS], slow


FAST_PREVIEWS, SHARD_OF_SLOW_PREVIEWS = _shard(LINKED)


def test_the_slow_previews_are_linked_presets_and_none_is_listed_twice():
    assert set(SLOW_PREVIEWS) <= set(LINKED) and len(set(SLOW_PREVIEWS)) == len(SLOW_PREVIEWS)
    assert not set(PREVIEW_SECONDS) & set(NOT_MEASURED)


@pytest.mark.parametrize(
    "key",
    FAST_PREVIEWS + [pytest.param(key, marks=pytest.mark.slow) for key in SHARD_OF_SLOW_PREVIEWS],
)
def test_every_linked_preset_previews_without_error(previewing, key):
    if key in REFUSED_BY_DESIGN:  # the preset shows a refusal: its build is refused, naming the assumption
        with pytest.raises(ValueError, match=REFUSED_BY_DESIGN[key]):
            previewing.load_preset(key)
        return
    previewing.load_preset(key)  # builds the scene and runs it to its stop for the time axis
    assert previewing.preset is presets.find_preset(key)
    assert previewing.horizon > 0


@pytest.mark.parametrize(
    "key",
    FAST_PREVIEWS + [pytest.param(key, marks=pytest.mark.slow) for key in SHARD_OF_SLOW_PREVIEWS],
)
def test_every_preset_a_lesson_links_to_builds_and_a_click_on_its_link_loads_that_very_scene(
    shared, key
):
    # One run per preset: the preset is built once, for the comparison, and it is the scene
    # the link's click must load beside the lesson. Each click opens its own lesson, so the
    # shared window needs no reset.
    window = shared
    preset = presets.find_preset(key)  # exists
    window.open_lesson(preset.tier)  # the lesson whose notes link it
    lesson = window.lesson_text.toPlainText()
    before = window.scene

    scrolled = click_link(window.lesson_text, key)

    if key in REFUSED_BY_DESIGN:  # the click shows the refusal, in red with its assumption, and keeps the scene
        assert window.scene is before
        assert REFUSED_BY_DESIGN[key] in window.last_error
        return
    built = presets.load(preset)
    assert holds_something(built, preset) and (built.stop is not None or key in RUN_TO_THE_LIMIT)
    assert window.scene is not before and shows_the_presets_scene(window, preset, built)
    assert window.lesson_presets.currentItem().text() == preset.name
    assert window.explainer.browser.toPlainText().startswith(as_read(preset.name))
    assert window.lesson_text.source().isEmpty()  # the browser did not navigate
    assert window.lesson_text.toPlainText() == lesson
    assert window.lesson_text.verticalScrollBar().value() == scrolled  # the lesson keeps its place


def as_read(name):
    """A preset's name as the reader prints it: t_c is set as t with a lowered c, so its text
    holds no underscore (the heading is `## name`, set by viz.markdown_page with this pattern)."""
    return markdown_page._SUBSCRIPT.sub(r"\1\2", name)


def test_a_linked_scene_runs_to_its_stop_its_events_validated_its_explainer_following(window):
    click_link(window.lesson_text, "THROWN_UP")
    assert window.explainer.marked_text() == ""

    window.time_bar.run_button.click()

    assert window.scene.stopped
    rows = window.events_panel.rows()
    assert len(rows) == len(readings.event_rows(window.scene)) == 2
    assert all(row[5] == "validated" for row in rows)
    assert all(row[6] == "yes" for row in window.readings_panel.rows())
    assert window.explainer.marked_text().startswith("At t = 2.995 s,")  # the return, as the run notices it
    window.time_bar.reset_button.click()
    assert window.explainer.marked_text() == ""


def test_picking_a_preset_in_the_lessons_list_loads_it_and_its_lesson_keeps_it(window):
    chase = presets.find_preset("CHASE")
    window.open_lesson(chase.tier)
    click_item(window.lesson_presets, preset_item(window, chase.name))
    assert shows_the_presets_scene(window, chase)

    click_item(window.contents, window.contents.topLevelItem(0))  # the lesson itself
    assert window.preset is chase  # the scene shown is already one of the lesson's own


def test_only_a_lessons_presets_are_offered(window):
    assert window.drawer.titles() == [
        "Guide", "Body", "Graphs", "Readings", "Events", "Evidence", "Compare",
    ]  # fmt: skip
    bodies = window.bodies_panel  # a body is changed here, and added in the sandbox
    assert window.new_scene_menu is None and bodies.add_button.isHidden()
    assert bodies.remove_button.isHidden() and bodies.new_body.isHidden()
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


BOOK_PAGE = """<!doctype html><html><body>
<h1>Scalar kinematics</h1>
<p>A chase: <a id="chase" href="preset:CHASE">Police car and speeder</a>.</p>
<p>A drop: <a class="preset" id="drop" href="#preset-BALL_DROP">Ball dropped from 20 m</a>.</p>
<aside class="preset-card" id="preset-ROCKET"><p class="preset-name">Rocket</p>
<p class="preset-run">python -m viz --preset ROCKET</p></aside>
<h2>The trigger to leave</h2>
</body></html>"""  # a link to preset:KEY, and the built book's link to a card and the card


@pytest.fixture
def book(tmp_path, monkeypatch):
    """A book of one page, its links to presets as a page of the book has them."""
    import viz.lessons

    (tmp_path / "index.html").write_text(BOOK_PAGE, encoding="utf-8")
    monkeypatch.setattr(viz.lessons, "BOOK", tmp_path)
    return tmp_path


def wait_for(app, condition, seconds=20.0):
    """Process events until `condition()` holds, or `seconds` pass; whether it holds."""
    end = time.monotonic() + seconds
    while not condition() and time.monotonic() < end:
        app.processEvents()
        QTest.qWait(20)
    return condition()


def test_a_lesson_is_read_in_its_notes_and_a_book_not_built_is_said_so(window):
    assert not window.shows_book() and window.reading.currentWidget() is window.lesson_text
    assert window.reading_bar.what.text().startswith("The lesson, tier0.md")
    assert "not built" in window.reading_bar.what.text()
    assert window.reading_bar.switch.isHidden()  # no book to switch to
    assert not window.reading_bar.browser_button.isEnabled()
    assert window.open_book_in_browser() is False and "build_book" in window.last_error


def test_the_book_is_read_beside_the_lesson_and_its_preset_links_load_the_scene(
    app, book, monkeypatch
):
    import viz.views.book_view
    from viz.lessons import LessonsWindow

    if not viz.views.book_view.available():
        pytest.skip("QtWebEngine cannot run here")
    opened = []
    monkeypatch.setattr(viz.views.book_view, "open_in_browser", opened.append)
    lessons = LessonsWindow()
    lessons.resize(1600, 980)
    lessons.show()
    try:
        assert lessons.lesson.tier == 0 and not lessons.shows_book()  # the lesson first
        assert lessons.reading_bar.what.text() == "The lesson, tier0.md"
        lessons.reading_bar.switch.buttons[True].click()  # Book
        assert lessons.shows_book() and lessons.book.path == book / "index.html"
        assert lessons.reading_bar.what.text().startswith("The book")
        page = lessons.book.page()
        assert wait_for(app, lambda: page.url().isLocalFile() and not page.isLoading())
        before = lessons.scene
        page.runJavaScript('document.getElementById("chase").click()')
        assert wait_for(app, lambda: lessons.preset is presets.find_preset("CHASE"))
        assert lessons.scene is not before and page.url().fileName() == "index.html"
        assert lessons.lesson_presets.currentItem().text() == "Police car and speeder"
        page.runJavaScript('document.getElementById("drop").click()')  # the book's link to a card
        assert wait_for(app, lambda: lessons.preset is presets.find_preset("BALL_DROP"))
        page.runJavaScript('document.getElementById("preset-ROCKET").click()')  # the card itself
        assert wait_for(app, lambda: lessons.preset is presets.find_preset("ROCKET"))
        assert page.url().fileName() == "index.html"  # the book stays where it is
        assert lessons.shows_book()

        lessons.reading_bar.switch.buttons[False].click()  # the lesson, in place of the book
        assert not lessons.shows_book() and lessons.reading.currentWidget() is lessons.lesson_text
        lessons.reading_bar.switch.buttons[True].click()
        assert lessons.shows_book()
        lessons.contents.setCurrentItem(lessons.contents.topLevelItem(1))  # a lesson picked
        assert lessons.lesson.tier == 1 and not lessons.shows_book()
        lessons.reading_bar.browser_button.click()
        assert opened == [book / "index.html"]
    finally:
        lessons.pause()
        lessons.close()
