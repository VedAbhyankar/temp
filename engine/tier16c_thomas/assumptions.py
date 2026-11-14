"""Tier 16c's engine assumptions, the ones the Wigner rotation, Thomas's precession and the spin-orbit term bring, in
Tier 0's form.

A16c.1 is the composition of boosts: the product of two Lorentz matrices is a boost times a rotation of space, the
rotation an SO(3) element, the angle of the perpendicular pair in [0, pi/2). Each matrix is checked to keep the
metric (or to be orthogonal, for a rotation) to LORENTZ_TOLERANCE, and every boost's speed is below c (A13.4).
A16c.2 is the Thomas half: the spin-orbit factor is (g_s - 1)/2 with Thomas precession, g_s/2 without; g_s must
exceed 1. A16c.3 is the leading order's model error: the spin-orbit doublet at order alpha^4 mu c^2 carries alpha^2 of
itself as its model error, and a residual beyond it is refused. Each is enforced on the line of its check, which cites
its id.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier16c_thomas"
_TESTS = "tests/test_tier16c_"

SPEED_OF_LIGHT_M_PER_S = 299792458.0  # m/s, exact (SI 2019)
LORENTZ_TOLERANCE = 1e-9  # the tolerance of A16c.1's checks on the metric and on orthogonality, binary64 estimates
ELECTRON_G_S = 2.0  # the Dirac moment's ratio; the anomaly is 16b's, added as measured (A16b.3)

ASSUMPTIONS = (
    Assumption(
        "A16c.1",
        "Two boosts compose to a boost times a rotation of space, the Wigner rotation",
        "A product of Lorentz matrices with L^0_0 > 0 factors uniquely as a pure boost times a rotation of space, and "
        "the rotation's angle for two perpendicular boosts is 2 arctan(g1 b1 g2 b2 / ((g1 + 1)(g2 + 1))), in [0, pi/2). "
        "Each matrix keeps the metric, and each rotation is orthogonal with det +1, to LORENTZ_TOLERANCE; a boost's speed "
        "is below c (A13.4). A pair that is not perpendicular is refused by the closed form.",
        [
            f"{_PKG}.groups.Lorentz.__init__",
            f"{_PKG}.groups.SO3.__init__",
            f"{_PKG}.wigner.polar_decomposition",
            f"{_PKG}.wigner.wigner_angle_perpendicular",
        ],
        [
            f"{_TESTS}assumptions.py::test_a_matrix_that_does_not_keep_the_metric_is_refused",
            f"{_TESTS}wigner.py::test_the_closed_form_matches_the_matrix_product_for_perpendicular_boosts",
            f"{_TESTS}wigner.py::test_the_angle_of_perpendicular_boosts_lies_in_zero_to_half_pi",
        ],
    ),
    Assumption(
        "A16c.2",
        "The Thomas half: the spin-orbit factor is (g_s - 1)/2 with Thomas precession, g_s/2 without",
        "The spin-orbit term of the Pauli reduction carries the moment's g_s/2 from the field of the motion and the "
        "Thomas precession's -1/2, so the factor is 1/2 at g_s = 2 with Thomas, and 1 without (the factor 2 of a plain "
        "sum of boosts and spins). The anomaly enters as 16b takes it (A16b.3). A g_s not above 1 is refused.",
        [
            f"{_PKG}.spin_orbit.spin_orbit_factor",
        ],
        [
            f"{_TESTS}assumptions.py::test_a_moment_not_above_one_is_refused",
            f"{_TESTS}trigger.py::test_the_plain_sum_of_boosts_and_spins_doubles_the_measured_doublet",
            f"{_TESTS}spin_orbit.py::test_the_thomas_half_gives_alpha_four_mu_c_squared_over_thirty_two",
        ],
    ),
    Assumption(
        "A16c.3",
        "Each truncated doublet carries its first omitted term, computed, as its model error",
        "The doublet at order alpha^4 mu c^2 omits first the anomaly's 2 a_e of itself (16b's part, 8.46e-4 cm^-1); with "
        "the anomaly it omits first Dirac's next order, the exact splitting less the leading term (1.215e-5 cm^-1, binary64, "
        "labelled), which alpha^2 of the leading term bounds. Each is carried beside NIST's sigma in quadrature (docs/guides/data.md). "
        "The expansion is refused where an omitted term is not below the term before it, on the line of check_expansion.",
        [
            f"{_PKG}.spin_orbit.check_expansion",
            f"{_PKG}.spin_orbit.model_error",
        ],
        [
            f"{_TESTS}assumptions.py::test_an_expansion_whose_omitted_term_is_not_below_the_term_before_it_is_refused",
            f"{_TESTS}assumptions.py::test_each_truncation_carries_its_first_omitted_term_and_agrees_while_the_plain_sum_disagrees",
            f"{_TESTS}spin_orbit.py::test_the_next_order_is_within_alpha_squared_of_the_leading_term",
        ],
    ),
)

TIER = "16c"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
