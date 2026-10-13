"""Tier 15d's post-Newtonian time to coalescence, to 3.5PN, with its model error and its own breakdown.

    τ(v) = (5 G M / (256 η c³)) v^(-8) [1 + Σ_k c_k(η) v^(2k) + (6848/105) ln v · v⁶]        (A15d.4)

with v = (π G M f / c³)^(1/3), M the total mass, η the symmetric mass ratio, and k = 1, 1.5, 2, 2.5, 3, 3.5 the
post-Newtonian orders. The leading term is chirp.py's: with M = 𝓜 η^(-3/5) the prefactor times v^(-8) is
(5/256) (T_⊙ 𝓜)^(-5/3) (π f)^(-8/3), independent of η. So τ = τ_leading(𝓜, f) × S(η, v), where S is the bracket.

The coefficients are Blanchet's, Living Rev. Relativ. 17, 2 (2014), arXiv:1310.1528 (read 2026-10-12), Eq. (xtau),
the frequency-to-time series x(τ) with x = v², to 3.5PN including its 3PN logarithm; inverted to τ(x) in exact
rational arithmetic with π, γ_E and ln 2 kept as symbols (docs/tier_notes/tier15d.md). The inverted coefficients are
Arun, Blanchet, Iyer and Qusailah (2008) in the same form. The 3PN logarithm: the bracket's constant and log together
are 6848/105 (γ_E + ln(4v)) at v⁶.

The 3PN constant carries γ_E and ln 4 as floats (binary64). The remaining coefficients are exact rationals times π.

A15d.4 (the post-Newtonian expansion): quasi-circular orbits, point masses, no spin, 0 < η ≤ 1/4, v > 0. A term
series is a series only while its successive terms decrease: the order k is settled if every term up to it is
smaller than the one before (the leading term, 1, counts first). A value beyond the last settled order is refused.
The model error of a truncated series is the size of its first omitted term (the last computed term at 3.5PN),
a standard uncertainty in the sense of the tier's convention, carried beside the numerical range.

Not in this tier: spins (spin-orbit, spin-spin), the merger and ringdown, numerical relativity. Phase B's trigger is
the point where the series stops settling and the merger must be computed instead.
"""

import math
from collections import namedtuple

from engine.tier0_kinematics_scalar.quantity import SECOND, Quantity
from engine.tier5_gravitation.units import SIGMAS
from engine.tier15d_waves.chirp import T_SUN, first_corrections, leading_time

ORDERS = (0, 1, 1.5, 2, 2.5, 3, 3.5)  # the post-Newtonian orders, the leading order first
LOG_COEFFICIENT_3PN = 6848.0 / 105.0  # the coefficient of v⁶ ln v in S, Eq. (xtau)'s 3PN logarithm
EULER_GAMMA = 0.5772156649015329  # γ_E, binary64
MAX_ETA = 0.25  # A15d.4: the symmetric mass ratio is at most 1/4, its equal-mass value

Partial = namedtuple("Partial", "order value model_error settled term")
Partial.__doc__ = """The series to one order: its partial sum S (a fraction of the leading order), the model error (the
size of the first omitted term, a fraction of the leading order), whether every term to this order decreases, and
the term at this order (1 at the leading order)."""


def _float(x):
    """A Quantity's value, or a float."""
    return x.value if hasattr(x, "value") else float(x)


def _check_eta(eta):
    """A15d.4: the symmetric mass ratio lies in (0, 1/4]."""
    if not 0.0 < eta <= MAX_ETA:  # A15d.4: point masses with 0 < η ≤ 1/4
        raise ValueError(f"the symmetric mass ratio lies in (0, 1/4], not {eta!r} (A15d.4)")


def _check_v(v):
    """A15d.4: the speed is positive."""
    if not v > 0.0:  # A15d.4: the expansion is in v > 0
        raise ValueError(f"v/c is positive, not {v!r} (A15d.4)")


def coefficient(order, eta):
    """c_k(η): the coefficient of v^(2k) in the bracket S (A15d.4). At 3PN it is the constant part only; the
    logarithm is LOG_COEFFICIENT_3PN ln v. Eq. (xtau) inverted."""
    _check_eta(eta)
    pi = math.pi
    if order == 1:
        return 743.0 / 252.0 + 11.0 / 3.0 * eta
    if order == 1.5:
        return -32.0 * pi / 5.0
    if order == 2:
        return 3058673.0 / 508032.0 + 5429.0 / 504.0 * eta + 617.0 / 72.0 * eta**2
    if order == 2.5:
        return pi * (-7729.0 / 252.0 + 13.0 / 3.0 * eta)
    if order == 3:
        return (
            -10052469856691.0 / 23471078400.0
            + LOG_COEFFICIENT_3PN * (EULER_GAMMA + math.log(4.0))
            + 128.0 / 3.0 * pi**2
            + (3147553127.0 / 3048192.0 - 451.0 / 12.0 * pi**2) * eta
            - 15211.0 / 1728.0 * eta**2
            + 25565.0 / 1296.0 * eta**3
        )
    if order == 3.5:
        return pi * (-15419335.0 / 127008.0 - 75703.0 / 756.0 * eta + 14809.0 / 378.0 * eta**2)
    raise ValueError(f"the series is taken to the orders {ORDERS[1:]!r}, not {order!r} (A15d.4)")


