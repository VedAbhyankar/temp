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
    (tools/assumptions.py lint) reports as missing until a record is rewritten:
    kind: one of KINDS; limit: where it stops holding, as a quantity and its error past it (not
    needed for CONVENTION or INVARIANT); bend: the id of its bend in simulation/universe.py, or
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
_QUANTITY = "mathematics.quantity"
_PARTICLE = "physics.kinematics.line_particle.Particle1D"
_CALCULATOR = "physics.kinematics.line_closed_form"
_MOTION = "tests/test_tier0_ball_drop.py::"
_ARITHMETIC = "tests/test_tier0_units_and_margins.py::"
_REGISTRY = "tests/test_tier0_assumptions.py::"
_LAYERS = "tests/test_architecture.py::"
_HISTORY = "tests/test_tier0_history.py::"

ASSUMPTIONS = (
    Assumption(
        "A0.1",
        "One clock for everything (spec A4)",
        "Time is a single universal scalar t, identical for every object: a particle keeps no "
        "clock of its own, and whoever steps it supplies the time step, so one clock can drive "
        "every particle at once.",
        [_PARTICLE, f"{_PARTICLE}.step"],
        [f"{_REGISTRY}test_a_particle_keeps_no_clock_of_its_own"],
    ),
    Assumption(
        "A0.2",
        "Space and time are continuous (spec A6)",
        "Positions, velocities, accelerations and times are finite real numbers. The one "
        "discreteness is the time step dt chosen to compute with, a passage from the continuous "
        "motion with its model error declared at each step: for a particle with a constant a, "
        "the step's error is |a| dt^2 / 2 (A0.16), with criterion |a| dt^2 / (2 L) against the "
        "length L the answer is read in; for the rate law, u = |k dt| below 1/2 and the error "
        "|x| u^2 / (2 (1 - u)) (A0.45). The float's rounding and the register's cut are the "
        "other passages (A0.8, A0.44), each with its bound (docs/notes/tier_notes/tier0.md, "
        "Passages from the discrete to the continuous). Bendable (A0.43, Stop 1): a lattice of cells, whole "
        "cells for a place and whole cells a tick for a velocity, read on the Euler step's line "
        "(mathematics.lattice.whole_cells); a place or a velocity off the lattice is refused at the call, "
        "naming A0.2.",
        [f"{_QUANTITY}.Quantity.__init__", f"{_QUANTITY}._make",
         f"{_PARTICLE}.step", f"{_ENGINE}.rate_law.RateParticle1D.step",
         "mathematics.lattice.whole_cells"],  # fmt: skip
        [f"{_ARITHMETIC}test_space_and_time_hold_no_infinite_or_undefined_values",
         "tests/test_tier0_assumptions.py::test_a0_2_names_both_steps_and_the_passages_table",
         "tests/test_stop01_bends.py::test_on_a_lattice_a_half_cell_a_tick_is_refused_at_the_call_and_whole_cells_run"],  # fmt: skip
    ),
    Assumption(
        "A0.3",
        "The system is closed (spec A7)",
        "A particle's next state is computed from its own position, velocity and acceleration "
        "and the time step, and from nothing else.",
        [f"{_PARTICLE}.step"],
        [f"{_REGISTRY}test_a_particles_motion_depends_on_its_own_state_alone"],
    ),
    Assumption(
        "A0.4",
        "Motion is deterministic (spec A8)",
        "The same start and the same steps give the same numbers, bit for bit: the engine "
        "runs on arithmetic alone, with nothing random and no hidden state. The one state the "
        "engine keeps between calls is the enforcement regime: set only by a `with lifting(...)` "
        "block its caller writes, restored when the block ends, our universe outside every "
        "block. A run that no check refuses gives the same numbers, bit for bit, in either "
        "mode.",
        [f"{_PARTICLE}.step"],
        [
            f"{_REGISTRY}test_the_same_drop_run_twice_gives_identical_numbers",
            f"{_LAYERS}test_the_mathematics_runs_on_the_math_module_alone",
        ],
    ),
    Assumption(
        "A0.5",
        "Dimensions are checked",
        "Every physical number carries its dimension, a product of powers of the base "
        "dimensions: length and time, Tier 0's, mass, added when Tier 2 opened, temperature, "
        "added when Tier 12 opened, and current, added when Tier 11 opened; quantities "
        "of different dimensions are never added, subtracted or compared, and each physical "
        "role requires its own dimension.",
        [f"{_QUANTITY}._same_dimension", f"{_QUANTITY}.require"],
        [
            f"{_ARITHMETIC}test_a_length_and_a_time_cannot_be_added",
            f"{_ARITHMETIC}test_a_push_of_200_newtons_is_200_kilogram_metres_per_second_squared",
            f"{_ARITHMETIC}test_a_joule_per_kelvin_times_300_kelvins_is_300_joules",
            f"{_ARITHMETIC}test_a_coulomb_passing_in_a_second_is_a_current_of_one_ampere",
            f"{_MOTION}test_a_particle_refuses_a_position_in_seconds_and_a_time_step_in_metres",
        ],
    ),
    Assumption(
        "A0.6",
        "SI units",
        "Values are held in SI units, metres, seconds, from Tier 2 kilograms, from Tier 12 "
        "kelvins and from Tier 11 amperes: a "
        "quantity's unit is the SI unit of its dimension, and no other unit exists to hold "
        "it in.",
        [f"{_QUANTITY}.Dimension"],
        [
            f"{_ARITHMETIC}test_100m_in_10s_is_a_speed_of_10m_per_s",
            f"{_ARITHMETIC}test_a_coulomb_passing_in_a_second_is_a_current_of_one_ampere",
        ],
    ),
    Assumption(
        "A0.7",
        "Binary64 arithmetic",
        "Arithmetic is IEEE 754 binary64, rounding to nearest, ties to even, with gradual "
        "underflow; every error bound "
        "is proven for that arithmetic, which is checked when the engine loads: a subnormal "
        "result is kept (flush-to-zero gives 0), a subnormal operand is read (denormals-are-zero "
        "gives 0) and the gap above zero is 2^-1074.",
        [_QUANTITY, f"{_QUANTITY}._arithmetic_is_binary64"],
        [
            f"{_ARITHMETIC}test_the_engine_runs_on_binary64_rounding_to_nearest",
            f"{_ARITHMETIC}test_the_load_check_is_a_named_function_that_holds_the_three_underflow_clauses",
        ],
    ),
    Assumption(
        "A0.8",
        "Every range holds the truth",
        "Every result's range holds the exact value of what it stands for. A quantity stores "
        "its nominal value, the number the simulation steps, and a proven lower and upper end: "
        "the exact value lies in [lower, upper], and so does the nominal value; the radius is "
        "derived from them, max(value - lower, upper - value) rounded upward. A sum's and a "
        "difference's ends are the sums of the operands' ends rounded outward by the sign of "
        "TwoSum's exact error. Every other operation finds a value and a radius and stores the "
        "ends value -/+ radius rounded outward: its rounding error is counted exactly where an "
        "error-free transformation applies and bounded by half an ulp where none does, or by "
        "2**-1074 where the result is so small that half an ulp would itself round to zero; the "
        "operands' ranges are spread through, and every radius is rounded upward. Bendable (A0.43, Stop 1): "
        "a universe whose ranges are not rounded outward (quantity.outward_rounding), read on the line of "
        "Scene.step.",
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
    ),
    Assumption(
        "A0.9",
        "Validated by overlapping ranges",
        "Physical quantities are never compared with ==; two agree when their error ranges "
        "overlap, and a phenomenon is validated only when its range overlaps the reference's.",
        [f"{_QUANTITY}.Quantity.__eq__", f"{_QUANTITY}.agrees"],
        [
            f"{_ARITHMETIC}test_no_two_physical_quantities_are_compared_with_equals",
            f"{_ARITHMETIC}test_a_phenomenon_is_validated_when_its_error_range_overlaps_the"
            "_references",
        ],
    ),
    Assumption(
        "A0.10",
        "Inputs mean what they say",
        "A plain number is the binary64 value it is, exactly; an integer binary64 cannot hold "
        "is a range holding it, its nominal value the nearest float. A decimal meant exactly enters "
        "through decimal(), with the gap to its binary value as its range; a measured figure "
        "enters through quoted(), with half a unit of its last digit. Text that is no decimal "
        "figure is refused, whatever was written before it. The functions of quantities "
        "(sqrt, agrees, between, widened_by) take a Quantity and refuse a plain number by name.",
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
    ),
    Assumption(
        "A0.11",
        "No guessing",
        "Where an error range is too wide to decide what an operation needs, a divisor that may "
        "be zero, a square root of what may be negative, an acceleration that may be zero, a "
        "discriminant that may be negative, a comparison whose two ranges overlap, the engine "
        "raises IndeterminateError. A comparison is true when every member of the first range "
        "stands in the relation to every member of the second, false when none does.",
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
    ),
    Assumption(
        "A0.12",
        "Quantities do not change",
        "A quantity, once made, never changes; motion changes a particle by giving it new "
        "quantities.",
        [f"{_QUANTITY}.Quantity.__setattr__"],
        [f"{_ARITHMETIC}test_a_quantity_cannot_be_changed_once_made"],
    ),
    Assumption(
        "A0.13",
        "A point on a line",
        "A particle is a point on one straight line: a position, a velocity and an acceleration "
        "along it, whose signs give direction along the line, and nothing else: no size, no "
        "shape, no second axis.",
        [_PARTICLE],
        [
            f"{_REGISTRY}test_a_particle_is_a_point_with_position_velocity_and_acceleration_alone",
            f"{_LAYERS}test_no_module_names_a_concept_from_a_later_tier",
        ],
    ),
    Assumption(
        "A0.14",
        "Falling does not depend on the body",
        "How a particle accelerates is given outright, and nothing about what it is derives it: a particle carries "
        "no mass or any property that could make two bodies dropped together fall apart "
        "(Galileo's result, built in).",
        [_PARTICLE],
        [f"{_REGISTRY}test_a_particle_is_a_point_with_position_velocity_and_acceleration_alone"],
    ),
    Assumption(
        "A0.15",
        "Acceleration is constant through a step",
        "A particle's acceleration holds from the start of a step to its end; it changes only "
        "between steps, and Euler's error bound is proven for exactly that.",
        [f"{_PARTICLE}.step"],
        [
            f"{_REGISTRY}test_an_acceleration_changed_between_steps_holds_the_exact_motion",
            f"{_MOTION}test_eulers_declared_error_holds_the_exact_motion_at_every_step",
        ],
    ),
    Assumption(
        "A0.16",
        "Forward Euler, its error declared",
        "Forward Euler is Tier 0's one integrator: the position moves at the velocity the step "
        "began with, then the velocity gains a*dt. Its truncation error, at most 0.5*|a|*dt**2 "
        "a step, is added to the position's range, and the position itself receives no correction.",
        [f"{_PARTICLE}.step", f"{_QUANTITY}.Quantity.widened_by"],
        [
            f"{_MOTION}test_car_accelerating_from_rest_at_2m_per_s2_for_10s_reaches_20m_per_s"
            "_after_100m",
            f"{_MOTION}test_halving_dt_changes_when_the_dropped_ball_lands",
            f"{_MOTION}test_a_body_whose_acceleration_may_be_zero_within_its_range_steps_on_and_holds"
            "_its_motion",
        ],
    ),
    Assumption(
        "A0.17",
        "Time steps forward",
        "A time step must be surely positive: zero, negative, or possibly either, is refused in "
        "our universe. Lifted (creative mode), a step surely negative runs the same Euler step "
        "backward, and its bound holds: for a constant a, x(t + h) = x + v h + a h^2 / 2 for every "
        "real h, so the truncation of A0.16 encloses it; the rate law's bound |w|^2 / (2 (1 - |w|)), "
        "w = k dt, holds for either sign of dt (creative_mode.md, section 3). Bendable (A0.43, Stop 1): "
        "a universe whose step is surely negative, read on the step's line and the scene's.",
        [f"{_PARTICLE}.step", f"{_ENGINE}.rate_law.RateParticle1D.step"],
        [f"{_MOTION}test_time_only_steps_forward",
         "tests/test_tier0_enforcement.py::test_the_refusals_of_the_calculator_and_the_steps_name_their_ids",
         "tests/test_tier0_enforcement.py::test_a_lifted_a0_17_runs_both_steps_backward_with_the_bound_holding",
         "tests/test_stop01_bends.py::test_our_time_steps_forward_and_a_bent_universe_refuses_a_forward_step"],  # fmt: skip
        liftable=True,
    ),
    Assumption(
        "A0.18",
        "The calculator is a reference",
        "The closed forms never move a particle; they are the exact reference the stepped "
        "motion is validated against.",
        [_CALCULATOR],
        [f"{_REGISTRY}test_the_calculator_never_moves_a_particle"],
    ),
    Assumption(
        "A0.19",
        "Resting is not arriving",
        "A body at rest at a place for all time has no moment of arriving there, and two bodies "
        "moving as one have no moment of meeting: the calculator gives none.",
        [f"{_CALCULATOR}._real_roots"],
        [f"{_MOTION}test_calculator_gives_a_cart_at_rest_no_moment_of_reaching_anywhere"],
    ),
    Assumption(
        "A0.20",
        "One number is one number",
        "A quantity less itself is exactly zero, however wide its range; and a decimal is "
        "the same number each time it is written, so decimal() returns one quantity for it. "
        "Two bodies given -9.8 m/s^2 fall at one rate, their accelerations' difference "
        "exactly zero, a range of radius zero.",
        [f"{_QUANTITY}.Quantity.__sub__", f"{_QUANTITY}.decimal"],
        [
            f"{_ARITHMETIC}test_a_quantity_less_itself_is_exactly_zero",
            f"{_ARITHMETIC}test_the_same_decimal_written_twice_is_one_number",
        ],
    ),
    Assumption(
        "A0.21",
        "Continuity brackets every event",
        "Motion is continuous, so a body surely on one side of a place at one moment and surely "
        "on the other at a later one passed it in between: that bracket is the window an event "
        "is validated against.",
        [f"{_QUANTITY}.between"],
        [
            f"{_ARITHMETIC}test_a_moment_known_only_to_lie_between_two_others",
            f"{_MOTION}test_ball_dropped_from_20m_hits_ground_at_2_02s_falling_at_19_8m_per_s",
        ],
    ),
    Assumption(
        "A0.41",
        "Current is a base dimension, in amperes",
        "Current is a base dimension beside length, time, mass and temperature, held in "
        "amperes: a coulomb is an ampere second, a volt a kg m^2/(s^3 A), a tesla a "
        "kg/(s^2 A), and a charge cannot be added to a time. Added when Tier 11 opened (the SI "
        "of 2019 fixes the elementary charge exactly).",
        [f"{_QUANTITY}.Dimension.__init__"],
        [f"{_ARITHMETIC}test_a_coulomb_passing_in_a_second_is_a_current_of_one_ampere"],
    ),
    Assumption(
        "A0.42",
        "Temperature is a base dimension, in kelvins",
        "Temperature is a fifth base dimension beside length, time and mass, held in kelvins: "
        "a temperature cannot be added to an energy, and Boltzmann's constant, in joules per "
        "kelvin, turns one into the other. Added when Tier 12 opened (the SI of 2019 fixes "
        "the constant exactly).",
        [f"{_QUANTITY}.Dimension.__init__"],
        [f"{_ARITHMETIC}test_a_joule_per_kelvin_times_300_kelvins_is_300_joules"],
    ),
    Assumption(
        "A0.44",
        "A register keeps a set count of binary places",
        "A number held in a fixed-point register is cut after its binary places toward zero, "
        "exactly: 1/10 s in the Patriot's 23 places is 838860/2^23 s, short by 0.1 x 2^-20 s. "
        "A range that spans a tick of the register has two possible cuts and is refused. Added "
        "when Tier 0 was re-opened for the history of numbers (GAO/IMTEC-92-26). Bendable (A0.43, "
        "Stop 1): a register that rounds to the nearest place or keeps its number exactly "
        "(mathematics.register.held).",
        ["mathematics.register.chopped", "mathematics.register.held"],
        [
            f"{_HISTORY}test_a_tenth_chopped_to_23_binary_places_is_a_tenth_less_one_part_in_2_to_the_20",
            f"{_HISTORY}test_a_chop_the_range_cannot_decide_is_refused",
            "tests/test_stop01_bends.py::test_a_register_chops_ours_rounds_to_the_nearest_or_keeps_the_tenth",
        ],
    ),
    Assumption(
        "A0.45",
        "A velocity may be given by place: the rate law v = k x",
        "A RateParticle1D has its velocity given by its place, v = k x, with k in 1/s: Sagredo's "
        "rule of a speed in proportion to the distance fallen. A0.14 holds for it in a new form: "
        "nothing about the body derives its motion, which the law gives outright. Forward Euler "
        "steps it, x += k x dt, and declares its error, |x| u^2 / (2 (1 - u)) with u = |k| dt, "
        "refused unless u < 1/2. Its exact motion is x0 e^(k t). Added when Tier 0 was re-opened "
        "for Galileo's refutation (Two New Sciences, Third Day).",
        [f"{_ENGINE}.rate_law.RateParticle1D.step"],
        [
            f"{_HISTORY}test_sagredos_body_at_rest_at_the_start_never_leaves_it",
            f"{_HISTORY}test_sagredos_body_from_one_metre_holds_the_exponential",
            f"{_HISTORY}test_a_rate_step_too_long_for_its_bound_is_refused",
        ],
    ),
    Assumption(
        "A0.48",
        "A bare number leaves a quantity only when exact",
        "A quantity of radius 0 converts to its value, which is its exact value (A0.8); a ranged "
        "quantity has no single number, and float() of it is refused: the exact value is any "
        "member of an interval of positive width, and one float would state one of them without "
        "proof. A caller that needs the nominal midpoint reads .value, and one that needs a "
        "proven bound reads .lower or .upper. Added in the rigour sweep (sprint F4).",
        [f"{_QUANTITY}.Quantity.__float__"],
        [f"{_ARITHMETIC}test_a_ranged_quantity_has_no_single_number_and_an_exact_one_has_its_value"],
    ),
    Assumption(
        "A0.49",
        "One named check for every refusal, on one thread",
        "Every refusal goes through enforce(id, holds, message, error, lift=kind): the id "
        "travels in the message and on the exception, a condition the ranges cannot decide "
        "raises naming the id and A0.11 in every mode, and a check of kind HELD, or of an "
        "assumption the ledger does not lift, raises in every mode. In creative mode, a "
        "`with lifting(ledger):` block, a liftable check that fails is recorded and the run "
        "goes on. The engine runs on one thread: the regime is a module list, read by the "
        "thread that pushed it, so no module of engine/ or simulation/ starts another thread "
        "or process that would run a check outside the block. The exceptions are the "
        "offline precomputation of simulation/neptune.py, which runs no Scene and whose "
        "worker processes run in our universe, and the lattice of a film of light "
        "(simulation/film_readings.light_frame), whose workers compute Lienard and Wiechert's "
        "terms with c and k passed in, and only for a scene that bends no law outside a "
        "lifting block; any other scene's lattice is read on the one thread.",
        ["mathematics.enforcement.enforce", "mathematics.enforcement.lifting"],
        [
            "tests/test_tier0_enforcement.py::test_a_failed_check_raises_with_its_id_in_the"
            "_message_and_on_the_exception",
            "tests/test_tier0_enforcement.py::test_the_block_ends_with_a_raise_and_our_universe"
            "_returns",
            f"{_LAYERS}test_no_module_imports_a_thread_or_process_library",
        ],
    ),
)

TIER = 0  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
