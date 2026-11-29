"""Bethe's 1947 estimate of the Lamb shift of an S level (Tier 17b, A17b.2). Math module only (rule 1).

Bethe (1947, Phys. Rev. 72, 339, eqs. (11) and (12), read from its scanned text layer) takes the electron's self-energy
from its interaction with the radiation field, sums over the intermediate states n, and integrates the photon energy k
up to a cutoff K. He identifies the part linear in K with the electromagnetic mass, already in the observed mass of the
electron, and subtracts the free-electron expression; what is left diverges only logarithmically. For an S state with
the nonrelativistic sum,

    Delta E_nS = (8 alpha^3 / (3 pi n^3)) Ry * ln( K / <E_n - E_m>_avg )        (Bethe's eq. (11), with Z = 1),

where Ry = alpha^2 m c^2 / 2 is the ionisation energy of the ground state (Bethe's Ry), and <E_n - E_m>_avg is the
average excitation energy of the state, which Bethe computed numerically for 2S as 17.8 Ry (read, eq. (12) text).

The prefactor. The OCR text layer of eq. (11) is only partly legible (the coefficient reads as 8, Z^4, n^3, Ry, and a
denominator with 3 and pi); the form used here, 8 alpha^3 Z^4 Ry / (3 pi n^3), is checked against Bethe's printed
136 megacycles for n = 2, which it reproduces (135.6 MHz, the tests hold it to 0.5%). The equation's typeset form is
marked "to read" in docs/notes/tier_notes/tier17b.md. Since alpha^5 m c^2 = 2 alpha^3 Ry, the same coefficient is
(4 alpha / 3 pi) (Z alpha)^4 m c^2 / n^3, the leading term's usual form.

Cutoff. Bethe takes K = m c^2 and says a relativistic calculation "to establish the limit K is in progress"; the paper
does not give one. The estimate's model error is therefore the cutoff's sensitivity: d Delta E / d ln K = the prefactor,
so a cutoff a factor 2 away from m c^2 moves the shift by the prefactor times ln 2 (about 94 MHz). That is an
order-of-magnitude estimate, labelled as one in bethe_model_error_mhz; it is not a proven bound.

Ranges. The inputs are CODATA's alpha, with relative uncertainty 1.5e-10 (negligible here), the exact c, and the
infinite-mass Rydberg constant. Every value is a binary64 estimate from these nominal values; no proven range is
carried for the estimate itself, since its model error dominates. The logarithm is evaluated as ln(2 / alpha^2 / 17.8),
with 2 / alpha^2 = m c^2 / Ry.

The 2P logarithm, as printed, is about 0.04 in magnitude; Bethe neglects the 2P shift. The estimate here is the 2S shift
alone, and the 2P term (about 5 MHz by the same prefactor) is outside it, in the model error.
"""

TIER = (17, "b")  # the tier that introduced this module

import math

from physics.quantum.atom.constants import RYDBERG_INFINITE
from physics.fields.qed.constants import ALPHA

LIGHT_M_PER_S = 299792458.0  # exact (SI 2019)
RYDBERG_HZ = RYDBERG_INFINITE * LIGHT_M_PER_S  # Ry in Hz, infinite-mass
MC2_OVER_RY = 2.0 / (ALPHA * ALPHA)  # m c^2 / Ry = 2 / alpha^2 (Ry = alpha^2 m c^2 / 2)


def bethe_prefactor_mhz(n=2):
    """8 alpha^3 Ry / (3 pi n^3) in MHz: the coefficient of the logarithm in Bethe's eq. (11), with Z = 1."""
    return 8.0 * ALPHA**3 / (3.0 * math.pi * n**3) * RYDBERG_HZ / 1e6


def check_cutoff(k_over_e):  # A17b.2
    """Refuse a cutoff below the average excitation energy: then the logarithm is not positive and the estimate has no
    physical meaning (K/<E> must exceed one; Bethe's argument is 'very large')."""
    if not k_over_e > 1.0:
        raise ValueError(f"A17b.2: the cutoff K must exceed the average excitation energy, K/<E> = {k_over_e}")
    return k_over_e


def bethe_log(avg_excitation_ry, cutoff_over_mc2=1.0):
    """ln(K / <E>) with K = cutoff_over_mc2 * m c^2 (Bethe takes 1) and <E> in Ry (A17b.2)."""
    k_over_e = check_cutoff(cutoff_over_mc2 * MC2_OVER_RY / avg_excitation_ry)  # A17b.2
    return math.log(k_over_e)


def bethe_shift_mhz(avg_excitation_ry, n=2, cutoff_over_mc2=1.0):
    """Bethe's estimate of the S level's shift Delta E_nS, in MHz (eq. (11), Z = 1; A17b.2)."""
    return bethe_prefactor_mhz(n) * bethe_log(avg_excitation_ry, cutoff_over_mc2)


def bethe_model_error_mhz(n=2):
    """The cutoff's sensitivity to a factor 2 in K: prefactor times ln 2, MHz. An order-of-magnitude estimate (A17b.2)."""
    return bethe_prefactor_mhz(n) * math.log(2.0)