def velocity_over_c_pn(chirp_mass, eta, f):
    """v/c = (π T_⊙ M f)^(1/3) with the total mass M = 𝓜 η^(-3/5) (A15d.4); floats in solar masses and Hz, or
    Quantities for f. At η = 1/4 this is the equal-mass v of chirp.py's leading order."""
    _check_eta(eta)
    mass = chirp_mass.value if hasattr(chirp_mass, "value") else float(chirp_mass)
    total = mass * eta ** (-3.0 / 5.0)
    return (math.pi * T_SUN * total * _float(f)) ** (1.0 / 3.0)


def _terms(eta, v):
    """The signed term at each order after the leading one, from v and η (no checks beyond the caller's)."""
    out = []
    for order in ORDERS[1:]:
        power = int(round(2 * order))
        term = coefficient(order, eta) * v**power
        if order == 3:
            term += LOG_COEFFICIENT_3PN * math.log(v) * v**6  # the 3PN logarithm (A15d.4)
        out.append(term)
    return out


def partial_sums(eta, v):
    """The partial sums S_k of the bracket to every order, with model error and settled flags (A15d.4).

    Returned for every order, settled or not: the report uses all of them; a value is taken by settled_sum.
    The model error at order k is |term k+1|, and at the last order, |term 3.5PN|.
    """
    _check_eta(eta)
    _check_v(v)
    terms = [1.0] + _terms(eta, v)
    rows = []
    running = 0.0
    settled = True
    for index, order in enumerate(ORDERS):
        if index > 0:
            running += terms[index]
            settled = settled and abs(terms[index]) < abs(terms[index - 1])
        next_term = terms[index + 1] if index + 1 < len(terms) else terms[index]
        rows.append(
            Partial(
                order=order,
                value=1.0 + running,
                model_error=abs(next_term),
                settled=settled,
                term=terms[index],
            )
        )
    return rows


def breakdown_order(eta, v):
    """The last order whose terms still decrease: where the series' own breakdown falls (A15d.4)."""
    last = None
    for row in partial_sums(eta, v):
        if not row.settled:
            break
        last = row.order
    return last


def settled_sum(eta, v, order):
    """The partial sum S to a chosen order, refused where its successive terms stop decreasing (A15d.4)."""
    rows = partial_sums(eta, v)
    matches = [row for row in rows if row.order == order]
    if not matches:
        raise ValueError(f"the series is taken to the orders {ORDERS!r}, not {order!r} (A15d.4)")
    row = matches[0]
    if not row.settled:
        raise ValueError(
            f"the series' terms stop decreasing before {order}PN at v/c = {v!r}: its breakdown is at "
            f"{breakdown_order(eta, v)}PN, so {order}PN is refused (A15d.4)"
        )
    return row.value


def leading_model_sigma(chirp, f):
    """The leading order's model error: |1PN term| × τ_leading, a standard uncertainty (A15d.3), with
    no range of its own. Its 1PN term at equal masses, the largest on η ≤ 1/4: a lower bound for unequal masses, as
    chirp.py's v/c is (the total mass is not yet an input)."""
    one_pn, _ = first_corrections(_float(chirp), _float(f))
    tau = leading_time(chirp, f).value
    return Quantity(abs(one_pn) * tau, SECOND, radius=0.0)


def combined_uncertainty(tau, sigma):
    """τ with its range widened to SIGMAS standard uncertainties of the measured range and the model error in
    quadrature (the tier's 3σ / 5σ convention): the model error is a standard uncertainty, not a range."""
    measured = tau.radius / SIGMAS
    return Quantity(tau.value, tau.dimension, radius=SIGMAS * math.hypot(measured, sigma.value))


def time_to_coalescence_series(chirp, eta, f, order):
    """τ to a chosen order, as (τ, model error) in seconds (A15d.4). τ carries the measured range; the model error
    is the first omitted term's size as a standard uncertainty. Refused where the series does not settle."""
    _check_eta(eta)
    v = velocity_over_c_pn(chirp, eta, f)
    s = settled_sum(eta, v, order)
    row = [r for r in partial_sums(eta, v) if r.order == order][0]
    lead = leading_time(chirp, f)
    tau = Quantity(lead.value * s, SECOND, radius=lead.radius * s)
    sigma = Quantity(lead.value * row.model_error, SECOND, radius=0.0)
    return tau, sigma


def convergence_report(chirp, eta, f):
    """Every order's τ, model error and settled flag at a frequency, without refusal: the report's table.
    Each row is (order, τ in s, model error in s, settled)."""
    v = velocity_over_c_pn(chirp, eta, f)
    lead = leading_time(chirp, f).value
    return [(r.order, lead * r.value, lead * r.model_error, r.settled) for r in partial_sums(eta, v)]


