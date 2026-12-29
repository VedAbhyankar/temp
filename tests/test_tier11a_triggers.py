"""Tier 11a's triggers to leave: a magnet pushed into a ring (to 11b), a charged gas (to Tier 12)."""

import pytest

from mathematics.core.quantity import METRE, METRE_PER_SECOND, Quantity, agrees
from mathematics.geometry.vector import Vector3
from mathematics.core.units_dynamics import KILOGRAM
from mathematics.analysis.calculus import sqrt
from physics.electromagnetism.charge import magnetic
from physics.electromagnetism.charge.charged_world import Charge, ChargedWorld
from physics.electromagnetism.charge.units import AMPERE, AMPERE_METRE_SQUARED, COULOMB, MU0, WEBER


def _m(*values):
    return Vector3(*(Quantity(v, METRE) for v in values))


@pytest.mark.xfail(
    strict=True, reason="Tier 11b: a changing flux drives a current", raises=AttributeError
)
def test_a_magnet_pushed_into_a_copper_ring_drives_a_current():
    # A 1 A m^2 magnet at 1 m/s on the axis of a 5 cm ring of copper wire 1 mm in radius.
    a, z, m = Quantity(0.05, METRE), Quantity(0.1, METRE), Quantity(1.0, AMPERE_METRE_SQUARED)
    flux = MU0 * m * a * a / (2.0 * (a * a + z * z) * sqrt(a * a + z * z))
    assert agrees(flux, Quantity(1.12397e-6, WEBER, radius=1e-11))
    ring = magnetic.Loop(_m(0.0, 0.0, 0.0), a, Quantity(0.0, AMPERE), _m(0.0, 0.0, 1.0))
    magnet = magnetic.PointDipole(_m(0.0, 0.0, 0.1), Vector3(0.0 * m, 0.0 * m, m))
    speed = Quantity(-1.0, METRE_PER_SECOND)
    # 26.9753 uV round 1.72414 mOhm drive 15.646 mA; in 11a a loop's current is what is set.
    current = ring.driven_current(magnet, speed)
    assert agrees(current, Quantity(15.646e-3, AMPERE, radius=1e-6))


@pytest.mark.xfail(
    strict=True, reason="Tier 12: a gas's temperature and pressure", raises=AttributeError
)
def test_a_charged_gas_in_a_box_has_a_temperature_and_a_pressure():
    # Charged discs released at 1 km/s; their kinetic and Coulomb energies are read, and
    # nothing in 11a turns either into a temperature or a push per unit of wall.
    q, mass = Quantity(1e-19, COULOMB), Quantity(1e-26, KILOGRAM)
    bodies = [
        Charge(mass, q, _m(1e-6 * i, 2e-6, 0.0),
               Vector3(*(Quantity(v, METRE_PER_SECOND) for v in (1000.0, 0.0, 0.0))))
        for i in range(1, 4)
    ]  # fmt: skip
    world = ChargedWorld(bodies, Quantity(1e-12, METRE / METRE_PER_SECOND))
    assert world.kinetic_energy().value > 0.0 and world.potential_energy().value > 0.0
    world.temperature()
