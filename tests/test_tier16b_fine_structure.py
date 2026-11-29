"""Tier 16b's trigger, in Tier 14b's vocabulary: the n = 2 doublet of hydrogen.

Tier 14b's Schrodinger levels depend on n alone (A14b.3): the radial equation has no spin and no
relativistic term, so 2P3/2 and 2P1/2 are one level, eps_2 = -1/8 hartree, and the splitting the
Schrodinger levels give is zero. NIST's Atomic Spectra Database records the two levels at
82259.2850014(4) and 82258.9191133(3) cm^-1, whose difference, 0.3658881 cm^-1, is the measured doublet
(the figures tier14b's balmer.py holds, retrieved 2026-10-12). The Schrodinger splitting must agree
with it within three standard uncertainties; it does not, and Tier 16b's Dirac levels turn it green.
Derivation: docs/notes/tier_notes/tier16b.md (to be written with the engine).
"""

import pytest

from physics.quantum.atom.constants import RYDBERG_INFINITE
from physics.quantum.atom.radial import eigenvalue

from simulation.datasets.hydrogen_lines import NIST_SPLITTING_CM  # cm^-1, 2P3/2 minus 2P1/2, the record
from simulation.datasets.hydrogen_lines import NIST_SPLITTING_SIGMA_CM as NIST_SIGMA_CM  # the levels' in quadrature

HARTREE_CM = 2.0 * 0.01 * RYDBERG_INFINITE  # cm^-1 per hartree, 2 R_inf (R_inf in m^-1)


def schrodinger_level(n, j):
    """Tier 14b's level for principal quantum number n: the same for every j (A14b.3)."""
    return eigenvalue(n).value


@pytest.mark.xfail(
    strict=True,
    reason="the trigger stays red by design: Schrodinger's levels give 0 for n = 2, against NIST's "
    "0.3658881 cm^-1; the Dirac levels of tier16b's fine_structure module are the replacement, and "
    "the Schrodinger solve itself is not changed",
)
def test_schrodinger_gives_no_splitting_of_the_n_equals_two_doublet_and_nist_measures_one():
    split_cm = (schrodinger_level(2, 3 / 2) - schrodinger_level(2, 1 / 2)) * HARTREE_CM
    assert split_cm == 0.0  # Schrodinger: one level for n = 2
    assert abs(split_cm - NIST_SPLITTING_CM) <= 3 * NIST_SIGMA_CM, (
        f"Schrodinger's 2P3/2 - 2P1/2 is {split_cm:.7f} cm^-1; NIST's is {NIST_SPLITTING_CM} cm^-1"
    )
