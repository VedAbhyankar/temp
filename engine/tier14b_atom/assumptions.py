"""Tier 14b's engine assumptions, the ones the atom brings, in Tier 0's form.

A14b.1 is the non-relativistic electron, A14b.2 the point, infinitely heavy proton of the radial
solve (the reduced mass applied after it), A14b.3 the absence of spin and fine structure (Tier
16), A14b.4 the truncation of the bound state at the outer boundary. Each is enforced on the line
of its check, which cites its id.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier14b_atom"
_ATOM = "tests/test_tier14b_atom.py::"
_BALMER = "tests/test_tier14b_balmer.py::"
_ASSUMPTIONS = "tests/test_tier14b_assumptions.py::"

ASSUMPTIONS = (
    Assumption(
        "A14b.1",
        "The electron is non-relativistic",
        "The radial equation is Schrodinger's: the kinetic energy is p^2 / 2m, the electron's speed "
        "v / c = alpha / n stays below 1 per cent. The relativistic correction to a level is of "
        "order (v / c)^2 of it (5 alpha^2 / 16 of the n = 2, j = 1/2 level, 0.456 cm^-1), far "
        "above the run's numerical error; it is part of the fine structure that A14b.3 bounds.",
        [
            f"{_PKG}.radial.require_non_relativistic",
        ],
        [
            f"{_ASSUMPTIONS}test_a_level_faster_than_one_per_cent_of_light_is_refused",
            f"{_ATOM}test_level_one_is_minus_half_a_hartree",
        ],
    ),
    Assumption(
        "A14b.2",
        "The proton is a point at the origin, infinitely heavy in the radial solve",
        "The radial equation holds the nucleus at the origin with no size and no recoil. The "
        "finite mass enters after the solve, as the reduced mass mu / m_e = 1 / (1 + m_e / m_p) "
        "scaling every level and every wavenumber.",
        [
            f"{_PKG}.balmer.vacuum_wavenumber",
        ],
        [
            f"{_ASSUMPTIONS}test_the_reduced_mass_scales_the_rydberg_and_is_needed_to_meet_nist",
            f"{_BALMER}test_the_balmer_lines_match_nist_within_the_fine_structure",
        ],
    ),
    Assumption(
        "A14b.3",
        "No spin and no fine structure: the Schrodinger levels are the whole of the lines",
        "The levels carry no spin-orbit or relativistic splitting, which is of order alpha^2 "
        "times the level; the Balmer residuals against NIST are read as that splitting, and "
        "must lie within the bound the fine structure allows. Spin and the Dirac levels belong "
        "to Tier 16.",
        [
            f"{_PKG}.balmer.within_fine_structure",
        ],
        [
            f"{_BALMER}test_the_balmer_lines_match_nist_within_the_fine_structure",
        ],
    ),
    Assumption(
        "A14b.4",
        "The bound state is truncated at the outer boundary, whose tail is negligible",
        "The grid stops at r_max = max(60, 10 n^2) bohr, and the bound state is taken to vanish "
        "there. The probability density beyond falls as exp(-2 kappa r), kappa = sqrt(-2 eps); "
        "its value at r_max, exp(-2 kappa r_max), is refused above 1e-9.",
        [
            f"{_PKG}.radial.check_boundary",
        ],
        [
            f"{_ASSUMPTIONS}test_a_boundary_too_near_for_its_level_is_refused",
            f"{_ATOM}test_the_ground_state_keeps_a_finite_radius",
        ],
    ),
)

TIER = "14b"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
