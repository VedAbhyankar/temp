"""Tier 11b's trigger made to pass: a magnet of 1 A m^2 carried at 1 m/s along the axis of a
copper ring 5 cm in radius, bent from wire 1 mm in radius, drives a current round the ring,
and the current pushes the magnet back (docs/project/plans/archive/tier11b.md, "The trigger")."""

import pytest

from mathematics.core.quantity import METRE, METRE_PER_SECOND, SECOND, Quantity, agrees
from mathematics.geometry.vector import Vector
from mathematics.core.units_dynamics import KILOGRAM
from physics.electromagnetism.charge.units import AMPERE, AMPERE_METRE_SQUARED, MU0_OVER_4PI, WEBER
from physics.electromagnetism.induction import flux
from physics.electromagnetism.induction.magnet_and_ring import AxialRun
from physics.electromagnetism.induction.ring import Ring, faraday_emf


def m(value):
    return Quantity(value, METRE)


MOMENT = Quantity(1.0, AMPERE_METRE_SQUARED)
STEP = Quantity(1e-5, SECOND)


def trigger_ring():
    return Ring(m(0.05), m(0.001))


@pytest.fixture(scope="module")
def carried():
    """The trigger's run, read at 10 cm and at 2.5 cm, z = a/2, where the EMF peaks."""
    run = AxialRun(trigger_ring(), MOMENT, m(0.2), Quantity(-1.0, METRE_PER_SECOND), STEP)
    readings = {}
    for mark in (0.1, 0.025):
        run.run_until(lambda r: r.offset.value <= mark + 1e-9)
        readings[mark] = (run.ring.current, run.emf(), run.force_on_magnet(), run.force_on_ring())
    return run, readings


def test_the_flux_of_a_dipole_on_the_axis_by_the_closed_form_and_round_the_ring_agree():
    closed = flux.dipole_flux_on_axis(MOMENT, m(0.05), m(0.1))
    assert agrees(closed, Quantity(1.12397e-6, WEBER, 5e-12))
    zero = Quantity(0.0, AMPERE_METRE_SQUARED)
    moment, place = Vector(zero, zero, MOMENT), Vector(m(0.0), m(0.0), m(0.1))

    def potential(at):  # A = (mu0 / 4 pi) p x r / r^3, the dipole's vector potential
        r = at - place
        size = r.magnitude()
        return MU0_OVER_4PI * (1.0 / (size * size * size)) * moment.cross(r)

    axis = Vector(Quantity(0.0), Quantity(0.0), Quantity(1.0))
    assert agrees(
        flux.flux_through_ring(Vector(m(0), m(0), m(0)), axis, m(0.05), potential), closed
    )


def test_maxwells_mutual_inductance_is_symmetric_and_gives_faradays_ring_in_air():
    there = flux.mutual_inductance_of_rings(m(0.05), m(0.03), m(0.05))
    back = flux.mutual_inductance_of_rings(m(0.03), m(0.05), m(0.05))
    assert agrees(there, back)
    faraday = flux.mutual_inductance_of_rings(m(0.05), m(0.05), m(0.05))
    assert agrees(faraday, Quantity(24.704e-9, there.dimension, 1e-12))


def test_the_trigger_ring_has_its_resistance_inductance_and_time_constant():
    ring = trigger_ring()
    assert agrees(ring.resistance, Quantity(1.72414e-3, ring.resistance.dimension, 1e-8))
    assert agrees(ring.inductance, Quantity(0.26650e-6, ring.inductance.dimension, 1e-10))
    assert agrees(ring.time_constant, Quantity(0.15457e-3, SECOND, 1e-8))


def test_lenz_law_has_one_of_two_signs():
    rate = Quantity(1.0, WEBER / SECOND)
    assert faraday_emf(rate).value == -1.0 and faraday_emf(rate, -1).value == 1.0
    with pytest.raises(ValueError):
        faraday_emf(rate, 0)


def test_a_magnet_pushed_into_a_copper_ring_drives_a_current(carried):
    run, readings = carried
    ring = run.ring
    for mark, settled_mA in ((0.1, 15.646), (0.025, 125.165)):
        current, emf, _, _ = readings[mark]
        settled = emf / ring.resistance
        assert agrees(abs(settled), Quantity(settled_mA * 1e-3, AMPERE, 1e-6))
        assert current.value < 0.0  # the current opposes the rising flux (A11.21)
        # |I - EMF/R| <= (L/R^2) max|dEMF/dt|: 1.35 mA over the whole approach
        assert abs((current - settled).value) <= 1.35e-3 and current.radius < 3e-6


def test_the_lag_behind_emf_over_r_is_tau_times_the_emfs_rate(carried):
    run, readings = carried
    ring = run.ring
    current, emf, _, _ = readings[0.1]
    curvature = flux.slope(lambda z: flux.slope(run.flux, z), m(0.1))
    rate = -(curvature * Quantity(1.0, METRE_PER_SECOND) ** 2)  # dEMF/dt = -Phi'' w^2
    expected = emf / ring.resistance - ring.time_constant * rate / ring.resistance
    lag = abs(expected.value - (emf / ring.resistance).value)  # 72.6 uA
    # the step's own lag, the EMF held from the step's start, lies within the declared range
    assert abs((current - expected).value) < current.radius + 0.01 * lag


def test_the_ring_pushes_the_magnet_back_and_feels_the_opposite_push(carried):
    _, readings = carried
    _, emf, on_magnet, on_ring = readings[0.1]
    assert on_magnet.value > 0.0  # away from the ring, against the approach (A11.21)
    assert agrees(on_magnet + on_ring, 0.0 * on_magnet)  # A11.31
    assert 0.415e-6 < on_magnet.value < 0.4221e-6  # 0.42205 uN at EMF/R, a little less lagging


def test_a_free_magnet_loses_the_energy_the_ring_turns_to_heat_and_field():
    ring = trigger_ring()
    run = AxialRun(ring, MOMENT, m(0.15), Quantity(-1.0, METRE_PER_SECOND), Quantity(2e-5, SECOND),
                   mass=Quantity(7.5e-3, KILOGRAM))  # fmt: skip
    run.run_until(lambda r: r.offset.value <= 0.05)
    lost = run.start_energy - run.kinetic_energy()
    assert lost.value > 0.0 and run.velocity.value > -1.0
    assert agrees(ring.work, ring.heat + ring.magnetic_energy())  # A11.27
    assert abs((lost - ring.work).value) < 1e-3 * ring.work.value


def test_with_lenz_law_reversed_a_ring_makes_energy_from_nothing():
    # Reversed, the ring's own EMF drives its current on: L dI/dt = R I - EMF, a runaway
    # growing as e^(t/tau), tau = 0.155 ms, whatever the magnet does (A11.21).
    ring = Ring(m(0.05), m(0.001), lenz_sign=-1)
    run = AxialRun(ring, MOMENT, m(0.1), Quantity(-1.0, METRE_PER_SECOND), Quantity(1e-6, SECOND),
                   mass=Quantity(7.5e-3, KILOGRAM))  # fmt: skip
    for _ in range(1000):
        run.step()
    settled = abs(run.emf() / ring.resistance)
    assert abs(ring.current).value > 100.0 * settled.value
    lost = run.start_energy - run.kinetic_energy()
    assert (ring.heat + ring.magnetic_energy()).value > 10.0 * abs(lost.value)
