"""The one check every refusal goes through, and the context that lifts it (A0.49).

A refusal is a call `enforce(id, holds, message, error, lift=kind)`: the assumption id travels
with the check, in the message and on the exception as `assumption_ids`. In our universe a check
that fails raises. In creative mode (a `with lifting(ledger):` block the Scene opens) a check of a
liftable kind that the ledger lifts is recorded and the run goes on. Three cases raise in every
mode: a check the ranges cannot decide (A0.11), a check of kind HELD, and an assumption the ledger
does not lift. Plan: docs/project/plans/creative_mode.md.

This module imports only stdlib `contextvars`, so every tier can import it without importing a
later tier and concurrent contexts never share mutable regime stack state.
"""

import contextvars

TIER = (0, "")  # the tier that introduced this module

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

# --- the decision by ranges ---------------------------------------------------------------

RELATIONS = ("<", "<=", ">", ">=", "!=")


def _ends(operand, role):
    """(lower, upper, dimension) of a quantity, or of a plain number as the exact point it is.

    A plain number carries no dimension, which `decide` reads as the dimensionless one (A0.10)."""
    if isinstance(operand, (int, float)) and not isinstance(operand, bool):
        return float(operand), float(operand), None
    if hasattr(operand, "lower") and hasattr(operand, "upper") and hasattr(operand, "dimension"):
        return operand.lower, operand.upper, operand.dimension
    raise TypeError(f"{role} of a decision is a quantity or a number, not {operand!r} (A0.10)")


def decide(a, relation, b):
    """Whether every member of a stands in `relation` to every member of b: True; whether none
    does: False; otherwise UNDECIDED. relation is one of <, <=, >, >=, !=.

    The answer is read from the proven ends `lower` and `upper` alone, and the dimensions are
    checked first (A0.5); a plain number enters as the exact point it is, dimensionless.

    Proof (A0.8, A0.11): every member a' of a lies in [a.lower, a.upper], every member b' of b in
    [b.lower, b.upper]. For <: if a.upper < b.lower, every a' <= a.upper < b.lower <= b', so
    a' < b' for every pair: True. If a.lower >= b.upper, every a' >= a.lower >= b.upper >= b',
    so no pair has a' < b': False. Otherwise a.lower < b.upper and a.upper >= b.lower, and both a
    pair with a' < b' (a.lower and b.upper) and a pair with a' >= b' (a.upper and b.lower) lie in
    the ranges: UNDECIDED. The other three orders follow by swapping the operands and the
    strictness. For !=: if a.upper < b.lower or b.upper < a.lower, the ranges share no member:
    True. If a.lower = a.upper = b.lower = b.upper, each range is one point and the two points
    are equal: False. Otherwise the ranges share a member and one of them holds a second member:
    UNDECIDED. The ends are compared as stored: a comparison of floats rounds nothing."""
    if relation not in RELATIONS:
        raise ValueError(f"a relation is one of {RELATIONS}, not {relation!r} (A0.49)")
    a_low, a_high, a_dimension = _ends(a, "the first operand")
    b_low, b_high, b_dimension = _ends(b, "the second operand")
    if a_dimension is None and b_dimension is not None:
        a_dimension = type(b_dimension)()  # the dimensionless one
    elif b_dimension is None and a_dimension is not None:
        b_dimension = type(a_dimension)()
    if a_dimension != b_dimension:
        raise DimensionError(f"cannot decide {a} {relation} {b}: {a_dimension} is not {b_dimension} (A0.5)")
    if relation == "<":
        surely, none = a_high < b_low, a_low >= b_high
    elif relation == "<=":
        surely, none = a_high <= b_low, a_low > b_high
    elif relation == ">":
        surely, none = a_low > b_high, a_high <= b_low
    elif relation == ">=":
        surely, none = a_low >= b_high, a_high < b_low
    else:  # !=
        surely = a_high < b_low or b_high < a_low
        none = a_low == a_high == b_low == b_high
    if surely:
        return True
    return False if none else UNDECIDED


