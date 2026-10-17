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
        "entered Tier 1's vectors when Tier 3's work needed it. Checked by Tier 1's refusals "
        "in Vector._match: another kind, another number of axes and "
        "another dimension are refused before the products are taken.",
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
        "the part of the force along the motion does work. Checked by checked_vector "
        "in energy.work for the force and the displacement, vectors of newtons and "
        "metres; the law itself is the function.",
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
        "a body is the kinetic energy it gains. Checked by Tier 1's _square in energy.kinetic: "
        "each component's square has a range at or above zero, so K's range never falls "
        "below zero for a positive mass.",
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
        "difference of potential energy is physical; the reference is a choice. Checked by "
        "checked_vector and checked_mass in energy.potential for the "
        "inputs; no line can check the reference, a choice of zero, so every reference is "
        "accepted.",
        [f"{_ENERGY}.potential"],
        [
            f"{_TESTS}test_potential_energy_is_zero_at_the_reference_and_grows_with_height_in_the"
            "_field"
        ],
    ),
    Assumption(
        "A3.5",
        "Energy is a diagnostic of the motion",
        "Energy is worked out from a body's state after a step, and nothing uses it to move the "
        "body: the functions read a particle and leave it as it was, and no step calls them. In "
        "the exact motion under a uniform field alone the mechanical energy is constant; the "
        "simulated energy's range holds that constant, and its nominal value drifts by Euler's "
        "error. Checked by test_architecture's import rule "
        "(tests/test_architecture.py::test_no_tier_imports_a_later_tier): Tier 2's step "
        "cannot import energy, which is Tier 3's.",
        [f"{_ENERGY}.total_mechanical_energy", _ENERGY],
        [
            f"{_TESTS}test_energy_is_a_diagnostic_it_reads_a_particle_and_never_moves_it",
            f"{_TESTS}test_a_2kg_ball_dropped_from_20m_holds_its_392J_at_every_step_kinetic_plus"
            "_potential",
            "tests/test_architecture.py::test_no_tier_imports_a_later_tier",
        ],
    ),
    Assumption(
        "A3.6",
        "Power is force dot velocity",
        "The rate a force does work on a body is F . v, in watts. Checked by checked_vector "
        "in energy.power for the force and the velocity; the law itself is "
        "the function.",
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
        "power carry these dimensions and add only to their own kind. Checked by Tier 0's "
        "dimension algebra: a sum of quantities of two dimensions is refused "
        "by Quantity's _same_dimension (A0.5).",
        ["engine.tier3_energy.units"],
        [f"{_TESTS}test_a_joule_is_a_newton_metre_and_a_watt_a_joule_per_second"],
    ),
    Assumption(
        "A3.12",
        "Heat warms a closed bath at its heat capacity",
        "Mechanical energy lost to a fluid is heat Q, and a closed bath of heat capacity C, "
        "surely positive and constant over the rise, that does no work warms by Q / C: the first "
        "law, dU = dQ, with U = C T. No heat leaves the bath. Added when Tier 3 was re-opened "
        "for Joule's paddle-wheel (re-opening 1).",
        ["engine.tier3_energy.heat.warming", "engine.tier3_energy.heat.heat_capacity"],
        [
            "tests/test_tier3_heat.py::test_a_kilojoule_into_a_kilogram_of_water_warms_it_by_heat"
            "_over_m_c",
            "tests/test_tier3_heat.py::test_a_bath_refuses_a_capacity_that_is_not_surely_positive",
        ],
    ),
)

TIER = 3  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
