"""The simulation layer's assumptions of Tier 11, as a registry of its own (consolidation item 111).

Moved from simulation/epistemic/assumptions.py with its entries unchanged; simulation/epistemic/registry.py discovers this module.
"""

from physics.assumptions.tier0 import Assumption

_SCENE = "simulation.scene.Scene"
_CHARGES = "simulation.mechanics.charges.Charges"
_CHARGED = "tests/test_simulation_charges.py::"

ASSUMPTIONS = (
    Assumption(
        "A11.15",
        "Charges and sources are named and changed at any moment",
        "A body's charge, and every source of E or B (a uniform field, a fixed charge, a shell, "
        "a wire, a loop, a magnet), is set, added or removed at any moment, each source by its "
        "name; each change begins a new stretch for the laws and starts the Boris step afresh "
        "from the bodies as they are. A charged body is stepped by Boris apart from Tier 5's "
        "World, as Tier 9's springs hold theirs; a body with a charge and a spring, or with a "
        "charge in gravitation between bodies, is refused.",
        [
            f"{_SCENE}.set_charge",
            f"{_SCENE}.add_wire",
            f"{_SCENE}.add_loop",
            f"{_SCENE}.add_magnet",
            f"{_CHARGES}.add_source",
            f"{_CHARGES}.changed",
            f"{_CHARGES}._refuse",
        ],
        [
            f"{_CHARGED}test_a_proton_across_one_tesla_runs_the_cyclotron_circle_within_borises_"
            "errors",
            f"{_CHARGED}test_a_source_added_mid_run_begins_a_new_stretch_and_a_charge_on_a_spring"
            "_is_refused",
        ],
    ),
    Assumption(
        "A11.16",
        "The field layers are readings, and field lines are drawing",
        "The sandbox's layers sample E, phi, B and A at the centres of a grid: a grid of at most "
        "16 cells a side keeps each sample's range, a finer one keeps the middles alone, for "
        "drawing, and each sample says which. Field lines and equipotentials are traced from "
        "nominal samples by fixed steps, the midpoint rule along the field and marching squares "
        "across phi: drawing, with no physics claimed of them. The sandbox draws them over the "
        "view as simulation.charge_drawing returns them, a layer's lines cut short at a time "
        "budget and said to be, and the viz package paints and computes nothing.",
        [
            "simulation.observables.charge_readings.field_layers",
            "simulation.observables.charge_readings.field_line",
            "simulation.observables.charge_readings.equipotentials",
            "simulation.mechanics.charge_drawing.drawing",
        ],
        [
            f"{_CHARGED}test_the_layers_keep_ranges_on_a_coarse_grid_and_lines_leave_plus_for_minus",
            "tests/test_viz_charges.py::test_the_drawing_in_space_traces_closed_lines_of_b_round_"
            "a_wire",
        ],
    ),
    Assumption(
        "A11.17",
        "The laws the charges promise",
        "Energy is promised where the fields are static and every magnetic force is at right "
        "angles to its charge's velocity, so that it does no work (A5.13); a magnetic force with "
        "a share along v (A11.6 bent), or a charge that leaks (A11.1 bent), withholds it, the "
        "Laws table naming the bend. Momentum and angular momentum are "
        "promised where every force is an equal and opposite pair along a line: a fixed source "
        "pushes from outside, and the magnetic forces between moving charges are no such pair "
        "(A11.13), so either withholds them.",
        [f"{_SCENE}.laws", f"{_CHARGES}.withheld"],
        [
            f"{_CHARGED}test_a_proton_across_one_tesla_runs_the_cyclotron_circle_within_borises_"
            "errors",
            f"{_CHARGED}test_two_like_charges_part_keeping_momentum_and_energy",
            "tests/test_tier11a_current_presets.py::test_the_systems_energy_holds_the_charges_"
            "pair_energy_where_only_charges_act",
        ],
    ),
    Assumption(
        "A11.18",
        "A what if is a bend, flagged in every reading",
        "A law bent from ours is a bend of the assumption that states it, chosen with scene.bend "
        "(A0.43) and named in every reading of the charges: Coulomb's exponent 2 + delta "
        "(A11.3), like charges that attract (A11.81), a magnetic force with a share along v "
        "(A11.6), a charge that leaks away (A11.1), a magnetic pole (A11.9). The Scene's "
        "set_coulomb_exponent, set_like_charges_attract and set_lorentz_what_if are those bends "
        "by name; set_leak and add_monopole are refused in our universe.",
        [
            f"{_SCENE}.set_coulomb_exponent",
            f"{_SCENE}.set_like_charges_attract",
            f"{_SCENE}.set_lorentz_what_if",
            f"{_SCENE}.set_leak",
            f"{_SCENE}.add_monopole",
            f"{_CHARGES}.what_ifs",
            "simulation.mechanics.charges.Monopole",
            "simulation.mechanics.charges._law_changed",
        ],
        [
            f"{_CHARGED}test_a_magnetic_force_along_v_does_work_and_is_flagged",
            "tests/test_tier11a_bends.py::test_a_leak_and_a_pole_are_refused_in_our_universe_and_"
            "allowed_in_one_that_bends_them",
        ],
    ),
    Assumption(
        "A11.88",
        "A drop in a gas feels Stokes's drag with Cunningham's slip",
        "A charged drop of radius a moving slowly through a gas of viscosity eta feels "
        "-6 pi eta a v / (1 + A l / a): Stokes's law, which holds where the drop's Reynolds "
        "number is small, with Cunningham's slip term A l / a for a mean free path l not small "
        "beside a (Millikan 1913 measured A = 0.874). Within a step the push is constant, so the "
        "drop relaxes to its terminal velocity exactly, by exp(-zeta dt / m); the step's "
        "velocity at its end is run forward. The slip term is zero or more; a drop with a drag "
        "is refused where a magnetic field acts, since Boris's turn has no drag; the drag "
        "withholds energy, turned into the gas's heat.",
        [
            f"{_SCENE}.set_stokes_drag",
            f"{_CHARGES}.set_stokes_drag",
            f"{_CHARGES}._turn",
            f"{_CHARGES}._refuse",
            f"{_CHARGES}.withheld",
        ],
        [
            "tests/test_tier11a_history.py::test_a_charged_drop_falls_at_stokess_speed_with_"
            "cunninghams_slip",
            "tests/test_tier11a_history.py::test_stokess_drag_is_refused_where_a_magnetic_field_"
            "acts_or_with_a_slip_below_zero",
        ],
    ),
    Assumption(
        "A11.89",
        "Two equal balls that touch share their charge equally",
        "Two equal conducting balls brought into contact and parted carry half their total "
        "charge each, by symmetry; the total is kept (A11.1). Both must carry a charge, zero "
        "allowed. Balls of unequal size share in proportion to their capacitances, which this "
        "scene does not compute.",
        [f"{_SCENE}.share_charge", f"{_CHARGES}.share"],
        [
            "tests/test_tier11a_history.py::test_two_equal_balls_that_touch_share_their_charge_"
            "and_keep_the_total"
        ],
    ),
)

TIER = 11
LAYER = "simulation"
