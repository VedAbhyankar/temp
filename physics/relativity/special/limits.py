"""How far Newton's mechanics stands from relativity's at a speed: its model error, in closed form.

Newton's velocity after an impulse J on a mass m is J/m, which is relativity's proper velocity
u = γ v: the two agree on the momentum and disagree on the speed. Each share below is exact,
computed from γ - 1 with no cancellation, so the slow limit's error is a proven range (A13.13).

Derivation: docs/notes/tier_notes/tier13b.md, "Newton as the slow limit".
"""

TIER = (13, "b")  # the tier that introduced this module

from physics.relativity.special import lorentz
from mathematics.geometry.spacetime import C


def speed_error(u, c=C):
    """The share by which Newton's speed |u| exceeds relativity's |v| for the same momentum:

        |u|/|v| - 1 = γ - 1,  γ = √(1 + u · u/c^2)

    u is Newton's velocity, read as the proper velocity; it may exceed c (A13.13)."""
    return lorentz.gamma_minus_one(u, c)


def momentum_error(v, c=C):
    """The share of the momentum γ m v that Newton's m v leaves out at velocity v:

    1 - 1/γ = (γ - 1)/γ"""
    u = lorentz.proper_velocity(v, c)  # A13.4: a body below c
    return lorentz.gamma_minus_one(u, c) / lorentz.gamma(u, c)


def kinetic_energy_error(v, c=C):
    """The share of the kinetic energy (γ - 1) m c^2 that Newton's ½ m v^2 leaves out:

    1 - (γ + 1)/(2 γ^2) = (2γ + 1)(γ - 1)/(2 γ^2)"""
    u = lorentz.proper_velocity(v, c)  # A13.4
    g, g1 = lorentz.gamma(u, c), lorentz.gamma_minus_one(u, c)
    return (2.0 * g + 1.0) * g1 / (2.0 * g * g)


def clock_error(v, c=C):
    """The share by which Newton's one clock runs ahead of a clock moving at v: t/τ - 1 = γ - 1."""
    return lorentz.gamma_minus_one(lorentz.proper_velocity(v, c), c)  # A13.4
