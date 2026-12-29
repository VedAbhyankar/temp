"""Tier 14b's trigger to leave, in Tier 11c's vocabulary: the classical atom. An electron on its
orbit about a proton loses energy to its own radiation, and its radius shrinks to nothing within 2 x 10^-11 s.

Tier 11c gives the radiated power, Larmor's P = q^2 a^2 / (6 pi eps0 c^3) (radiation.py). Its
energy E = -k e^2 / (2 r) then falls at that rate, and dr/dt = -(4/3) (k e^2 / m)^2 / (c^3 r^2),
so r^3 = r0^3 - 4 r_e^2 c t, with r_e = k e^2 / (m c^2) the classical electron radius. The
collapse takes t = r0^3 / (4 r_e^2 c) = 1.56 x 10^-11 s from the Bohr radius (Jackson,
Classical Electrodynamics, 3rd ed., problem 14.2). Hydrogen is observed to last indefinitely,
so the classical model is the failing one. Derivation: docs/notes/tier_notes/tier14a.md, "The trigger".
"""

import pytest

from mathematics.core.quantity import METRE_PER_SECOND_SQUARED, Quantity
from physics.electromagnetism.charge.units import (
    COULOMB_CONSTANT,
    ELECTRON_MASS,
    ELEMENTARY_CHARGE,
    SPEED_OF_LIGHT,
)
from physics.electromagnetism.fields_that_move.radiation import larmor_power

BOHR_RADIUS = 5.29177210903e-11  # m, CODATA 2018 (a0 = 5.291 772 109 03(80) x 10^-11 m)
WINDOW = 2e-11  # s, the time the orbit must keep its radius
FLOOR = 1e-13  # m, the radius below which the electron has fallen into the proton


@pytest.mark.xfail(
    strict=True,
    reason="Tier 14b: the atom's stationary states, which radiate nothing",
    raises=AssertionError,
)
def test_an_electron_orbiting_a_proton_keeps_its_orbit():
    k = COULOMB_CONSTANT.value  # N m^2 / C^2
    e = ELEMENTARY_CHARGE.value  # C
    m = ELECTRON_MASS.value  # kg
    c = SPEED_OF_LIGHT.value  # m / s
    r0 = BOHR_RADIUS
    acceleration = k * e * e / (m * r0 * r0)  # the Coulomb pull on the orbit, m/s^2
    power = larmor_power(ELEMENTARY_CHARGE, Quantity(acceleration, METRE_PER_SECOND_SQUARED))
    assert power.value > 0.0  # Tier 11c's radiation is real: the orbit does lose energy
    classical_radius = k * e * e / (m * c * c)  # r_e = 2.818 x 10^-15 m
    radius_cubed = r0**3 - 4.0 * classical_radius**2 * c * WINDOW  # m^3, Tier 11c's rate
    assert radius_cubed > FLOOR**3, "the electron's orbit has shrunk below 1e-13 m within 2e-11 s"
