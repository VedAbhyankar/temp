"""Tier 14a's trigger to leave: a beam of 54 eV electrons on a nickel crystal peaks at 50 degrees.

In Tier 11d's vocabulary the grating condition d sin(theta) = n lambda describes light. A beam
of classical particles (Tiers 2 and 7) carries no wavelength, and a smooth reflecting wall sends
it off at angles set by the wall's normal alone, so no maximum follows from the lattice's
spacing d. Davisson and Germer found an intensity maximum at 50 degrees for 54 eV electrons on
nickel, with the row spacing d = 2.15 Angstrom (Davisson and Germer, Phys. Rev. 30, 705 (1927);
the figures are checked in docs/tier_notes/tier14a.md, "The trigger"). The test is a strict
expected failure until Tier 14a's wavelength predicts the maximum.
"""

import pytest

PEAK_DEGREES = 50.0  # the measured maximum, from the paper's curve
TOLERANCE_DEGREES = 1.0  # the test's tolerance; the preset compares in measured sigmas


def classical_peak_degrees(energy_ev, spacing_angstrom):
    """The classical particle model's maximum of scattered particles on a lattice of spacing d:
    none, so None. A particle leaves a smooth wall at angles fixed by the wall's normal, and
    the spacing of a lattice in the wall never enters its path (Tiers 2 and 7)."""
    return None


@pytest.mark.xfail(
    strict=True,
    reason="Tier 14a: de Broglie's wavelength, which a classical particle lacks",
    raises=AssertionError,
)
def test_a_beam_of_54_ev_electrons_peaks_at_fifty_degrees_on_nickel():
    peak = classical_peak_degrees(54.0, 2.15)
    assert peak is not None, "the classical particle model predicts no maximum on the lattice"
    assert abs(peak - PEAK_DEGREES) <= TOLERANCE_DEGREES