# --- the regime -------------------------------------------------------------------------

_ledgers_var = contextvars.ContextVar("physics_engine_enforcement_ledgers", default=())


class RegimeSnapshot:
    """Immutable snapshot of the active enforcement regime stack in one context (A0.49)."""

    __slots__ = ("_ledgers",)

    def __init__(self, ledgers=()):
        object.__setattr__(self, "_ledgers", tuple(ledgers))

    def __setattr__(self, name, value):
        raise AttributeError("RegimeSnapshot is immutable (A0.49)")

    def __delattr__(self, name):
        raise AttributeError("RegimeSnapshot is immutable (A0.49)")

    @property
    def ledgers(self):
        """Immutable tuple of ledgers from outermost to innermost (None is our universe)."""
        return self._ledgers

    @property
    def active_ledger(self):
        """The innermost ledger in the snapshot, or None for our universe."""
        return self._ledgers[-1] if self._ledgers else None

    @property
    def depth(self):
        """Number of nested `lifting` entries captured in this snapshot."""
        return len(self._ledgers)

    @property
    def is_lifted(self):
        """Whether any ledger other than our universe is active in this snapshot."""
        return any(ledger is not None for ledger in self._ledgers)

    def __eq__(self, other):
        if not isinstance(other, RegimeSnapshot):
            return NotImplemented
        return self._ledgers == other._ledgers

    def __repr__(self):
        return f"RegimeSnapshot(ledgers={self._ledgers!r})"


def snapshot_regime():
    """Capture the current context's immutable enforcement regime stack (A0.49)."""
    return RegimeSnapshot(_ledgers_var.get())


def restore_regime(snapshot):
    """Set the current context's enforcement regime stack from `snapshot` (A0.49).

    Returns the `contextvars.Token` for the previous value."""
    if not isinstance(snapshot, RegimeSnapshot):
        raise TypeError(f"restore_regime expects a RegimeSnapshot, not {snapshot!r} (A0.49)")
    return _ledgers_var.set(snapshot.ledgers)


class using_regime:
    """A block that runs under an explicit `RegimeSnapshot`, restored when the block ends (A0.49)."""

    __slots__ = ("snapshot", "_tokens")

    def __init__(self, snapshot):
        if not isinstance(snapshot, RegimeSnapshot):
            raise TypeError(f"using_regime expects a RegimeSnapshot, not {snapshot!r} (A0.49)")
        self.snapshot = snapshot
        self._tokens = []

    def __enter__(self):
        self._tokens.append(_ledgers_var.set(self.snapshot.ledgers))
        return self.snapshot

    def __exit__(self, exc_type, exc, traceback):
        _ledgers_var.reset(self._tokens.pop())
        return False


class lifting:
    """A block in which checks are read against `ledger`, restored when the block ends.

    `lifting(None)` pushes our universe. The regime stack is kept in a `ContextVar` as an
    immutable tuple, so `contextvars.copy_context()` never shares mutable stack state across
    independent contexts (A0.49)."""

    __slots__ = ("ledger", "_tokens")

    def __init__(self, ledger):
        self.ledger = ledger
        self._tokens = []

    def __enter__(self):
        self._tokens.append(_ledgers_var.set(_ledgers_var.get() + (self.ledger,)))
        return self.ledger

    def __exit__(self, exc_type, exc, traceback):
        _ledgers_var.reset(self._tokens.pop())
        return False  # a raise passes through


def lifted():
    """Whether a `lifting` block for a ledger other than our universe is open (A0.49)."""
    return any(ledger is not None for ledger in _ledgers_var.get())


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
    ledgers = _ledgers_var.get()
    ledger = ledgers[-1] if ledgers else None
    if ledger is not None and lift != HELD and ledger.lifts(assumption_id, lift):
        ledger.record(assumption_id, lift, message)  # creative mode: recorded, the run goes on
        return False
    failure = error(f"{message} ({assumption_id})")  # our universe, or a check that is never lifted
    failure.assumption_ids = (assumption_id,)
    raise failure
