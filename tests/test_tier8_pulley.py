"""Tier 8's pulley (A8.26, A8.27): a string over a wheel holds its length, the rate of each leg
has a range that contains zero at every step, and Atwood's machine falls at the closed form.

Each test runs the scene's own steps (scene.step) and reads the bodies' ranges; the legs and
rates are computed here over the ranged positions and velocities, apart from the solver's rows.
"""

import math

from engine.tier0_kinematics_scalar.quantity import METRE, decimal
from engine.tier1_vectors.vector import Vector
from engine.tier7_collision.narrow import length
from simulation.presets import tier8_history
from simulation.scene import Scene

G = 9.82022  # m/s^2: the planet's pull at the Earth's ground, the runs' value (A5.27)
R = 0.05  # m: the wheel's radius, the preset's
M_WHEEL = 8500 * math.pi * R * R * 0.01  # kg: a brass disc of 1 cm thickness
A_MASSIVE = G * 0.01 / (1.01 + M_WHEEL / 2)  # m/s^2: Atwood with I/R^2 = M/2
A_IDEAL = G * 0.01 / 1.01  # m/s^2: the ideal wheel


def _by_name(scene):
    return {obj.name: obj.particle for obj in scene.objects()}


def _vector(x, y):
    return Vector(decimal(str(x), METRE), decimal(str(y), METRE))


def _leg_rates(heavy, light, wheel):
    """Each leg's rate over the ranges: n_1 . v_1 - R w and n_2 . v_2 + R w (A8.27)."""
    t_1 = _vector(-R, 0.0)
    t_2 = _vector(R, 0.0)
    leg_1 = heavy.x - t_1
    leg_2 = light.x - t_2
    n_1 = (1.0 / length(leg_1)) * leg_1
    n_2 = (1.0 / length(leg_2)) * leg_2
    omega = wheel.omega
    radius = decimal(str(R), METRE)
    rate_1 = n_1.dot(heavy.v) - radius * omega
    rate_2 = n_2.dot(light.v) + radius * omega
    return (leg_1, leg_2), (rate_1, rate_2)


def test_atwood_with_massive_wheel_falls_at_the_closed_form_and_holds_its_string():
    scene = Scene()
    tier8_history.atwoods_machine(scene)
    by_name = _by_name(scene)
    heavy, light, wheel = by_name["Heavy weight"], by_name["Light weight"], by_name["String wheel"]
    for _ in range(2000):  # 2 s at 1 ms
        scene.step()
        legs, rates = _leg_rates(heavy, light, wheel)
        for rate in rates:  # the rate's range contains 0 at every step
            assert rate.lower <= 0.0 <= rate.upper, (scene.time, rate)
        total = length(legs[0]) + length(legs[1])  # the string's length, over the ranges
        assert total.lower <= 2.0 <= total.upper, (scene.time, total)  # L_0 = 1 m + 1 m (A8.26)
        assert abs(total.value - 2.0) < 1e-12, (scene.time, total)  # projection holds it nominally
    fall = heavy.v[1]  # the heavy weight's downward velocity at 2 s
    assert fall.lower <= -2.0 * A_MASSIVE <= fall.upper, fall


def test_atwood_with_ideal_wheel_falls_at_g_times_the_mass_difference():
    scene = Scene()
    scene.set_axes(2)
    scene.set_planet("earth")
    heavy_mass = tier8_history.ATWOOD_HEAVY
    light_mass = tier8_history.ATWOOD_LIGHT
    rim = tier8_history.ATWOOD_RIM
    from engine.tier6_rotation import shapes
    from engine.tier1_vectors.vector import Vector as V
    from simulation.presets.tier8 import STILL
    from engine.tier0_kinematics_scalar.quantity import SECOND

    scene.set_step_size(decimal("0.001", SECOND))
    heavy = scene.add_rigid_body("Heavy", x=V(decimal("-0.05", METRE), decimal("-1.0", METRE)),
                                 v=STILL, mass=heavy_mass, shape=shapes.Disc(rim))
    light = scene.add_rigid_body("Light", x=V(decimal("0.05", METRE), decimal("-1.0", METRE)),
                                 v=STILL, mass=light_mass, shape=shapes.Disc(rim))
    scene.add_pulley("String", heavy.id, V(decimal("-0.05", METRE), decimal("-1.0", METRE)),
                     light.id, V(decimal("0.05", METRE), decimal("-1.0", METRE)),
                     V(0.0 * METRE, 0.0 * METRE), decimal("0.05", METRE))
    scene.set_position_correction("projection")
    for _ in range(500):  # 0.5 s
        scene.step()
    fall = {obj.name: obj.particle for obj in scene.objects()}["Heavy"].v[1]
    expected = -0.5 * A_IDEAL
    assert fall.lower <= expected <= fall.upper, fall


G_HERE = 9.82022  # m/s^2, as above
THIRD = 1.0 / 3.0  # Amontons's greased third, the table's friction for both coefficients


def _amontons(width, weight):
    scene = Scene()
    tier8_history.amontons_string_and_weight(scene, width=str(width), weight=str(weight))
    return scene


def test_amontons_threshold_does_not_depend_on_the_contact_area():
    # the hanger's threshold is mu m_block = 0.33333 kg; 0.332 kg holds, 0.335 kg slides at
    # a = g (W - mu m) / (m + W) = 0.012259 m/s^2, so v(0.5 s) = 0.00613 m/s
    for width in (0.2, 0.05):  # contact areas 0.02 and 0.005 m^2
        held = _amontons(width, 0.332)
        block = {obj.name: obj.particle for obj in held.objects()}["Block"]
        for _ in range(500):
            held.step()
        assert abs(block.v[0].value) < 1e-3, (width, block.v[0])
        slid = _amontons(width, 0.335)
        block = {obj.name: obj.particle for obj in slid.objects()}["Block"]
        for _ in range(500):
            slid.step()
        expected = G_HERE * (0.335 - THIRD) / (1.0 + 0.335) * 0.5
        speed = block.v[0].value
        assert abs(speed - expected) < 0.05 * expected, (width, speed, expected)
