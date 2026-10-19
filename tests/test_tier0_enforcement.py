"""Tier 0's one named check, enforce, and the context that lifts it (creative mode, sprint C1).

Every refusal goes through enforce(id, holds, message, error, lift=kind). In our universe a failed
check raises with the assumption id in the message and on the exception; inside a
`with lifting(ledger):` block a check of a liftable kind, which the ledger lifts, is recorded and
the run goes on. A check the ranges leave undecided raises in every mode (A0.11), and so does one
of kind HELD. Plan: docs/plans/creative_mode.md, sections 1 to 3.
"""

import pytest

from engine.tier0_kinematics_scalar import enforcement, quantity
from engine.tier0_kinematics_scalar.enforcement import (
    EVENT,
    HELD,
    INPUT,
    PRECONDITION,
    UNDECIDED,
    IndeterminateError,
    enforce,
    lifting,
)


class StubLedger:
    """A ledger that lifts one assumption id and keeps the rows it is given."""

    def __init__(self, lifted_id):
        self.lifted_id = lifted_id
        self.rows = []

    def lifts(self, assumption_id, kind):
        return assumption_id == self.lifted_id and kind != HELD

    def record(self, assumption_id, kind, message):
        self.rows.append((assumption_id, kind, message))


def test_a_failed_check_raises_with_its_id_in_the_message_and_on_the_exception():
    with pytest.raises(ValueError) as caught:
        enforce("A0.17", False, "m")
    assert str(caught.value).endswith("(A0.17)")
    assert caught.value.assumption_ids == ("A0.17",)
    with pytest.raises(OverflowError) as caught:  # the caller's own error class is kept
        enforce("A0.2", False, "past binary64", OverflowError)
    assert caught.value.assumption_ids == ("A0.2",)
    assert enforce("A0.17", True, "m") is True


def test_a_check_the_ranges_cannot_decide_raises_naming_the_id_and_a0_11_in_every_mode():
    with pytest.raises(IndeterminateError) as caught:
        enforce("A0.17", UNDECIDED, "dt may be zero")
    assert "A0.17" in str(caught.value) and "A0.11" in str(caught.value)
    assert caught.value.assumption_ids == ("A0.17", "A0.11")
    ledger = StubLedger("A0.17")
    with lifting(ledger):
        with pytest.raises(IndeterminateError):
            enforce("A0.17", UNDECIDED, "dt may be zero", lift=INPUT)
    assert ledger.rows == []


def test_inside_lifting_a_liftable_kind_is_recorded_and_returns_false_and_held_still_raises():
    ledger = StubLedger("A0.17")
    with lifting(ledger):
        for kind in (INPUT, PRECONDITION, EVENT):
            assert enforce("A0.17", False, "a step must go forward", lift=kind) is False
        with pytest.raises(ValueError):
            enforce("A0.17", False, "a step must go forward", lift=HELD)
        with pytest.raises(ValueError):  # the ledger lifts one id only
            enforce("A0.99", False, "another check", lift=INPUT)
        assert enforce("A0.17", True, "holds", lift=INPUT) is True
    assert [row[:2] for row in ledger.rows] == [("A0.17", INPUT), ("A0.17", PRECONDITION), ("A0.17", EVENT)]
    assert ledger.rows[0][2] == "a step must go forward"
    assert len([r for r in ledger.rows if r[1] == INPUT]) == 1


def test_the_block_ends_with_a_raise_and_our_universe_returns():
    ledger = StubLedger("A0.17")
    with lifting(ledger):
        assert enforce("A0.17", False, "m", lift=INPUT) is False
    with pytest.raises(ValueError):  # after the block
        enforce("A0.17", False, "m", lift=INPUT)
    with pytest.raises(RuntimeError):
        with lifting(ledger):
            raise RuntimeError("left by a raise")
    with pytest.raises(ValueError):  # after a block left by a raise
        enforce("A0.17", False, "m", lift=INPUT)
    with lifting(ledger):  # lifting(None) pushes our universe inside a creative block
        with lifting(None):
            with pytest.raises(ValueError):
                enforce("A0.17", False, "m", lift=INPUT)
        assert enforce("A0.17", False, "m", lift=INPUT) is False


