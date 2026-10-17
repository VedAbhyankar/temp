"""Tier 15b's orbit against the closed form, one revolution, in Tier 15b's vocabulary (A15b.1, A15b.4).

The Schwarzschild orbit with a = 0.387 au and e = 0.2056 around the Sun (IAU 2015 GM) advances its
perihelion by 6πGM/(c^2 a(1-e^2)) per revolution to the first order, 0.1035423″ (Einstein 1915).
The run's shift must agree with it within the run's declared error: the step-doubling estimate of
the RK4 error (A15b.4), plus the Newtonian twin's numerical zero, which is the integrator's own
floor on a shift that should be 0.
"""

from engine.tier15b_geodesics import perihelion as P
from engine.tier5_gravitation.units import SUN_GM

AU = 149597870700.0  # metres, exact (IAU 2012 B2)
GM = float(SUN_GM.value)
A, E = 0.387 * AU, 0.2056


def test_one_orbit_shift_agrees_with_the_closed_form_within_the_declared_error():
    """The 4000-step run's shift per orbit against 6πGM/(c^2 a(1-e^2)), within the RK4 estimate
    and the twin's floor (A15b.4): both in arcseconds per revolution."""
    closed = P.closed_form_per_orbit(GM, A, E) * P.ARCSECONDS_PER_RADIAN
    fine, _ = P.run(GM, A, E, 1, 4000)
    coarse, _ = P.run(GM, A, E, 1, 2000)
    twin, _ = P.run(GM, A, E, 1, 4000, relativistic=False)
    shift = P.advance_per_orbit(fine) * P.ARCSECONDS_PER_RADIAN
    shift_coarse = P.advance_per_orbit(coarse) * P.ARCSECONDS_PER_RADIAN
    floor = P.advance_per_orbit(twin) * P.ARCSECONDS_PER_RADIAN
    estimate = (shift - shift_coarse) / (2 ** P.RK4_ORDER - 1)  # Richardson, an estimate (A15b.4)
    assert abs(closed - 0.1035423) < 1e-6  # the closed form's value, 0.1035423″
    assert abs(shift - closed) <= abs(estimate) + abs(floor)
    assert abs(shift / closed - 1.0) < 1e-5


def test_the_first_integral_holds_to_rounding_over_the_revolution():
    """The energy check (A15b.4): the first integral's residual, relative, stays at rounding."""
    _, residual = P.run(GM, A, E, 1, 4000)
    assert residual < 1e-12
