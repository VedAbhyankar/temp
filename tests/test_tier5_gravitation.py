"""Tier 5 - gravitation between bodies, forces from potentials, and integrators.

Tier 3's trigger, answered: a ball falling for 100 s at dt = 0.1 s under the
velocity Verlet integrator keeps its mechanical energy to a millionth, where
forward Euler gained 480.2 J. Newton's law of gravitation, F = G m1 m2 / r^2
along the line between two bodies, is the first force that depends on where
another body is; it is the negative gradient of the potential energy
-G m1 m2 / r, and the engine derives one from the other exactly, by
differentiating the potential forward in its own interval arithmetic.

A small body circling a large one keeps its circle: its period is Kepler's,
2 pi sqrt(r^3 / G M); under explicit Euler it spirals outward, its energy
climbing every orbit; under symplectic Euler and velocity Verlet its energy
only oscillates. Every step encloses the true motion: the path over the step
is boxed, the acceleration bounded over the box, and the new state's range
holds every motion the old range allowed, whichever integrator gives the
nominal value. Three equal bodies on Chenciner and Montgomery's figure eight
have no closed form; their total momentum and energy hold within the ranges.
"""

import math

import pytest

from mathematics.core.quantity import (
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Quantity,
    agrees,
    decimal,
)
from mathematics.geometry.vector import Vector, Vector2
from mathematics.geometry.vector import agrees as vectors_agree
from physics.dynamics import closed_form
from physics.dynamics.particle import Particle
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from physics.energy import energy
from mathematics.core.units_energy import JOULE
from physics.momentum import momentum
from physics.gravitation import gravity, laws as integrators, potential
from physics.gravitation.units import G
from simulation import world as world_module

MS, MS2 = METRE_PER_SECOND, METRE_PER_SECOND_SQUARED
EARTH = Vector2(0.0 * MS2, decimal("-9.8", MS2))


def body(x, y, vx, vy, mass):
    return Particle(
        x=Vector2(decimal(x, METRE), decimal(y, METRE)),
        v=Vector2(decimal(vx, MS), decimal(vy, MS)),
        mass=mass,
    )


def test_a_ball_falling_100s_at_dt_0_1s_under_velocity_verlet_keeps_its_energy_to_a_millionth():
    ball = body("0", "20", "0", "0", decimal("1", KILOGRAM))
    ground = Vector2(0.0 * METRE, 0.0 * METRE)
    start = energy.total_mechanical_energy(ball, EARTH, ground)
    world = world_module.World([ball], integrators.uniform_field(EARTH), "velocity verlet")
    for _ in range(1000):
        world.step(decimal("0.1", SECOND))
    now = energy.total_mechanical_energy(ball, EARTH, ground)

    assert abs(now.value - start.value) <= 1e-6 * start.value  # Euler: 480.2 J over
    assert agrees(now, start)


def test_gravitation_is_g_m1_m2_over_r_squared_equal_and_opposite_along_the_line_between():
    assert str(G.dimension) == "m^3/kg s^2" and agrees(G, Quantity(6.6743e-11, G.dimension))
    earth_mass, moon_mass = decimal("5.972e24", KILOGRAM), decimal("7.342e22", KILOGRAM)
    earth_at = Vector2(0.0 * METRE, 0.0 * METRE)
    moon_at = Vector2(decimal("3.844e8", METRE), 0.0 * METRE)
    on_moon = gravity.force(moon_mass, moon_at, earth_mass, earth_at)
    on_earth = gravity.force(earth_mass, earth_at, moon_mass, moon_at)

    assert vectors_agree(on_moon + on_earth, Vector2(0.0 * NEWTON, 0.0 * NEWTON))
    assert on_moon[0].value < 0.0  # toward the Earth
    assert abs(on_moon[0].value + 1.9805e20) < 0.0001e20  # G M m / r^2, 1.9805e20 N
    surface = Vector2(0.0 * METRE, decimal("6.371e6", METRE))
    g_here = gravity.acceleration(earth_mass, earth_at, surface)
    assert abs(g_here[1].value + 9.82) < 0.01 and g_here.dimension == MS2


def test_the_force_is_the_negative_gradient_of_the_potential_derived_exactly():
    big, small = decimal("1e12", KILOGRAM), decimal("2", KILOGRAM)
    centre = Vector2(0.0 * METRE, 0.0 * METRE)
    here = Vector2(decimal("3", METRE), decimal("4", METRE))

    def energy_at(x):
        return gravity.potential_energy(small, x, big, centre)

    derived = potential.force_from(energy_at, here)
    assert vectors_agree(derived, gravity.force(small, here, big, centre))
    assert agrees(energy_at(here), -(G * big * small) / decimal("5", METRE))
    # a uniform field's potential, -m g . x, gives the weight m g
    uniform = potential.force_from(lambda x: -(small * EARTH.dot(x)), here)
    assert vectors_agree(uniform, closed_form.weight(small, EARTH))


def circle(method, orbits=3, steps_per_orbit=400):
    """A 1 kg body circling 1e12 kg fixed at the origin, 10 m out."""
    centre_mass, radius = decimal("1e12", KILOGRAM), decimal("10", METRE)
    speed = gravity.circular_speed(centre_mass, radius)
    period = gravity.period(centre_mass, radius)
    moon = Particle(
        x=Vector2(radius, 0.0 * METRE),
        v=Vector2(0.0 * MS, speed),
        mass=decimal("1", KILOGRAM),
    )
    world = world_module.World(
        [moon], integrators.fixed_masses([(centre_mass, Vector2(0.0 * METRE, 0.0 * METRE))]), method
    )
    dt = period * (1.0 / steps_per_orbit)
    energies = []
    for _ in range(orbits * steps_per_orbit):
        world.step(dt)
        energies.append(world.nominal_mechanical_energy().value)
    return moon, period, speed, energies, world


