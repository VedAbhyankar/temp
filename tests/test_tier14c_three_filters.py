"""Tier 14c: three Stern-Gerlach filters in a row, z then x then z.

A filter passes the atoms of one outcome and blocks the rest. After a z filter keeps spin up,
an x filter sees an atom in a z eigenstate: each x outcome has Born probability one half, and
the atoms it passes are in an x eigenstate, from which a z filter again splits them one half
each. The first z filter's choice is forgotten: that is the three-filter result.
"""

import pytest

from physics.quantum.spin.measurement import measure, probability
from physics.quantum.spin.pauli import AXIS_X, AXIS_Z
from physics.quantum.spin.spinor import Spinor

TOLERANCE = 1e-12
SPIN_UP_Z = Spinor(1.0, 0.0)


def test_z_then_x_then_z_gives_one_half_each():
    assert probability(SPIN_UP_Z, AXIS_X, 1) == pytest.approx(0.5, abs=TOLERANCE)
    assert probability(SPIN_UP_Z, AXIS_X, -1) == pytest.approx(0.5, abs=TOLERANCE)

    _, after_x = measure(SPIN_UP_Z, AXIS_X, 0.0)  # a draw of 0.0 falls in the spin-up band
    assert probability(after_x, AXIS_Z, 1) == pytest.approx(0.5, abs=TOLERANCE)
    assert probability(after_x, AXIS_Z, -1) == pytest.approx(0.5, abs=TOLERANCE)


def test_z_then_z_passes_every_atom_so_the_middle_filter_is_what_forgets():
    assert probability(SPIN_UP_Z, AXIS_Z, 1) == pytest.approx(1.0, abs=TOLERANCE)
    assert probability(SPIN_UP_Z, AXIS_Z, -1) == pytest.approx(0.0, abs=TOLERANCE)
