"""Universes of batch 2: a G that changes in time (A5.2), inertia that depends on direction,
Aristotle's world, a space of four axes. Each bends one assumption with scene.bend (A0.43)."""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    decimal,
)
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.fields import PER_SECOND
from simulation import presets, readings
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
