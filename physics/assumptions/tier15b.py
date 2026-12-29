"""Tier 15b's engine assumptions: the test particle, the Sun's shape, the planets from the record, and the
integrator's declared error (A15b.1 to A15b.4, the orbit's own); the metric inferred from the sources, the test body
in it, and the weak field's order (A15b.5 to A15b.7, the re-opening of 2026-12-25: geodesics of any metric).
"""

from physics.assumptions.tier0 import Assumption

_PKG = "physics.relativity.general"
_ORBIT = "tests/test_tier15b_assumptions.py::"
_RUN = "tests/test_tier15b_orbit.py::"
_GEO = "tests/test_tier15b_metric.py::"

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
    Assumption(
        "A15b.5",
        "The metric follows from the sources by the tree of theories",
        "One source gives its exact solution (Kerr-Newman, the spin along z); several give the weak field when "
        "|Phi|/c^2 <= 1e-2 at their surfaces, the post-Newtonian g_00 up to 0.1, and a refusal beyond (E807): "
        "3+1 numerical relativity is out of scope. A horizon is required (a^2 + q^2 <= m^2, E808).",
        [f"{_PKG}.weak_field.infer", f"{_PKG}.solutions.horizon", "simulation.mixins.spacetime_world.SpacetimeMixin._build"],
        [f"{_GEO}test_the_tree_picks_the_exact_weak_and_refused_branches",
         f"{_GEO}test_a_spin_above_the_mass_has_no_horizon_and_is_refused"],
    ),
    Assumption(
        "A15b.6",
        "A geodesic is a test body: it does not move the sources, and it stops at a source's surface",
        "The body's own field is of order m_body/M of the sources'; inside a source the exterior metric does not "
        "hold, so the run ends there and says why.",
        ["simulation.mixins.spacetime_world.SpacetimeMixin.inside"],
        [f"{_GEO}test_a_probe_stops_at_a_source_surface"],
    ),
    Assumption(
        "A15b.7",
        "The weak field is linear in Phi/c^2: model error (Phi/c^2)^2",
        "g = eta + h with h_00 = h_ii = -2 Phi/c^2 and h_0i from the mass currents; its inverse is eta - h to the "
        "same order. The perihelion needs g_00 to the second order (the PPN beta term), which the exact branch "
        "holds and the weak branch does not.",
        [f"{_PKG}.weak_field.metric", "simulation.mixins.spacetime_world.linear_inverse"],
        [f"{_GEO}test_two_balls_weak_field_is_the_sum_of_point_potentials"],
    ),
)

TIER = "15b"  # the tier that first makes these assumptions (item 111: discovered by simulation/epistemic/registry.py)
LAYER = "engine"
