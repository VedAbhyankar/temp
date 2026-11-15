"""Electron scattering at lowest order: Rutherford's, Mott's and Bhabha's cross sections (Tier 17b, A17b.4). Math only.

Rutherford (point nucleus of charge Ze, electron of momentum p, speed beta c, scattering angle theta). Writing
dsigma/dOmega in units of (hbar c / p c)^2, so that the result is dimensionless:

    (pc / hbar c)^2 dsigma/dOmega = (Z alpha)^2 / (4 beta^2 sin^4(theta/2)).

This is the form the Mott article prints as (z Z e^2 / p beta c)^2 / (1 - cos theta)^2 (Boschini et al. 2013, arXiv:1304.5871,
eq. 1, read on 2026-10-19), since 1 - cos theta = 2 sin^2(theta/2) and e^2 = alpha hbar c.

Mott (1929). The spin-1/2 electron's cross section at lowest order in Z alpha is Rutherford's times the spin factor
1 - beta^2 sin^2(theta/2), which is 1 at beta -> 0 and cos^2(theta/2) at beta = 1. The exact ratio R_Mott is a
series in the form factors (Boschini et al., eq. 4, read); its lowest-order limit is the spin factor, the source for which
(Mott 1929; Mott and Massey, The Theory of Atomic Collisions, ch. IX) is to read. The spin factor is the first term of
an expansion of R_Mott in powers of Z alpha; the first omitted term is of relative order Z alpha (McKinley and Feshbach
1948, to read for its coefficient and its dependence on beta and theta). Following docs/guides/data.md ("A model's own error",
item 72), that term is carried as the labelled model error mott_model_error = Z alpha, and the form is refused only
where the expansion breaks down: Z alpha >= 1, where the first omitted term is as large as the kept one (A17b.4).
The Sommerfeld parameter Z alpha / beta is not the criterion: at beta -> 0 the spin factor tends to 1, and Rutherford's
formula is the exact nonrelativistic cross section of the Coulomb field, so slow electrons need no refusal.

Bhabha (tree level, electron-positron, massless). With s = (p1+p2)^2, t = (p1-p3)^2, u = (p1-p4)^2, s + t + u = 0:

    dsigma/dOmega = (alpha^2 / s) [ (s^2/2 + t^2 + s t) / s^2 + (t^2/2 + s^2 + s t) / t^2 + (s + t)^2 / (s t) ]

from arXiv:0704.2400 (Bhabha tree level, Section 2, eq. 2.5, read on 2026-10-19 through the ar5iv HTML); the same
expression equals (alpha^2 / s)(s/t + 1 + t/s)^2 under u = -s - t, checked by hand and numerically in the tests. It holds
in the massless region m^2 << s, |t|, |u| (A17b.4). The first omitted term of the massive tree formula is of relative
order m^2 / min(s, |t|, |u|) (its coefficient is to read), carried as the labelled model error bhabha_model_error; the
massless form is refused only where that ratio reaches 1 and the expansion breaks down (`check_massless`, item 72).

Scope: every function returns a dimensionless number or a cross section in the units stated; no range is carried (the
closed forms are exact in their stated limits, the model errors are the ones named above).
"""

TIER = (17, "b")  # the tier that introduced this module

import math

# A17b.4: each lowest-order form is an expansion in a small ratio (Z alpha for Mott, m^2 / min(s, |t|, |u|) for Bhabha).
# Its first omitted term is carried as the model error, and the form is refused where the ratio reaches 1, the
# expansion's breakdown (docs/guides/data.md, "A model's own error"). No tolerance is chosen: the caller compares the model
# error with its own tolerance.
EXPANSION_BREAKDOWN = 1.0


def _check_angle(theta):
    if not 0.0 < theta <= math.pi:
        raise ValueError(f"A17b.4: the scattering angle must lie in (0, pi], not {theta}")


def _check_speed(beta):
    if not 0.0 < beta < 1.0:
        raise ValueError(f"A17b.4: the speed must lie in (0, 1), not {beta}")


