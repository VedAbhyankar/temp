"""Tier 0's engine assumptions, each with the code that enforces it and the test that checks it.

The enforcing code cites the id back on the line of its check, and
tests/test_tier0_assumptions.py fails if a named code or test is missing or uncited.

Enforces A0.1, A0.4, A0.5. Proof: tier0.md, "Methods and proofs", `tier0.py`, the module."""


# The six kinds of assumption (docs/project/plans/assumptions.md, section 2).
IDEALISATION = "idealisation"  # a model simpler than the world, with a limit
NUMERICAL = "numerical"  # a choice of method, with an error bound
SCOPE = "scope"  # what the tier leaves out and refuses
LAW = "law"  # a law taken as given
CONVENTION = "convention"  # a choice with no physical content
INVARIANT = "invariant"  # dimensions and ranges, held in every mode
KINDS = (IDEALISATION, NUMERICAL, SCOPE, LAW, CONVENTION, INVARIANT)
KINDS_WITHOUT_LIMIT = (CONVENTION, INVARIANT)  # the lint asks for a limit of every other kind

LIFT_HELD = "held"  # held in every mode
LIFT_LIFTABLE = "liftable"  # liftable in creative mode (creative_mode.md)
LIFTS = (LIFT_HELD, LIFT_LIFTABLE)

class NoBend:
    """bend: the assumption is not bendable, with the reason it is not (the plan's section 1)."""

    __slots__ = ("reason",)

    def __init__(self, reason):
        self.reason = reason

    def __eq__(self, other):
        return isinstance(other, NoBend) and other.reason == self.reason

    def __hash__(self):
        return hash(("NoBend", self.reason))

    def __repr__(self):
        return f"NoBend({self.reason!r})"


class Assumption:
    """One assumption: its id, title, statement, enforcing code and checking tests.

    liftable: whether creative mode may lift the assumption's checks (A0.49). False until a
    classification sprint has set it with its reason in the statement: a dimension, a range, or
    a computation with no meaning past the check is never lifted (docs/project/plans/creative_mode.md,
    section 2).

    The plan's fields (docs/project/plans/assumptions.md, section 1) default to None, which the lint
    (tools/figures_cli/assumptions.py lint) reports as missing until a record is rewritten:
    kind: one of KINDS; limit: where it stops holding, as a quantity and its error past it (not
    needed for CONVENTION or INVARIANT); bend: the id of its bend in simulation/epistemic/universe.py, or
    NoBend(reason); lift: LIFT_HELD or LIFT_LIFTABLE; shown_by: the presets that show it, a tuple of
    names; book: the book section that introduces it."""

    __slots__ = (
        "id", "title", "statement", "enforced_by", "checked_by", "liftable",
        "kind", "limit", "bend", "lift", "shown_by", "book",
    )  # fmt: skip

    def __init__(
        self, assumption_id, title, statement, enforced_by, checked_by, *, liftable=False,
        kind=None, limit=None, bend=None, lift=None, shown_by=None, book=None,
    ):  # fmt: skip
        self.id = assumption_id
        self.title = title
        self.statement = statement
        self.enforced_by = tuple(enforced_by)
        self.checked_by = tuple(checked_by)
        self.liftable = liftable
        self.kind = kind
        self.limit = limit
        self.bend = bend
        self.lift = lift
        self.shown_by = None if shown_by is None else tuple(shown_by)
        self.book = book

    def __repr__(self):
        return f"Assumption({self.id!r}, {self.title!r})"


_ENGINE = "physics.kinematics"
_QUANTITY = "mathematics.core.quantity"
_PARTICLE = "physics.kinematics.line_particle.Particle1D"
_CALCULATOR = "physics.kinematics.line_closed_form"
_MOTION = "tests/test_tier0_ball_drop.py::"
_EXTREMUM = "tests/test_tier0_extremum.py::"
_ARITHMETIC = "tests/test_tier0_units_and_margins.py::"
_REGISTRY = "tests/test_tier0_assumptions.py::"
_LAYERS = "tests/test_architecture.py::"
_HISTORY = "tests/test_tier0_history.py::"

