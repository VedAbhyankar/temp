"""Tier 14c's engine assumption, the one spin one half brings, in Tier 0's form.

A14c.1 is the spin-one-half model: the state is two complex amplitudes of unit norm, the
measured direction is a unit vector in three axes, the measurement is ideal and projective, and
the atom's spin is its only degree of freedom (no orbital coupling). Each check on that
rule cites A14c.1 on its line. The Tiers 0 to 13b assumptions still hold, each within the bound
its own module declares.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier14c_spin"
_MODEL = "tests/test_tier14c_assumptions.py::"
_TRIGGER = "tests/test_tier14c_stern_gerlach.py::"
_FILTERS = "tests/test_tier14c_three_filters.py::"

ASSUMPTIONS = (
    Assumption(
        "A14c.1",
        "A spin-one-half atom is a two-amplitude state, measured ideally along a unit direction",
        "The state is two complex amplitudes of unit norm; the measured direction is a unit "
        "vector in three axes; the measurement is ideal and projective, with outcomes +1 and -1 "
        "in units of hbar/2 and Born probabilities; the spin is the atom's only degree of "
        "freedom, with no orbital coupling.",
        [
            f"{_PKG}.spinor.Spinor.__init__",
            f"{_PKG}.spinor.from_uniform",
            f"{_PKG}.pauli.along",
            f"{_PKG}.measurement.measure",
        ],
        [
            f"{_MODEL}test_a_state_of_norm_two_is_refused",
            f"{_MODEL}test_a_direction_that_is_not_a_unit_vector_is_refused",
            f"{_TRIGGER}test_the_observed_beam_splits_into_exactly_two_spots",
            f"{_FILTERS}test_z_then_x_then_z_gives_one_half_each",
        ],
    ),
)
