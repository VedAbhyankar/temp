"""Tier 10 - equilibria and normal modes, proven.

The trigger's double pendulum, 1 kg bobs on 1 m links in the Earth's real pull, rests
hanging straight down: Newton's method finds the place and Krawczyk's test proves it the
one equilibrium in a box about it. About it, det(K - omega^2 M) = 0 has the roots
(2 -+ sqrt 2) g / L, the slow mode 2.39845 rad/s with theta_2 = sqrt 2 theta_1 and the fast
5.79037 rad/s with theta_2 = -sqrt 2 theta_1, each in a proven bracket. Those closed forms
are the uniform field's; in the planet's real pull the roots move by a share of order
L / R, and the test allows three times that. The triple
pendulum's three roots are lambda g / L with lambda^3 - 9 lambda^2 + 18 lambda - 6 = 0:
2.02064, 4.74661 and 7.85930 rad/s in a uniform field, a few millionths more in the real pull. Upside down, the double pendulum's equilibrium is
proven too, and both its roots are below zero: it falls whichever way it is nudged.
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, METRE, decimal
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation.units import EARTH_GM, EARTH_RADIUS
from engine.tier10_analytical import modes
from engine.tier10_analytical.coordinates import Coordinates
from engine.tier10_analytical.lagrangian import LagrangianSystem
from engine.tier10_analytical.potentials import planet_pull

from test_tier10_lagrangian import G_GROUND, double_pendulum, triple_pendulum_places


def triple_pendulum():
    def potential(q, t, p):
        places = triple_pendulum_places(q, t, p)
        return sum((planet_pull(p.mass, x, p.gm, p.radius) for x in places[1:]),
                   planet_pull(p.mass, places[0], p.gm, p.radius))  # fmt: skip

    return LagrangianSystem(
        Coordinates(*((f"theta_{k}", DIMENSIONLESS) for k in (1, 2, 3))),
        {"length": decimal("1", METRE), "mass": decimal("1", KILOGRAM), "gm": EARTH_GM,
         "radius": EARTH_RADIUS},  # fmt: skip
        potential,
        places=triple_pendulum_places,
        masses=("mass", "mass", "mass"),
    )


TIDE = 1.0 / 6371008.8  # L / R: the real pull's departure from a uniform field, as a share


def holds(quantity, value, share):
    """Whether `value` lies within the quantity's range widened by `share` of itself."""
    return quantity.lower * (1.0 - share) <= value <= quantity.upper * (1.0 + share)


def test_the_double_pendulum_rests_hanging_down_and_swings_in_two_proven_modes():
    system = double_pendulum()
    rest = modes.equilibrium(system, [0.05, -0.03])
    assert all(x.lower <= 0.0 <= x.upper and x.radius < 1e-9 for x in rest)
    slow, fast = modes.normal_modes(system, [0.0, 0.0])
    assert slow.stable and fast.stable
    assert holds(slow.frequency, math.sqrt((2.0 - math.sqrt(2.0)) * G_GROUND), 3.0 * TIDE)
    assert holds(fast.frequency, math.sqrt((2.0 + math.sqrt(2.0)) * G_GROUND), 3.0 * TIDE)
    assert abs(slow.frequency.value - 2.39845) < 5e-6 and abs(fast.frequency.value - 5.79037) < 5e-6
    assert slow.frequency.radius < 1e-7 * slow.frequency.value
    assert abs(slow.shape[1] / math.sqrt(2.0) - 1.0) < 3.0 * TIDE
    assert abs(fast.shape[1] / math.sqrt(2.0) + 1.0) < 3.0 * TIDE


def test_the_triple_pendulums_modes_are_the_cubics_roots():
    found = [m.frequency for m in modes.normal_modes(triple_pendulum(), [0.0, 0.0, 0.0])]
    for omega, expected in zip(
        found, (2.02064, 4.74661, 7.85930)
    ):  # the uniform field's, to 5 decimals
        assert abs(omega.value - expected) < 1e-5 and omega.radius < 1e-7 * omega.value
    for omega in found:  # each lambda = omega^2 L / g is a root of the cubic, the tide aside
        lam = omega.value**2 / G_GROUND
        newton = (lam**3 - 9.0 * lam**2 + 18.0 * lam - 6.0) / (3.0 * lam**2 - 18.0 * lam + 18.0)
        assert abs(newton / lam) < 10.0 * TIDE  # how far lambda lies from the cubic's root


def test_upside_down_the_double_pendulum_falls_whichever_way_it_is_nudged():
    system = double_pendulum()
    top = modes.equilibrium(system, [3.1, 3.2])
    assert all(x.lower <= math.pi <= x.upper for x in top)
    both = modes.normal_modes(system, [math.pi, math.pi])
    assert not any(m.stable for m in both) and all(m.growth is not None for m in both)
    assert holds(both[0].growth, math.sqrt((2.0 + math.sqrt(2.0)) * G_GROUND), 3.0 * TIDE)
