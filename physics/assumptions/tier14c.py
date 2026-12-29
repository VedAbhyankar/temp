"""Tier 14c's assumptions, A14c.1 to A14c.3, in Tier 0's form.

A14c.1 is the spin-one-half model: the state is two complex amplitudes of unit norm, the
measured direction is a unit vector in three axes, the measurement is ideal and projective, and
the atom's spin is its only degree of freedom (no orbital coupling). Each check on that
rule cites A14c.1 on its line. The Tiers 0 to 13b assumptions still hold, each within the bound
its own module declares.
"""

from physics.assumptions.tier0 import Assumption

_PKG = "physics.quantum.spin"
_MODEL = "tests/test_tier14c_assumptions.py::"
_TRIGGER = "tests/test_tier14c_stern_gerlach.py::"
_FILTERS = "tests/test_tier14c_three_filters.py::"
_SINGLET = "tests/test_tier14c_singlet.py::"
_LOCAL = "tests/test_tier14c_local_model.py::"
_SCENE = "tests/test_tier14c_scene.py::"
_GHZ = "tests/test_tier14c_ghz.py::"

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
    Assumption(
        "A14c.2",
        "Detection is ideal and local: every pair is detected at both sides, and each outcome "
        "depends on its own direction and the pair's hidden vector alone",
        "Each pair gives one outcome of +1 or -1 at each side, so the four outcome probabilities "
        "sum to one (no undetected pair). A local model's outcome at one side depends on that "
        "side's direction and the hidden unit vector lambda only; the outcome at the other side "
        "is -sign(b . lambda), and neither side takes the other's direction.",
        [
            f"{_PKG}.two_spin.joint_probabilities",
            f"{_PKG}.local.alice",
            f"{_PKG}.local.bob",
        ],
        [
            f"{_SINGLET}test_the_correlation_derived_from_the_singlet_is_minus_a_dot_b_at_several_angles",
            f"{_SINGLET}test_chsh_at_the_standard_angles_reaches_two_root_two",
            f"{_LOCAL}test_a_local_model_stays_at_or_below_two_within_its_sampling_sigma",
            f"{_LOCAL}test_a_hidden_vector_that_is_not_a_unit_vector_is_refused",
        ],
    ),
    Assumption(
        "A14c.3",
        "The draws of a run come from one recorded seed, and its counts are binomial",
        "A run's outcomes are drawn from random.Random(seed), one generator per system, in a fixed "
        "order, and the seed is recorded with the run, so a run is reproduced from its seed alone. "
        "A count of n outcomes with probability p of one value has standard uncertainty "
        "sqrt(n p (1 - p)), with p the observed fraction.",
        [
            "simulation.observables.spin_readings.spin_beam_readings",
        ],
        [
            f"{_SCENE}test_the_beam_sigma_is_binomial_in_its_count",
            f"{_SCENE}test_a_reset_run_reproduces_the_same_counts_from_its_seed",
        ],
    ),
    Assumption(
        "A14c.4",
        "Local realism for three spins: each spin carries predetermined values of sigma_x and sigma_y, the same in every run",
        "Each of the three spins has a value x_j and a value y_j in {+1, -1} for sigma_x and sigma_y, fixed before any "
        "measurement and the same in every run; the value of a product of the spins' operators is the product of the "
        "values. Mermin's argument shows that the quantum GHZ state violates this (XXX = +1 against the product identity "
        "that forces -1); no local assignment fits the four products of one run of each setting.",
        [
            f"{_PKG}.ghz.local_values",
            f"{_PKG}.ghz.local_assignments_fitting",
        ],
        [
            f"{_GHZ}test_no_local_assignment_matches_the_four_products_in_a_single_run",
            f"{_GHZ}test_the_local_products_obey_the_identity_that_forces_xxx_to_minus_one",
            f"{_GHZ}test_mermin_sum_is_four_in_quantum_mechanics_and_at_most_two_locally",
        ],
    ),
    Assumption(
        "A14c.5",
        "The three-spin GHZ state is exactly (|000> + |111>) / sqrt(2), its amplitudes enclosed by disc arithmetic",
        "The state of three spins is the unit-norm vector with amplitude 1/sqrt(2) on |000> and on |111> and zero "
        "elsewhere; the amplitude is the disc of the Quantity square root of 1/2 (rounded outward, A0.8), and its norm is "
        "checked to hold 1 by the disc arithmetic. The expectation values read from it are proven ranges.",
        [
            f"{_PKG}.ghz.ghz_state",
            f"{_PKG}.ghz.quantum_sign",
        ],
        [
            f"{_GHZ}test_the_ghz_state_has_amplitude_one_over_root_two_on_000_and_111",
            f"{_GHZ}test_mermin_sum_is_four_in_quantum_mechanics_and_at_most_two_locally",
        ],
    ),
)

TIER = "14c"  # the tier that first makes these assumptions (item 111: discovered by simulation/epistemic/registry.py)
LAYER = "engine"
