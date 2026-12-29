"""The simulation layer's assumptions of Tier 8, as a registry of its own (consolidation item 111).

Moved from simulation/epistemic/constraint_assumptions.py with its entries unchanged; simulation/epistemic/registry.py discovers this module.
"""

from physics.assumptions.tier0 import Assumption

_SCENE = "simulation.scene.Scene"
_HOLD = "simulation.mechanics.constraints"
_T = "tests/test_tier8_constraints.py::test_"
_SLOPE = "tests/test_tier7_block_on_a_slope.py::test_a_steel_block_on_a_steel_slope_at_30_degrees_stays_put"

ASSUMPTIONS = (
    Assumption(
        "A8.12",
        "The rigid model leaves a split open",
        "Where the rigid model leaves contact forces open, two points of one box on a face, the "
        "solver's split is one solution of many; the readings mark the split so and report the "
        "pair's sums as determined.",
        ["simulation.observables.readings.friction"],
        [f"{_T}the_readings_give_each_joint_and_each_friction_point"],
    ),
    Assumption(
        "A8.15",
        "Joints are named, added and removed at any moment",
        "A distance joint, a rope or a revolute joint is added by name between two bodies or a "
        "body and a fixed place, its anchors kept in each body's own frame, and removed at any "
        "moment; each change starts a new stretch for the laws.",
        [f"{_SCENE}._add_joint", f"{_SCENE}.remove_joint"],
        [f"{_T}a_disc_on_a_distance_joint_keeps_its_length"],
    ),
    Assumption(
        "A8.16",
        "Surfaces and their pairs",
        "Each body may have a surface; each pair of surfaces has a static and a kinetic "
        "coefficient from the scene's table, measured (a dataset's figure) or chosen; a pair "
        "with no row is frictionless.",
        [f"{_SCENE}.set_surface", f"{_SCENE}.set_friction", "simulation.mechanics.surfaces.Surfaces.pair"],
        [_SLOPE],
    ),
    Assumption(
        "A8.17",
        "Friction's work is heat",
        "Friction's work at each point, its impulse times the mean sliding speed over the step, "
        "is booked as heat; energy is withdrawn where friction can act.",
        [f"{_HOLD}._heat", f"{_HOLD}.withheld"],
        [f"{_T}a_universe_whose_friction_pushes_speeds_a_shoved_block_up_at_0_2_g"],
    ),
    Assumption(
        "A8.18",
        "A fixed pivot pushes from outside",
        "A fixed pivot, a static body or a driven body pushes from outside the system: momentum "
        "is withdrawn; energy is promised only where every joint is fixed and ideal, no friction "
        "acts and no correction moves a body.",
        [f"{_HOLD}.withheld"],
        [f"{_T}a_disc_on_a_distance_joint_keeps_its_length"],
    ),
    Assumption(
        "A8.19",
        "A held stretch of the calculator",
        "A body held at rest by its constraints, or sliding on one fixed face with every point "
        "sliding one way, keeps one stretch of its calculator across steps, the constraints' "
        "forces in its closed form, checked at every step against the run.",
        [f"{_HOLD}._calculators", f"{_HOLD}._sliding", f"{_SCENE}.hold"],
        [f"{_T}a_held_block_keeps_one_stretch_of_its_calculator_at_rest_and_sliding"],
    ),
    Assumption(
        "A8.20",
        "The constraints are solved after each step",
        "After each step is checked, every island of contacts and joints is solved at the new "
        "places, the impulses applied, places corrected where the scene asks, and the island "
        "logged.",
        [f"{_HOLD}.resolve"],
        [f"{_T}a_disc_on_a_distance_joint_keeps_its_length", _SLOPE],
    ),
    Assumption(
        "A8.22",
        "The scene's choice of error frame",
        "A scene carries a joint island's error in Lohner's turned frame by default, or per axis "
        "where it asks, chosen before a run; an island the frame cannot carry, or whose ranges "
        "were set by hand since, starts again from its box per axis.",
        [f"{_SCENE}.set_error_frame", f"{_HOLD}._carry_frames"],
        ["tests/test_tier8_lohner.py::test_a_5_degree_swing_keeps_the_true_swing_past_one_period",
         "tests/test_tier8_lohner.py::test_the_error_frame_is_chosen_before_a_run"],
    ),
)

TIER = 8
LAYER = "simulation"
