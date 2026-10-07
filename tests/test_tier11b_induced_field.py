"""Tier 11b's induced electric field: a changing B makes an E with a curl and no source
(docs/plans/tier11b.md, commit 7)."""

from engine.tier0_kinematics_scalar.quantity import (
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
    agrees,
)
from engine.tier1_vectors.angles import PI
from engine.tier1_vectors.vector import Vector
from engine.tier11a_charge.electrostatics import ElectricDipole
from engine.tier11a_charge.magnetic import PointDipole
from engine.tier11a_charge.units import (
    AMPERE_METRE_SQUARED,
    SPEED_OF_LIGHT,
    TESLA,
    VOLT,
    WEBER,
)
from engine.tier11b_induction import induced_field as induced


def m(*values):
    return Vector(*(Quantity(v, METRE) for v in values))


RATE = Quantity(1.0, induced.TESLA_PER_SECOND)


def flat_coil():
    return induced.SolenoidRamp(m(0.0, 0.0), Quantity(0.2, METRE), RATE)


def test_a_ramped_solenoids_field_is_r_over_2_inside_and_r2_over_2r_outside():
    coil = flat_coil()
    assert agrees(coil.electric_at(m(0.1, 0.0))[1], Quantity(-0.05, VOLT / METRE))
    assert agrees(coil.electric_at(m(0.4, 0.0))[1], Quantity(-0.05, VOLT / METRE))
    assert agrees(coil.field_at(m(0.4, 0.0), Quantity(3.0, SECOND)), Quantity(0.0, TESLA))


def test_the_induced_fields_curl_is_minus_db_dt_inside_and_zero_outside():
    coil = flat_coil()
    assert agrees(induced.curl_of_induced_field([coil], m(0.1, 0.02)), -RATE)
    assert agrees(induced.curl_of_induced_field([coil], m(0.4, 0.1)), 0.0 * RATE)
    space = induced.SolenoidRamp(m(0, 0, 0), Quantity(0.2, METRE), RATE, axis=m(0, 0, 1))
    assert agrees(induced.curl_of_induced_field([space], m(0.05, 0.02, 0.3))[2], -RATE)
    assert agrees(induced.curl_of_induced_field([space], m(0.3, -0.1, 0.0))[2], 0.0 * RATE)


def test_round_a_circle_the_induced_field_does_work_so_it_has_no_potential():
    work = induced.circulation([flat_coil()], m(0.0, 0.0), Quantity(0.1, METRE))
    assert agrees(work, -PI * Quantity(0.01, METRE * METRE) * RATE)
    assert abs(work.value) > 1e6 * work.radius  # surely nonzero round a closed loop


def test_a_carried_magnets_field_obeys_faradays_law_at_every_place():
    moment = Quantity(1.0, AMPERE_METRE_SQUARED)
    dipole = PointDipole(m(0.0, 0.0, 0.1), Vector(0.0 * moment, 0.0 * moment, moment))
    speed = Vector(*(Quantity(v, METRE_PER_SECOND) for v in (0.0, 0.0, -1.0)))
    carried = induced.CarriedMagnet(dipole, speed)
    for place in (m(0.03, 0.01, 0.02), m(-0.02, 0.04, -0.05)):
        curl = induced.curl_of_induced_field([carried], place)
        assert all(agrees(c, -r) for c, r in zip(curl, carried.field_rate_at(place)))
    # The trigger's EMF, 26.9753 uV at 10 cm, as the induced field's work round the ring.
    work = induced.circulation([carried], m(0.0, 0.0, 0.0), Quantity(0.05, METRE))
    assert agrees(work, Quantity(-26.9753e-6, VOLT, radius=1e-10))


class _Gradient:
    """An electrostatic source read as the induced field's sum reads a source."""

    def __init__(self, source):
        self.source = source

    def electric_at(self, at):
        return self.source.field_at(at)


def test_a_carried_magnets_electric_dipole_left_out_is_as_large_and_does_no_work_round_a_loop():
    # A11.25: the trigger's magnet, 1 A m^2 at 1 m/s, is also an electric dipole v x m/c^2.
    # Its field is of the order of -dA/dt beside the magnet, and a gradient: no EMF round a ring.
    moment = Quantity(1.0, AMPERE_METRE_SQUARED)
    m_vector = Vector(0.0 * moment, 0.0 * moment, moment)
    dipole = PointDipole(m(0.0, 0.0, 0.1), m_vector)
    speed = Vector(*(Quantity(v, METRE_PER_SECOND) for v in (1.0, 0.0, 0.0)))
    p = (1.0 / (SPEED_OF_LIGHT * SPEED_OF_LIGHT)) * speed.cross(m_vector)
    electric = _Gradient(ElectricDipole(m(0.0, 0.0, 0.1), p))
    carried = induced.CarriedMagnet(dipole, speed)
    place = m(0.03, 0.02, 0.05)
    left_out = electric.electric_at(place).magnitude().value
    kept = carried.electric_at(place).magnitude().value
    assert 0.1 < left_out / kept < 10.0  # the same order: no small correction
    ring = m(0.06, 0.0, 0.0)  # off the magnet's line, so the sideways motion changes its flux
    work = induced.circulation([electric], ring, Quantity(0.05, METRE))
    kept_work = induced.circulation([carried], ring, Quantity(0.05, METRE))
    assert agrees(work, 0.0 * work)  # zero within its range
    assert abs(kept_work.value) > 1e3 * kept_work.radius  # while -dA/dt drives an EMF
    assert abs(work.value) < 1e-3 * abs(kept_work.value)


def test_a_rings_potential_far_away_is_its_dipoles():
    a = Quantity(0.05, METRE)
    far = induced.ring_potential_per_ampere(m(0, 0, 0), a, m(0, 0, 1), m(1, 0, 0))
    dipole = 1e-7 * PI * 0.05 * 0.05  # mu0 a^2 / (4 r^2) per ampere at r = 1 m
    assert abs(far[1].value / dipole - 1.0) < 2e-3  # the ring's size, (a/r)^2 = 0.0025
    flat = induced.ring_potential_per_ampere(m(0, 0), a, None, m(1, 0))
    assert agrees(flat[1], far[1])


def test_the_betatron_keeps_its_radius_at_half_the_mean_field():
    flux = 0.02 * PI * Quantity(1.0, WEBER)  # a mean of 2 T inside a 0.1 m circle
    ratio = induced.betatron_ratio(Quantity(1.0, TESLA), flux, Quantity(0.1, METRE))
    assert agrees(ratio, Quantity(0.5))
