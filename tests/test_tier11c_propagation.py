"""Tier 11c: every interaction a scene computes at once declares its crossing ratio, and is
flagged with its assumption named past the model tolerance (A11.52)."""

from mathematics.core.quantity import METRE, METRE_PER_SECOND, decimal
from mathematics.geometry.vector import Vector
from mathematics.core.units_dynamics import KILOGRAM
from physics.electromagnetism.fields_that_move.units import COULOMB
from simulation.observables import readings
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


def test_a_push_down_a_chain_crosses_it_at_the_speed_of_sound_and_flags_a_rigid_rod():
    scene = Scene()
    find_preset("PUSH_A_LONG_ROD").build(scene)
    (row,) = readings.propagation(scene)
    assert row["assumption"] == "A7.21" and row["flagged"] and not row["kept"]
    assert abs(row["speed_m_per_s"] - 5.0) < 1e-9  # a sqrt(k / m) at 50 masses over 5 m
    assert abs(row["size_m"] - 5.0) < 1e-9  # the chain's length
    assert 0.45 < row["crossing_ratio"] < 0.55  # 1 s of sound over the 2.04 s of the first blow
    assert "dv L / c_s = 0.001 m" in row["measure"] and "sound crosses" in row["reason"]


def test_driven_charges_in_the_retarded_formulation_make_no_assumption_of_action_at_once():
    scene = Scene()
    find_preset("RETARDED_NEWS").build(scene)
    for _ in range(30):
        scene.step()
    (row,) = readings.propagation(scene)
    assert row["assumption"] == "A11.49" and not row["kept"] and not row["flagged"]
    assert 0.0999 < row["crossing_ratio"] < 0.1001  # v / c, the mover at a tenth of light's
    scene.set_field_formulation("instantaneous")
    (row,) = readings.propagation(scene)
    assert row["kept"] and row["flagged"] and "acting at once fails (A11.52)" in row["reason"]


def test_the_retarded_pull_spreads_two_equal_stars_by_4_pi_v_over_c_and_a_planet_far_less():
    scene = Scene()
    find_preset("GRAVITY_AT_LIGHT_SPEED").build(scene)
    (row,) = readings.propagation(scene)
    assert "= 0.000883 of its separation an orbit" in row["measure"]  # 4 pi 21064 m/s / c
    scene = Scene()
    scene.set_axes(2)
    scene.set_gravitation(True)
    for name, x, v, m in (("Sun", "0", "0", "1.989e30"), ("Earth", "1.496e11", "29780", "5.972e24")):
        scene.add_body(
            name,
            x=Vector(decimal(x, METRE), decimal("0", METRE)),
            v=Vector(decimal("0", METRE_PER_SECOND), decimal(v, METRE_PER_SECOND)),
            mass=decimal(m, KILOGRAM),
        )
    (row,) = readings.propagation(scene)
    assert "= 7.5e-09 of its separation" in row["measure"]  # 8 pi m1 m2 V / (M^2 c), not 4 pi v / c
