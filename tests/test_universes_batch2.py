"""Universes of batch 2: a G that changes in time (A5.2), inertia that depends on direction,
Aristotle's world, a space of four axes. Each bends one assumption with scene.bend (A0.43)."""

import math

import pytest

from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    DIMENSIONLESS,
    Dimension,
    decimal,
)
from mathematics.geometry.vector import Vector, Vector2
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from physics.gravitation.fields import PER_SECOND
from simulation import presets
from simulation.observables import readings
from simulation.scene import Scene


def _orbit(rate):
    """A 1 kg body on a circular orbit 1 m from 10¹⁰ kg, G changing at `rate` per second."""
    scene = Scene(axes=2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    scene.bend("A5.2", decimal(rate, PER_SECOND))
    scene.add_body("Heavy body", x=Vector2(0.0 * METRE, 0.0 * METRE),
                   v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                   mass=decimal("1e10", KILOGRAM))  # fmt: skip
    scene.add_body("Light body", x=Vector2(decimal("1", METRE), 0.0 * METRE),
                   v=Vector2(0.0 * METRE_PER_SECOND, decimal("0.81696", METRE_PER_SECOND)),
                   mass=decimal("1", KILOGRAM))  # fmt: skip
    return scene


def _gap(scene):
    x = {o.name: o.particle.x for o in scene.objects()}
    d = x["Light body"] - x["Heavy body"]
    return math.sqrt(d.dot(d).value)


def test_a_growing_g_shrinks_an_orbit_as_1_over_g_keeping_angular_momentum_not_energy():
    # A central pull keeps h = r v_t whatever G does; slowly, the orbit stays round and
    # G M r = h², so r G is kept: r = exp(-rate t) m (the adiabatic invariant)
    scene = _orbit("0.02")
    rows = {row["law"]: row for row in readings.laws(scene)}
    assert rows["energy"]["bent"] == ["A5.2"] and not rows["energy"]["expected"]
    assert rows["angular momentum"]["expected"] and rows["momentum"]["expected"]
    for _ in range(1000):
        scene.step()
    assert _gap(scene) == pytest.approx(math.exp(-0.2), rel=0.02)  # 0.8187 m
    assert all(row["verdict"] == "kept" for row in readings.laws(scene) if row["expected"])


def test_the_start_energy_is_read_with_g_as_it_was_at_the_start():
    # ½ m v² - G0 M m / r at t = 0: 0.5 × 0.81696² - 6.6743e-11 × 1e10 = -0.333718 J,
    # whatever G has grown to since (A5.2 bent)
    scene = _orbit("0.02")
    for _ in range(100):
        scene.step()
    start = readings.system(scene)["mechanical_start"]
    assert start["value"] == pytest.approx(0.5 * 0.81696**2 - 0.66743, abs=1e-5)


def test_g_bends_only_within_its_range_and_refuses_a_planet():
    scene = Scene(axes=2)
    with pytest.raises(ValueError, match="A5.2"):
        scene.bend("A5.2", decimal("2", PER_SECOND))
    scene.bend("A5.2", decimal("0.02", PER_SECOND))
    with pytest.raises(ValueError, match="A5.2") as refusal:
        scene.set_planet("earth")
    assert "A5.2" in readings.assumptions_behind(refusal.value)
    scene.unbend("A5.2")
    assert scene.bends() == {}


def test_lunar_laser_ranging_excludes_dirac_and_the_growing_g_and_keeps_ours():
    preset = presets.find_preset("GROWING_G")
    scene = presets.load(preset)
    assert scene.bends() == {"A5.2": scene.rule("A5.2")} and scene.rule("A5.2").value == 0.02
    rows = readings.evidence(scene, preset)
    assert [row["verdict"] for row in rows] == ["disagrees", "disagrees", "agrees"]
    assert rows[1]["separation"] == pytest.approx(81.04, abs=0.01)  # (7.253e-11 + 4e-13) / 9e-13


def _four_axes(speed):
    """A 1 kg body 1 m from 10¹⁰ kg along x, launched along w, in a space of four axes."""
    scene = Scene(axes=2)
    scene.bend("A1.14", 4)
    scene.set_axes(4)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_integrator("velocity verlet")
    scene.set_gravitation(True)
    zero, still = 0.0 * METRE, 0.0 * METRE_PER_SECOND
    scene.add_body("Heavy body", x=Vector(zero, zero, zero, zero),
                   v=Vector(still, still, still, still), mass=decimal("1e10", KILOGRAM))  # fmt: skip
    scene.add_body("Light body", x=Vector(decimal("1", METRE), zero, zero, zero),
                   v=Vector(still, still, still, decimal(speed, METRE_PER_SECOND)),
                   mass=decimal("1", KILOGRAM))  # fmt: skip
    return scene


def test_in_four_axes_gravitation_falls_as_1_over_r_cubed_and_a_slow_orbit_spirals_in():
    # Gauss in four axes: the pull spreads over 2π² r³, so G M m (1 m) / r³; then
    # r̈ = (L² - K) / r³ and r² = 1 - (K - L²) t² / r0², K = 0.66743, L = 0.8088 m²/s
    scene = _four_axes("0.8088")
    assert scene.axes == 4 and scene.bends() == {"A1.14": 4}
    rows = {row["law"]: row for row in readings.laws(scene)}
    assert all(row["expected"] for row in rows.values())
    for _ in range(200):
        scene.step()
    assert _gap(scene) ** 2 == pytest.approx(1 - 0.0132726 * 4, abs=1e-4)  # 0.97309 m at 2 s
    x = {o.name: o.particle.x for o in scene.objects()}["Light body"]
    assert x[1].value == 0.0 and x[2].value == 0.0  # the orbit keeps the x-w plane
    verdicts = {row["law"]: row["verdict"] for row in readings.laws(scene)}
    assert verdicts["energy"] == verdicts["momentum"] == "kept"  # read in a plane alone: L
    assert verdicts["angular momentum"] == "undecided"


def test_four_axes_are_refused_in_ours_and_keep_gausss_power():
    scene = Scene(axes=2)
    with pytest.raises(ValueError, match="A1.14"):
        scene.set_axes(4)
    scene = _four_axes("0.81696")
    with pytest.raises(ValueError, match="Gauss"):
        scene.bend("A5.3", 2)
    with pytest.raises(ValueError, match="A1.14"):
        scene.unbend("A1.14")
    zero, still = 0.0 * METRE, 0.0 * METRE_PER_SECOND
    scene.add_object("Marker", x=Vector(zero, zero, zero, zero),
                     v=Vector(still, still, still, still),
                     a=Vector(*[0.0 * METRE / SECOND / SECOND] * 4))  # fmt: skip
    with pytest.raises(ValueError, match="A1.14"):
        scene.step()  # four axes step bodies with a mass under pushes and gravitation alone


RESISTANCE = Dimension(mass=1, time=-1)  # kg/s: Aristotle's medium, a force over a speed


def _aristotle():
    """Two stones thrown alike at 10 m/s along x and y, in a medium of 10 kg/s (A2.3 bent)."""
    scene = Scene(axes=2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.set_planet("earth")
    scene.bend("A2.3", decimal("10", RESISTANCE))
    for name, mass, x in (("Light stone", "1", "0"), ("Heavy stone", "2", "1")):
        scene.add_body(name, x=Vector2(decimal(x, METRE), decimal("10", METRE)),
                       v=Vector2(decimal("10", METRE_PER_SECOND), decimal("10", METRE_PER_SECOND)),
                       mass=decimal(mass, KILOGRAM))  # fmt: skip
    return scene


def test_in_aristotles_world_a_thrown_stone_falls_straight_down_the_heavier_twice_as_fast():
    # v = F / R at every moment: the throw is gone at once, and the weight m g drives the
    # stone down at m g / R, constant; g is the Earth's real pull 10 m up (A2.3 bent)
    scene = _aristotle()
    rows = {row["law"]: row for row in readings.laws(scene)}
    assert all(rows[law]["bent"] == ["A2.3"] for law in ("energy", "momentum"))
    for _ in range(100):
        scene.step()
    x = {o.name: o.particle.x for o in scene.objects()}
    v = {o.name: o.particle.v for o in scene.objects()}
    g = 9.80665  # within 0.3% of the Earth's pull anywhere on its surface
    # no flight: each falls along the line to the Earth's centre, 1 m / 6371 km off vertical at x = 1
    assert x["Light stone"][0].value == 0.0
    assert x["Heavy stone"][0].value == pytest.approx(1.0 - 1.96 / 6.371e6, abs=1e-8)
    assert v["Light stone"][1].value == pytest.approx(-g / 10, rel=3e-3)
    assert v["Heavy stone"][1].value == pytest.approx(2 * v["Light stone"][1].value, rel=1e-6)
    assert 10 - x["Light stone"][1].value == pytest.approx(g / 10, rel=3e-3)  # 1 s at m g / R


def test_aristotles_law_refuses_what_it_cannot_step():
    scene = _aristotle()
    with pytest.raises(ValueError, match="A2.3"):
        scene.set_gravitation(True)
    with pytest.raises(ValueError, match="A2.3"):
        scene.bend("A2.3", decimal("-1", RESISTANCE))
    scene.unbend("A2.3")
    assert scene.bends() == {}


def test_galileos_folio_107v_refutes_aristotles_equal_distances_in_equal_times():
    preset = presets.find_preset("ARISTOTLES_WORLD")
    scene = presets.load(preset)
    assert scene.run()
    rows = readings.evidence(scene, preset)
    assert rows[0]["prediction"]["value"] == pytest.approx(1.0, abs=1e-6)  # d as t, from the run
    assert rows[0]["verdict"] == "disagrees" and rows[0]["separation"] > 270
    assert rows[1]["verdict"] == "in tension"  # Newton's 2 at 3.9 sigma of the scatter's sigma


def _directional(anisotropy):
    """1 kg bodies pushed with 1 N along x, along y and at 45°, inertia m (1 + δ) along y."""
    scene = Scene(axes=2)
    scene.set_step_size(decimal("0.01", SECOND))
    scene.bend("A2.21", decimal(anisotropy, DIMENSIONLESS))
    half = decimal("0.70710678118654752", NEWTON)
    pushes = {
        "Along x": (decimal("1", NEWTON), 0.0 * NEWTON),
        "Along y": (0.0 * NEWTON, decimal("1", NEWTON)),
        "At 45 degrees": (half, half),
    }
    for row, (name, push) in enumerate(pushes.items()):
        body = scene.add_body(name, x=Vector2(0.0 * METRE, decimal(str(row), METRE)),
                              v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                              mass=decimal("1", KILOGRAM))  # fmt: skip
        scene.set_force(body.id, "push", Vector2(*push))
    return scene


def test_with_inertia_heavier_along_y_a_push_at_45_degrees_accelerates_at_33_7_degrees():
    # a = M⁻¹ F, M = m (1 + δ ŷŷ): along y the push gives 1 N / 1.5 kg = 0.66667 m/s²; at
    # 45° a = (0.70711, 0.47140) m/s², at atan(1 / 1.5) = 33.69° (A2.21 bent)
    scene = _directional("0.5")
    rows = {row["law"]: row for row in readings.laws(scene)}
    assert rows["energy"]["bent"] == ["A2.21"]
    for _ in range(100):
        scene.step()
    v = {o.name: o.particle.v for o in scene.objects()}
    assert v["Along x"][0].value == pytest.approx(1.0, rel=1e-9)
    assert v["Along y"][1].value == pytest.approx(1 / 1.5, rel=1e-9)
    found = math.degrees(math.atan2(v["At 45 degrees"][1].value, v["At 45 degrees"][0].value))
    assert found == pytest.approx(math.degrees(math.atan(1 / 1.5)), abs=1e-6)  # 33.69°
    with pytest.raises(ValueError, match="A2.21"):
        scene.bend("A2.21", decimal("2", DIMENSIONLESS))
