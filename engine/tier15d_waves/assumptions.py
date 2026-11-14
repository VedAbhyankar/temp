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
    Assumption(
        "A15d.3",
        "The leading-order chirp: the quadrupole sweep, while v/c is small",
        "The frequency sweep and the time to coalescence are the leading (quadrupole) order: the "
        "post-Newtonian terms, of relative order (v/c)^2, are left out. A sweep takes only the chirp "
        "mass, so v/c is taken at the equal-mass total mass, the least for a given chirp mass; for "
        "unequal masses it is a lower bound (the total mass is not yet an input). The engine refuses a "
        "sweep above v/c = 0.161, where the first post-Newtonian term of the time to coalescence, "
        "(743/252 + 11η/3) v², reaches 10 % of the leading term at equal masses; a caller may widen the "
        "bound, by name, up to v/c = 0.509, where that term equals the leading term, and no further. A "
        "non-positive chirp mass or frequency is refused.",
        [
            f"{_PKG}.chirp.sweep_rate",
            f"{_PKG}.chirp.time_to_coalescence",
            f"{_PKG}.chirp.velocity_over_c",
        ],
        [
            "tests/test_tier15d_chirp.py::test_the_sweep_is_refused_above_its_velocity_bound",
            "tests/test_tier15d_chirp.py::test_a_non_positive_chirp_mass_or_frequency_is_refused",
        ],
    ),
    Assumption(
        "A15d.4",
        "The 1PN frequency track and its waveform, refused past each order's limit (A15d.3's 10 % criterion)",
        "The frequency derivative carries its 1PN term −(743/336 + 11η/4) x and its 1.5PN tail +4π x^(3/2) "
        "(Blanchet 2014, from the energy flux and binding energy); the terms' sizes are their model errors. The "
        "strain is the leading-order quadrupole amplitude with the phase integrated along the track. A track or sweep "
        "is refused past its limit, where each omitted term is at most 10 % of the kept terms (A15d.3's criterion on "
        "the time to coalescence): x ≤ 0.0259 for the leading order (3.8 Hz at GW150914), the 1PN order's tail to "
        "5.09 Hz; the 1.5PN order, whose 10 % limit needs the 2PN term, is refused where the series of the time "
        "stops decreasing, the tail's size reaching the 1PN term's (6.43 Hz at GW150914). A non-positive mass or frequency "
        "is refused.",
        [
            f"{_PKG}.waveform.sweep_rate",
            f"{_PKG}.waveform.pn_terms",
            f"{_PKG}.waveform.strain_track",
        ],
        [
            "tests/test_tier15d_waveform.py::test_the_sweep_is_refused_above_each_orders_limit",
            "tests/test_tier15d_waveform.py::test_a_strain_track_from_35_hz_is_refused_at_every_order",
            "tests/test_tier15d_waveform.py::test_a_track_starting_above_its_refusal_frequency_is_refused",
        ],
    ),
)

TIER = "15d"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
