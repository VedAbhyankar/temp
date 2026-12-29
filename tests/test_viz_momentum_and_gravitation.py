"""The sandbox at Tiers 4 and 5: collisions, momentum, the integrator and gravitation.

The Environment panel chooses how bodies with a radius collide, the integrator the
bodies with a mass are stepped by, and whether they pull one another: each the
Scene's own call; the first two are refused once a run has begun. The Inspector types a
body's radius, blank for a point, and reads out its momentum, m v. The Readings
give each body's momentum, and the bodies with a mass as one system: total
momentum and mechanical energy now, beside their start. The Collisions tab lists
each collision as readings.collision_rows reads it. Under gravitation a body has
no calculator: its calculator columns read "none", the Error tab says why, the
Energy tab reads the system, and each pull is drawn as a force. A law the run
breaks is flagged at the end of the run bar, and a click there opens the Laws.

Run offscreen (QT_QPA_PLATFORM=offscreen); skipped where PySide6 is absent.
"""

import os
import sys
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

sys.path.insert(0, str(Path(__file__).resolve().parent))

from simulation.observables import readings  # noqa: E402
from test_simulation_collisions import ball, table  # noqa: E402
from test_simulation_gravitation import orbit  # noqa: E402
from viz.chrome.formatting import figure_text  # noqa: E402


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


def choose(combo, data):
    combo.setCurrentIndex(combo.findData(data))
    combo.activated.emit(combo.currentIndex())


def test_the_environment_chooses_collisions_the_integrator_and_gravitation(window):
    window.new_scene(axes=2)
    window.add_body("Ball")
    env = window.environment_panel
    choose(env.collisions_choice, "stick")
    choose(env.integrator_choice, "velocity verlet")
    env.gravitation_box.click()
    assert window.scene.collision_kind == "stick"
    assert window.scene.integrator == "velocity verlet" and window.scene.gravitation is True
    assert env.collisions.summary.text() == "Collide and stick"
    assert env.stepping.summary.text() == "Velocity Verlet"
    assert env.gravitation.summary.text() == "on, acting on 1 body"
    window.step_once()
    assert not env.collisions_choice.isEnabled() and env.gravitation_box.isEnabled()
    assert window.set_collisions("elastic") is False and window.scene.collision_kind == "stick"
    assert "refused" in window.last_error


def test_the_inspector_types_a_radius_and_reads_out_the_momentum(window):
    window.new_scene(axes=2)
    window.add_body("Cart", mass="20", v=["3", "0"])
    [cart] = window.scene.objects()
    window.inspector.radius.setText("0.5")
    window.inspector.radius.editingFinished.emit()
    assert window.scene.radius(cart.id).value == 0.5
    body = readings.snapshot(window.scene)["objects"][0]
    momentum = window.inspector.momentum
    assert momentum.text().startswith(figure_text(body["momentum"], 6, ranges=False))
    assert figure_text(body["momentum"], 12) in momentum.toolTip()  # its range, on hover
    assert body["momentum"]["components"][0]["value"] == 60.0  # 20 kg x 3 m/s
    window.readings_panel.set_ranges(True)
    assert window.readings_panel.rows()[0][-1] == figure_text(body["momentum"], 9)
    window.inspector.radius.setText("")
    window.inspector.radius.editingFinished.emit()
    assert window.scene.radius(cart.id) is None


def test_the_collisions_tab_lists_each_collision_and_the_readings_the_system(window, app):
    scene = table()
    ball(scene, "Cue ball", "0", "2")
    ball(scene, "Object ball", "1", "0")
    window.open_scene(scene)
    for _ in range(6000):
        window.scene.step()
    window.refresh()
    assert window.readings_tabs.isTabVisible(3)
    [row] = window.collisions_panel.rows()
    assert row[1] == "Cue ball and Object ball" and row[2] == "elastic"
    assert row[-2:] == ["yes", "yes"]
    text = window.readings_panel.system.text()
    assert text.startswith("The system (2 bodies with a mass): momentum") and "kept" in text


def test_under_gravitation_a_body_has_no_calculator_and_the_energy_is_the_systems(window, app):
    scene, planet, moon = orbit()
    window.open_scene(scene)
    for _ in range(20):
        window.step_once()
    window.select(moon.id)
    row = window.readings_panel.rows()[1]
    assert row[4] == row[5] == "none: no closed form" and row[6] == "-"
    window.graph_tabs.setCurrentWidget(window.error_graph)
    app.processEvents()
    assert "no closed-form motion" in window.error_graph._note
    window.graph_tabs.setCurrentWidget(window.energy_graph)
    window.readings_tabs.setCurrentWidget(window.energy_panel)
    app.processEvents()
    assert window.energy_panel.energy_rows()[0][0] == "kinetic K"
    assert "agrees" in window.energy_panel.verdict.text()
    assert window.energy_graph.series("mechanical")
    kinds = [kind for kind, *_ in window.plane.force_arrows[moon.id]]
    assert kinds == ["pull", "net"]
    assert window.last_error == ""


