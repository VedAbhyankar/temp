"""The assumptions of Tier 19's stars. Their ids run from A19.1. Each states where it is enforced and where it is
checked, in Tier 0's form."""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier19_stars"
_T = "tests/test_tier19_assumptions.py::test_"
_E = "tests/test_tier19_eddington.py::test_"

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
    Assumption(
        "A19.2",
        "Electron scattering is the only opacity: kappa = 0.2 (1 + X) cm^2/g, fully ionised",
        "The gas is fully ionised, so its opacity is taken as Thomson scattering by free electrons alone, "
        "kappa = 0.02 (1 + X) m^2/kg (0.2 (1 + X) cm^2/g), with X the hydrogen mass fraction. This is the smallest "
        "opacity a fully ionised gas has: free-free and bound-free absorption (which exceed it in the Sun's core) add "
        "to kappa and lower the limit, so L_Edd with electron scattering alone is an upper bound on a stellar "
        "luminosity. The check refuses a hydrogen fraction outside [0, 1], on its line.",
        [f"{_PKG}.eddington.electron_scattering_opacity", f"{_PKG}.eddington.eddington_luminosity"],
        [
            f"{_E}the_opacity_of_pure_helium_is_0_2_cm2_per_g_or_0_02_m2_per_kg",
            f"{_E}a19_2_refuses_a_hydrogen_fraction_outside_zero_one",
        ],
    ),
)

TIER = 19  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
