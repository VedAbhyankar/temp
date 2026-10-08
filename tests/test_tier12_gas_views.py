"""Tier 12 - the readings the sandbox draws of a gas: the speeds' histogram beside Maxwell and
Boltzmann's curve with its counting errors, and the gauges (pressure on each wall, temperature,
Z beside the equation of state). Plain numbers from simulation.gas_readings; viz draws them."""

import math

from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, decimal
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier12_thermodynamics.units import KELVIN
from simulation import gas_readings
from simulation.scene import Scene

ARGON = decimal("6.6335e-26", KILOGRAM)
DIAMETER = decimal("0.34e-9", METRE)


def scene_with_gas(axes=2, count=150, side="20e-9", steps=40, snapshots=True, **settings):
    scene = Scene(step_size=decimal("10e-12", SECOND))
    scene.set_axes(axes)
    size = Vector(*([decimal(side, METRE)] * axes))
    scene.add_gas("argon", count, size, decimal("273.15", KELVIN), ARGON, DIAMETER, 2,
                  settle=decimal("100e-12", SECOND), **settings)  # fmt: skip
    if snapshots:
        scene.set_gas_snapshots("argon", decimal("20e-12", SECOND))
    for _ in range(steps):
        scene.step()
    return scene


def test_the_histogram_counts_every_disc_and_its_curve_is_the_rayleigh_form_in_a_plane():
    scene = scene_with_gas(start="one speed")
    h = gas_readings.speed_histogram(scene, "argon")
    assert h["form"] == "Rayleigh" and h["count"] == 150 and sum(h["counts"]) == 150
    assert len(h["edges"]) == len(h["counts"]) + 1 and h["edges"][0] == 0.0
    assert all(abs(e - math.sqrt(n)) < 1e-12 for e, n in zip(h["errors"], h["counts"]))
    # the expected counts sum to the share below the top: all but a hair of the discs
    assert abs(sum(h["expected"]) - 150) < 0.1
    # Rayleigh: f(v) = (m v / k T) exp(-m v² / 2 k T), with the bin width, at a curve point
    m, k, kelvin = 6.6335e-26, 1.380649e-23, h["temperature"]
    width = h["edges"][1]
    point = h["curve"][30]
    density = m * point["speed"] / (k * kelvin) * math.exp(-m * point["speed"] ** 2 / (2 * k * kelvin))
    assert abs(point["count"] - 150 * width * density) < 1e-3 * 150 * width * density
    assert abs(point["high"] - point["count"] - math.sqrt(point["count"])) < 1e-12
    assert abs(h["peak"] - math.sqrt(k * kelvin / m)) < 1e-9  # the Rayleigh peak, √(k T / m)


def test_the_curve_is_maxwells_in_space_and_the_run_fills_the_histogram_to_it():
    scene = scene_with_gas(axes=3, count=300, side="9e-9", steps=50)
    h = gas_readings.speed_histogram(scene, "argon", bins=10)
    assert h["form"] == "Maxwell" and sum(h["counts"]) == 300
    m, k, kelvin = 6.6335e-26, 1.380649e-23, h["temperature"]
    width = h["edges"][1]
    point = h["curve"][40]
    v = point["speed"]
    maxwell = 4 * math.pi * (m / (2 * math.pi * k * kelvin)) ** 1.5 * v * v * math.exp(
        -m * v * v / (2 * k * kelvin))
    assert abs(point["count"] - 300 * width * maxwell) < 1e-3 * 300 * width * maxwell
    # after the meetings, each count lies within five counting errors of the curve's bin
    for n, expected in zip(h["counts"], h["expected"]):
        assert abs(n - expected) < 5 * math.sqrt(max(expected, 1.0)) + 1


def test_the_gauges_give_each_wall_the_temperature_and_z_beside_the_equation_of_state():
    scene = scene_with_gas()
    early = gas_readings.gauges(scene_with_gas(steps=3), "argon")
    assert early["walls"] == [] and early["z"] is None  # before the settling time
    g = gas_readings.gauges(scene, "argon")
    assert len(g["walls"]) == 4 and g["unit"] == "N/m"
    assert all(w["value"] > 0 and w["error"] > 0 for w in g["walls"])
    assert abs(g["temperature"] - 273.15) < 1e-9 and g["temperature_label"] == "proven"
    assert abs(g["temperature_now"] - 273.15) < 1e-6  # the energy is kept
    z = g["z"]
    assert z["model"] == "Henderson" and z["verdict"] in ("agrees", "undecided", "disagrees")
    assert z["where"] in ("the middle", "the whole box") and z["model_value"] > 1.0


def test_a_leaking_gas_has_no_pressure_and_its_temperature_now_counts_the_discs_inside():
    scene = Scene(step_size=decimal("10e-12", SECOND))
    scene.set_axes(2)
    size = Vector(decimal("12e-9", METRE), decimal("12e-9", METRE))
    scene.add_gas("argon", 80, size, decimal("273.15", KELVIN), ARGON, DIAMETER, 2,
                  settle=decimal("30e-12", SECOND))  # fmt: skip
    scene.set_gas_hole("argon", "right wall", Vector(decimal("2e-9", METRE)),
                       Vector(decimal("10e-9", METRE)))  # fmt: skip
    for _ in range(25):
        scene.step()
    g = gas_readings.gauges(scene, "argon")
    assert g["leaks"] and g["walls"] == [] and g["z"] is None
    h = gas_readings.speed_histogram(scene, "argon")
    assert 0 < h["count"] < 80 and sum(h["counts"]) == h["count"]  # some discs have left
    inside = scene.gas("argon").engine.velocities_inside()
    mean = sum(sum(c * c for c in v) for v in inside) * 6.6335e-26 / (2 * len(inside) * 1.380649e-23)
    assert abs(g["temperature_now"] - mean) < 1e-9 * mean