def test_a_refusal_names_its_assumption_and_the_assumptions_panel_flags_it(window):
    window.load_preset("FIELD_TURNED_OFF")
    window.step_once()
    assert window.set_metric("manhattan") is False
    assert window.last_error.endswith("[A5.14]")
    [(where, reason)] = window.assumptions_panel.flags()
    assert where == "t = 0.001 ± 2.2e-19 s  A5.14" and "metric" in reason  # one step: the decimal 0.001 s, one ulp either side


def test_a_watched_law_pops_up_a_warning_for_a_setting_and_pauses_the_run_that_breaks_it(window):
    # Loading a preset runs its scene to the stop once, to size the graphs' time axis
    # (viz.comparisons._preview): the taxicab orbit takes 14600 steps at 40 to 90 ms each, ten
    # minutes or more. This test reads the warnings and the first step, so it skips that run, as
    # tests/test_lessons.py does.
    window._preview = lambda saved=None: setattr(window, "horizon", 1.0)
    window.set_law_check("momentum", True)
    window.load_preset("FIELD_WITH_MEMBERS")  # Earth's field pulls from outside
    [(title, text)] = window.law_warnings_shown
    assert title == "Momentum will not be kept" and "outside" in text
    assert window.environment_panel.watch["momentum"].isChecked()
    window.set_law_check("momentum", False)
    window.set_law_check("angular momentum", True)
    window.load_preset("TAXICAB_ORBIT_BY_POTENTIAL")  # the check carries from scene to scene
    assert window.scene.law_checks() == ["angular momentum"]
    assert window.law_warnings_shown[-1][0] == "Angular momentum will not be kept"
    window.play()
    window._advance(5)  # the first step turns it: the run stops there and warns
    assert window.scene.time.value == 0.005 and not window.playing
    assert window.law_warnings_shown[-1][0] == "Angular momentum was not kept"


def test_a_broken_law_is_flagged_in_the_run_bar_and_a_click_opens_the_laws(window):
    window.load_preset("FIELD_TURNED_OFF")
    bar = window.time_bar
    assert bar.flag.isHidden()  # every law the environment promises is kept
    snapshot = readings.snapshot(window.scene)
    laws = [dict(law, verdict="BROKEN") if law["law"] == "energy" else law
            for law in snapshot["laws"]]  # fmt: skip
    bar.refresh(dict(snapshot, laws=laws), readings.watch_rows(window.scene), False)
    assert not bar.flag.isHidden() and bar.flag.text() == "Energy: BROKEN"
    assert "(A5.16)" in bar.flag.toolTip()
    window.environment_panel.laws_section.set_expanded(False)
    bar.flag.click()
    assert window.side_tabs.currentWidget() is window.environment_panel
    assert window.environment_panel.laws_section.expanded


def test_the_assumptions_panel_flags_the_step_from_which_the_worlds_estimate_is_untrusted(window):
    # A5.6: the satellite under forward Euler, 100 steps a period: the third column's
    # remainder passes half the margin on the velocity at step 147, t = 8820 s, and A5.6 is
    # flagged there.
    window.load_preset("SATELLITE_EULER")
    for _ in range(146):
        window.scene.step()
    window.refresh()
    assert window.assumptions_panel.flags() == []
    window.scene.step()
    window.refresh()
    [(where, reason)] = window.assumptions_panel.flags()
    assert where.startswith("t = 8820") and where.endswith("A5.6"), where
    assert "no longer trustworthy" in reason


def test_the_laws_table_reads_its_verdicts_on_untrusted_ranges_from_the_step_the_check_rose(
    window,
):
    # A5.6, A5.32: the satellite under forward Euler. Through step 146 the Laws table's
    # "kept" column reads the verdict alone; from step 147, t = 8820 s, each row says its
    # ranges are untrusted from that moment and names A5.6, and the section's summary states it.
    window.load_preset("SATELLITE_EULER")
    for _ in range(146):
        window.scene.step()
    window.refresh()
    assert not any("untrusted" in row[3] for row in window.environment_panel.law_rows())
    window.scene.step()
    window.refresh()
    rows = window.environment_panel.law_rows()
    assert rows and all("ranges untrusted from t = 8820" in row[3] for row in rows), rows
    assert all(row[3].endswith("(A5.6)") for row in rows)
    assert "ranges untrusted" in window.environment_panel.laws_section.summary.text()
