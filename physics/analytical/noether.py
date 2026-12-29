"""Noether's theorem as code: a symmetry of L found, and the quantity it keeps promised.

If a family of changes q -> G_eps(q, t), G_0(q, t) = q, leaves L unchanged up to a total
derivative, dL(G_eps(q), d/dt G_eps(q), t)/deps at eps = 0 equal to dF/dt, then

    Q = sum_i (dL/dq_dot_i) dq_i - F,    dq_i = dG_eps,i/deps at eps = 0,

is constant along every true path. Proof: dQ/dt = sum [d/dt(dL/dq_dot_i) dq_i +
dL/dq_dot_i d/dt dq_i] - dF/dt; by the Euler-Lagrange equations the first term is
dL/dq_i dq_i; so dQ/dt = dL/deps - dF/dt = 0 (E. Noether, 1918). A shift in time is the
same argument with t: where L has no t, the energy function h = sum q_dot_i dL/dq_dot_i - L
is kept (Jacobi's integral; T + U where the places have no t, A10.5).

The engine takes each slope by one dual seed: eps for the change, and one seed along
(q_dot, 1) for d/dt G_eps. Its verdict on a symmetry (A10.6):
- promised: the slope dL/deps - dF/dt is exactly zero, value and radius, at every state
  checked: L never sees eps, or every route by which it sees it cancels exactly. It holds
  by L's form, at every state.
- evidence: the slope's range holds zero at every state checked, but is not exactly zero:
  evidence at those states, labelled so, as the turning hoop's L in an inertial frame,
  whose t cancels between cos^2 and sin^2 only within rounding.
- broken: the slope is surely nonzero at some state: nothing is promised.

Derivation: docs/notes/tier_notes/tier10.md, "Noether's theorem, whole".
"""

