"""Tier 14b.5: orbitals in three dimensions, the spherical harmonics, the full psi_nlm and its density.

Tier 14b gives each level's radial function alone. Its wave function depends on r only, so it cannot say where in
space the electron of a 2p state is found, or why a p state has two lobes along an axis. The trigger test below
states that fact in 14b's own vocabulary: the density of 2p_z on the z axis is positive and the same on both sides,
and it is zero on the plane z = 0, where the radial function alone gives the same value in every direction.
"""

import pytest

from simulation.orbital_readings import probability_density


def test_a_2p_electron_has_two_equal_lobes_on_the_z_axis_and_none_on_the_plane():
    up = probability_density(2, 1, 0, 0.0, 0.0, 3.0)
    down = probability_density(2, 1, 0, 0.0, 0.0, -3.0)
    side = probability_density(2, 1, 0, 3.0, 0.0, 0.0)
    assert up > 0.0
    assert down == pytest.approx(up, rel=1e-9)  # the two lobes are equal
    assert side == pytest.approx(0.0, abs=1e-30)  # the node of p_z on the plane z = 0
