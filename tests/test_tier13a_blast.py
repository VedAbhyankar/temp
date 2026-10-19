"""The strong point blast (Tier 13a, A13a.4.1) and a blast in the Scene's gas (A12.105)."""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, Quantity
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier12_thermodynamics.units import KELVIN
from engine.tier13a_continuum import blast
from simulation import film_readings, gas_readings
from simulation.scene import Scene


def test_the_strong_blasts_exponent_is_two_over_d_plus_two():
    assert [blast.exponent(d) for d in (1, 2, 3)] == [2 / 3, 0.5, 0.4]
    with pytest.raises(ValueError):
        blast.exponent(4)


def test_the_scale_has_the_units_of_a_length_and_grows_as_the_exponent_says():
    one = blast.scale(1.0, 1.0, 1.0, 2)
    assert blast.scale(1.0, 1.0, 4.0, 2) == pytest.approx(2.0 * one)  # t^(1/2) in a plane
    assert blast.scale(16.0, 1.0, 1.0, 2) == pytest.approx(2.0 * one)  # E^(1/4)
    with pytest.raises(ValueError):
        blast.scale(-1.0, 1.0, 1.0, 2)


def _gas_with_a_blast():
    scene = Scene()
    scene.set_axes(2)
    scene.set_step_size(Quantity(2e-13, SECOND))
    side = Quantity(30e-9, METRE)
    scene.add_gas("argon", 1500, Vector(side, side), Quantity(300.0, KELVIN),
                  Quantity(6.6335209e-26, KILOGRAM), Quantity(3.4e-10, METRE), seed=3)  # fmt: skip
    scene.set_gas_blast("argon", Quantity(1e-12, SECOND), 20, 8.0, Quantity(2e-13, SECOND))
    return scene


def test_a_blast_gives_the_named_share_of_the_energy_and_the_books_close():
    scene = _gas_with_a_blast()
    gas = scene.gas("argon")
    before = gas.engine.energy().value
    while scene.time.value < 1.1e-12:
        scene.step()
    after = gas.engine.energy().value
    assert gas.blast_energy == pytest.approx(8.0 * before, rel=1e-9)
    assert after - before == pytest.approx(gas.engine.pushed, rel=1e-9)  # A12.101: the work booked


def test_the_rings_hold_every_disc_inside_the_circle_and_the_shock_is_read():
    scene = _gas_with_a_blast()
    while scene.time.value < 4e-12:
        scene.step()
    gas = scene.gas("argon")
    assert gas.blast_log, "the rings are read every spacing from the blast on"
    rings = gas.blast_log[-1][1]
    width, density = rings["ring width"], rings["density"]
    mean = gas.count / (30e-9) ** 2
    counted = sum(d * mean * math.pi * ((k + 1) ** 2 - k**2) * width * width
                  for k, d in enumerate(density))  # fmt: skip
    inside = sum(math.dist(gas.place(i)[:2], (15e-9, 15e-9)) < 15e-9 for i in range(gas.count))
    assert counted == pytest.approx(inside, abs=0.5)  # every disc inside the circle, once
    found = gas_readings.blast(scene, "argon")
    assert found["law exponent"] == 0.5
    assert any(r is not None for _, r in found["track"])
    frame = film_readings.gas_frame(scene, "argon")
    assert len(frame["places_m"]) == gas.count and frame["blast"]["law exponent"] == 0.5
