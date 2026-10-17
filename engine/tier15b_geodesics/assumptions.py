"""Tier 15b's engine assumptions: the test particle, the Sun's shape, the planets from the record, and the
integrator's declared error. Tiers 0 to 15a's still hold; these four are the orbit's own.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier15b_geodesics"
_ORBIT = "tests/test_tier15b_assumptions.py::"
_RUN = "tests/test_tier15b_orbit.py::"

ASSUMPTIONS = (
    Assumption(
        "A15b.1",
        "The test particle: Mercury's mass is neglected against the Sun's",
        "The orbiting body moves in the Schwarzschild field of the Sun alone, its own GM below 10^-6 "
        "of the Sun's; the orbit is equatorial and timelike, with the conserved E and L per unit mass.",
        [
            f"{_PKG}.orbit.check_test_particle",
            f"{_PKG}.orbit.coefficients",
            f"{_PKG}.orbit.perihelion_state",
        ],
        [
            f"{_ORBIT}test_a_body_of_a_tenth_of_a_millionth_of_the_suns_gm_is_a_test_particle",
            f"{_ORBIT}test_a_body_as_heavy_as_a_hundredth_part_of_the_sun_is_refused",
        ],
    ),
    Assumption(
        "A15b.2",
        "The Sun is spherical and static: its J2 is neglected, its effect bounded",
        "The central field is Schwarzschild's, of the Sun's GM alone, with no quadrupole. Its effect on "
        "the perihelion is bounded by 0.03 arcseconds a century from Clemence's record.",
        [f"{_PKG}.perihelion.sun_quadrupole_bound"],
        [f"{_ORBIT}test_the_suns_quadrupole_is_bounded_by_clemences_record"],
    ),
    Assumption(
        "A15b.3",
        "The planets' perturbations are taken from the record and are not computed here",
        "The advance the planets cause is Clemence's 531.54 ± 0.69 arcseconds a century (Table 2, as "
        "Berche and Medina print it); the geodesic orbit is not perturbed by them.",
        [f"{_PKG}.perihelion.advance_per_century_arcseconds"],
        [f"{_ORBIT}test_the_planets_are_the_record_and_the_residual_is_clemences"],
    ),
    Assumption(
        "A15b.4",
        "The integrator's error is declared: RK4's step-doubling estimate, labelled as such",
        "The run's advance is Runge–Kutta of order 4 in φ; its error is the step-doubling estimate "
        "(Δ(h/2) − Δ(h))/15, labelled an estimate. The first integral's residual is the energy check.",
        [f"{_PKG}.perihelion.step_doubling", f"{_PKG}.perihelion.run"],
        [
            f"{_RUN}test_one_orbit_shift_agrees_with_the_closed_form_within_the_declared_error",
            f"{_RUN}test_the_first_integral_holds_to_rounding_over_the_revolution",
        ],
    ),
)

TIER = "15b"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
