"""Each test's outcome, kept on its item as item.rep_setup, rep_call and rep_teardown, so a
fixture can see after its test whether the test failed (tests/test_lessons.py closes and
rebuilds its shared window then)."""

import gc
import os
import sys
import zlib

import pytest

# The tests of these files that are parametrized over every preset (every linked preset's
# preview, every preset's run in the sandbox) are too many to run on each change: of each test
# function named here, the default suite (`tools/test.sh --parallel 8 -m "not slow"`) keeps the tests whose node id's CRC-32
# is a multiple of N, one in N, and the rest are marked slow and run by night
# (`tools/night_suite.py -m slow`). The rule is a function of the node id alone, so the sample
# does not change from run to run or with the order of collection, and a preset added later
# is in the sample or in the night by its own id without moving the others.
NIGHTLY_SAMPLE = {
    "test_lessons.py": {
        "test_every_linked_preset_previews_without_error": 12,
        "test_every_preset_a_lesson_links_to_builds_and_a_click_on_its_link_loads_that_very_scene": 12,
    },
    "test_viz_sandbox.py": {
        "test_every_preset_loads_runs_to_its_stop_and_shows_its_events_validated": 10,
    },
}


def in_the_sample(nodeid, one_in):
    """Whether this test is one of the one in `one_in` the default suite keeps."""
    return zlib.crc32(nodeid.encode("utf-8")) % one_in == 0


def pytest_collection_modifyitems(config, items):
    """Mark the tests outside the sample of each function named above slow; then, when PREVIEW_SHARD is
    "i/n", keep of the slow tests only every n-th from the i-th (in collection order), so that n
    processes run a file's slow tests once between them (tools/night_suite.py, lessons_shards.sh)."""
    for item in items:
        one_in = NIGHTLY_SAMPLE.get(item.path.name, {}).get(getattr(item, "originalname", None))
        if one_in and not in_the_sample(item.nodeid, one_in):
            item.add_marker(pytest.mark.slow)
    shard = os.environ.get("PREVIEW_SHARD")
    if shard:
        i, n = map(int, shard.split("/"))
        slow = [item for item in items if item.get_closest_marker("slow")]
        dropped = {id(item) for index, item in enumerate(slow) if index % n != i}
        config.hook.pytest_deselected(items=[item for item in items if id(item) in dropped])
        items[:] = [item for item in items if id(item) not in dropped]


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    report = yield
    setattr(item, "rep_" + report.when, report)
    return report


@pytest.fixture(autouse=True)
def _sandbox_windows_made_by_a_test_are_released_after_it():
    """The memory of the sandbox windows a test made is given back when the test ends.

    A `SandboxWindow` closed and dropped was not freed: its panels and signal connections form
    reference cycles, and Qt keeps the widget tree until the event loop deletes it, so each
    window of tests/test_viz_sandbox.py (567 of them) added 30 to 70 MB and the file grew to
    8.3 GB over 120 tests. Closing, `deleteLater`, the deferred-delete event and one
    `gc.collect()` leave the process flat: measured over 14 windows, 106 MB at the start and
    201 to 212 MB after each (the same loop without them: 188 MB rising to 380 MB over seven).
    A window that existed before the test (a module's shared one) is left alone.
    """
    qt = sys.modules.get("PySide6.QtWidgets")
    before = set()
    if qt is not None and qt.QApplication.instance() is not None:
        before = {id(w) for w in qt.QApplication.topLevelWidgets()}
    yield
    qt = sys.modules.get("PySide6.QtWidgets")
    app = qt.QApplication.instance() if qt is not None else None
    app_module = sys.modules.get("viz.app")
    if app is None or app_module is None:
        return
    made = [
        w
        for w in qt.QApplication.topLevelWidgets()
        if isinstance(w, app_module.SandboxWindow) and id(w) not in before
    ]
    if not made:
        return
    from PySide6 import QtCore

    for window in made:
        window.pause()
        window.close()
        window.deleteLater()
    made.clear()
    app.sendPostedEvents(None, QtCore.QEvent.Type.DeferredDelete)
    app.processEvents()
    gc.collect()