def rutherford_over_p2(z_alpha, beta, theta):
    """(pc / hbar c)^2 dsigma/dOmega for Rutherford's point nucleus: (Z alpha)^2 / (4 beta^2 sin^4(theta/2))."""
    _check_angle(theta)
    _check_speed(beta)
    return z_alpha * z_alpha / (4.0 * beta * beta * math.sin(theta / 2.0) ** 4)


def born_check(z_alpha, beta):
    """A17b.4: the lowest-order spin factor is refused where its expansion in Z alpha breaks down, |Z alpha| >= 1."""
    _check_speed(beta)
    if abs(z_alpha) >= EXPANSION_BREAKDOWN:  # A17b.4
        raise ValueError(
            f"A17b.4: Z alpha = {abs(z_alpha):.3g} is not below 1; the expansion in Z alpha has broken down and the "
            "lowest-order spin factor is refused (Mott's exact series is needed)"
        )
    return z_alpha


def mott_model_error(z_alpha):
    """The relative model error of the lowest-order spin factor: the order Z alpha of the first omitted term, a labelled
    order-of-magnitude estimate (its coefficient, McKinley and Feshbach 1948, is to read; A17b.4)."""
    return abs(born_check(z_alpha, 0.5))


def mott_spin_factor(beta, theta):
    """1 - beta^2 sin^2(theta/2): Mott's lowest-order spin factor (A17b.4)."""
    _check_angle(theta)
    _check_speed(beta)
    return 1.0 - beta * beta * math.sin(theta / 2.0) ** 2


def mott_over_p2(z_alpha, beta, theta):
    """(pc / hbar c)^2 dsigma/dOmega for the spin-1/2 electron at lowest order (Mott), refused beyond the Born bound."""
    born_check(z_alpha, beta)
    return rutherford_over_p2(z_alpha, beta, theta) * mott_spin_factor(beta, theta)


def check_massless(s, t, u, lepton_mass):  # A17b.4
    """Refuse a Bhabha evaluation where the massless expansion breaks down, m^2 / min(s, |t|, |u|) >= 1; return the ratio."""
    if not (s > 0.0 and t < 0.0 and u < 0.0):
        raise ValueError(f"A17b.4: the physical region needs s > 0, t < 0, u < 0, not s={s}, t={t}, u={u}")
    ratio = lepton_mass * lepton_mass / min(s, -t, -u)
    if ratio >= EXPANSION_BREAKDOWN:  # A17b.4
        raise ValueError(
            f"A17b.4: m^2 / min(s, |t|, |u|) = {ratio:.3g} is not below 1; the massless expansion has broken down and "
            "the massless tree formula is refused"
        )
    return ratio


def bhabha_model_error(s, t, lepton_mass):
    """The relative model error of the massless tree formula: m^2 / min(s, |t|, |u|), the order of the first omitted
    term of the massive formula, a labelled order-of-magnitude estimate (A17b.4)."""
    return check_massless(s, t, -s - t, lepton_mass)


def bhabha_massless(alpha, s, t, lepton_mass=0.0):
    """dsigma/dOmega for e+e- -> e+e- at tree level, massless (A17b.4): the arXiv:0704.2400 eq. (2.5) form, in the
    units of s (natural units, hbar = c = 1: the result has the dimension of 1 / s)."""
    u = -s - t
    check_massless(s, t, u, lepton_mass)
    return alpha * alpha / s * (
        (s * s / 2.0 + t * t + s * t) / (s * s)
        + (t * t / 2.0 + s * s + s * t) / (t * t)
        + (s + t) * (s + t) / (s * t)
    )


def bhabha_compact(alpha, s, t):
    """(alpha^2 / s) (s/t + 1 + t/s)^2: the same massless expression under u = -s - t (checked in the tests)."""
    return alpha * alpha / s * (s / t + 1.0 + t / s) ** 2
