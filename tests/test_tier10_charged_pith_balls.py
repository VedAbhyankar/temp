"""Tier 10's trigger to leave: two charged pith balls hang straight down.

Both tests are written in Tier 10's vocabulary, a system in generalized coordinates with
L = T - U(q, t), and fail there by design (strict expected failures). Tier 11a adds charge,
Coulomb's law and the Lorentz force, whose velocity part enters a Lagrangian as q v . A
(Susskind, Classical Mechanics, Stanford 2011, Lec. 9): a potential that depends on the
velocity, the step past Tier 10's U(q, t) (A10.15).

1. Two 1 g balls hang on 0.5 m threads from one point in the Earth's pull, each given
   50 nC. Coulomb's law pushes them apart until tan theta = F / (m g), with
   F = k q^2 / (2 l sin theta)^2 and k = 8.9875517923 x 10^9 N m^2/C^2: each thread at
   7.5499 degrees from the vertical, the balls 0.13139 m apart, pushed by 1.3016 mN
   (g = 9.82022 m/s^2, the Earth's pull at its mean radius). Every Tier 10 Lagrangian of the
   pair is built from the balls' masses and the planet's pull; it has no charge to hold,
   and its one equilibrium, proven by Krawczyk's test, hangs both threads straight down.
   Coulomb's torsion balance of 1785 measured this force; 11a's register traces his
   readings.
2. In a uniform magnetic field two particles leaving one place with opposite velocities
   feel opposite forces, q v x B and -q v x B, and two with equal velocities and opposite
   charges are bent opposite ways. In the scene's inertial frame any Tier 10 L, T - U(q, t)
   with T the bodies' kinetic energy, gives both the force -dU/dq at the shared place,
   whatever their velocities: the same push for both. Turning coordinates hold a term
   linear in the velocity whose Coriolis force does push opposite velocities apart (Larmor's
   theorem); it belongs to the coordinates, vanishes in the inertial frame, and is the same
   for every body whatever its charge. A force that depends on a body's charge and velocity
   and does no work has no U(q, t).
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, decimal
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
from engine.tier10_analytical import modes
from engine.tier10_analytical.coordinates import Coordinates
from engine.tier10_analytical.lagrangian import LagrangianSystem
from engine.tier10_analytical.numbers import cos, sin, vector
from engine.tier10_analytical.potentials import planet_pull

COULOMB_APART = 0.13139  # m, each thread at 7.5499 degrees, pushed by 1.3016 mN


def two_balls_on_threads():
    def places(q, t, p):
        return [p.thread * vector(sin(q[0]), -cos(q[0])), p.thread * vector(sin(q[1]), -cos(q[1]))]

    def potential(q, t, p):
        a, b = places(q, t, p)
        return planet_pull(p.ball, a, p.gm, p.radius) + planet_pull(p.ball, b, p.gm, p.radius)

    return LagrangianSystem(
        Coordinates(("theta_a", DIMENSIONLESS), ("theta_b", DIMENSIONLESS)),
        {"thread": decimal("0.5", METRE), "ball": decimal("0.001", KILOGRAM), "gm": EARTH_GM,
         "radius": EARTH_RADIUS},  # fmt: skip
        potential,
        places=places,
        masses=("ball", "ball"),
        name="two pith balls on threads",
    )


@pytest.mark.xfail(strict=True, reason="Tier 10 has no charge: the trigger to leave for 11a")
def test_two_charged_pith_balls_on_threads_hang_apart():
    pair = two_balls_on_threads()
    assert "charge" not in pair.parameters  # Tier 10's L holds masses and the planet's pull
    rest = modes.equilibrium(pair, [math.radians(7.5), math.radians(-7.5)])
    apart = 0.5 * abs(math.sin(rest[0].value) - math.sin(rest[1].value))
    assert abs(apart - COULOMB_APART) < 1e-4


@pytest.mark.xfail(strict=True, reason="no U(q, t) bends a path by its velocity: 11a's force")
def test_two_particles_leaving_one_place_curve_to_opposite_sides():
    pair = two_balls_on_threads()
    q = [0.2, 0.2]  # both at one place
    one = pair.accelerations(q, [1.0, 1.0], 0.0)
    other = pair.accelerations(q, [-1.0, -1.0], 0.0)
    bend = [a + b for a, b in zip(one, other)]  # the push both share, gravity's and the thread's
    split = [0.5 * (a - b) for a, b in zip(one, other)]  # what the velocity's sign changes
    # A magnetic field's q v x B would give opposite pushes beside the shared one; the
    # thread's pull, m l theta_dot^2 along the thread, does not bend the path sideways.
    assert all(abs(s) > 1e-3 for s in split), (bend, split)
