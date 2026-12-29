"""Tier 15d's 1PN frequency track and waveform: the post-Newtonian corrections to the leading (quadrupole) sweep.

    x      = (π T_⊙ M f)^(2/3),  M = m_1 + m_2 (detector frame), f the gravitational-wave frequency
    ḟ      = (96/5) π^(8/3) (T_⊙ 𝓜)^(5/3) f^(11/3) [1 − (743/336 + 11η/4) x + 4π x^(3/2)]
    h D    = 4 c T_⊙ 𝓜 (π T_⊙ 𝓜 f)^(2/3) cos Φ,   dΦ/dt = 2π f    (leading-order amplitude, face-on)

Source: Blanchet, Living Rev. Relativ. 17, 2 (2014), arXiv:1310.1528. The quasi-circular energy flux, from the
paragraph "At long last, adding all pieces together", is F = (32/5) ν² x⁵ [1 + (−1247/336 − 35ν/12) x + 4π x^(3/2)
+ ...]. The energy of a circular orbit, from the expression after Kepler's law (eq. 373, Sect. 3.2.5), is
E = −(μc²γ/2)[1 + (−7/4 + ν/4) γ + ...] with γ = Gm/(rc²), and Kepler's law gives x = γ[1 + (−1 + ν/3) γ + ...].
Together, E = −(μc²x/2)[1 − (3/4 + ν/12) x + ...]. With dx/dt = −F/(dE/dx) the rate is
dx/dt = (64ν/5M) x⁵ [1 − (743/336 + 11ν/4) x + 4π x^(3/2)]: the coefficients −1247/336 + 2·(3/4) = −743/336 and
−35/12 + 2·(1/12) = −11/4 (tests/test_tier15d_waveform.py checks this in exact fractions). The frequency has the
same relative correction, since ḟ/f = (3/2) ẋ/x. The minus on the 1PN term and the plus on the tail are the signs.
The integral of dt/dx from x to infinity reproduces chirp.py's time series (1PN 743/252 + 11η/3, tail −32π/5).

A15d.4 (the 1PN track and its waveform): each order's omitted term must be at most MAX_FIRST_CORRECTION (10 %) of the
kept terms, on the time to coalescence as A15d.3 states it. The leading order holds while (743/252 + 11/12) x ≤ 0.1
at equal masses: x ≤ X_BOUND = 0.0259, about 3.8 Hz for GW150914. The 1PN order holds while its omitted 1.5PN tail,
(32π/5) x^(3/2), is at most 10 % of the 1PN-corrected series, at this binary's η. The 1.5PN order's omitted term is the
2PN one, whose coefficient is not yet in the code, so that order has no 10 % limit here; it is refused where the series
of τ stops decreasing, the tail's size reaching the 1PN term's (6.4 Hz for GW150914). Past a limit a track is refused;
the sizes of the terms are computed beyond it, where the caller decides what they mean. The leading-order amplitude
is the quadrupole formula's; its factor 4 is the normalisation of h_+ for the (2,2) mode face-on, read from the
standard form and not checked on the page.
"""

TIER = (15, "d")  # the tier that introduced this module

import math

from mathematics.geometry.spacetime import C
from physics.relativity.general.chirp import (
    MAX_FIRST_CORRECTION,
    ONE_PN_COEFFICIENT_EQUAL_MASS,
    T_SUN,
)
from physics.relativity.general.inspiral import chirp_mass

X_BOUND = MAX_FIRST_CORRECTION / ONE_PN_COEFFICIENT_EQUAL_MASS  # A15d.4: the leading order's limit, 0.0259 (A15d.3)
TAIL_FREQUENCY_COEFFICIENT = 4.0 * math.pi  # the 1.5PN tail of ḟ/ḟ_leading, Blanchet 2014 (sign +)
ORDERS = (0, 1, 1.5)  # the leading order, with the 1PN term, with the 1.5PN tail (A15d.4)


def symmetric_mass_ratio(m1, m2):
    """η = m_1 m_2 / (m_1 + m_2)², dimensionless (independent of the redshift scaling of the masses)."""
    return m1 * m2 / (m1 + m2) ** 2


