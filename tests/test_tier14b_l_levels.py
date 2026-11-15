"""Tier 14b.2: hydrogen's levels for l > 0, and the Balmer components that the dipole selection rule allows.

Tier 14b solves the radial equation for l = 0 alone and takes every Balmer line from two s levels. A transition
from an s level to an s level is forbidden by Delta l = +-1 (audit 14b, D13): the line 3s -> 2s, which the l = 0
run would take, is not a line of hydrogen. This file states the two facts the slice must hold: the l > 0 levels
of the run are the Coulomb levels -1/(2 n^2) for every l below n (the degeneracy of the Schrodinger atom), and
the lines of 3 -> 2 are the transitions with Delta l = +-1 only.

The reference wavelengths are NIST's Ritz values read on 2026-10-19 (simulation/datasets/hydrogen_series.py).
"""

import pytest

from physics.quantum.atom import radial_l, selection

LEVEL_TOLERANCE = 2e-6  # hartree: the run's labelled error at h = 0.005 bohr (A14b.5), with its margin


@pytest.mark.parametrize(
    "n,l",
    [(2, 1), (3, 1), (3, 2), (4, 1), (4, 2), (4, 3)],
)
def test_the_run_gives_the_coulomb_level_for_every_l_below_n(n, l):
    eps = radial_l.eigenvalue(n, l).value
    assert eps == pytest.approx(-1.0 / (2.0 * n * n), abs=LEVEL_TOLERANCE)


def test_the_3_to_2_lines_are_the_delta_l_plus_or_minus_one_transitions_only():
    allowed = selection.allowed_pairs(upper_n=3, lower_n=2)
    assert allowed == {((3, 0), (2, 1)), ((3, 1), (2, 0)), ((3, 2), (2, 1))}  # 3s-2p, 3p-2s, 3d-2p
    forbidden = selection.forbidden_pairs(upper_n=3, lower_n=2)
    assert ((3, 0), (2, 0)) in forbidden  # 3s -> 2s: Delta l = 0 (the l = 0 run's line, refused)
    assert ((3, 2), (2, 0)) in forbidden  # 3d -> 2s: Delta l = 2
    assert ((3, 1), (2, 1)) in forbidden  # 3p -> 2p: Delta l = 0


def test_the_selection_rule_keeps_three_of_the_six_pairs_for_the_alpha_line():
    assert len(selection.allowed_pairs(upper_n=3, lower_n=2)) == 3
    assert len(selection.forbidden_pairs(upper_n=3, lower_n=2)) == 3
