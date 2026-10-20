"""Tier 17a, slice 24: a massive field with periodic ends, and the sphere-plate sum.

The trigger is written in Tier 17a's vocabulary. 17a's field is massless, with Dirichlet ends, and
its Casimir energy is -pi hbar c / (24 L) and nothing else. Three things are not computed yet: the
same field with a mass m, whose Casimir energy depends on m L; the same chain with periodic ends,
whose energy is -pi hbar c / (6 L); and Lamoreaux's sphere beside a plate, whose force the
proximity-force approximation gives as -pi^3 hbar c R / (360 d^3).

Scenario: with m L = 1e-3 the massive Casimir energy with Dirichlet ends is within 1e-4 relative of
-pi hbar c / (24 L) once its linear mass term m c^2 / 4 is set aside, and with periodic ends within
1e-4 of -pi hbar c / (6 L) once m c^2 / 2 is set aside. The sphere of radius R = 0.113 m at d = 0.6 um
has the proximity-force force, with the model error of order d / R.

The modules are imported inside each test, so each test fails on its own until its code exists.
"""

from engine.tier0_kinematics_scalar.quantity import METRE, Quantity
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier9_oscillation.units import LIGHT
from engine.tier17a_fields.units import HBAR
from engine.tier17a_fields import casimir

import math

MU_L = 1e-3  # m L, the inverse Compton wavelength times the box's length


def _mass_for(length):
    """The mass whose inverse Compton wavelength m c / hbar is MU_L / length, in kg."""
    return Quantity(MU_L / length.value * HBAR.value / LIGHT.value, KILOGRAM)


def test_a_massive_field_with_dirichlet_ends_approaches_the_17a_casimir_energy_as_m_L_goes_to_zero():
    from engine.tier17a_fields import massive

    length = Quantity(1.0, METRE)
    mass = _mass_for(length)
    energy = massive.casimir_energy(length, mass, "dirichlet")
    linear = massive.linear_mass_term(mass, "dirichlet")
    massless = casimir.continuum_casimir_energy(length)
    assert abs((energy.value - linear.value) / massless.value - 1.0) < 1e-4


def test_a_massive_field_with_periodic_ends_approaches_minus_pi_hbar_c_over_6_L_as_m_L_goes_to_zero():
    from engine.tier17a_fields import massive

    length = Quantity(1.0, METRE)
    mass = _mass_for(length)
    energy = massive.casimir_energy(length, mass, "periodic")
    linear = massive.linear_mass_term(mass, "periodic")
    periodic = -math.pi / 6.0 * HBAR.value * LIGHT.value / length.value
    assert abs((energy.value - linear.value) / periodic - 1.0) < 1e-4


def test_the_proximity_force_approximation_gives_lamoreaux_s_sphere_force_with_its_order_of_error():
    from engine.tier17a_fields import sphere_plate

    radius = Quantity(0.113, METRE)
    distance = Quantity(0.6e-6, METRE)
    force = sphere_plate.pfa_force(radius, distance)
    expected = -(math.pi**3) * HBAR.value * LIGHT.value * radius.value / (360.0 * distance.value**3)
    assert abs(force.value / expected - 1.0) < 1e-12
    assert abs(sphere_plate.model_order(radius, distance) - 0.6e-6 / 0.113) < 1e-15
