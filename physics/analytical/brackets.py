"""The Poisson bracket of two functions of a phase state.

    {f, g} = sum_i (df/dq_i dg/dp_i - df/dp_i dg/dq_i),
each derivative one dual seed (A10.2). For a quantity f with no t of its own,
df/dt = {f, H} along every motion: f is kept exactly where {f, H} = 0. A bracket whose
range holds zero at the states checked is evidence at those states, labelled so; a
bracket whose range excludes zero proves f is not kept (A10.13).

Derivation: docs/notes/tier_notes/tier10.md, "Poisson brackets".
"""

TIER = (10, "")  # the tier that introduced this module

from mathematics.core.quantity import Quantity
from mathematics.core.numbers import is_proven, new_tag, seeded, slope


def poisson_bracket(f, g, q, p, t):
    """{f, g} at (q, p, t), f and g functions (q, p, t) of one number each."""
    proven = is_proven(q)
    unit = Quantity(1.0) if proven else 1.0
    total = None
    for i in range(len(q)):
        by = {}
        for role, values in (("q", q), ("p", p)):
            tag = new_tag(proven)
            moved = list(values)
            moved[i] = seeded(moved[i], unit, tag)
            per = values[i].dimension if proven else None
            args = (moved, p) if role == "q" else (q, moved)
            by[role] = (slope(f(*args, t), tag, per), slope(g(*args, t), tag, per))
        term = by["q"][0] * by["p"][1] - by["p"][0] * by["q"][1]
        total = term if total is None else total + term
    return total


def verdict(bracket):
    """The verdict: "surely nonzero" where the range excludes zero, a proof that f changes;
    "agrees with zero" where it holds zero, evidence at this state alone (A10.13)."""
    if isinstance(bracket, Quantity):
        surely = bracket.lower > 0.0 or bracket.upper < 0.0  # A10.13: proven to change
    else:
        surely = bracket != 0.0
    return "surely nonzero" if surely else "agrees with zero"
