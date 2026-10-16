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
