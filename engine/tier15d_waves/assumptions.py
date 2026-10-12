"""Tier 15d's engine assumption, the one the quadrupole inspiral brings, in Tier 0's form.

The assumptions of Tiers 0 to 13b still hold; the inspiral adds this one.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier15d_waves"
_INSPIRAL = "tests/test_tier15d_assumptions.py::"

ASSUMPTIONS = (
    Assumption(
        "A15d.1",
        "The orbit-averaged quadrupole inspiral: weak field, slow motion, point masses",
        "The period derivative is Peters and Mathews' orbit average for two point masses on a "
        "bound orbit, 0 <= e < 1, in the weak field (G M / (a c^2) well below one) and at slow "
        "motion. The average over one orbit is the rate; the waveform is not in it. The engine "
        "refuses an eccentricity outside [0, 1) and a compactness of 0.1 or more.",
        [
            f"{_PKG}.inspiral.period_derivative",
            f"{_PKG}.inspiral.enhancement",
        ],
        [
            f"{_INSPIRAL}test_an_unbound_eccentricity_is_refused",
            f"{_INSPIRAL}test_a_compact_orbit_outside_the_weak_field_is_refused",
        ],
    ),
)
