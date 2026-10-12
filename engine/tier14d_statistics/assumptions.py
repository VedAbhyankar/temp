"""The assumptions of Tier 14d's photon gas. Their ids run from A14d.1. Each states where it is enforced
and where it is checked, in Tier 0's form."""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier14d_statistics"
_T = "tests/test_tier14d_statistics.py::test_"

ASSUMPTIONS = (
    Assumption(
        "A14d.1",
        "An ideal photon gas in equilibrium, with no chemical potential",
        "Photons in a cavity at temperature T are non-interacting bosons whose number is not conserved, so the "
        "chemical potential is zero, and each mode of frequency nu holds the Bose-Einstein mean "
        "1/(e^(h nu / kT) - 1). The check refuses any nonzero chemical potential, on its line.",
        [f"{_PKG}.photons.bose_einstein_occupation"],
        [
            f"{_T}a_nonzero_chemical_potential_is_refused_by_a14d_1",
            f"{_T}bose_einstein_occupation_at_low_frequency_is_the_classical_kt_over_h_nu_less_one_half",
        ],
    ),
)
