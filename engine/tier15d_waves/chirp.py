"""Tier 15d's chirp: the leading-order (quadrupole) frequency sweep of a circular inspiral.

    f      = 2 f_orb, the gravitational-wave frequency
    ḟ      = (96/5) π^(8/3) (G𝓜/c³)^(5/3) f^(11/3)                  the sweep's rate
    τ(f)   = (5/256) (G𝓜/c³)^(-5/3) (π f)^(-8/3)                    the time from f to coalescence
    𝓜      = (c³/G) [(5/96) π^(-8/3) f^(-11/3) ḟ]^(3/5)             the chirp mass from a measured sweep

Peters and Mathews (1963) and Peters (1964), as in inspiral.py: G𝓜/c³ = T_⊙ 𝓜 with T_⊙ = G M_⊙ / c³, from
Tier 5's SUN_GM and Tier 13b's C, so G itself is never needed. Masses are in solar masses, dimensionless as in
inspiral.py; frequencies are Quantities in HERTZ.

A15d.3 (leading order): the sweep leaves out the post-Newtonian terms, of relative order (v/c)². The orbital speed
at the gravitational-wave frequency is v = (π G M f / c³)^(1/3), with M the total mass. A sweep takes only the
chirp mass, so the total mass is the equal-mass one, M = 4^(3/5) 𝓜: since M = 𝓜 η^(-3/5) with η the symmetric mass
ratio, η ≤ 1/4 makes this the least total mass at a given 𝓜. For unequal masses M is larger, so this v/c is a
lower bound and the check admits some systems it should refuse; the total mass is not yet an input (logged gap).
The bound MAX_V_OVER_C = 0.5 is justified from the expansion's parameter v = (π G M f / c³)^(1/3). Blanchet's
review (Living Rev. Relativ. 17, 2, 2014, eq. 484, read as arXiv:1310.1528 on 2026-10-12) gives the time to
coalescence as τ = leading × [1 + (743/252 + 11η/3) v² + ...]. At equal masses the coefficient is 3.865, and the
first correction equals the leading term at v = 1/√3.865 = 0.509. The bound is 0.5, just below that point; the
1.5PN and higher terms are not in this bound. The owner confirms the rounding (CLAUDE.md rule 9).
"""

import math

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, Quantity
from engine.tier5_gravitation.units import SIGMAS, SUN_GM
from engine.tier13b_relativity.spacetime import C

HERTZ = DIMENSIONLESS / SECOND  # a frequency, 1/s
HERTZ_PER_SECOND = HERTZ / SECOND  # ḟ, 1/s²
MAX_V_OVER_C = 0.5  # A15d.3: the leading order is refused above this equal-mass orbital speed over c
ONE_PN_COEFFICIENT_EQUAL_MASS = 743.0 / 252.0 + 11.0 / 12.0  # 743/252 + 11η/3 at η = 1/4, Blanchet (2014), eq. 484
T_SUN = SUN_GM.value / C.value**3  # T_⊙ = G M_⊙ / c³, s
EQUAL_MASS_TOTAL = 4.0 ** 0.6  # M / 𝓜 for equal masses: 𝓜 = M (1/4)^(3/5)


def velocity_over_c(chirp_mass, f):
    """v/c = (π T_⊙ M f)^(1/3) with the equal-mass total M = 4^(3/5) 𝓜 (A15d.3); floats in solar masses and Hz."""
    return (math.pi * T_SUN * EQUAL_MASS_TOTAL * chirp_mass * f) ** (1.0 / 3.0)


def refusal_frequency(chirp):
    """The frequency, Hz, at which v/c reaches MAX_V_OVER_C: where A15d.3 refuses the sweep above it.

    From v = (π T_⊙ M f)^(1/3) with M = 4^(3/5) 𝓜: f = MAX_V_OVER_C³ / (π T_⊙ M). A Quantity in HERTZ.
    """
    value = MAX_V_OVER_C**3 / (math.pi * T_SUN * EQUAL_MASS_TOTAL * chirp.value)
    return Quantity(value, HERTZ, radius=0.0)