def frequency_coefficient_1pn(eta):
    """743/336 + 11η/4: the 1PN coefficient of ḟ/ḟ_leading is minus this, times x (A15d.4)."""
    return 743.0 / 336.0 + 11.0 * eta / 4.0


def x_of_frequency(m1, m2, f):
    """x = (π T_⊙ M f)^(2/3) with M = m_1 + m_2 in solar masses and f in Hz (A15d.4)."""
    return (math.pi * T_SUN * (m1 + m2) * f) ** (2.0 / 3.0)


def frequency_of_x(m1, m2, x):
    """The inverse of x_of_frequency: f = x^(3/2) / (π T_⊙ M), in Hz."""
    return x**1.5 / (math.pi * T_SUN * (m1 + m2))


def pn_terms(m1, m2, f):
    """The 1PN and 1.5PN corrections to ḟ, as fractions of the leading term: (−(743/336 + 11η/4) x, 4π x^(3/2)).

    The sizes are computed beyond a limit too: the caller decides what they mean there (A15d.4)."""
    x = x_of_frequency(m1, m2, f)
    return -frequency_coefficient_1pn(symmetric_mass_ratio(m1, m2)) * x, TAIL_FREQUENCY_COEFFICIENT * x**1.5


def _bisect(g, lo, hi):
    """The root of g in [lo, hi] with g(lo) <= 0 < g(hi), by bisection of 200 halvings (A15d.4)."""
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if g(mid) <= 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def order_limit_frequency(m1, m2, order):
    """The frequency, Hz, up to which an order holds for these masses (A15d.4); None where no limit is in the code.

    order 0: the leading order, while its omitted 1PN term of τ is at most 10 % (A15d.3, at equal masses).
    order 1: the 1PN order, while its omitted 1.5PN tail of τ is at most 10 % of the 1PN-corrected series, at η.
    order 1.5: its 10 % limit needs the omitted 2PN term, which the code does not hold. It is refused at least where the series
    of τ stops decreasing, the tail's size (32π/5) x^(3/2) reaching the 1PN term's a x: x = (a / (32π/5))^2 (docs/guides/data.md,
    "A model's own error": a truncated theory is refused where its successive terms stop decreasing)."""
    if order == 0:
        x = X_BOUND
    elif order == 1:
        one, tail = tau_series_coefficients(symmetric_mass_ratio(m1, m2))
        x = _bisect(lambda y: abs(tail) * y**1.5 - MAX_FIRST_CORRECTION * (1.0 + one * y), 0.0, 1.0)
    elif order == 1.5:
        one, tail = tau_series_coefficients(symmetric_mass_ratio(m1, m2))
        x = (one / abs(tail)) ** 2  # A15d.4: the tail's size equals the 1PN term's, where the series stops decreasing
    else:
        raise ValueError(f"the orders are {ORDERS!r}, not {order!r} (A15d.4)")
    return frequency_of_x(m1, m2, x)


def _check(m1, m2, f, order):
    """A15d.4: positive masses and frequency, a known order, and f within the order's limit; above it, refused."""
    if not (m1 > 0.0 and m2 > 0.0):  # A15d.4: point masses, each positive
        raise ValueError(f"point masses are positive, not {m1!r} and {m2!r} solar masses (A15d.4)")
    if not f > 0.0:  # A15d.4: a track is taken at a positive gravitational-wave frequency
        raise ValueError(f"a track is taken at a positive frequency, not {f!r} Hz (A15d.4)")
    if order not in ORDERS:  # A15d.4: the orders the code holds
        raise ValueError(f"the orders are {ORDERS!r}, not {order!r} (A15d.4)")
    limit = order_limit_frequency(m1, m2, order)
    if limit is not None and f > limit:  # A15d.4: refused above the order's limit
        raise ValueError(f"{f!r} Hz is above order {order!r}'s limit of {limit!r} Hz: refused (A15d.4)")


def leading_sweep_rate(m1, m2, f):
    """ḟ at leading (quadrupole) order, (96/5) π^(8/3) (T_⊙ 𝓜)^(5/3) f^(11/3), in 1/s² (chirp.py's formula)."""
    return (96.0 / 5.0) * math.pi ** (8.0 / 3.0) * (T_SUN * chirp_mass(m1, m2)) ** (5.0 / 3.0) * f ** (11.0 / 3.0)


