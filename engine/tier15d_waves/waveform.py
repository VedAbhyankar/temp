"""Tier 15d's 1PN frequency track and waveform: the post-Newtonian corrections to the leading (quadrupole) sweep.

    x      = (π T_⊙ M f)^(2/3),  M = m_1 + m_2 (detector frame), f the gravitational-wave frequency
    ḟ      = (96/5) π^(8/3) (T_⊙ 𝓜)^(5/3) f^(11/3) [1 − (743/336 + 11η/4) x + 4π x^(3/2)]
    h D    = 4 c T_⊙ 𝓜 (π T_⊙ 𝓜 f)^(2/3) cos Φ,   dΦ/dt = 2π f    (leading-order amplitude, face-on)

Source: Blanchet, Living Rev. Relativ. 17, 2 (2014), arXiv:1310.1528. The quasi-circular energy flux, read from the
paragraph "At long last, adding all pieces together", is F = (32/5) ν² x⁵ [1 + (−1247/336 − 35ν/12) x + 4π x^(3/2)];
the binding energy of Sect. 3.2.5 is E = −(μ c² x/2) [1 − (3/4 + ν/12) x + ...]. With dx/dt = −F/(dE/dx) the rate is
dx/dt = (64ν/5M) x⁵ [1 − (743/336 + 11ν/4) x + 4π x^(3/2)]. The frequency f = x^(3/2)/(π M) has the same relative
correction, since ḟ/f = (3/2) ẋ/x. Consistency: −1247/336 + 504/336 = −743/336 and −35/12 + 1/6 = −11/4, the
coefficients of the flux and of E as read; the sign is minus for the 1PN term, plus for the tail. The integral
of dt/dx from x to infinity reproduces chirp.py's time series (1PN 743/252 + 11η/3, tail −32π/5), tested in
tests/test_tier15d_waveform.py.

A15d.4 (the 1PN track and its waveform): the terms are sized beyond their range where it is reported, but a sweep
or a strain track is refused above x = X_BOUND. The bound 0.2 is the owner's value for slice 23 and is not sourced
here; the 1PN term at x = 0.2 is about 58 % of the leading term at GW150914's η, so the bound is a choice and is
named as one (CLAUDE.md, rule 9). The leading-order amplitude is that of Tier 15d's quadrupole formula; the factor 4
is the normalisation of h_+ for the (2,2) mode face-on, read from the standard form and not checked on the page.
"""

import math

from engine.tier13b_relativity.spacetime import C
from engine.tier15d_waves.chirp import T_SUN
from engine.tier15d_waves.inspiral import chirp_mass

X_BOUND = 0.2  # A15d.4: the 1PN track is refused above x = 0.2, the owner's value for slice 23 (a choice with no source)
TAIL_FREQUENCY_COEFFICIENT = 4.0 * math.pi  # the 1.5PN tail of ḟ/ḟ_leading, Blanchet 2014, Sect. 3 (sign +)


def symmetric_mass_ratio(m1, m2):
    """η = m_1 m_2 / (m_1 + m_2)², dimensionless (independent of the redshift scaling of the masses)."""
    return m1 * m2 / (m1 + m2) ** 2


def frequency_coefficient_1pn(eta):
    """743/336 + 11η/4: the 1PN coefficient of ḟ/ḟ_leading is minus this, times x (A15d.4)."""
    return 743.0 / 336.0 + 11.0 * eta / 4.0


def x_of_frequency(m1, m2, f):
    """x = (π T_⊙ M f)^(2/3) with M = m_1 + m_2 in solar masses and f in Hz (A15d.4)."""
    return (math.pi * T_SUN * (m1 + m2) * f) ** (2.0 / 3.0)


def _check(m1, m2, f):
    """A15d.4: positive masses and frequency, and x within X_BOUND; a track above it is refused."""
    if not (m1 > 0.0 and m2 > 0.0):  # A15d.4: point masses, each positive
        raise ValueError(f"point masses are positive, not {m1!r} and {m2!r} solar masses (A15d.4)")
    if not f > 0.0:  # A15d.4: a track is taken at a positive gravitational-wave frequency
        raise ValueError(f"a track is taken at a positive frequency, not {f!r} Hz (A15d.4)")
    x = x_of_frequency(m1, m2, f)
    if x > X_BOUND:  # A15d.4: the 1PN track is refused where x exceeds the bound
        raise ValueError(f"x = {x!r} at {f!r} Hz is above {X_BOUND!r}: the 1PN track is refused (A15d.4)")


def pn_terms(m1, m2, f):
    """The 1PN and 1.5PN corrections to ḟ, as fractions of the leading term: (−(743/336 + 11η/4) x, 4π x^(3/2)).

    The sizes are computed where the track is refused too: the caller decides what they mean there (A15d.4)."""
    x = x_of_frequency(m1, m2, f)
    return -frequency_coefficient_1pn(symmetric_mass_ratio(m1, m2)) * x, TAIL_FREQUENCY_COEFFICIENT * x**1.5


def leading_sweep_rate(m1, m2, f):
    """ḟ at leading (quadrupole) order, (96/5) π^(8/3) (T_⊙ 𝓜)^(5/3) f^(11/3), in 1/s² (chirp.py's formula)."""
    return (96.0 / 5.0) * math.pi ** (8.0 / 3.0) * (T_SUN * chirp_mass(m1, m2)) ** (5.0 / 3.0) * f ** (11.0 / 3.0)


def sweep_rate(m1, m2, f):
    """ḟ with its 1PN and 1.5PN terms, in 1/s² (A15d.4): refused above x = X_BOUND."""
    _check(m1, m2, f)
    one_pn, tail = pn_terms(m1, m2, f)
    return leading_sweep_rate(m1, m2, f) * (1.0 + one_pn + tail)


def refusal_frequency(m1, m2):
    """The frequency, Hz, where x reaches X_BOUND and the track is refused: f = X_BOUND^(3/2) / (π T_⊙ M) (A15d.4)."""
    return X_BOUND**1.5 / (math.pi * T_SUN * (m1 + m2))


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


def strain_track(m1, m2, f0, t_end, dt):
    """h(t) D = A(f) cos Φ with f(t) from sweep_rate and Φ from dΦ/dt = 2π f, by classical Runge–Kutta of order four.

    Returns (t, f, Φ, h D) at each step from t = 0 to t_end; refused if the track leaves X_BOUND (A15d.4).
    dt is in seconds, chosen by the caller: the integrator's error is not bounded here."""
    _check(m1, m2, f0)
    if not (t_end > 0.0 and dt > 0.0):  # A15d.4: a track has a positive duration and step
        raise ValueError(f"a track has a positive duration and step, not {t_end!r} s and {dt!r} s (A15d.4)")

    def rates(f):
        return sweep_rate(m1, m2, f), 2.0 * math.pi * f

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
