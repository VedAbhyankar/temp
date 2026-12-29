"""Tier 16b, a hydrogen-like atom in a world of its own alpha (A16b.4, A16b.5): Bohr's and Dirac's levels as functions
of Z alpha, the doublet, and the Dirac ground state's end at Z alpha = 1."""

import math

import pytest

from mathematics.core.quantity import DIMENSIONLESS, Quantity
from physics.quantum.fine_structure import atom
from simulation.scene import Scene


def test_alpha_is_bent_above_zero_and_the_levels_scale_as_z_alpha_squared():
    with pytest.raises(ValueError, match="A16b.4"):
        atom.checked_alpha(-0.1)
    scene = Scene()
    scene.set_fine_structure(Quantity(0.05, DIMENSIONLESS))
    scene.add_atom("H", 1)
    reading = scene.atom_reading("H")
    assert reading["alpha"] == 0.05
    assert atom.bohr_level(2, 3, 0.05) == pytest.approx(9.0 * atom.bohr_level(2, 1, 0.05))
    with pytest.raises(ValueError, match="A16b.4"):
        scene.add_atom("X", 0)


def test_the_dirac_ground_state_falls_to_zero_at_z_alpha_one_and_is_refused_past_it():
    for za in (0.1, 0.5, 0.9, 0.999):
        assert atom.ground_over_rest(1, za) == pytest.approx(math.sqrt(1.0 - za * za), rel=1e-12)
    with pytest.raises(ArithmeticError, match="A16b.5"):
        atom.dirac_level(1, 0.5, 1, 1.0001)
    assert atom.dirac_level(2, 1.5, 1, 1.2) < 0.0  # j = 3/2 holds to Z alpha = 2
    scene = Scene()
    scene.set_fine_structure(Quantity(1.05, DIMENSIONLESS))
    scene.add_atom("H", 1)
    assert scene.atom_reading("H")["refused"] is not None


def test_the_doublet_agrees_with_its_leading_term_to_order_z_alpha_squared():
    for za in (atom.MEASURED_ALPHA, 0.05, 0.2):
        exact, leading = atom.splitting(2, 1, za), atom.splitting_leading(2, 1, za)
        assert abs(exact - leading) / leading < 2.0 * za * za