def sweep_rate(m1, m2, f, order=1):
    """ḟ through the given order, in 1/s² (A15d.4): the leading term times (1 + the corrections the order keeps).

    Refused above the order's limit, order_limit_frequency."""
    _check(m1, m2, f, order)
    one_pn, tail = pn_terms(m1, m2, f)
    kept = 1.0 + (one_pn if order >= 1 else 0.0) + (tail if order >= 1.5 else 0.0)
    return leading_sweep_rate(m1, m2, f) * kept


def refusal_frequency(m1, m2):
    """The frequency, Hz, above which the leading order is refused: order_limit_frequency(m1, m2, 0) (A15d.3, A15d.4)."""
    return order_limit_frequency(m1, m2, 0)


def model_error_leading(m1, m2, f):
    """The leading order's model error: the size of the 1PN term, a fraction of the leading sweep (A15d.4)."""
    return abs(pn_terms(m1, m2, f)[0])


def model_error_1pn(m1, m2, f):
    """The 1PN track's model error: the size of the 1.5PN tail term, a fraction of the leading sweep (A15d.4)."""
    return abs(pn_terms(m1, m2, f)[1])


def inferred_chirp_mass_ratios(m1, m2, f):
    """(𝓜_inferred / 𝓜) when a leading-order fit reads the 1PN sweep, with the 1PN term, then with the tail.

    ḟ ∝ 𝓜^(5/3) at leading order, so reading ḟ = ḟ_leading (1 + δ) gives 𝓜_inferred = 𝓜 (1 + δ)^(3/5) (A15d.4)."""
    one_pn, tail = pn_terms(m1, m2, f)
    return (1.0 + one_pn) ** 0.6, (1.0 + one_pn + tail) ** 0.6


def tau_series_coefficients(eta):
    """The coefficients of the time to coalescence τ = τ_0 x^(-4) [1 + a x + b x^(3/2)] from the frequency series.

    Integrating dt/dx from x to infinity: a = (4/3)(743/336 + 11η/4) = 743/252 + 11η/3, b = −(4π)(2/5)(4) = −32π/5."""
    return 4.0 / 3.0 * frequency_coefficient_1pn(eta), -(4.0 * math.pi) * (2.0 / 5.0) * 4.0


def amplitude_times_distance(m1, m2, f):
    """h D = 4 c T_⊙ 𝓜 (π T_⊙ 𝓜 f)^(2/3), in metres: the leading-order amplitude of h_+ (A15d.4)."""
    mc = chirp_mass(m1, m2)
    return 4.0 * C.value * T_SUN * mc * (math.pi * T_SUN * mc * f) ** (2.0 / 3.0)


def strain_track(m1, m2, f0, t_end, dt, order=1):
    """h(t) D = A(f) cos Φ with f(t) from sweep_rate(order) and Φ from dΦ/dt = 2π f, by Runge–Kutta of order four.

    Returns (t, f, Φ, h D) at each step from t = 0 to t_end; refused if the track leaves the order's limit (A15d.4).
    dt is in seconds, chosen by the caller: the integrator's error is not bounded here."""
    _check(m1, m2, f0, order)
    if not (t_end > 0.0 and dt > 0.0):  # A15d.4: a track has a positive duration and step
        raise ValueError(f"a track has a positive duration and step, not {t_end!r} s and {dt!r} s (A15d.4)")

    def rates(f):
        return sweep_rate(m1, m2, f, order), 2.0 * math.pi * f

    samples = []
    t, f, phi = 0.0, f0, 0.0
    steps = int(round(t_end / dt))
    for step in range(steps + 1):
        samples.append((t, f, phi, amplitude_times_distance(m1, m2, f) * math.cos(phi)))
        if step == steps:
            break
        k1f, k1p = rates(f)
        k2f, k2p = rates(f + 0.5 * dt * k1f)
        k3f, k3p = rates(f + 0.5 * dt * k2f)
        k4f, k4p = rates(f + dt * k3f)
        f += dt * (k1f + 2.0 * k2f + 2.0 * k3f + k4f) / 6.0
        phi += dt * (k1p + 2.0 * k2p + 2.0 * k3p + k4p) / 6.0
        t += dt
    return samples
