"""The sandbox's homes for the later tiers: each tier's panels in the folded drawer, none in the
default view.

Tier 9's springs and strings, Tier 10's systems, Tier 11a's charges and field lines, Tier 11b's
rings and ledger each have a page in the drawer's Readings, offered only while the scene has
what it shows; a scene of systems in generalized coordinates has a view of its own. The Universe
section's reset gives every assumption our rule, and the planet's turning that A5.27 leaves out
is named over the view of a scene on the ground. Every number the pages show is the
simulation's.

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
from engine.tier11a_charge.units import AMPERE_METRE_SQUARED  # noqa: E402
from simulation import readings  # noqa: E402
from simulation.scene import Scene  # noqa: E402
from viz.paper import BENT  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def window(app):
    from viz.app import SandboxWindow

    sandbox = SandboxWindow()
    yield sandbox
    sandbox.pause()
    sandbox.close()


def offered(window, key):
    """Whether the Readings page `key` is offered in the drawer."""
    return not window.readings_page.switch.buttons[key].isHidden()


def test_a_spring_scene_has_a_springs_page_and_an_energy_of_the_system(window):
    window.load_preset("SPRING_AND_MASS")
    for _ in range(3):
        window.step_once()
    assert offered(window, "oscillation")
    panel = window.oscillation_panel
    assert panel.springs.rowCount() == len(readings.springs(window.scene)) >= 1
    assert len(panel.tensions.values) == panel.springs.rowCount()
    assert "joined by springs" in window.energy_panel.heading.text()
    assert len(window.spring_overlay.joined) == panel.springs.rowCount()  # a coil to the wall
    assert window.drawer.is_folded  # the default view stays the scene


def test_a_string_scene_draws_its_first_fifteen_modes(window):
    window.load_preset("PLUCKED_AT_A_FIFTH")
    window.step_once()
    panel = window.oscillation_panel
    assert offered(window, "oscillation")
    assert panel.strings.rowCount() == 1 and len(panel.modes.values) == 15
    nodes = window.string_overlay.strings[0]
    assert len(nodes["places"]) == len(nodes["rest"]) == 66 and window.string_overlay.points()


def test_a_scene_of_systems_has_its_own_view_and_a_systems_page(window):
    window.load_preset("DOUBLE_PENDULUM_TWINS")
    for _ in range(5):
        window.step_once()
    assert window.scene_view() is window.mechanism_view
    assert offered(window, "systems")
    panel = window.analytical_panel
    assert panel.systems.rowCount() == 2 and panel.coordinates.rowCount() == 4
    assert len(panel.portrait.path) > 1 and panel.portrait.grid  # the path over H's contours
    assert not panel.twins.isHidden()
    assert not offered(window, "oscillation") and not offered(window, "charges")


def test_charges_have_a_page_and_lines_of_the_field(window):
    window.load_preset("DIPOLE_FIELD_LINES")
    window.step_once()
    assert offered(window, "charges")
    page = window.charge_panel
    assert [row[0] for row in page.rows()] == ["+1 nC", "-1 nC"]
    drawing = window.charge_overlay.drawing
    assert drawing["E lines"] and drawing["equipotentials"]
    assert all("NOT ZERO" not in row[4] for row in page.rows())  # a magnetic force does no work


def test_a_lone_charge_in_a_magnetic_field_shows_its_circle(window):
    window.load_preset("CYCLOTRON_ORBIT")
    window.step_once()
    assert offered(window, "charges") and len(window.charge_panel.rows()) == 1
    drawing = window.charge_overlay.drawing
    assert drawing["B marks"] and drawing["B lines"] == []  # B across a flat scene: marks only
    low, high = window.plane.world_bounds()[0]
    assert high - low < 0.2  # the circle, a centimetre across, is shown whole


def rows_of(table):
    return [
        [table.item(r, c).text() for c in range(table.columnCount())]
        for r in range(table.rowCount())
    ]


def test_the_drawer_goes_home_to_charges_only_for_a_scene_that_holds_charges(window):
    window.load_preset("LIKE_AND_UNLIKE")
    assert window.readings_page.switch.current() == "charges"
    assert "charged, pushing and pulling" in window.energy_panel.heading.text()
    assert "joined by springs" not in window.energy_panel.heading.text()
    window.new_scene(2)
    window.add_body("Ball", "1", ["0", "0"], ["1", "0"])
    assert offered(window, "charges")  # a massive body in a plane is offered the page
    window.readings_page._chosen("frame")
    window.readings_page.switch.set_current("frame")
    window.show_home()
    assert window.readings_page.switch.current() == "frame"


def induction_scene():
    scene = Scene()
    scene.set_step_size(decimal("0.00002", SECOND))
    magnet = scene.add_object(
        "Magnet",
        decimal("0.15", METRE),
        decimal("-1", METRE_PER_SECOND),
        0.0 * METRE_PER_SECOND_SQUARED,
    )
    scene.add_ring("Ring", decimal("0", METRE), decimal("0.05", METRE), decimal("0.001", METRE))
    scene.carry_magnet("M", decimal("1", AMPERE_METRE_SQUARED), magnet.id)
    return scene


def test_a_ring_has_a_circuits_page_with_its_ledger(window):
    window.open_scene(induction_scene())
    for _ in range(40):
        window.step_once()
    assert offered(window, "circuits")
    assert "Tier 11b" in window.windowTitle()  # a scene by hand is named for its latest tier
    found = readings.induction(window.scene)
    panel = window.induction_panel
    assert panel.rings.rowCount() == len(found["rings"]) == 1
    assert panel.ledger.rowCount() == 5
    assert ("balances" in panel.verdict.text()) == found["ledger"]["kept"]
    assert window.scene_view() is not window.systems_view  # induction is no system to draw


def test_a_scene_without_these_has_none_of_the_pages(window):
    window.load_preset("BALL_DROP")
    window.step_once()
    for key in ("oscillation", "systems", "charges", "circuits"):
        assert not offered(window, key)
    assert window.turning_note.isHidden()


def test_the_universe_section_resets_to_ours_and_the_view_names_every_bend(window):
    window.load_preset("BALL_BOUNCES_LOWER")
    assert window.time_bar.bent.isHidden() and window.bent_badge.isHidden()
    assert window.bend("A7.6", "-1 to 2") is not False
    assert not window.time_bar.bent.isHidden() and "A7.6" in window.time_bar.bent.text()
    assert not window.bent_badge.isHidden() and "A7.6" in window.bent_badge.text()
    assert window.time_bar.minimumSizeHint().width() < 1000  # a bend does not widen the bar
    assert window.universe_panel.ours_button.isEnabled()
    tab = window.side_tabs.tabBar().tabTextColor(window.side_titles.index("Universe"))
    assert tab.name() == BENT
    window.universe_panel.ours_button.click()
    assert window.scene.bends() == {}
    assert window.time_bar.bent.isHidden() and window.bent_badge.isHidden()
    assert not window.universe_panel.ours_button.isEnabled()
    assert (
        not window.side_tabs.tabBar().tabTextColor(window.side_titles.index("Universe")).isValid()
    )


def test_a_scene_on_the_ground_names_the_bound_a5_27_leaves_out(window):
    window.load_preset("MASSES_FALL_TOGETHER")
    window.step_once()
    note = window.turning_note
    assert not note.isHidden() and "A5.27" in note.text()
    bound = max(
        b["turning_left_out"]["value"]
        for b in readings.snapshot(window.scene)["objects"]
        if b.get("turning_left_out")
    )
    assert f"{bound:.3g}" in note.text()
    assert "Left out (A5.27)" in window.environment_panel.turning_note.text()
