"""Tier 11b's presets: each is built by the Scene's public calls, runs to its stop, has an explainer with its sections
in order, and gives the figures its explainer quotes."""

import ast
import inspect

import pytest

from simulation import presets
from simulation.presets.tier11b import TIER11B_PRESETS

SECTIONS = ("### The question", "### The calculator's answer", "### In the scene", "### Look",
            "### What it shows", "### Try", "### Build it yourself", "### Sources")  # fmt: skip


def scene_of(key, until=None):
    scene = presets.load(presets.find_preset(key))
    if until is not None:
        scene.run(limit=until)
    else:
        scene.run()
    return scene


def current(scene, ring):
    return scene.induction().rings[ring].ring.current.value


@pytest.mark.parametrize("preset", TIER11B_PRESETS, ids=lambda preset: preset.key)
def test_each_preset_is_built_by_public_calls_and_explained_in_its_sections(preset):
    tree = ast.parse(inspect.getsource(preset.build).lstrip())
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            assert not (node.value.id == "scene" and node.attr.startswith("_")), preset.key
    positions = [preset.explainer.find(section) for section in SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions), preset.key


def test_the_ring_s_current_is_largest_at_half_a_radius_and_turns_over_as_the_magnet_passes():
    from engine.tier0_kinematics_scalar.quantity import SECOND, decimal

    scene = presets.load(presets.find_preset("MAGNET_THROUGH_A_RING"))
    scene.run(limit=decimal("0.125", SECOND))
    coming = current(scene, "Ring")
    assert coming == pytest.approx(-0.125157, abs=2e-6)  # EMF/R = 0.12516 A at x = a/2, a time constant behind
    scene.run(limit=decimal("0.175", SECOND))
    assert current(scene, "Ring") == pytest.approx(0.125157, abs=2e-6)  # the same size, the other way
    scene.run()
    assert scene.stopped and scene.induction().ledger()["kept"]


def test_faradays_galvanometer_pulses_one_way_at_make_and_the_other_at_break():
    from engine.tier0_kinematics_scalar.quantity import SECOND, decimal

    scene = presets.load(presets.find_preset("FARADAYS_RING_1831"))
    seen = []
    for stop in ("0.0001", "0.0019", "0.0021"):
        scene.run(limit=decimal(stop, SECOND))
        seen.append(current(scene, "Galvanometer's coil"))
    assert seen[0] == pytest.approx(-0.0181, abs=2e-4) and seen[2] == pytest.approx(0.0182, abs=2e-4)
    assert abs(seen[1]) < 1e-3 * abs(seen[0])  # still while the battery's current is steady
    assert current(scene, "Battery's coil") == pytest.approx(0.2082, abs=2e-4)


def test_one_magnet_of_levin_s_measured_393_mt_leaves_the_pipe_at_19_04_s_beside_his_22_9_s_undecided():
    from simulation.presets.tier11b import stack_moment

    # Levin's eq. (12) times h: p = 2 pi B r^2 sqrt(h^2 + r^2)/mu0 with B = 393 mT, r = h = 6.35 mm
    assert stack_moment(1).value == pytest.approx(0.71154, abs=1e-5)
    scene = scene_of("COPPER_PIPE_BRAKE")
    assert scene.stopped
    assert scene.time.value == pytest.approx(19.04, abs=0.01)
    (theory, prediction, measurement), = presets.find_preset("COPPER_PIPE_BRAKE").evidence(scene)
    assert measurement.sigma is None  # Levin's 22.9 s is a statement: no verdict (A0.40)
    assert prediction.value == pytest.approx(19.04, abs=0.01)


def test_the_point_dipole_s_stacks_take_nearly_two_and_three_times_as_long():
    from simulation.presets.tier11b import stack_moment

    scene = scene_of("COPPER_PIPE_STACKS")
    rows = presets.find_preset("COPPER_PIPE_STACKS").evidence(scene)
    times = [prediction.value for _, prediction, _ in rows]
    # the time goes as p^2/M: each stack's moment from its own measured face field, its mass n times one's
    for n in (2, 3):
        expected = (stack_moment(n).value / stack_moment(1).value) ** 2 / n
        assert times[n - 1] / times[0] == pytest.approx(expected, rel=1e-3)
    measured = [measurement.value.value for _, _, measurement in rows]
    assert measured == [22.9, 26.7, 23.7]  # Levin's times barely move: the point dipole breaks down for a stack


def test_the_bar_slows_as_e_to_the_minus_t_over_a_tenth_of_a_second_and_its_heat_is_kept():
    scene = scene_of("BAR_ON_RAILS")
    bar = next(o for o in scene.objects() if o.name == "Bar")
    assert bar.particle.v[0].value == pytest.approx(2.0 * 0.1353352832, rel=1e-3)  # v0 e^(-2) at 0.2 s
    ledger = scene.induction().ledger()
    assert ledger["kept"] and ledger["heat"].value == pytest.approx(0.196442, abs=1e-6)


def test_with_lenz_reversed_the_current_runs_away_and_the_ledger_breaks():
    scene = scene_of("LENZ_REVERSED")
    ledger = scene.induction().ledger()
    assert not ledger["kept"] and ledger["what if"] == ["Lenz's law reversed (A11.21)"]
    assert abs(current(scene, "Ring")) > 1e5  # from microamperes to a megaampere in 3 ms
