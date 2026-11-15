"""Dirac's energy levels of a one-electron atom, exact in alpha (Sommerfeld 1916, Dirac 1928):

    E_nj = m c^2 [1 + (alpha / (n - delta + sqrt(delta^2 - alpha^2)))^2]^(-1/2),   delta = j + 1/2.

The levels depend on n and j alone: the orbital number l does not enter (A16b.2), so 2S1/2 and
2P1/2 are one level in Dirac's theory, and the measured shift between them is the Lamb shift.

Writing x = (alpha / (n - delta + sqrt(delta^2 - alpha^2)))^2 and s = sqrt(1 + x), the binding
energy is E - m c^2 = -m c^2 x / (s (1 + s)), a form free of the cancellation that (1 + x)^(-1/2) - 1
would suffer when x ~ alpha^2 / n^2 ~ 1e-5.

The expansion to order alpha^4 (checked by the tests): sqrt(delta^2 - alpha^2) ~ delta - alpha^2 /
(2 delta), so x ~ (alpha^2 / n^2) (1 + alpha^2 / (n delta)); with (1 + x)^(-1/2) ~ 1 - x/2 + 3x^2/8,

    E_nj - m c^2 ~ -m c^2 [alpha^2 / (2 n^2) + (alpha^4 / (2 n^3)) (1 / delta - 3 / (4 n))].

The reduced mass enters as m -> mu (a labelled approximation, A16b.1); the recoil correction is
outside it.

Every value returned is a binary64 estimate from the constants' nominal values; no range is carried (the gate review, 2026-10-17; the audit's R1 rows).
"""

TIER = (16, "b")  # the tier that introduced this module

import math

from physics.quantum.fine_structure.constants import ALPHA


def check_levels(n, j):
    """Refuse a level that does not exist: n >= 1 and j = 1/2, 3/2, ..., n - 1/2 (A16b.2)."""
    delta = j + 0.5
    if n < 1 or not (1.0 <= delta <= n):  # A16b.2: n and j alone; no l, no spin
        raise ValueError(f"A16b.2: no Dirac level with n = {n}, j = {j}")
    return delta


def electron_rest_cm(rydberg_m):
    """m c^2 / h c in cm^-1, from R = alpha^2 m c / (2 h): m c^2 / h c = 2 R / alpha^2 (R in m^-1)."""
    return 2.0 * rydberg_m / (ALPHA * ALPHA) * 0.01


def energy_above_rest(n, j, mc2_cm, alpha=ALPHA):
    """E_nj - m c^2 in cm^-1, for a rest energy mc2_cm in cm^-1 (A16b.2: n and j only)."""
    delta = check_levels(n, j)
    root = math.sqrt(delta * delta - alpha * alpha)
    x = (alpha / (n - delta + root)) ** 2
    s = math.sqrt(1.0 + x)
    return -mc2_cm * x / (s * (1.0 + s))


def expansion_above_rest(n, j, mc2_cm, alpha=ALPHA):
    """The expansion of energy_above_rest to order alpha^4, cm^-1 (see the module docstring)."""
    delta = check_levels(n, j)
    return -mc2_cm * (alpha * alpha / (2.0 * n * n) + alpha ** 4 / (2.0 * n ** 3) * (1.0 / delta - 3.0 / (4.0 * n)))


def splitting_3_2_minus_1_2(mc2_cm, n=2, alpha=ALPHA):
    """E(n, 3/2) - E(n, 1/2), cm^-1: the doublet's splitting, positive (at n = 2 the expansion gives
    m c^2 alpha^4 / 32)."""
    return energy_above_rest(n, 1.5, mc2_cm, alpha) - energy_above_rest(n, 0.5, mc2_cm, alpha)
