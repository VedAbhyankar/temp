"""Tier 11a: the Lorentz force and the Boris step, its orbit in closed form."""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    Quantity,
    agrees,
)
from engine.tier1_vectors import angles
from engine.tier1_vectors.vector import Vector2, Vector3
from engine.tier5_gravitation.calculus import sqrt
from engine.tier11a_charge import closed_form, lorentz, magnetic
from engine.tier11a_charge.charged_world import Charge, ChargedWorld
from engine.tier11a_charge.units import (
    ALPHA_MASS,
    ELECTRON_MASS,
    ELEMENTARY_CHARGE,
    PROTON_MASS,
    TESLA,
    VOLT,
    VOLT_PER_METRE,
)

E_, P_ = ELEMENTARY_CHARGE, PROTON_MASS
ONE_TESLA = Quantity(1.0, TESLA)
FAST = Quantity(1e6, METRE_PER_SECOND)


def _v(*values):
    return (Vector2 if len(values) == 2 else Vector3)(
        *(Quantity(v, METRE_PER_SECOND) for v in values)
    )


def _m(*values):
    return (Vector2 if len(values) == 2 else Vector3)(*(Quantity(v, METRE) for v in values))


def _none(axes):
    return lambda at: (
        Vector3(*(Quantity(0.0, VOLT_PER_METRE),) * 3)
        if axes == 3
        else Vector2(Quantity(0.0, VOLT_PER_METRE), Quantity(0.0, VOLT_PER_METRE))
    )


def test_two_particles_leaving_one_place_in_opposite_directions_curve_to_opposite_sides():
    # The trigger from Tier 10: every L = T - U(q) bends both paths the same way at the start.
    protons = [
        Charge(P_, E_, _m(0.0, 0.0), _v(1e6, 0.0)),
        Charge(P_, E_, _m(0.0, 0.0), _v(-1e6, 0.0)),
    ]
    dt = 0.01 / (E_ * ONE_TESLA / P_)
    world = ChargedWorld(protons, dt, magnetic=[magnetic.UniformMagneticField(ONE_TESLA)],
                         interacting=False)  # fmt: skip
    for _ in range(40):
        world.step()
    (_, y1), (_, y2) = world.places
    assert y1.upper < 0.0 < y2.lower  # opposite sides
    for v in world.velocities():
        assert agrees(sqrt(v.dot(v)), FAST)  # the magnetic force keeps the speed (A11.6)


def test_the_lorentz_force_turns_a_proton_one_way_and_an_electron_the_other():
    zero = Vector2(Quantity(0.0, VOLT_PER_METRE), Quantity(0.0, VOLT_PER_METRE))
    on_proton = lorentz.lorentz_force(E_, _v(1e6, 0.0), zero, ONE_TESLA)
    on_electron = lorentz.lorentz_force(-E_, _v(1e6, 0.0), zero, ONE_TESLA)
    assert agrees(on_proton[1], -(E_ * FAST * ONE_TESLA)) and on_electron[1].lower > 0.0
    twisted = Vector3(Quantity(0.3, TESLA), Quantity(-1.1, TESLA), Quantity(0.7, TESLA))
    power = lorentz.magnetic_power(E_, _v(2e5, -3e5, 7e5), twisted)
    assert power.lower <= 0.0 <= power.upper  # it does no work (A11.6)


def test_a_cyclotron_orbit_lies_within_borises_proven_errors():
    radius, omega, period = closed_form.cyclotron(E_, P_, ONE_TESLA, FAST)
    assert agrees(radius, Quantity(1.04397e-2, METRE, radius=1e-7))
    frequency = 1.0 / period
    assert agrees(frequency, Quantity(15.2452e6, frequency.dimension, radius=1e2))
    dt = 0.01 / omega
    x, v = _m(0.0, 0.0), _v(1e6, 0.0)
    for _ in range(628):  # one turn is 628.3 steps
        x, v = lorentz.boris_step(x, v, E_, P_, _none(2), lambda at: ONE_TESLA, dt)
    place, velocity = lorentz.boris_orbit(_m(0.0, 0.0), _v(1e6, 0.0), E_, P_, ONE_TESLA, dt, 628)
    assert all(agrees(a, b) for a, b in zip(x, place))
    assert all(agrees(a, b) for a, b in zip(v, velocity))
    lag = lorentz.boris_phase_error(Quantity(0.01)) * (2.0 * angles.PI / 0.01)
    assert agrees(lag, Quantity(-5.2359e-5, radius=1e-9))  # a turn's lag in radians
    assert agrees(lorentz.boris_radius_factor(Quantity(0.01)) - 1.0, Quantity(1.25e-5, radius=1e-9))


