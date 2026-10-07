"""Tier 3's engine assumptions, the ones work and energy bring, in Tier 0's registry form.

Tier 0's, Tier 1's and Tier 2's assumptions still hold.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_ENERGY = "engine.tier3_energy.energy"
_TESTS = "tests/test_tier3_energy.py::"

ASSUMPTIONS = (
    Assumption(
        "A3.1",
        "The dot product",
        "Two vectors of one number of axes multiply by the dot product, the sum of their "
        "components' products, its dimension the product of theirs, every rounding counted; it "
        "entered Tier 1's vectors when Tier 3's work needed it.",
        ["engine.tier1_vectors.vector.Vector.dot"],
        [
            "tests/test_tier1_vectors.py::test_the_dot_product_of_two_vectors_sums_their_products"
            "_axis_by_axis"
        ],
    ),
    Assumption(
        "A3.2",
        "Work is force dot displacement",
        "The work a constant force does on a body over a displacement is F . d, in joules: only "
        "the part of the force along the motion does work.",
        [f"{_ENERGY}.work"],
        [
            f"{_TESTS}test_work_force_dot_displacement_on_a_frictionless_floor_is_the_kinetic"
            "_energy_gained"
        ],
    ),
    Assumption(
        "A3.3",
        "Kinetic energy is half m v dot v",
        "A body's kinetic energy is 1/2 m v . v; with the work-energy theorem, the work done on "
        "a body is the kinetic energy it gains.",
        [f"{_ENERGY}.kinetic"],
        [
            f"{_TESTS}test_after_one_small_step_the_kinetic_energy_gained_is_m_g_times_the_height"
            "_fallen",
            f"{_TESTS}test_work_force_dot_displacement_on_a_frictionless_floor_is_the_kinetic"
            "_energy_gained",
        ],
    ),
    Assumption(
        "A3.4",
        "A uniform field's potential energy",
        "In a uniform field g a mass's potential energy is -m g . (x - x_ref), zero at a "
        "reference point chosen for it: m |g| h for a height h above the reference. Only a "
        "difference of potential energy is physical; the reference is a choice.",
        [f"{_ENERGY}.potential"],
        [
            f"{_TESTS}test_potential_energy_is_zero_at_the_reference_and_grows_with_height_in_the"
            "_field"
        ],
    ),
    Assumption(
        "A3.5",
        "Energy is a diagnostic of the motion, and counts the field's",
        "Energy is worked out from a body's state after a step, and nothing uses it to move the "
        "body: the functions read a particle and leave it as it was, and no step calls them. In "
        "the exact motion under a uniform field alone the mechanical energy is constant; the "
        "simulated energy's range holds that constant, and its nominal value drifts by Euler's "
        "error. Since Tier 11c a field holds energy of its own and carries it away: what is kept "
        "is the bodies' energy, plus the field's, plus what the field has radiated out of the "
        "region, one unit for all three, the radiated part never negative (A11.44). The sum is "
        "checked in a closed box, where the carriers' energy and the field's are computed apart "
        "and their sum is kept within a proven bound (A11.88).",
        [f"{_ENERGY}.total_mechanical_energy", f"{_ENERGY}.energy_counting_field", _ENERGY],
        [
            f"{_TESTS}test_electrons_and_their_field_in_a_closed_box_keep_their_summed_energy",
            f"{_TESTS}test_a_push_that_reads_e_and_v_at_different_times_breaks_the_boxs_sum",
            f"{_TESTS}test_energy_radiated_is_never_negative_and_shares_the_ledgers_unit",
            f"{_TESTS}test_energy_is_a_diagnostic_it_reads_a_particle_and_never_moves_it",
            f"{_TESTS}test_a_2kg_ball_dropped_from_20m_holds_its_392J_at_every_step_kinetic_plus"
            "_potential",
            "tests/test_architecture.py::test_no_tier_imports_a_later_tier",
        ],
    ),
    Assumption(
        "A3.6",
        "Power is force dot velocity",
        "The rate a force does work on a body is F . v, in watts.",
        [f"{_ENERGY}.power"],
        [
            f"{_TESTS}test_work_force_dot_displacement_on_a_frictionless_floor_is_the_kinetic"
            "_energy_gained"
        ],
    ),
    Assumption(
        "A3.7",
        "Joules and watts",
        "A joule is a newton metre, kg m^2/s^2; a watt is a joule per second. Work, energy and "
        "power carry these dimensions and add only to their own kind.",
        ["engine.tier3_energy.units"],
        [f"{_TESTS}test_a_joule_is_a_newton_metre_and_a_watt_a_joule_per_second"],
    ),
)
