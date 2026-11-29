"""Tier 14b's trigger to leave, in Tier 14b's vocabulary: the atom's stationary states.

The classical electron of tests/test_tier11c_classical_atom.py spirals into the proton in
about 1.6 x 10^-11 s; that test stays as the record of the failure (strict xfail). Here the
electron is a standing wave of the radial equation u'' = [l(l+1)/r^2 - 2/r - 2 eps] u in
atomic units. The energy has a lowest value, the nodeless state at -1/2 hartree, with
<r> = 1.5 a0: there is no lower state to fall to. The test shows the lowest state and its radius;
it does not model radiation, and that a stationary state radiates nothing is Tier 14b's reading
of these states, which no run here checks.

The eigenvalues are checked against -1/(2 n^2) hartree, one test per level (n = 1, 2, 3),
each within its declared error (the bracket's width plus the grid's estimate). Derivation:
docs/notes/tier_notes/tier14b.md.
"""

import pytest

from physics.quantum.atom.constants import HARTREE_EV
from physics.quantum.atom.radial import H, R_MAX, eigenvalue, expectation_radius, nodes, outward


def exact_energy(n):
    """The hydrogen level -1/(2 n^2) hartree (Bohr's and Schrodinger's energies)."""
    return -1.0 / (2.0 * n * n)


def test_the_ground_state_keeps_a_finite_radius():
    """A bound electron's ground state has <r> = 1.5 a0: the orbit does not collapse."""
    ground = eigenvalue(1)
    assert ground.value < 0.0  # a bound state: below the ionisation threshold
    assert nodes(outward(ground.bracket[0], H, R_MAX)) == 0  # no nodes: by Sturm, no state lies lower
    radius = expectation_radius(ground.value)  # bohr radii, a0 = 1 in atomic units
    assert radius == pytest.approx(1.5, abs=1e-3), "the ground state's <r> is 1.5 a0"


def test_level_one_is_minus_half_a_hartree():
    level = eigenvalue(1)
    assert abs(level.value - exact_energy(1)) <= level.error
    assert abs(level.value * HARTREE_EV - (-13.6)) < 0.01  # eV, against -13.6 / n^2


def test_level_two_is_minus_one_eighth_of_a_hartree():
    level = eigenvalue(2)
    assert abs(level.value - exact_energy(2)) <= level.error
    assert abs(level.value * HARTREE_EV - (-13.6 / 4)) < 0.01  # eV, against -13.6 / n^2


def test_level_three_is_minus_one_eighteenth_of_a_hartree():
    level = eigenvalue(3)
    assert abs(level.value - exact_energy(3)) <= level.error
    assert abs(level.value * HARTREE_EV - (-13.6 / 9)) < 0.01  # eV, against -13.6 / n^2