def test_a_proton_at_thirty_degrees_to_one_tesla_runs_a_helix():
    angle = angles.degrees(Quantity(30.0))
    radius, pitch = closed_form.helix(E_, P_, ONE_TESLA, FAST, angle)
    assert agrees(radius, Quantity(5.2198e-3, METRE, radius=1e-7))
    assert agrees(pitch, Quantity(56.806e-3, METRE, radius=1e-6))
    field = Vector3(Quantity(0.0, TESLA), Quantity(0.0, TESLA), ONE_TESLA)
    v0 = FAST * Vector3(angles.sin(angle), Quantity(0.0), angles.cos(angle))
    dt = 0.01 / (E_ * ONE_TESLA / P_)
    x, v = _m(0.0, 0.0, 0.0), v0
    for _ in range(300):
        x, v = lorentz.boris_step(x, v, E_, P_, _none(3), lambda at: field, dt)
    place, _ = lorentz.boris_orbit(_m(0.0, 0.0, 0.0), v0, E_, P_, field, dt, 300)
    assert all(agrees(a, b) for a, b in zip(x, place))
    assert agrees(x[2], 300.0 * dt * v0[2])  # Boris keeps the velocity along B exactly


def test_in_crossed_fields_an_electron_and_a_proton_drift_together_at_e_over_b():
    electric = Vector3(Quantity(0.0, VOLT_PER_METRE), Quantity(1000.0, VOLT_PER_METRE),
                       Quantity(0.0, VOLT_PER_METRE))  # fmt: skip
    field = Vector3(Quantity(0.0, TESLA), Quantity(0.0, TESLA), Quantity(0.01, TESLA))
    heights = []
    for charge, mass in ((-E_, ELECTRON_MASS), (E_, P_)):
        drift, height = closed_form.crossed_fields(charge, mass, electric, field)
        assert agrees(drift[0], Quantity(1e5, METRE_PER_SECOND)) and agrees(
            drift[1], 0.0 * drift[1]
        )
        heights.append(height)
        # Boris in the drifting frame is Boris in B alone: the run is the drift plus that orbit.
        dt = 0.01 / (abs(charge) * field[2] / mass)
        rest = _v(0.0, 0.0, 0.0)
        v_half = lorentz.boris_velocity(rest, charge, mass, electric, field, 0.5 * dt)
        x, v = _m(0.0, 0.0, 0.0), v_half
        for _ in range(200):
            x, v = lorentz.boris_step(x, v, charge, mass, lambda at: electric, lambda at: field, dt)
        turn, _ = lorentz.boris_orbit(
            _m(0.0, 0.0, 0.0), v_half - drift, charge, mass, field, dt, 200
        )
        expected = (200.0 * dt) * drift + turn
        assert all(agrees(a, b) for a, b in zip(x, expected))
    assert agrees(heights[0], Quantity(0.1137e-3, METRE, radius=1e-7))
    assert agrees(heights[1], Quantity(0.2088, METRE, radius=1e-4))


def test_the_bottle_and_the_nucleus_in_closed_form():
    cone = closed_form.loss_cone(Quantity(4.0))
    assert agrees(cone, angles.degrees(Quantity(30.0)))
    turning = closed_form.mirror_turning_field(ONE_TESLA, angles.degrees(Quantity(45.0)))
    assert agrees(turning, Quantity(2.0, TESLA))
    energy = 5e6 * E_ * Quantity(1.0, VOLT)  # 5 MeV
    speed = sqrt(2.0 * energy / ALPHA_MASS)
    gold = 79.0 * E_
    head_on = closed_form.closest_approach(2.0 * E_, gold, ALPHA_MASS, speed, angles.PI)
    assert agrees(head_on, Quantity(45.503e-15, METRE, radius=1e-18))
    deflection = closed_form.rutherford_angle(2.0 * E_, gold, ALPHA_MASS, speed, 0.5 * head_on)
    assert agrees(deflection, angles.degrees(Quantity(90.0)))  # b = d0/2 turns it by 90 degrees


def test_each_charges_speed_is_read_against_light():
    world = ChargedWorld(
        [Charge(P_, E_, _m(0.0, 0.0), _v(1e6, 0.0))],
        Quantity(1e-11, METRE / METRE_PER_SECOND),
        magnetic=[magnetic.UniformMagneticField(ONE_TESLA)],
    )
    (beta,) = world.betas()
    assert agrees(beta, Quantity(3.33564e-3, radius=1e-8))
    slip = 1.0 - sqrt(1.0 - beta * beta)  # 1 - 1/gamma, the period's Newtonian shortfall
    assert agrees(slip, Quantity(5.5633e-6, radius=1e-9))