def test_a_decision_is_true_false_or_undecided_and_nothing_else():
    assert repr(UNDECIDED) == "UNDECIDED" and enforcement.UNDECIDED is UNDECIDED
    with pytest.raises(TypeError):
        bool(UNDECIDED)  # an undecided answer is never read as a truth value
    with pytest.raises(TypeError):
        enforce("A0.17", 1, "m")
    with pytest.raises(ValueError, match="lift"):
        enforce("A0.17", False, "m", lift="sometimes")


def test_the_error_classes_live_in_enforcement_and_quantity_re_exports_them():
    assert quantity.IndeterminateError is enforcement.IndeterminateError
    assert quantity.DimensionError is enforcement.DimensionError
    assert issubclass(enforcement.IndeterminateError, ArithmeticError)
    assert issubclass(enforcement.DimensionError, TypeError)


# --- C2: decide(a, relation, b), the decision by the ranges ---------------------------------


def test_decide_reads_the_proven_ends_and_answers_true_false_or_undecided():
    from engine.tier0_kinematics_scalar.enforcement import DimensionError, decide
    from engine.tier0_kinematics_scalar.quantity import METRE, SECOND, Quantity

    assert decide(Quantity(1.0, radius=1.0), "<", Quantity(1.5)) is UNDECIDED
    assert decide(Quantity(1.0, radius=0.1), "<", Quantity(1.5)) is True
    assert decide(Quantity(1.0, radius=0.1), ">", Quantity(1.5)) is False
    with pytest.raises(DimensionError):
        decide(Quantity(1.0, METRE), "<", Quantity(1.5, SECOND))
    assert decide(Quantity(0.0), "!=", 0.0) is False  # one point against the same point
    assert decide(Quantity(2.0, radius=1.0), "!=", Quantity(5.0, radius=1.0)) is True
    assert decide(Quantity(2.0, radius=2.0), "!=", Quantity(3.0, radius=2.0)) is UNDECIDED
    assert decide(Quantity(1.0), "<=", 1) is True and decide(1, "<", Quantity(1.0)) is False
    with pytest.raises(DimensionError):  # a plain number is dimensionless
        decide(Quantity(1.0, METRE), "<", 2.0)
    with pytest.raises(ValueError, match="relation"):
        decide(Quantity(1.0), "==", Quantity(1.0))
    with pytest.raises(TypeError):
        decide(Quantity(1.0), "<", "a")


def test_decide_agrees_with_the_exact_members_of_boxes_on_a_small_grid():
    import random
    from fractions import Fraction

    from engine.tier0_kinematics_scalar.enforcement import decide
    from engine.tier0_kinematics_scalar.quantity import METRE, Quantity

    holds = {
        "<": lambda x, y: x < y,
        "<=": lambda x, y: x <= y,
        ">": lambda x, y: x > y,
        ">=": lambda x, y: x >= y,
        "!=": lambda x, y: x != y,
    }

    def members(q):
        # every half-integer of the grid inside the box, its ends included: the ends lie on the
        # grid, and a relation among grid points decides the same as one among all the reals
        # between them, since the other box's ends are grid points too
        return [Fraction(k, 2) for k in range(0, 9) if q.lower <= Fraction(k, 2) <= q.upper]

    rng = random.Random(109)
    answers = {True: 0, False: 0, "undecided": 0}
    for _ in range(600):
        points = [rng.choice([0.0, 1.0, 2.0, 3.0, 4.0]) for _ in range(4)]
        a = Quantity.from_ends(min(points[:2]), min(points[:2]), max(points[:2]), METRE)
        b = Quantity.from_ends(min(points[2:]), min(points[2:]), max(points[2:]), METRE)
        for symbol, relation in holds.items():
            pairs = [relation(x, y) for x in members(a) for y in members(b)]
            answer = decide(a, symbol, b)
            where = (a.lower, a.upper, symbol, b.lower, b.upper)
            if all(pairs):
                assert answer is True, where
            elif not any(pairs):
                assert answer is False, where
            else:
                assert answer is UNDECIDED, where
            answers[answer if answer is not UNDECIDED else "undecided"] += 1
    assert all(count > 100 for count in answers.values())


