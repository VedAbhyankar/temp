"""Tier 13a.0's engine assumptions, the ones a field on a grid brings, in Tier 0's form.

Each states where it is enforced and where it is checked. The assumptions of Tiers 0 to 12
still hold where this tier's grid meets them.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier13a_continuum.diffusion"
_TESTS = "tests/test_tier13a_diffusion.py::"

ASSUMPTIONS = (
    Assumption(
        "A13a.0.1",
        "The dye is a field on a uniform grid, and its ends pass no dye",
        "The concentration c is a list of floats at places x_i = (i - (n - 1) / 2) dx, n of two "
        "or more and dx above zero. Each end's ghost place mirrors its neighbour, so no flux "
        "crosses an end, and the total sum c_i dx is conserved to rounding. No molecule is "
        "followed; the closed form is the unbounded line, so the grid's half-width must "
        "exceed six spreads at the time read.",
        [f"{_PKG}.positions", f"{_PKG}._neighbours", f"{_PKG}.mass"],
        [
            f"{_TESTS}test_both_ends_conserve_the_dye",
            f"{_TESTS}test_the_grid_profile_is_within_one_percent_of_the_closed_form",
        ],
    ),
    Assumption(
        "A13a.0.2",
        "Fick's law with a constant diffusivity gives the diffusion equation",
        "The flux is J = -D dc/dx with D constant and above zero, so dc/dt = D d2c/dx2; a point "
        "release of mass M at t = 0 has the Gaussian M exp(-x^2 / 4 D t) / sqrt(4 pi D t) for "
        "t above zero. The diffusion number r = D dt / dx^2 is the one dimensionless number of "
        "both schemes.",
        [
            f"{_PKG}.gaussian",
            f"{_PKG}.diffusion_number",
            f"{_PKG}.run",
        ],
        [
            f"{_TESTS}test_the_closed_form_solves_the_diffusion_equation",
            f"{_TESTS}test_the_grid_profile_is_within_one_percent_of_the_closed_form",
        ],
    ),
    Assumption(
        "A13a.0.3",
        "The explicit scheme is stable only for r at most one half",
        "The explicit (FTCS) step is taken only for 0 < r <= 1/2, that is dt <= dx^2 / (2 D); "
        "above it the amplification factor 1 - 4 r sin^2(k dx / 2) leaves [-1, 1] and the "
        "highest mode grows without bound, so the step is refused.",
        [f"{_PKG}.explicit_step", f"{_PKG}.largest_stable_time_step"],
        [f"{_TESTS}test_the_explicit_scheme_refuses_a_step_past_the_stability_bound"],
    ),
    Assumption(
        "A13a.0.4",
        "Crank-Nicolson is stable for every diffusion number",
        "The implicit half (I - r/2 L) is diagonally dominant for every r > 0: its pivots stay "
        "positive in Thomas's algorithm, and the amplification factor (1 - 2 r s)/(1 + 2 r s) "
        "has modulus at most one, so the step is taken at any r above zero and the run stays "
        "bounded for any data. Bounded is not positive: above r = 1 the scheme has no maximum "
        "principle, and a spike's centre goes negative.",
        [f"{_PKG}.crank_nicolson_step", f"{_PKG}._solve_tridiagonal"],
        [f"{_TESTS}test_crank_nicolson_stays_bounded_far_past_the_explicit_bound"],
    ),
    Assumption(
        "A13a.0.5",
        "The truncation error is second order in dx at a fixed diffusion number",
        "The explicit scheme's error is O(dt) + O(dx^2) and Crank-Nicolson's O(dt^2) + O(dx^2); "
        "at a fixed r, dt is tied to dx^2, so both are second order in dx. The error is "
        "measured as the largest difference from the closed form in units of the peak, and "
        "its order is log2 of the ratio at dx and dx / 2. Measured: 2.00 for each scheme at "
        "T = 100 s, and 9e-5 (explicit) and 6e-5 (Crank-Nicolson) of the peak at T = 1000 s.",
        [f"{_PKG}.peak_relative_error", f"{_PKG}.observed_order"],
        [
            f"{_TESTS}test_halving_dx_cuts_the_truncation_error_by_four",
            f"{_TESTS}test_the_grid_profile_is_within_one_percent_of_the_closed_form",
        ],
    ),
)
