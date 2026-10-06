"""The sandbox at Tier 3: energy and work, read and shown, never used.

Once a scene has a body with a mass, the Readings gain an Energy tab and the
graphs an Energy tab. For the selected body the panel gives its kinetic,
potential and mechanical energy now, the work each force and its weight have
done beside its kinetic energy's change and the verdict on the two, and the
power of each force now: every number the readings' own, written with J and
W. The energy graph draws the readings' energy history, and its starting
value; Compare at two step sizes gives each run's change in mechanical
energy, a hundred times larger at a hundred times the step. A body without a
mass shows no energy, and a scene without one shows no Energy tabs.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from engine.tier0_kinematics_scalar.quantity import (  # noqa: E402
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2  # noqa: E402
from engine.tier2_dynamics.units import KILOGRAM, NEWTON  # noqa: E402
from simulation import readings  # noqa: E402
from simulation.scene import Scene  # noqa: E402
from viz.formatting import figure_text, unit_symbol  # noqa: E402

MS, MS2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED
EARTH = Vector2(0.0 * MS2, decimal("-9.8", MS2))


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def window(app):
    from viz.app import SandboxWindow

    sandbox = SandboxWindow()
    sandbox.resize(1600, 980)
    sandbox.show()
    app.processEvents()
    yield sandbox
    sandbox.pause()
    sandbox.close()


def dropped(step="0.01"):
    scene = Scene(step_size=decimal(step, SECOND), axes=2)
    scene.set_gravity(EARTH)
    ball = scene.add_body(
        "Ball",
        x=Vector2(0.0 * METRE, decimal("20", METRE)),
        v=Vector2(0.0 * MS, 0.0 * MS),
        mass=decimal("2", KILOGRAM),
    )
    scene.stop_at_time(decimal("2", SECOND))
    return scene, ball


def pushed():
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    block = scene.add_body(
        "Block",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(0.0 * MS, 0.0 * MS),
        mass=decimal("1", KILOGRAM),
    )
    scene.set_force(block.id, "push", Vector2(decimal("5", NEWTON), 0.0 * NEWTON))
    scene.stop_at_time(decimal("2", SECOND))
    return scene, block


def shown(window, scene, body):
    window.open_scene(scene)
    window.run_to_stop()
    window.select(body.id)
    window.refresh()


def test_joules_and_watts_are_written_by_name():
    assert unit_symbol("kg m^2/s^2") == "J" and unit_symbol("kg m^2/s^3") == "W"


def test_the_energy_panel_reads_the_dropped_balls_energies_and_work_as_the_readings_do(window):
    scene, ball = dropped()
    shown(window, scene, ball)
    energy = readings.energy(window.scene, ball.id)
    account = readings.work_done(window.scene, ball.id)

    assert window.readings_tabs.isTabVisible(2)
    assert window.energy_panel.energy_rows() == [
        ["kinetic K", figure_text(energy["kinetic"], 10)],
        ["potential U", figure_text(energy["potential"], 10)],
        ["mechanical E = K + U", figure_text(energy["mechanical"], 10)],
    ]
    work = dict(window.energy_panel.work_rows())
    assert work["by its weight"] == figure_text(account["by_weight"], 10)
    assert work["change in kinetic energy ΔK"] == figure_text(account["kinetic_change"], 10)
    assert "✓" in window.energy_panel.verdict.text() and account["agrees"] is True
    power = dict(window.energy_panel.power_rows())
    assert power["of its weight"] == figure_text(
        readings.power(window.scene, ball.id)["weight"], 10
    )
    assert " J" in energy_text(window) and "W" in power["of the net force"]


def energy_text(window):
    return " ".join(value for _, value in window.energy_panel.energy_rows())


def test_the_pushed_blocks_work_account_is_the_readings_force_by_force(window):
    scene, block = pushed()
    shown(window, scene, block)
    account = readings.work_done(window.scene, block.id)
    work = dict(window.energy_panel.work_rows())

    assert work["by push"] == figure_text(account["by_force"]["push"], 10)
    assert work["by its weight"] == "none (no field)"
    assert work["total work W"] == figure_text(account["total"], 10)
    assert dict(window.energy_panel.energy_rows())["potential U"] == "none (no field)"


def test_the_energy_graph_draws_the_readings_energy_history_and_its_start(window):
    scene, ball = dropped()
    shown(window, scene, ball)
    window.graph_tabs.setCurrentWidget(window.energy_graph)
    window.refresh()
    history = readings.energy_history(window.scene, ball.id)
    graph = window.energy_graph

    for key in ("kinetic", "potential", "mechanical"):
        assert graph.series(key) == [
            (row["time"], row[key]["value"], row[key]["radius"]) for row in history
        ]
    assert graph.start == history[0]["mechanical"]
    window.energy_graph.grab()  # it paints


def test_compare_at_0_1_and_0_001_s_gives_a_drift_a_hundred_times_larger(window):
    scene, ball = dropped("0.1")
    window.open_scene(scene)
    window.compare("0.1, 0.001")
    rows = window.compare_panel.drift_rows()
    drifts = window.energy_drifts(window.comparisons)

    assert len(rows) == 2 and len(drifts) == 2
    coarse, fine = sorted(drifts, key=lambda d: -d["step"]["value"])
    assert coarse["change"] > 0.0 and abs(coarse["change"] / fine["change"] - 100.0) < 0.1
    assert abs(coarse["change"] - 0.5 * 2 * 9.8**2 * 2.0 * 0.1) < 1e-9  # 1/2 m g^2 t dt


def test_a_body_without_a_mass_shows_no_energy_and_a_scene_without_one_no_energy_tabs(window):
    scene = Scene(step_size=decimal("0.01", SECOND), axes=2)
    marker = scene.add_object(
        "Marker",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("1", MS), 0.0 * MS),
        a=Vector2(0.0 * MS2, 0.0 * MS2),
    )
    window.open_scene(scene)
    window.select(marker.id)
    window.refresh()
    assert not window.readings_tabs.isTabVisible(2)
    assert not window.graph_tabs.tabBar().isVisible()

    scene, ball = dropped()
    marker = scene.add_object(
        "Marker",
        x=Vector2(0.0 * METRE, 0.0 * METRE),
        v=Vector2(decimal("1", MS), 0.0 * MS),
        a=Vector2(0.0 * MS2, 0.0 * MS2),
    )
    window.open_scene(scene)
    window.select(marker.id)
    window.refresh()
    assert window.readings_tabs.isTabVisible(2)
    assert "no mass" in window.energy_panel.heading.text()
    assert window.energy_panel.energy_rows() == []


def test_tier_0_and_tier_1_scenes_show_no_energy(window):
    for key in ("BALL_DROP", "LAUNCH_45"):
        window.load_preset(key)
        window.run_to_stop()
        window.refresh()
        assert not window.readings_tabs.isTabVisible(2)
        assert window.graph_tabs.currentIndex() == 0 and not window.graph_tabs.tabBar().isVisible()
