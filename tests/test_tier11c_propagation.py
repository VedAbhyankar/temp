"""Tier 11c: every interaction a scene computes at once declares its crossing ratio, and is
flagged with its assumption named past the model tolerance (A11.52)."""

from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, decimal
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier11c_fields_that_move.units import COULOMB
from simulation import readings
from simulation.presets import find_preset
from simulation.scene import Scene


def test_the_earth_and_sun_cross_in_a_ten_thousandth_of_their_time_and_keep_a5_1():
    scene = Scene()
    find_preset("BINARY_STARS").build(scene)
    (row,) = readings.propagation(scene)
    assert row["assumption"] == "A5.1" and row["kept"] and not row["flagged"]
    assert 1.40e-4 < row["crossing_ratio"] < 1.41e-4  # v_rel / c: 42.1 km/s against c
    assert "estimated" in row["measure"]


def _charges_at(speed):
    scene = Scene()
    scene.set_axes(2)
    still = decimal("0", METRE_PER_SECOND)
    for name, x, v in (("one", "-0.5", still), ("two", "0.5", decimal(speed, METRE_PER_SECOND))):
        body = scene.add_body(
            name,
            Vector(decimal(x, METRE), decimal("0", METRE)),
            Vector(still, v),
            decimal("1", KILOGRAM),
        )
        scene.set_charge(body.id, decimal("1e-6", COULOMB))
    return scene


def test_a_charge_at_a_tenth_of_light_flags_coulombs_instantaneous_push():
    (row,) = readings.propagation(_charges_at("29979245.8"))
    assert row["assumption"] == "A11.8" and row["flagged"]
    assert abs(row["crossing_ratio"] - 0.1) < 1e-12  # (l / c) / (l / v) = v / c
    assert "A11.8 fails (A11.52)" in row["reason"]


def test_a_slow_charge_keeps_it():
    (row,) = readings.propagation(_charges_at("1"))
    assert not row["flagged"] and row["crossing_ratio"] < 1e-8