def test_the_refusals_of_the_calculator_and_the_steps_name_their_ids():
    """Each refusal converted to enforce (A0.11 in the calculator, A0.17 in the two steps) raises
    with its id on the exception: a range that may be zero, a discriminant that may be negative,
    a step that is not surely forward, and a step whose dt the ranges leave open."""
    from engine.tier0_kinematics_scalar import closed_form, rate_law
    from engine.tier0_kinematics_scalar.particle import Particle1D
    from engine.tier0_kinematics_scalar.quantity import (
        METRE,
        METRE_PER_SECOND,
        METRE_PER_SECOND_SQUARED,
        SECOND,
        Quantity,
    )

    may_be_zero = Quantity(0.0, METRE_PER_SECOND_SQUARED, radius=1.0)
    start_v = Quantity(0.0, METRE_PER_SECOND)
    with pytest.raises(IndeterminateError) as found:  # A0.11: the divisor a
        closed_form.time_at_velocity(start_v, may_be_zero, Quantity(1.0, METRE_PER_SECOND))
    assert "A0.11" in found.value.assumption_ids

    # the discriminant q^2 - 4 p r, with r = x0 - x in [-0.5, 0.5] m, is open in sign
    with pytest.raises(IndeterminateError) as found:  # A0.11: the discriminant
        closed_form.times_at_position(Quantity(0.0, METRE, radius=0.5), start_v,
                                      Quantity(-9.8, METRE_PER_SECOND_SQUARED), Quantity(0.0, METRE))
    assert "A0.11" in found.value.assumption_ids

    ball = Particle1D(x=Quantity(20.0, METRE), v=Quantity(0.0, METRE_PER_SECOND),
                      a=Quantity(-9.8, METRE_PER_SECOND_SQUARED))
    with pytest.raises(ValueError) as found:  # A0.17: surely backward
        ball.step(Quantity(-0.001, SECOND))
    assert found.value.assumption_ids == ("A0.17",)
    with pytest.raises(IndeterminateError) as found:  # A0.17 with dt that may be backward
        ball.step(Quantity(0.001, SECOND, radius=0.002))
    assert found.value.assumption_ids == ("A0.17", "A0.11")

    walker = rate_law.RateParticle1D(Quantity(1.0, METRE), rate_law.PER_SECOND * 0.5)
    with pytest.raises(ValueError) as found:  # A0.17 in the rate law
        walker.step(Quantity(-0.001, SECOND))
    assert found.value.assumption_ids == ("A0.17",)


def test_a_lifted_a0_17_runs_both_steps_backward_with_the_bound_holding():
    """A0.17 is liftable on its proof (creative_mode.md, section 3): a ledger that lifts it lets a
    step surely negative run, and each step's range holds the exact motion. The rate law's bound
    must hold for negative dt too: with w = k dt = -0.05, the old form (k dt)^2 / (2 (1 - k dt))
    gives 0.00119, less than the true error 0.00123 of e^w - 1 - w, and the range would miss e^w."""
    import math

    from engine.tier0_kinematics_scalar import rate_law
    from engine.tier0_kinematics_scalar.particle import Particle1D
    from engine.tier0_kinematics_scalar.quantity import (
        METRE,
        METRE_PER_SECOND,
        METRE_PER_SECOND_SQUARED,
        SECOND,
        Quantity,
    )

    ledger = StubLedger("A0.17")
    with lifting(ledger):
        ball = Particle1D(x=Quantity(20.0, METRE), v=Quantity(0.0, METRE_PER_SECOND),
                          a=Quantity(-9.8, METRE_PER_SECOND_SQUARED))
        ball.step(Quantity(-0.1, SECOND))
        walker = rate_law.RateParticle1D(Quantity(1.0, METRE), rate_law.PER_SECOND * 0.5)
        walker.step(Quantity(-0.1, SECOND))
    assert [row[0] for row in ledger.rows] == ["A0.17", "A0.17"]
    exact_fall = 20.0 - 9.8 * 0.1 * 0.1 / 2.0  # x + v h + a h^2 / 2 at h = -0.1 s
    assert ball.x.lower <= exact_fall <= ball.x.upper
    exact_growth = math.exp(-0.05)  # e^(k h) at h = -0.1 s with k = 0.5 /s
    assert walker.x.lower <= exact_growth <= walker.x.upper
