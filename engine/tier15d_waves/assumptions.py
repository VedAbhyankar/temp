"""Tier 15d's engine assumptions, the ones the quadrupole inspiral brings, in Tier 0's form.

The assumptions of Tiers 0 to 13b still hold; the inspiral adds these two.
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
    Assumption(
        "A15d.2",
        "A binary pulsar's masses follow from general relativity's periastron advance and delay",
        "The two masses come from the measured periastron advance and Einstein delay through "
        "general relativity's first post-Keplerian terms (Damour and Deruelle): the advance fixes "
        "the total mass, the delay then the companion's. Their errors are anticorrelated, so the "
        "prediction is propagated from the four timing measurables, which carries that "
        "anticorrelation. The engine refuses a non-positive advance or delay, and an eccentricity "
        "outside (0, 1), where the delay fixes no mass.",
        [
            f"{_PKG}.inspiral.masses_from_timing",
            f"{_PKG}.inspiral.timing_period_derivative",
        ],
        [
            f"{_INSPIRAL}test_a_receding_periastron_or_a_negative_delay_is_refused",
            f"{_INSPIRAL}test_the_timing_masses_are_the_printed_masses",
        ],
    ),
)
