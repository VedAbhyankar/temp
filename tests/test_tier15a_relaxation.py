"""Tier 15a re-opens Tier 13b's A13.16 (item 112): a planet's pull is accepted in a relativistic
scene where the weak field holds (A15a.1), and refused where the next order it leaves out,
(G M / r c^2)^2, lies past the model tolerance (A15a.3)."""

import pytest

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, Quantity
from engine.tier13b_relativity.spacetime import C
from engine.tier5_gravitation import units
from simulation import relativity
from simulation.scene import Scene


def test_a_planets_weak_field_is_accepted_in_a_relativistic_scene():
    scene = Scene(axes=2)
    scene.set_relativity(True)
    scene.set_planet("earth")  # A13.16 relaxed: the Earth's next order is 5e-19, inside 1e-3
    assert "planet" in scene.fields()
    assert scene.planet_refusal("earth") is None


def test_a_strong_planet_field_is_refused_past_the_model_tolerance(monkeypatch):
    radius = units.EARTH_GM / (Quantity(0.05, DIMENSIONLESS) * C * C)  # GM/(r c^2) = 0.05
    monkeypatch.setitem(units.PLANETS, "dense", (units.EARTH_GM, radius))
    monkeypatch.setitem(units.SIDEREAL_RATES, "dense", units.SIDEREAL_RATES["earth"])  # A5.27
    scene = Scene(axes=2)
    scene.set_relativity(True)
    with pytest.raises(relativity.RelativityError, match="A15a.3"):  # next order 2.5e-3 > 1e-3
        scene.set_planet("dense")


def test_a_planet_past_the_weak_field_is_refused_by_its_own_check(monkeypatch):
    radius = units.EARTH_GM / (Quantity(0.6, DIMENSIONLESS) * C * C)  # GM/(r c^2) = 0.6
    monkeypatch.setitem(units.PLANETS, "collapsed", (units.EARTH_GM, radius))
    monkeypatch.setitem(units.SIDEREAL_RATES, "collapsed", units.SIDEREAL_RATES["earth"])  # A5.27
    scene = Scene(axes=2)
    scene.set_relativity(True)
    with pytest.raises(relativity.RelativityError, match="A15a.1"):
        scene.set_planet("collapsed")
