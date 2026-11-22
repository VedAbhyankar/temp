"""Tier 14e.2: decay chains, the Bateman solution (Bateman 1910) of a linear chain of radioactive members.

A chain 0 -> 1 -> ... -> k, each member decaying with its own constant lambda_i to the next, obeys

    dN_0/dt = -lambda_0 N_0,      dN_i/dt = lambda_{i-1} N_{i-1} - lambda_i N_i,

with N_i(0) = 0 for the daughters (A14e.4). Bateman's solution, for distinct lambda_i, is

    N_k(t) = N_0(0) (prod_{i<k} lambda_i) sum_{i<=k} exp(-lambda_i t) / prod_{j<=k, j != i} (lambda_j - lambda_i).

The sum is evaluated term by term. Where the lambdas lie close the terms are large and cancel, so every result carries
a labelled estimate of its rounding, the sum of the terms' magnitudes times the binary64 unit roundoff (A14e.5). Equal
lambdas make the formula singular; they are refused (A14e.4), since the repeated-root form is another solution.
"""

TIER = (14, "e")  # the tier that introduced this module

import math

UNIT_ROUNDOFF = 2.0 ** -53  # binary64 (IEEE 754), the rounding of each term in the sum (A14e.5)


def _check(lam):
    """The decay constants: positive, and distinct (A14e.4)."""
    if len(lam) < 1:
        raise ValueError("a chain has at least one member (A14e.4)")
    for value in lam:
        if not value > 0.0:  # A14e.4: a decay constant is positive, 1/s
            raise ValueError(f"a decay constant is above zero (A14e.4), not {value!r}")
    for i in range(len(lam)):
        for j in range(i + 1, len(lam)):
            if lam[i] == lam[j]:  # A14e.4: distinct constants; equal ones are the repeated-root case, refused
                raise ValueError(
                    f"equal decay constants {lam[i]!r} at members {i} and {j} make the Bateman sum singular "
                    f"(A14e.4); the repeated-root form is not in this solver"
                )


def bateman(lam, n0, t):
    """N_k(t) for k = 0..len(lam) - 1 members of a chain whose parent starts at n0 and whose daughters start at 0,
    with decay constants lam (1/s) and time t (s) (A14e.4). Returns a list of floats (atoms)."""
    _check(lam)
    if t < 0.0:
        raise ValueError(f"a time after the start, not {t!r} (A14e.4)")
    out = []
    for k in range(len(lam)):
        out.append(_member(lam, n0, t, k)[0])
    return out


def _member(lam, n0, t, k):
    """N_k(t) and the sum of the magnitudes of its terms, the rounding's scale (A14e.5)."""
    prefactor = n0
    for i in range(k):
        prefactor *= lam[i]
    total = 0.0
    magnitude = 0.0
    for i in range(k + 1):
        denom = 1.0
        for j in range(k + 1):
            if j != i:
                denom *= lam[j] - lam[i]
        term = math.exp(-lam[i] * t) / denom
        total += term
        magnitude += abs(term)
    return prefactor * total, prefactor * magnitude


def rounding_estimate(lam, n0, t):
    """The labelled estimate of each N_k's rounding, atoms: the sum of the terms' magnitudes times the unit roundoff,
    the scale of the cancellation (A14e.5). Not a proven bound: the magnitudes are themselves floats."""
    _check(lam)
    return [UNIT_ROUNDOFF * _member(lam, n0, t, k)[1] for k in range(len(lam))]


def activities(lam, n0, t):
    """The activities lambda_k N_k(t) of each member, decays per second (A14e.4)."""
    return [lam[k] * n for k, n in enumerate(bateman(lam, n0, t))]


def transient_ratio(lam_parent, lam_daughter):
    """The limit of the daughter's activity over the parent's at long times, in transient equilibrium: the parent
    decays more slowly, lam_daughter > lam_parent (A14e.4). It is lam_d / (lam_d - lam_p)."""
    if not lam_daughter > lam_parent > 0.0:  # A14e.4: transient equilibrium needs the daughter's constant larger
        raise ValueError("transient equilibrium needs the daughter's constant above the parent's (A14e.4)")
    return lam_daughter / (lam_daughter - lam_parent)
