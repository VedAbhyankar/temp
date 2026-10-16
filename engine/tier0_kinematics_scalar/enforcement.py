"""The one check every refusal goes through, and the context that lifts it (A0.49).

A refusal is a call `enforce(id, holds, message, error, lift=kind)`: the assumption id travels
with the check, in the message and on the exception as `assumption_ids`. In our universe a check
that fails raises. In creative mode (a `with lifting(ledger):` block the Scene opens) a check of a
liftable kind that the ledger lifts is recorded and the run goes on. Three cases raise in every
mode: a check the ranges cannot decide (A0.11), a check of kind HELD, and an assumption the ledger
does not lift. Plan: docs/plans/creative_mode.md.

This module imports nothing, so every tier can import it without importing a later tier.
"""

# --- the error classes every tier raises ------------------------------------------------


class DimensionError(TypeError):
    """A quantity's dimension does not fit the sum, comparison or role it is given."""


class IndeterminateError(ArithmeticError):
    """A range is too wide to decide what an operation needs, such as whether a divisor is zero."""


# --- the kinds of check, and the third answer of a decision by ranges --------------------

INPUT = "input"  # a value a call or a law receives
PRECONDITION = "precondition"  # the domain of a law or a model
EVENT = "event"  # an event's outcome set against the rule it must keep
HELD = "held"  # in every mode: a dimension, a range, a computation with no meaning past it
KINDS = (INPUT, PRECONDITION, EVENT, HELD)


class Undecided:
    """The third answer of a decision by ranges: members stand on both sides of the condition.

    It has no truth value: reading it as True or False would be the guess A0.11 forbids."""

    __slots__ = ()

    def __bool__(self):
        raise TypeError("an undecided condition is neither true nor false (A0.11)")

    def __repr__(self):
        return "UNDECIDED"


UNDECIDED = Undecided()

# --- the regime -------------------------------------------------------------------------

_ledgers = []  # the ledgers `lifting` has pushed, innermost last; None is our universe


class lifting:
    """A block in which checks are read against `ledger`, restored when the block ends.

    `lifting(None)` pushes our universe. The one state the engine keeps between calls is this
    list, set only by a `with` block its caller writes and popped on a raise as well (A0.49)."""

    __slots__ = ("ledger",)

    def __init__(self, ledger):
        self.ledger = ledger

    def __enter__(self):
        _ledgers.append(self.ledger)
        return self.ledger

    def __exit__(self, exc_type, exc, traceback):
        _ledgers.pop()
        return False  # a raise passes through


def enforce(assumption_id, holds, message, error=ValueError, *, lift=HELD):
    """The one check every refusal goes through (A0.49).

    holds: True, False or UNDECIDED, the assumption's condition decided by the ranges.
    True: returns True. UNDECIDED: raises IndeterminateError naming the id and A0.11, in every
    mode. False: raises error(f"{message} ({assumption_id})") with assumption_ids set to
    (assumption_id,); inside `lifting(ledger)`, where `lift` is a kind but HELD and the ledger
    lifts the id for that kind, the failure is recorded in the ledger and False is returned."""
    if lift not in KINDS:
        raise ValueError(f"a check's lift is one of {KINDS}, not {lift!r} (A0.49)")
    if holds is True:
        return True
    if holds is UNDECIDED:  # A0.11: the ranges leave the condition open, in every mode
        failure = IndeterminateError(
            f"{message} ({assumption_id}): the ranges cannot decide whether it holds (A0.11)"
        )
        failure.assumption_ids = (assumption_id, "A0.11")
        raise failure
    if holds is not False:
        raise TypeError(f"a check's condition is True, False or UNDECIDED, not {holds!r} (A0.49)")
    ledger = _ledgers[-1] if _ledgers else None
    if ledger is not None and lift != HELD and ledger.lifts(assumption_id, lift):
        ledger.record(assumption_id, lift, message)  # creative mode: recorded, the run goes on
        return False
    failure = error(f"{message} ({assumption_id})")  # our universe, or a check that is never lifted
    failure.assumption_ids = (assumption_id,)
    raise failure