TIER = (10, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, SECOND, Quantity
from mathematics.core.numbers import is_proven, new_tag, seeded, slope

PROMISED, EVIDENCE, BROKEN = "promised", "evidence", "broken"


class TimeShift:
    """t -> t + eps: kept where L has no t, its kept quantity the energy function h (A10.5)."""

    name = "a shift in time"

    def __repr__(self):
        return "TimeShift()"


class Shift:
    """q_i -> q_i + eps: kept where L does not contain q_i, its kept quantity the momentum p_i."""

    def __init__(self, coordinate, name=None):
        self.coordinate = coordinate
        self.name = name or f"a shift of coordinate {coordinate}"

    def __repr__(self):
        return f"Shift({self.coordinate})"


class Family:
    """q -> change(q, t, eps, p), any family with change(q, t, 0, p) = q, eps dimensionless;
    gauge(q, t, p): F, where L changes by the total derivative dF/dt (a boost), or None."""

    def __init__(self, name, change, gauge=None):
        self.name, self.change, self.gauge = name, change, gauge

    def __repr__(self):
        return f"Family({self.name!r})"


def symmetry_slope(system, symmetry, q, q_dot, t):
    """dL/deps - dF/dt at the state (q, q_dot, t), each slope by one dual seed (A10.6)."""
    proven = is_proven(q)
    one = Quantity(1.0, DIMENSIONLESS) if proven else 1.0
    if isinstance(symmetry, TimeShift):
        tag = new_tag(proven)
        value = system.lagrangian(q, q_dot, seeded(t, one, tag))
        return slope(value, tag, SECOND if proven else None)
    if isinstance(symmetry, Shift):
        tag = new_tag(proven)
        qs = list(q)
        qs[symmetry.coordinate] = seeded(qs[symmetry.coordinate], one, tag)
        per = q[symmetry.coordinate].dimension if proven else None
        return slope(system.lagrangian(qs, q_dot, t), tag, per)
    eps = new_tag(proven)
    zero = seeded(0.0 * one, one, eps)
    p = system.p(proven)
    places = symmetry.change(list(q), t, zero, p)
    along = new_tag(proven)
    qs = [seeded(x, v, along) for x, v in zip(q, q_dot)]
    ts = seeded(t, one, along)
    per_second = SECOND if proven else None
    rates = [slope(x, along, per_second) for x in symmetry.change(qs, ts, zero, p)]
    found = slope(system.lagrangian(places, rates, t), eps)
    if symmetry.gauge is not None:
        found = found - slope(symmetry.gauge(qs, ts, p), along, per_second)
    return found


def variation(system, symmetry, q, t):
    """dq_i = dG_eps,i/deps at eps = 0, one per coordinate."""
    proven = is_proven(q)
    one = Quantity(1.0, DIMENSIONLESS) if proven else 1.0
    if isinstance(symmetry, Shift):
        return [one if i == symmetry.coordinate else 0.0 * one for i in range(len(q))]
    eps = new_tag(proven)
    changed = symmetry.change(list(q), t, seeded(0.0 * one, one, eps), system.p(proven))
    return [slope(x, eps) for x in changed]


def kept_quantity(system, symmetry, q, q_dot, t):
    """Noether's kept quantity: h for a shift in time; sum p_i dq_i - F for a change of places."""
    if isinstance(symmetry, TimeShift):
        return system.energy_function(q, q_dot, t)
    momenta = system.momenta(q, q_dot, t)
    total, zero = None, None
    for m, d in zip(momenta, variation(system, symmetry, q, t)):
        if _exact_zero(d):  # a coordinate the change does not move (an angle under a shift): it adds nothing
            zero = m * d if zero is None else zero
            continue
        total = m * d if total is None else total + m * d
    total = zero if total is None else total
    if isinstance(symmetry, Family) and symmetry.gauge is not None:
        total = total - symmetry.gauge(list(q), t, system.p(is_proven(q)))
    return total


def verdict(system, symmetry, states):
    """PROMISED, EVIDENCE or BROKEN for a symmetry, from its slope at each (q, q_dot, t),
    taken in the proven arithmetic, where rounding is a range (A10.6)."""
    found = PROMISED
    for q, q_dot, t in (_proven(system, state) for state in states):
        s = symmetry_slope(system, symmetry, q, q_dot, t)
        value, radius = (s.value, s.radius) if isinstance(s, Quantity) else (float(s), 0.0)
        if value == 0.0 and radius == 0.0:
            continue  # A10.6: exactly zero, by L's form
        lower, upper = (s.lower, s.upper) if isinstance(s, Quantity) else (value, value)
        if lower > 0.0 or upper < 0.0:  # A10.6: surely nonzero, so nothing is promised
            return BROKEN
        found = EVIDENCE  # A10.6: zero within its range, at the states checked
    return found


def _proven(system, state):
    """A state in the proven arithmetic, where a slope carries its range (A10.6): floats are
    made exact quantities of each coordinate's dimension."""
    q, q_dot, t = state
    if is_proven(q):
        return q, q_dot, t
    c = system.coordinates
    return (
        [Quantity(float(x), d) for x, d in zip(q, c.dimensions)],
        [Quantity(float(v), d) for v, d in zip(q_dot, c.velocity_dimensions())],
        Quantity(float(t), SECOND),
    )


def promised_quantities(system, states, symmetries=None):
    """[(symmetry, verdict)] for a shift in time, a shift of each coordinate and any
    families given, judged at `states` (A10.6)."""
    symmetries = list(symmetries or [])
    every = [TimeShift()] + [Shift(i) for i in range(len(system.coordinates))] + symmetries
    return [(s, verdict(system, s, states)) for s in every]


def _exact_zero(x):
    """Whether a variation is exactly zero, a range of no width at 0: its term adds nothing to the kept quantity."""
    value, radius = (x.value, x.radius) if isinstance(x, Quantity) else (x, 0.0)
    return value == 0.0 and radius == 0.0
