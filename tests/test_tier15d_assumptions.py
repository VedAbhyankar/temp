"""Tier 15d's engine checks: A15d.1's refusals, and the range against finite differences."""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, Quantity
from engine.tier5_gravitation.units import SIGMAS
from engine.tier15d_waves.hulse_taylor import ECCENTRICITY, MASS_COMPANION, MASS_PULSAR, PERIOD
from engine.tier15d_waves.inspiral import enhancement, period_derivative


def test_an_unbound_eccentricity_is_refused():
    """A15d.1: a bound orbit has 0 <= e < 1; e = 1 and beyond have no average over a period."""
    with pytest.raises(ValueError):
        enhancement(1.0)
    with pytest.raises(ValueError):
        period_derivative(MASS_PULSAR, MASS_COMPANION, PERIOD, Quantity(1.2, DIMENSIONLESS))


def test_a_compact_orbit_outside_the_weak_field_is_refused():
    """A15d.1: at a period of a millisecond, G M / (a c²) is above 0.1; the weak field fails."""
    with pytest.raises(ValueError):
        period_derivative(MASS_PULSAR, MASS_COMPANION, Quantity(1e-3, SECOND), ECCENTRICITY)


def test_the_range_is_the_quadrature_of_the_input_partials():
    """The propagated sigma equals the quadrature of each input's central difference times its
    standard uncertainty, within 0.1%: the first-order propagation (A0.40). The Sun's G M enters
    at a relative 7.5e-11 and is left out of the differences."""
    sigma = period_derivative(MASS_PULSAR, MASS_COMPANION, PERIOD, ECCENTRICITY).radius / SIGMAS

    def rate(mass_p=1.438, mass_c=1.390, period=PERIOD.value, e=ECCENTRICITY.value):
        return period_derivative(
            Quantity(mass_p, DIMENSIONLESS),
            Quantity(mass_c, DIMENSIONLESS),
            Quantity(period, SECOND),
            Quantity(e, DIMENSIONLESS),
        ).value

    steps = {
        "mass_p": MASS_PULSAR.radius / SIGMAS,
        "mass_c": MASS_COMPANION.radius / SIGMAS,
        "period": PERIOD.radius / SIGMAS,
        "e": ECCENTRICITY.radius / SIGMAS,
    }
    slopes = {
        "mass_p": (rate(mass_p=1.438 + steps["mass_p"]) - rate(mass_p=1.438 - steps["mass_p"])),
        "mass_c": (rate(mass_c=1.390 + steps["mass_c"]) - rate(mass_c=1.390 - steps["mass_c"])),
        "period": (
            rate(period=PERIOD.value + steps["period"])
            - rate(period=PERIOD.value - steps["period"])
        ),
        "e": rate(e=ECCENTRICITY.value + steps["e"]) - rate(e=ECCENTRICITY.value - steps["e"]),
    }
    rebuilt = math.sqrt(sum((slopes[name] / 2.0) ** 2 for name in slopes))
    assert abs(rebuilt - sigma) <= 1e-3 * sigma
