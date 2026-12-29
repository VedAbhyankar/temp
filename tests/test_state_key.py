"""The readings are taken once for each state of the scene, and not served stale.

`Scene.state_key()` names the state: the scene and the count of the public calls that may have
changed it. A reading kept at one key is given again at that key and taken afresh at the next
(simulation.state_cache); the test that matters is the last: a body edited after a refresh shows
its edited value in the next refresh.

Run offscreen (QT_QPA_PLATFORM=offscreen); the window tests are skipped where PySide6 is absent.
"""

import inspect
import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from simulation import presets  # noqa: E402
from simulation.observables import readings
from simulation.scene import READERS, Scene, counted_calls  # noqa: E402

SAMPLE = ("BALL_DROP", "DOUBLE_PENDULUM_TWINS", "STEEL_CRADLE", "MAGNETIC_BOTTLE", "ADAMS_PLANET")


def scene_of(key):
    return presets.load(presets.find_preset(key))


def test_every_public_call_is_a_reader_or_counts_itself():
    public = {
        name
        for name in dir(Scene)
        if not name.startswith("_")
        and not isinstance(inspect.getattr_static(Scene, name), (property, staticmethod, classmethod))
        and callable(inspect.getattr_static(Scene, name))
    }
    counted = set(counted_calls(Scene))
    assert counted | READERS >= public
    assert not counted & READERS
    assert READERS <= public | {"on_rate_law"}, sorted(READERS - public)  # a reader named but gone


@pytest.mark.parametrize("key", SAMPLE)
def test_a_reading_does_not_change_the_state_it_reads(key):
    scene = scene_of(key)
    before = scene.state_key()
    first = readings.snapshot(scene)
    readings.system(scene)
    readings.laws(scene)
    scene.frame_view()
    assert scene.state_key() == before
    assert readings.snapshot(scene) is first  # the same state, the one reading


@pytest.mark.parametrize("key", ("BALL_DROP", "STEEL_CRADLE", "MAGNETIC_BOTTLE"))
def test_a_step_or_an_edit_makes_the_state_new(key):
    scene = scene_of(key)
    first = readings.snapshot(scene)
    scene.step()
    second = readings.snapshot(scene)
    assert second is not first
    assert second["time"]["value"] > first["time"]["value"]
    assert readings.snapshot(scene) is second
    scene.set_name(scene.objects()[0].id, "Renamed")
    third = readings.snapshot(scene)
    assert third is not second
    assert third["objects"][0]["name"] == "Renamed"


def test_a_copy_keeps_its_own_readings():
    scene = scene_of("BALL_DROP")
    kept = readings.snapshot(scene)
    twin = scene.copy()
    twin.step()
    assert readings.snapshot(scene) is kept
    assert readings.snapshot(twin) is not kept
    assert readings.snapshot(scene)["time"]["value"] == kept["time"]["value"]


def test_an_edited_body_shows_its_edited_value_in_the_next_refresh():
    QtWidgets = pytest.importorskip("PySide6.QtWidgets")
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    from viz.app import SandboxWindow

    window = SandboxWindow()
    window.resize(1600, 980)
    window.show()
    app.processEvents()
    try:
        window.load_preset("BALL_DROP")
        window.refresh()
        body = window.scene.objects()[0]
        listed = [window.bodies_panel.list.item(i).text() for i in range(window.bodies_panel.list.count())]
        assert not any("Edited ball" in text for text in listed)
        window.scene.set_name(body.id, "Edited ball")
        window.refresh()  # no step between the two refreshes: only the edit tells the state is new
        listed = [window.bodies_panel.list.item(i).text() for i in range(window.bodies_panel.list.count())]
        assert any("Edited ball" in text for text in listed)
        assert readings.snapshot(window.scene)["objects"][0]["name"] == "Edited ball"
    finally:
        window.pause()
        window.close()
