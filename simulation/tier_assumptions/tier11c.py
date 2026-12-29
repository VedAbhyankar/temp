"""The simulation layer's assumptions of Tier 11c, as a registry of its own (consolidation item 111).

Moved from simulation/epistemic/assumptions.py with its entries unchanged; simulation/epistemic/registry.py discovers this module.
"""

from physics.assumptions.tier0 import Assumption

_MOVING = "simulation.mixins.fields_that_move"
_MOVE = "tests/test_simulation_fields_that_move.py::"

ASSUMPTIONS = (
    Assumption(
        "A11.49",
        "The field's formulation, chosen at any moment",
        "The electromagnetic field is held on Yee grids stepped on the scene's clock, each "
        "taking every whole step of its own that fits before the scene's time, or computed "
        "from the driven charges, retarded from their past or instantaneous from their present "
        "places. A grid is rebuilt from the calls that made it when the scene starts again.",
        [
            f"{_MOVING}.FieldSpace.set_formulation",
            f"{_MOVING}.FieldSpace.advance",
            f"{_MOVING}.FieldSpace.field_at",
        ],
        [
            f"{_MOVE}test_the_grids_catch_up_with_the_scenes_clock_and_start_again_on_reset",
            f"{_MOVE}test_a_driven_charges_field_is_retarded_or_instantaneous_by_the_scenes_choice",
        ],
    ),
    Assumption(
        "A11.50",
        "A painted disturbance keeps Gauss's law",
        "Any component of c B may be painted, and E across the grid; E along the grid's own "
        "axes only as a swirl, the discrete curl of a potential, whose divergence is zero. A "
        "bump of E along an axis would hold a charge no one placed, and is refused.",
        [f"{_MOVING}.FieldSpace.paint", "physics.electromagnetism.fields_that_move.yee.YeeGrid.paint_swirl"],
        [f"{_MOVE}test_a_bump_of_e_along_the_grids_axes_is_refused_and_a_swirl_is_kept"],
    ),
    Assumption(
        "A11.51",
        "A what if is flagged in every reading",
        "Light slowed (mu0 kept as measured, eps0 = 1 / (mu0 c^2)), Faraday's law switched off, "
        "or the displacement current removed, so that nothing travels and only the "
        "instantaneous formulation holds: each bends a law of our universe, and every reading "
        "of the scene's fields names it.",
        [
            f"{_MOVING}.FieldSpace.what_ifs",
            f"{_MOVING}.FieldSpace.set_speed",
            f"{_MOVING}.FieldSpace.set_formulation",
            "physics.electromagnetism.fields_that_move.yee.YeeGrid.__init__",
        ],
        [
            f"{_MOVE}test_each_what_if_is_flagged_in_the_readings",
            f"{_MOVE}test_slow_light_reaches_five_metres_at_half_a_second",
        ],
    ),
    Assumption(
        "A11.52",
        "Every interaction acting at once declares its crossing ratio",
        "Each interaction the scene computes at once, gravitation (A5.1) and Coulomb's push "
        "between charges (A11.8), reads its crossing ratio, light's time across the bodies' "
        "largest separation over the least time in which a pair's separation changes; a "
        "source held still reads zero. Past the scene's model tolerance the row is flagged "
        "with the assumption it rests on. Beside it, the bound on Coulomb's field (A11.48) or "
        "gravitation's post-Newtonian sizes, labelled estimates.",
        ["simulation.mechanics.propagation._row"],
        [
            "tests/test_tier11c_propagation.py::"
            "test_a_charge_at_a_tenth_of_light_flags_coulombs_instantaneous_push",
            "tests/test_tier11c_propagation.py::"
            "test_the_earth_and_sun_cross_in_a_ten_thousandth_of_their_time_and_keep_a5_1",
        ],
    ),
    Assumption(
        "A11.45",
        "Momentum is promised counting the field's",
        "Between moving charges the pushes need not be equal and opposite, and the bodies' "
        "momentum alone is not kept; the field's interaction momentum, eps0 times the integral "
        "of E1 x B2 + E2 x B1, changes at minus the forces' sum, and the account holds when it "
        "does within three times its quadrature's estimated error and the sum's range. An "
        "instantaneous field holds no momentum, and its pushes pair exactly.",
        [f"{_MOVING}.FieldSpace.momentum_account"],
        [
            "tests/test_tier11c_third_law.py::"
            "test_the_preset_reads_the_failure_and_the_field_paying_for_it",
            "tests/test_tier11c_third_law.py::"
            "test_an_instantaneous_field_keeps_the_third_law_and_holds_no_momentum",
        ],
    ),
    Assumption(
        "A11.53",
        "A driven charge's driver is outside",
        "A driven charge moves as its path says; the field's push on it is read and not obeyed, "
        "and its driver supplies the opposite push from outside the system, booked beside the "
        "field's momentum so that the account closes.",
        [f"{_MOVING}.FieldSpace.forces", f"{_MOVING}.FieldSpace.momentum_account"],
        [
            "tests/test_tier11c_third_law.py::"
            "test_the_preset_reads_the_failure_and_the_field_paying_for_it"
        ],
    ),
    Assumption(
        "A11.54",
        "A wire is a neutral lattice of driven charges",
        "A wire is a lattice of point charges along x: rings of ions at rest and as many electrons per metre on its "
        "axis, drifting at one speed, so it is neutral in its own frame. Each charge moves uniformly for all time and "
        "its field is Heaviside's from its present place, Lienard and Wiechert's exactly; the wire is finite, its "
        "ends as far from the test charges as its rings reach.",
        ["simulation.mechanics.charged_wire.Wire", "simulation.mechanics.charged_wire.Wire.field"],
        ["tests/test_tier13b_wire.py::test_a_wire_holds_as_many_electrons_as_ions"],
    ),
)

TIER = '11c'
LAYER = "simulation"