ASSUMPTIONS = (
    Assumption(
        "A0.1",
        "One clock for everything (spec A4)",
        "Time is one scalar t for every object: a particle keeps no clock of its own, and one step size drives every particle at once. Long text: docs/notes/tier_notes/tier0.md, A0.1.",
        [_PARTICLE, f"{_PARTICLE}.step"],
        [f"{_REGISTRY}test_a_particle_keeps_no_clock_of_its_own"],
        kind="idealisation",
        limit="Margin v/c of the fastest body. Past it, two clocks at speed v run apart by gamma - 1, about (v/c)^2/2 of the elapsed time (Einstein 1905, section 4).",
        bend=NoBend("a clock per body is special relativity's assumption, a different theory with its own tier (Tier 15a), so this one has no value to set"),
        lift="held",
        shown_by=("CHASE",),
        book="none yet",
    ),
    Assumption(
        "A0.2",
        "Space and time are continuous (spec A6)",
        "Positions, velocities and times are finite reals; the one discreteness is the step dt, whose error is declared at each step. Long text: docs/notes/tier_notes/tier0.md, A0.2.",
        [f"{_QUANTITY}.Quantity.__init__", f"{_QUANTITY}._make",
         f"{_PARTICLE}.step", f"{_ENGINE}.rate_law.RateParticle1D.step",
         "mathematics.linalg.lattice.whole_cells"],
        [f"{_ARITHMETIC}test_space_and_time_hold_no_infinite_or_undefined_values",
         "tests/test_tier0_assumptions.py::test_a0_2_names_both_steps_and_the_passages_table",
         "tests/test_stop01_bends.py::test_on_a_lattice_a_half_cell_a_tick_is_refused_at_the_call_and_whole_cells_run"],
        kind="idealisation",
        limit="Margin dt over T, the shortest time scale of the motion (its period, or 1/|k| for the rate law). Past it the step error |a| dt^2/2 is a fraction (dt/T)^2 of the motion (Hairer, Norsett and Wanner 1993, II.1).",
        bend="A0.2",
        lift="held",
        shown_by=("CRUISING_ON_A_LATTICE", "ZENO_ON_A_LATTICE",),
        book="none yet",
    ),
    Assumption(
        "A0.3",
        "The system is closed (spec A7)",
        "A particle's next state comes from its own position, velocity, acceleration and the step, and from nothing else. Long text: docs/notes/tier_notes/tier0.md, A0.3.",
        [f"{_PARTICLE}.step"],
        [f"{_REGISTRY}test_a_particles_motion_depends_on_its_own_state_alone"],
        kind="idealisation",
        limit="Margin a_ext over |a|: the acceleration from outside the scene over the body's own. Past it the position is wrong by a_ext t^2 / 2 after time t (Newton 1687, Book I, Law II).",
        bend=NoBend("an outside push is a force the scene adds in a later tier, so this assumption has no value for it"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A0.4",
        "Motion is deterministic (spec A8)",
        "The same start and steps give the same numbers, bit for bit: the engine runs on arithmetic alone, with no random draws, and its one state between calls is the enforcement regime. Long text: docs/notes/tier_notes/tier0.md, A0.4.",
        [f"{_PARTICLE}.step"],
        [
            f"{_REGISTRY}test_the_same_drop_run_twice_gives_identical_numbers",
            f"{_LAYERS}test_the_mathematics_runs_on_the_math_module_alone",
        ],
        kind="numerical",
        limit="Margin none while the engine uses only the IEEE 754 operations, which round exactly. Past it a library function (exp, sin) may differ by one ulp, 2^-52 relative, between machines (IEEE 754-2019, clause 9).",
        bend=NoBend("a random step would be a different method, so this one has no value to set"),
        lift="held",
        shown_by=("DOUBLE_PENDULUM_TWINS",),
        book="none yet",
    ),
    Assumption(
        "A0.5",
        "Dimensions are checked",
        "Every physical number carries its dimension, a product of powers of the base dimensions; unlike dimensions are never added, subtracted or compared. Long text: docs/notes/tier_notes/tier0.md, A0.5.",
        [f"{_QUANTITY}._same_dimension", f"{_QUANTITY}.require"],
        [
            f"{_ARITHMETIC}test_a_length_and_a_time_cannot_be_added",
            f"{_ARITHMETIC}test_a_push_of_200_newtons_is_200_kilogram_metres_per_second_squared",
            f"{_ARITHMETIC}test_a_joule_per_kelvin_times_300_kelvins_is_300_joules",
            f"{_ARITHMETIC}test_a_coulomb_passing_in_a_second_is_a_current_of_one_ampere",
            f"{_MOTION}test_a_particle_refuses_a_position_in_seconds_and_a_time_step_in_metres",
        ],
        kind="invariant",
        bend=NoBend("a dimension is what a number is, and is no parameter; no bend makes a length and a time comparable"),
        lift="held",
        shown_by=("MARS_CLIMATE_ORBITER",),
        book="none yet",
    ),
    Assumption(
        "A0.6",
        "SI units",
        "A quantity is held in the SI unit of its dimension (metre, second, kilogram, kelvin, ampere); the engine has no other unit to hold it in. Long text: docs/notes/tier_notes/tier0.md, A0.6.",
        [f"{_QUANTITY}.Dimension"],
        [
            f"{_ARITHMETIC}test_100m_in_10s_is_a_speed_of_10m_per_s",
            f"{_ARITHMETIC}test_a_coulomb_passing_in_a_second_is_a_current_of_one_ampere",
        ],
        kind="convention",
        bend=NoBend("the unit is a scale of display: a bend would change only the printed number"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A0.7",
        "Binary64 arithmetic",
        "Arithmetic is IEEE 754 binary64, rounding to nearest with gradual underflow; every error bound is proven for it, and the engine checks it on load. Long text: docs/notes/tier_notes/tier0.md, A0.7.",
        [_QUANTITY, f"{_QUANTITY}._arithmetic_is_binary64"],
        [
            f"{_ARITHMETIC}test_the_engine_runs_on_binary64_rounding_to_nearest",
            f"{_ARITHMETIC}test_the_load_check_is_a_named_function_that_holds_the_three_underflow_clauses",
        ],
        kind="numerical",
        limit="Margin: results above 2^-1022 keep 2^-53 relative rounding. Below it, subnormal results lose bits, with an absolute error per operation up to 2^-1075 (IEEE 754-2019, subnormal numbers).",
        bend=NoBend("binary64 is the floor every proof stands on; a bend would make the other bounds untrue"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A0.8",
        "Every range holds the truth",
        "Every result's range holds the exact value it stands for: its ends are rounded outward, so the truth lies within the stored bounds. Long text: docs/notes/tier_notes/tier0.md, A0.8.",
        [
            f"{_QUANTITY}._half_ulp",
            f"{_QUANTITY}.Quantity.from_ends",
            f"{_QUANTITY}.Quantity.radius",
            f"{_QUANTITY}.Quantity.__add__",
            f"{_QUANTITY}.Quantity.__mul__",
            f"{_QUANTITY}.Quantity.__truediv__",
            f"{_QUANTITY}.sqrt",
            f"{_QUANTITY}._up",
            f"{_QUANTITY}._make",
        ],
        [
            f"{_ARITHMETIC}test_three_thousand_uncertain_operations_hold_the_exact_answer"
            "_within_five_ulps_extra",
            f"{_ARITHMETIC}test_results_too_small_for_a_normal_number_still_hold_the_exact_answer",
            f"{_ARITHMETIC}test_a_sum_and_a_difference_have_the_nearest_binary_ends_outward",
            f"{_ARITHMETIC}test_the_radius_is_a_valid_bound_from_the_ends_and_at_most_one_step_above_it",
            f"{_ARITHMETIC}test_a_quantity_from_its_ends_is_refused_when_its_value_lies_outside_them",
            f"{_ARITHMETIC}test_a_one_signed_range_keeps_its_lower_end_through_a_sum",
            "tests/test_stop01_bends.py::test_our_ranges_hold_the_exact_answer_and_a_world_without_outward"
            "_rounding_misses_it",
        ],
        kind="numerical",
        limit="Margin: the rounding error of one operation, at most half an ulp, 2^-53 relative. Past it, with ends rounded to nearest, the exact value can lie outside the stored range by that much per operation (Moore, Kearfott and Cloud 2009, chapter 2).",
        bend="A0.8",
        lift="held",
        shown_by=("CLOCK_WITHOUT_A_LEAST_COUNT", "RANGES_THAT_MISS",),
        book="none yet",
    ),
    Assumption(
        "A0.9",
        "Validated by overlapping ranges",
        "Quantities are never compared with ==; two agree when their ranges overlap, and a phenomenon is validated when its range overlaps the reference's. Long text: docs/notes/tier_notes/tier0.md, A0.9.",
        [f"{_QUANTITY}.Quantity.__eq__", f"{_QUANTITY}.agrees"],
        [
            f"{_ARITHMETIC}test_no_two_physical_quantities_are_compared_with_equals",
            f"{_ARITHMETIC}test_a_phenomenon_is_validated_when_its_error_range_overlaps_the"
            "_references",
        ],
        kind="numerical",
        limit="Margin: the gap between the two ranges in units of their radii. A verdict changes only where the ranges just touch, within one ulp of their value; the statistical verdict beyond is A0.40's.",
        bend=NoBend("a comparison by == is refused in every universe: overlapping ranges are what make a verdict proven"),
        lift="held",
        shown_by=("RANGES_THAT_MISS",),
        book="none yet",
    ),
    Assumption(
        "A0.10",
        "Inputs mean what they say",
        "A plain number enters as the binary64 value it is; a decimal meant exactly enters through decimal(), with its binary gap as the range; other text is refused. Long text: docs/notes/tier_notes/tier0.md, A0.10.",
        [
            f"{_QUANTITY}._coerce",
            f"{_QUANTITY}._quantity_argument",
            f"{_QUANTITY}.decimal",
            f"{_QUANTITY}.quoted",
            f"{_QUANTITY}._power_of_ten",
            f"{_QUANTITY}._parse_decimal",
        ],
        [
            f"{_ARITHMETIC}test_a_decimal_enters_exactly_when_binary_can_hold_it_and_with_its_gap"
            "_when_not",
            f"{_ARITHMETIC}test_a_figure_quoted_to_three_digits_stands_for_half_a_unit_either_side"
            "_of_its_last",
            f"{_ARITHMETIC}test_malformed_decimal_text_is_refused_even_when_its_number_is_known",
            f"{_ARITHMETIC}test_a_quoted_half_unit_is_the_same_on_every_machine",
            f"{_ARITHMETIC}test_the_functions_of_quantities_refuse_a_bare_number_by_name",
        ],
        kind="invariant",
        bend=NoBend("an input's range is what was typed: a bend would misstate the input"),
        lift="held",
        shown_by=("none yet",),
        book="docs/book/src/01-numbers.md",
    ),
    Assumption(
        "A0.11",
        "No guessing",
        "Where a range is too wide to decide an operation, the engine raises IndeterminateError; a comparison is true only when every member of the ranges agrees. Long text: docs/notes/tier_notes/tier0.md, A0.11.",
        [
            f"{_QUANTITY}.Quantity.__truediv__",
            f"{_QUANTITY}.Quantity._decide",
            f"{_QUANTITY}.sqrt",
            f"{_CALCULATOR}._real_roots",
            f"{_CALCULATOR}.time_at_velocity",
        ],
        [
            f"{_ARITHMETIC}test_dividing_by_something_that_may_be_zero_is_refused",
            f"{_ARITHMETIC}test_the_square_root_of_something_that_may_be_negative_is_refused",
            f"{_ARITHMETIC}test_a_discriminant_that_may_be_negative_is_refused",
            f"{_ARITHMETIC}test_a_comparison_is_true_when_every_member_stands_in_it_and_refused_"
            "when_the_ranges_cannot_decide",
            f"{_ARITHMETIC}test_the_four_comparisons_agree_with_the_exact_members_of_five_hundred_"
            "random_boxes",
            f"{_MOTION}test_calculator_will_not_guess_when_an_acceleration_may_be_zero",
        ],
        kind="invariant",
        bend=NoBend("a guessed answer is the refusal the ranges exist to prevent; no bend allows one"),
        lift="held",
        shown_by=("HOVER",),
        book="none yet",
    ),
    Assumption(
        "A0.12",
        "Quantities do not change",
        "A quantity, once made, never changes; motion gives a particle new quantities instead. Long text: docs/notes/tier_notes/tier0.md, A0.12.",
        [f"{_QUANTITY}.Quantity.__setattr__"],
        [f"{_ARITHMETIC}test_a_quantity_cannot_be_changed_once_made"],
        kind="invariant",
        bend=NoBend("a changed quantity would void the proof of every range it entered"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A0.13",
        "A point on a line",
        "A particle is a point on one straight line, with a position, velocity and acceleration along it, and nothing else: no size, shape or second axis. Long text: docs/notes/tier_notes/tier0.md, A0.13.",
        [_PARTICLE],
        [
            f"{_REGISTRY}test_a_particle_is_a_point_with_position_velocity_and_acceleration_alone",
            f"{_LAYERS}test_no_module_names_a_concept_from_a_later_tier",
        ],
        kind="idealisation",
        limit="Margin L over d: the body's size over the distance the motion covers. Past 1 % (a chosen margin) the body's extent matters, and it is no longer a point, and the position misses by about L/2 (Goldstein, Classical Mechanics, on rigid bodies).",
        bend=NoBend("a size is a later model, added with rigid bodies; this particle has no value for it"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A0.14",
        "Falling does not depend on the body",
        "A particle's acceleration is given outright: nothing about the body derives it, so bodies dropped together fall alike (Galileo's result, built in). Long text: docs/notes/tier_notes/tier0.md, A0.14.",
        [_PARTICLE],
        [f"{_REGISTRY}test_a_particle_is_a_point_with_position_velocity_and_acceleration_alone"],
        kind="law",
        limit="Margin F_drag over m g, the drag force over the weight. Past 1 % (a chosen margin) falls differ by about that fraction in time (Galileo 1638, Third Day; the drag law is Tier 9's).",
        bend=NoBend("a mass-dependent pull is an alternate universe the registry does not yet register"),
        lift="held",
        shown_by=("HALVING_THE_STEP", "TIMES_SQUARED", "ODD_NUMBERS", "THROWN_UP", "LEDGE_THROW", "DROPPED_AND_THROWN", "ROCKET", "ADDED_ACCELERATION", "GALILEOS_INCLINED_PLANE", "LAUNCH_45", "PROJECTILE_IN_COMPONENTS", "SAME_UPWARD_SPEED", "COMPLEMENTARY_ANGLES", "ROLLED_OFF_A_TABLE", "SEMI_PARABOLA", "MONKEY_AND_HUNTER", "CLIFF_LAUNCH", "KICK_TO_THE_SIDE", "GALILEOS_CHORDS", "SLANTED_ACCELERATION", "THROWN_AT_A_WALL", "BALL_FROM_A_MOVING_CART", "PROJECTILE_DECOMPOSED", "FLAT_CROSS_PRODUCT", "MASSES_FALL_TOGETHER",),
        book="none yet",
    ),
    Assumption(
        "A0.15",
        "Acceleration is constant through a step",
        "A particle's acceleration holds from a step's start to its end, changing only between steps; Euler's error bound is proven for exactly that. Long text: docs/notes/tier_notes/tier0.md, A0.15.",
        [f"{_PARTICLE}.step"],
        [
            f"{_REGISTRY}test_an_acceleration_changed_between_steps_holds_the_exact_motion",
            f"{_MOTION}test_eulers_declared_error_holds_the_exact_motion_at_every_step",
            f"{_EXTREMUM}test_a_ball_thrown_up_at_20_m_per_s_tops_out_inside_a_step"
            "_at_its_closed_form_moment",
        ],
        kind="idealisation",
        limit="Margin j dt over |a|, with j the jerk da/dt. Past it the step adds the next Taylor term, j dt^3 / 6, to the error of A0.16 (Hairer, Norsett and Wanner 1993, II.1).",
        bend=NoBend("a changing acceleration within a step is a different integrator, added as a method in a later tier"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A0.16",
        "Forward Euler, its error declared",
        "Forward Euler moves the position at the velocity the step began with, then adds a dt to the velocity; its error, 0.5 |a| dt^2 a step, is added to the range. Long text: docs/notes/tier_notes/tier0.md, A0.16.",
        [f"{_PARTICLE}.step", f"{_QUANTITY}.Quantity.widened_by"],
        [
            f"{_MOTION}test_car_accelerating_from_rest_at_2m_per_s2_for_10s_reaches_20m_per_s"
            "_after_100m",
            f"{_MOTION}test_halving_dt_changes_when_the_dropped_ball_lands",
            f"{_MOTION}test_a_body_whose_acceleration_may_be_zero_within_its_range_steps_on_and_holds"
            "_its_motion",
        ],
        kind="numerical",
        limit="Margin the global error 0.5 |a| t dt against the length L the answer is read in. Past it the error grows linearly in t and the declared range is too narrow (Hairer, Norsett and Wanner 1993, II.1).",
        bend=NoBend("a higher-order integrator is a different method, added in a later tier; Euler has no value for it"),
        lift="held",
        shown_by=("EULER_ERROR_GROWS",),
        book="none yet",
    ),
    Assumption(
        "A0.17",
        "Time steps forward",
        "A time step must be surely positive: zero, negative or possibly either is refused in our universe, where time runs forward through the step. Long text: docs/notes/tier_notes/tier0.md, A0.17.",
        [f"{_PARTICLE}.step", f"{_ENGINE}.rate_law.RateParticle1D.step"],
        [f"{_MOTION}test_time_only_steps_forward",
         "tests/test_tier0_enforcement.py::test_the_refusals_of_the_calculator_and_the_steps_name_their_ids",
         "tests/test_tier0_enforcement.py::test_a_lifted_a0_17_runs_both_steps_backward_with_the_bound_holding",
         "tests/test_stop01_bends.py::test_our_time_steps_forward_and_a_bent_universe_refuses_a_forward_step"],
        kind="numerical",
        limit="Margin dt over zero, in seconds. Past it, a step that is zero or surely negative is refused in our universe; lifted, it runs backward with the error 0.5 |a| dt^2 (creative_mode.md, section 3).",
        bend="A0.17",
        lift="liftable",
        liftable=True,
        shown_by=("TIME_RUN_BACKWARDS",),
        book="none yet",
    ),
    Assumption(
        "A0.18",
        "The calculator is a reference",
        "The closed forms never move a particle; they are the exact reference against which the stepped motion is validated. Long text: docs/notes/tier_notes/tier0.md, A0.18.",
        [_CALCULATOR],
        [f"{_REGISTRY}test_the_calculator_never_moves_a_particle"],
        kind="convention",
        bend=NoBend("a reference states the answer; it does not choose the motion, so it has no value to bend"),
        lift="held",
        shown_by=("none yet",),
        book="docs/book/earlier/02-falling.md",
    ),
    Assumption(
        "A0.19",
        "Resting is not arriving",
        "A body at rest at a place has no moment of arriving there, and bodies moving as one have no moment of meeting: the calculator reports none. Long text: docs/notes/tier_notes/tier0.md, A0.19.",
        [f"{_CALCULATOR}._real_roots"],
        [f"{_MOTION}test_calculator_gives_a_cart_at_rest_no_moment_of_reaching_anywhere"],
        kind="convention",
        bend=NoBend("an empty set of arrival moments is the definition the calculator uses, and is no quantity to bend"),
        lift="held",
        shown_by=("BALL_FROM_A_MOVING_CART",),
        book="none yet",
    ),
    Assumption(
        "A0.20",
        "One number is one number",
        "A quantity less itself is exactly zero however wide its range, and a decimal written twice is one quantity: two bodies at -9.8 m/s^2 share one acceleration. Long text: docs/notes/tier_notes/tier0.md, A0.20.",
        [f"{_QUANTITY}.Quantity.__sub__", f"{_QUANTITY}.decimal"],
        [
            f"{_ARITHMETIC}test_a_quantity_less_itself_is_exactly_zero",
            f"{_ARITHMETIC}test_the_same_decimal_written_twice_is_one_number",
        ],
        kind="invariant",
        bend=NoBend("exact cancellation is what the range arithmetic proves; a bend would let x - x differ from zero"),
        lift="held",
        shown_by=("HALVING_THE_STEP", "TIMES_SQUARED", "ODD_NUMBERS", "THROWN_UP", "LEDGE_THROW", "DROPPED_AND_THROWN", "ROCKET", "ADDED_ACCELERATION", "GALILEOS_INCLINED_PLANE", "LAUNCH_45", "PROJECTILE_IN_COMPONENTS", "SAME_UPWARD_SPEED", "COMPLEMENTARY_ANGLES", "ROLLED_OFF_A_TABLE", "SEMI_PARABOLA", "MONKEY_AND_HUNTER", "CLIFF_LAUNCH", "KICK_TO_THE_SIDE", "GALILEOS_CHORDS", "SLANTED_ACCELERATION", "THROWN_AT_A_WALL", "BALL_FROM_A_MOVING_CART", "PROJECTILE_DECOMPOSED", "FLAT_CROSS_PRODUCT",),
        book="none yet",
    ),
    Assumption(
        "A0.21",
        "Continuity brackets every event",
        "Motion is continuous, so a body on one side of a place at one moment and on the other later passed it between: that bracket is the event's window. Long text: docs/notes/tier_notes/tier0.md, A0.21.",
        [f"{_QUANTITY}.between"],
        [
            f"{_ARITHMETIC}test_a_moment_known_only_to_lie_between_two_others",
            f"{_MOTION}test_ball_dropped_from_20m_hits_ground_at_2_02s_falling_at_19_8m_per_s",
        ],
        kind="idealisation",
        limit="Margin |v| dt over L, the distance a body moves in a step over the length the event is read in. Past 1 % a body can pass a place unseen within one step, and the moment is bracketed only to dt (Apostol, Mathematical Analysis, the intermediate value theorem).",
        bend=NoBend("continuity is what makes the window a bracket; a jump is a different motion, the scene's jump of A0.36"),
        lift="held",
        shown_by=("none yet",),
        book="docs/book/earlier/02-falling.md",
    ),
    Assumption(
        "A0.41",
        "Current is a base dimension, in amperes",
        "Current is a base dimension beside length, time, mass and temperature, held in amperes: a coulomb is an ampere second, and a charge cannot be added to a time. Long text: docs/notes/tier_notes/tier0.md, A0.41.",
        [f"{_QUANTITY}.Dimension.__init__"],
        [f"{_ARITHMETIC}test_a_coulomb_passing_in_a_second_is_a_current_of_one_ampere"],
        kind="invariant",
        bend=NoBend("a dimension is not bent: the same dimension in other units is the same dimension"),
        lift="held",
        shown_by=("none yet",),
        book="docs/book/src/01-numbers.md",
    ),
    Assumption(
        "A0.42",
        "Temperature is a base dimension, in kelvins",
        "Temperature is a base dimension held in kelvins, so a temperature cannot be added to an energy; Boltzmann's constant turns one into the other. Long text: docs/notes/tier_notes/tier0.md, A0.42.",
        [f"{_QUANTITY}.Dimension.__init__"],
        [f"{_ARITHMETIC}test_a_joule_per_kelvin_times_300_kelvins_is_300_joules"],
        kind="invariant",
        bend=NoBend("a dimension is not bent: the same dimension in other units is the same dimension"),
        lift="held",
        shown_by=("none yet",),
        book="docs/book/src/01-numbers.md",
    ),
    Assumption(
        "A0.44",
        "A register keeps a set count of places",
        "A number held in a fixed-point register is cut after a set count of binary places, toward zero; a range spanning a tick of the register is refused. Long text: docs/notes/tier_notes/tier0.md, A0.44.",
        ["mathematics.core.register.chopped", "mathematics.core.register.held"],
        [
            f"{_HISTORY}test_a_tenth_chopped_to_23_binary_places_is_a_tenth_less_one_part_in_2_to_the_20",
            f"{_HISTORY}test_a_chop_the_range_cannot_decide_is_refused",
            "tests/test_stop01_bends.py::test_a_register_chops_ours_rounds_to_the_nearest_or_keeps_the_tenth",
        ],
        kind="numerical",
        limit="Margin the cut error in ticks: up to one tick, 2^-n s for n binary places. Past it the cut is wrong by that much: 1/10 s in 23 places misses by 0.1 x 2^-20 s, about 9.5e-8 s (GAO/IMTEC-92-26, 1992).",
        bend="A0.44",
        lift="held",
        shown_by=("CLOCK_THAT_ROUNDS", "CLOCK_WITHOUT_A_LEAST_COUNT",),
        book="none yet",
    ),
    Assumption(
        "A0.45",
        "Velocity given by place, v = kx",
        "A RateParticle1D's velocity is v = k x, a law taken as given, stepped forward by Euler; its error is declared and the step refused unless |k dt| < 1/2. Long text: docs/notes/tier_notes/tier0.md, A0.45.",
        [f"{_ENGINE}.rate_law.RateParticle1D.step"],
        [
            f"{_HISTORY}test_sagredos_body_at_rest_at_the_start_never_leaves_it",
            f"{_HISTORY}test_sagredos_body_from_one_metre_holds_the_exponential",
            f"{_HISTORY}test_a_rate_step_too_long_for_its_bound_is_refused",
        ],
        kind="law",
        limit="Margin u = |k dt|, which must stay below 1/2. At u = 0.4 the declared error |x| u^2 / (2 (1 - u)) is 0.13 |x|; at u of 1/2 or more the step is refused (Hairer, Norsett and Wanner 1993, II.1; Galileo 1638, Third Day).",
        bend=NoBend("the rate law belongs to this particle; an alternate rate law is a new law, registered when an alternate universe needs it"),
        lift="held",
        shown_by=("SPEED_PROPORTIONAL_TO_DISTANCE",),
        book="none yet",
    ),
    Assumption(
        "A0.48",
        "A bare number only when exact",
        "A quantity of radius 0 converts to its value; a ranged quantity has no single number, so float() of it is refused and a caller reads .lower or .upper. Long text: docs/notes/tier_notes/tier0.md, A0.48.",
        [f"{_QUANTITY}.Quantity.__float__"],
        [f"{_ARITHMETIC}test_a_ranged_quantity_has_no_single_number_and_an_exact_one_has_its_value"],
        kind="invariant",
        bend=NoBend("a ranged quantity's single number is a claim no proof backs; the refusal is the rule"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A0.49",
        "One named check for every refusal",
        "Every refusal goes through enforce(id, holds, message, error, lift=kind), whose id travels in the message; the engine runs on one thread, so one regime governs every check. Long text: docs/notes/tier_notes/tier0.md, A0.49.",
        ["mathematics.core.enforcement.enforce", "mathematics.core.enforcement.lifting"],
        [
            "tests/test_tier0_enforcement.py::test_a_failed_check_raises_with_its_id_in_the"
            "_message_and_on_the_exception",
            "tests/test_tier0_enforcement.py::test_the_block_ends_with_a_raise_and_our_universe"
            "_returns",
            f"{_LAYERS}test_no_module_imports_a_thread_or_process_library",
        ],
        kind="invariant",
        bend=NoBend("one check is how every refusal is seen; a bend would hide a refusal from the record"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
    Assumption(
        "A0.50",
        "A body that lands stays where it landed",
        "A body registered to come to rest at a watch's event keeps, from that moment, the place the event's window proves, with no velocity and no acceleration, and the run goes on for the other bodies; it is no contact force (a floor is Tier 7's, A7.1), and a body with a mass is taken out of every field's set. Long text: docs/notes/tier_notes/tier0.md, A0.50.",
        ["simulation.scene.Scene.rest_when", "simulation.scene.Scene._come_to_rest"],
        [
            "tests/test_tier0_rest.py::test_a_body_that_lands_stays_at_its_landing_while_the_others_fly_on",
            "tests/test_tier0_rest.py::test_a_line_rests_at_its_event_and_a_reset_sets_it_flying_again",
        ],
        kind="idealisation",
        limit="Margin: the window of the event, proven by the lookahead (A0.28): the body rests at the hull of its places over that window, so its range holds the place it reached.",
        bend=NoBend("a body that stays where it came down is a choice of the scene, stated by its `rest` line; no value of it is bent"),
        lift="held",
        shown_by=("none yet",),
        book="none yet",
    ),
)

TIER = 0  # the tier that first makes these assumptions (item 111: discovered by simulation/epistemic/registry.py)
LAYER = "engine"