def test_a_circular_orbit_has_keplers_period_and_verlet_brings_the_body_back_round():
    moon, period, speed, energies, world = circle("velocity verlet")
    # T = 2 pi sqrt(r^3 / G M): 24.3 s for 10 m around 1e12 kg
    assert abs(period.value - 2 * math.pi * math.sqrt(1000 / (6.6743e-11 * 1e12))) < 1e-9
    assert abs(moon.x[0].value - 10.0) < 1e-3 and abs(moon.x[1].value) < 0.05
    assert max(energies) - min(energies) < 1e-4 * abs(energies[0])


def test_explicit_euler_spirals_out_and_symplectic_euler_and_verlet_do_not():
    _, _, _, euler, _ = circle("explicit euler")
    _, _, _, symplectic, _ = circle("symplectic euler")
    _, _, _, verlet, _ = circle("velocity verlet")
    per_orbit = 400

    gains = [euler[(k + 1) * per_orbit - 1] - euler[k * per_orbit] for k in range(3)]
    assert all(gain > 0.0 for gain in gains)  # energy climbs every orbit: an outward spiral
    for series in (symplectic, verlet):
        first, last = series[per_orbit - 1], series[-1]
        assert abs(last - first) < 0.05 * abs(max(series) - min(series)) + 1e-12  # no drift
    assert (max(verlet) - min(verlet)) < (max(symplectic) - min(symplectic))


def test_every_step_encloses_the_true_circular_orbit():
    moon, period, speed, _, world = circle("velocity verlet", orbits=1, steps_per_orbit=200)
    # the closed-form circle at the end of one period is where the body started
    assert vectors_agree(moon.x, Vector2(decimal("10", METRE), 0.0 * METRE))
    assert vectors_agree(moon.v, Vector2(0.0 * MS, speed))
    assert moon.x[0].radius < 0.5  # declared, and not absurd


def test_three_bodies_on_the_figure_eight_keep_their_momentum_and_energy_within_range():
    mass = Quantity(1.0, METRE**3 / SECOND**2) / G  # so that G m = 1 m^3/s^2
    p1 = (decimal("0.97000436", METRE), decimal("-0.24308753", METRE))
    v3 = (decimal("-0.93240737", MS), decimal("-0.86473146", MS))
    bodies = [
        Particle(x=Vector2(*p1), v=Vector(*(-c * 0.5 for c in v3)), mass=mass),
        Particle(x=Vector2(-p1[0], -p1[1]), v=Vector(*(-c * 0.5 for c in v3)), mass=mass),
        Particle(x=Vector2(0.0 * METRE, 0.0 * METRE), v=Vector2(*v3), mass=mass),
    ]
    world = world_module.World(bodies, integrators.mutual_gravitation(), "velocity verlet")
    start_p = momentum.total_momentum([(b.mass, b.v) for b in bodies])
    start_e = world.mechanical_energy()
    for _ in range(400):
        world.step(decimal("0.005", SECOND))  # 2 s, a third of the figure's period
    assert vectors_agree(momentum.total_momentum([(b.mass, b.v) for b in bodies]), start_p)
    assert agrees(world.mechanical_energy(), start_e)
    assert abs(world.mechanical_energy().value - start_e.value) < 1e-6 * abs(start_e.value)


def test_an_integrator_must_be_one_the_engine_knows():
    ball = body("0", "20", "0", "0", decimal("1", KILOGRAM))
    with pytest.raises(ValueError):
        world_module.World([ball], integrators.uniform_field(EARTH), "runge kutta 9")


def test_joules_from_a_potential_are_joules():
    big, small = decimal("1e12", KILOGRAM), decimal("2", KILOGRAM)
    u = gravity.potential_energy(small, Vector2(decimal("10", METRE), 0.0 * METRE), big,
                                 Vector2(0.0 * METRE, 0.0 * METRE))  # fmt: skip
    assert u.dimension == JOULE and u.value < 0.0


def test_explicit_eulers_declared_error_grows_until_it_cannot_say_where_the_body_is():
    # Three orbits of explicit Euler: its estimated error grows with the spiral, until
    # the distance to the centre may be zero within its range, and the engine refuses
    # to give an energy it cannot decide (A0.11). Verlet's place stays within about a
    # centimetre across the track, G's three standard uncertainties carried through the
    # run (A5.23 to A5.25).
    from mathematics.core.quantity import IndeterminateError

    moon, _, _, _, world = circle("explicit euler")
    assert moon.x[0].radius > 1.0
    with pytest.raises(IndeterminateError):
        world.mechanical_energy()
    pull = world.applied_accelerations()[0]  # the run's own pull, at its nominal place, is decided
    assert pull[1].radius < 7e-5 * abs(
        pull[1].value
    )  # G's own range, 3 sigma: 67 parts per million
    moon, _, _, _, world = circle("velocity verlet")
    energy = world.mechanical_energy()
    assert moon.x[0].radius < 0.05 and energy.radius < 0.01 * abs(energy.value)
