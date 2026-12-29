"""Tier 11b's trigger to leave, to 11c: a charge one metre from a ring feels the ring's current
switched on at once (docs/project/plans/archive/tier11b.md, "The trigger to leave")."""

import pytest

from mathematics.core.quantity import METRE, SECOND, Quantity
from mathematics.geometry.vector import Vector
from mathematics.special.elementary import exp
from physics.electromagnetism.charge.units import COULOMB, VOLT
from physics.electromagnetism.induction import induced_field as induced
from physics.electromagnetism.induction.ring import Ring


@pytest.mark.xfail(strict=True, reason="Tier 11c: the field travels at c", raises=AssertionError)
def test_a_charge_one_metre_away_feels_nothing_before_light_could_reach_it():
    # A 5 cm copper ring in the plane, 1 mV switched on at t = 0; a charge at rest 1 m away.
    # Its nearest point is 0.95 m off: nothing can arrive before 0.95 m/c = 3.16886 ns.
    ring = Ring(Quantity(0.05, METRE), Quantity(0.001, METRE))
    charge, emf = Quantity(1e-9, COULOMB), Quantity(1e-3, VOLT)
    place = Vector(Quantity(1.0, METRE), Quantity(0.0, METRE))
    for t in (1e-9, 3.1e-9):
        # dI/dt = (EMF/L) e^(-t/tau): the current of the ring's present state, everywhere at once
        rate = (emf / ring.inductance) * exp(-(Quantity(t, SECOND) / ring.time_constant))
        source = induced.ChangingRing(Vector(0.0 * place[0], 0.0 * place[0]), ring.radius, rate)
        push = induced.push_on_charge(charge, [source], place)
        assert push.magnitude().upper == 0.0, f"at {Quantity(t, SECOND)} the charge feels {push}"
