"""The running of alpha by the one-loop vacuum polarisation of the charged leptons (Tier 17b, A17b.3). Math module only.

For a fermion of mass m and charge e, the one-loop vacuum polarisation at spacelike momentum Q^2 (Peskin and Schroeder,
section 7.5, the standard one-loop Pi_2; to read for the equation number) gives the running coupling

    alpha(Q) = alpha / (1 - Delta(Q)),   Delta(Q) = alpha h(Q),
    h(Q) = (2 / pi) * integral_0^1 x (1 - x) ln(1 + x (1 - x) Q^2 / m^2) dx.

Its inverse, which the engine computes, is 1 / alpha(Q) = 1 / alpha - sum over the leptons of h(Q). For Q much greater than m, the integral is evaluated by splitting the logarithm,
ln(1 + x(1-x) Q^2/m^2) = ln(Q^2/m^2) + ln(x(1-x)) + O(m^2/Q^2), and using the two moments
integral_0^1 x(1-x) dx = 1/6 and integral_0^1 x(1-x) ln(x(1-x)) dx = -5/18:

    h(Q) = (1 / (3 pi)) [ ln(Q^2 / m^2) - 5/3 ] + O(m^2 / Q^2 ln).

The constant -5/3 is not optional: without it the coefficient is 5/(3 pi) = 0.53 too large in 1/alpha. The function
`inverse_alpha_asymptotic` keeps it; `inverse_alpha_leading` is the form with the constant dropped, which the leading
logarithm alone gives, kept so the size of the constant is shown (A17b.3).

The O(m^2/Q^2) term is the model error of the asymptotic form. `asymptotic_error` computes it from the exact integral by
composite Simpson's rule, and checks the rule's own error by halving the panels.
"""

TIER = (17, "b")  # the tier that introduced this module

import math

from physics.fields.qed.constants import ALPHA

ONE_LOOP_CONSTANT = 5.0 / 3.0  # the -5/3 of the on-shell massive fermion, derived in the docstring
SIMPSON_PANELS = 2000  # composite Simpson's rule on [0, 1]; the error is checked by halving (see asymptotic_error)


def _check_scale(q_mev, mass_mev):  # A17b.3
    if not (q_mev > 0.0 and mass_mev > 0.0):
        raise ValueError(f"A17b.3: the scale and the lepton mass must be positive, not {q_mev}, {mass_mev}")
    if q_mev < mass_mev:
        raise ValueError(f"A17b.3: the one-loop running is refused below the lepton's mass ({q_mev} < {mass_mev} MeV)")


def h_exact(q_mev, mass_mev, panels=SIMPSON_PANELS):
    """h(Q) of one lepton by composite Simpson's rule on the exact integral (A17b.3)."""
    _check_scale(q_mev, mass_mev)
    if panels % 2:
        raise ValueError("A17b.3: Simpson's rule needs an even number of panels")
    ratio = q_mev * q_mev / (mass_mev * mass_mev)

    def integrand(x):
        return x * (1.0 - x) * math.log1p(x * (1.0 - x) * ratio)

    step = 1.0 / panels
    total = integrand(0.0) + integrand(1.0)
    for i in range(1, panels):
        total += (4.0 if i % 2 else 2.0) * integrand(i * step)
    return (2.0 / math.pi) * total * step / 3.0


def h_asymptotic(q_mev, mass_mev, constant=ONE_LOOP_CONSTANT):
    """(1 / 3 pi) [ln(Q^2/m^2) - constant], the Q >> m form (A17b.3); the constant defaults to the derived 5/3."""
    _check_scale(q_mev, mass_mev)
    return (math.log(q_mev * q_mev / (mass_mev * mass_mev)) - constant) / (3.0 * math.pi)


def inverse_alpha_asymptotic(q_mev, masses_mev, alpha=ALPHA):
    """1 / alpha(Q) with the leptons in `masses_mev` (MeV/c^2), each in the asymptotic form with the constant (A17b.3)."""
    return 1.0 / alpha - sum(h_asymptotic(q_mev, m) for m in masses_mev)


def inverse_alpha_leading(q_mev, masses_mev, alpha=ALPHA):
    """1 / alpha(Q) with the constant dropped: the leading logarithm alone, A17b.3."""
    return 1.0 / alpha - sum(h_asymptotic(q_mev, m, constant=0.0) for m in masses_mev)


def inverse_alpha_exact(q_mev, masses_mev, alpha=ALPHA, panels=SIMPSON_PANELS):
    """1 / alpha(Q) from the exact one-loop integral, the leptons together (A17b.3)."""
    return 1.0 / alpha - sum(h_exact(q_mev, m, panels) for m in masses_mev)


def asymptotic_error(q_mev, mass_mev):
    """|h_exact - h_asymptotic| for one lepton, the model error of the Q >> m form (A17b.3), and the Simpson error
    estimated by comparing the rule with twice as many panels (their difference, divided by 15, the Richardson
    estimate of the error of the coarser rule). Returns (model error, Simpson error estimate)."""
    coarse = h_exact(q_mev, mass_mev, SIMPSON_PANELS // 2)
    fine = h_exact(q_mev, mass_mev, SIMPSON_PANELS)
    model = abs(fine - h_asymptotic(q_mev, mass_mev))
    simpson = abs(fine - coarse) / 15.0
    return model, simpson