def _check(chirp_mass, f):
    """The domain of the leading order: a positive chirp mass and frequency, and v/c within the bound (A15d.3)."""
    if not chirp_mass > 0.0:  # A15d.3: a chirp mass of a bound binary is positive
        raise ValueError(f"a chirp mass is positive, not {chirp_mass!r} solar masses (A15d.3)")
    if not f > 0.0:  # A15d.3: the sweep is taken at a positive gravitational-wave frequency
        raise ValueError(f"a sweep is taken at a positive frequency, not {f!r} Hz (A15d.3)")
    speed = velocity_over_c(chirp_mass, f)
    if speed > MAX_V_OVER_C:  # A15d.3: the leading order is refused above the stated v/c
        raise ValueError(
            f"v/c = {speed!r} at {f!r} Hz is above {MAX_V_OVER_C!r}: the leading-order sweep is refused (A15d.3)"
        )


def sweep_rate(chirp_mass, f):
    """ḟ = (96/5) π^(8/3) (T_⊙ 𝓜)^(5/3) f^(11/3), in 1/s², from floats (solar masses, Hz) (A15d.3)."""
    _check(chirp_mass, f)
    return (96.0 / 5.0) * math.pi ** (8.0 / 3.0) * (T_SUN * chirp_mass) ** (5.0 / 3.0) * f ** (11.0 / 3.0)


def frequency_derivative(chirp, f):
    """ḟ as a Quantity in 1/s². Its range: ḟ ∝ 𝓜^(5/3) f^(11/3), so its relative standard uncertainty is
    the quadrature of (5/3) σ_𝓜/𝓜 and (11/3) σ_f/f; the range is SIGMAS such standard uncertainties (A0.40)."""
    value = sweep_rate(chirp.value, f.value)
    relative = math.hypot(
        (5.0 / 3.0) * chirp.radius / SIGMAS / chirp.value,
        (11.0 / 3.0) * f.radius / SIGMAS / f.value,
    )
    return Quantity(value, HERTZ_PER_SECOND, radius=SIGMAS * value * relative)


def time_to_coalescence(chirp, f):
    """τ = (5/256) (T_⊙ 𝓜)^(-5/3) (π f)^(-8/3), the time from f to coalescence, as a Quantity in s.

    Range: τ ∝ 𝓜^(-5/3) f^(-8/3), so the relative standard uncertainty is the quadrature of (5/3) σ_𝓜/𝓜 and
    (8/3) σ_f/f. This is the leading order: refused above MAX_V_OVER_C (A15d.3).
    """
    _check(chirp.value, f.value)
    value = (5.0 / 256.0) * (T_SUN * chirp.value) ** (-5.0 / 3.0) * (math.pi * f.value) ** (-8.0 / 3.0)
    relative = math.hypot(
        (5.0 / 3.0) * chirp.radius / SIGMAS / chirp.value,
        (8.0 / 3.0) * f.radius / SIGMAS / f.value,
    )
    return Quantity(value, SECOND, radius=SIGMAS * value * relative)


def chirp_mass_from_sweep(f, f_dot):
    """𝓜 = (1/T_⊙) [(5/96) π^(-8/3) f^(-11/3) ḟ]^(3/5), a dimensionless solar-mass Quantity (as inspiral.py).

    f is the measured frequency (Hz), f_dot its measured rate (1/s²). The range: 𝓜 ∝ ḟ^(3/5) f^(-11/5), so
    the relative standard uncertainty is the quadrature of (3/5) σ_ḟ/ḟ and (11/5) σ_f/f.
    """
    if not (f.value > 0.0 and f_dot.value > 0.0):  # A15d.3: a sweep rises, at a positive frequency
        raise ValueError(f"a sweep rises at a positive frequency: f = {f.value!r} Hz, ḟ = {f_dot.value!r} /s² (A15d.3)")
    bracket = (5.0 / 96.0) * math.pi ** (-8.0 / 3.0) * f.value ** (-11.0 / 3.0) * f_dot.value
    value = bracket ** 0.6 / T_SUN
    relative = math.hypot(
        0.6 * f_dot.radius / SIGMAS / f_dot.value,
        2.2 * f.radius / SIGMAS / f.value,
    )
    return Quantity(value, DIMENSIONLESS, radius=SIGMAS * value * relative)
