"""The assumptions of Tier 19's stars. Their ids run from A19.1. Each states where it is enforced and where it is
checked, in Tier 0's form."""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier19_stars"
_T = "tests/test_tier19_assumptions.py::test_"

ASSUMPTIONS = (
    Assumption(
        "A19.1",
        "A self-gravitating ideal gas in hydrostatic equilibrium, polytropic, radiation pressure bounded at the centre",
        "A star is a ball of ideal gas, P = rho k T / (mu m_u), in hydrostatic equilibrium, dP/dr = -rho G M(r)/r^2, "
        "with the polytropic pressure P = K rho^(1 + 1/n) for an index n in [0, 3] (the uniform ball at 0, Eddington's "
        "standard model at 3). Radiation pressure is left out of the structure: the check bounds it at the centre, "
        "where a T^4 / 3 must be below 1e-2 of the gas pressure. The check refuses an index outside [0, 3] and a "
        "radiation share above the bound, on its line.",
        [f"{_PKG}.structure.ball", f"{_PKG}.structure.uniform_ball"],
        [
            f"{_T}an_index_above_3_is_refused_by_a19_1",
            f"{_T}a_radiation_share_above_the_bound_is_refused_by_a19_1",
            f"{_T}a19_1_admits_the_standard_model_and_the_polytropes",
        ],
    ),
)
