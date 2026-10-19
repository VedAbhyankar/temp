"""The assumptions of Tier 14d's photon gas. Their ids run from A14d.1; A19.3 is held here since owner ruling note 125 moved it with its id. Each states where it is enforced
and where it is checked, in Tier 0's form."""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier14d_statistics"
_T = "tests/test_tier14d_statistics.py::test_"
_F = "tests/test_tier14d_fermions.py::test_"
_S = "tests/test_tier19_saha.py::test_"  # A19.3, moved from Tier 19 (note 125)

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
    Assumption(
        "A14d.2",
        "Zero-temperature degenerate electrons; the ions supply the mass",
        "A white dwarf's electrons fill the states below the Fermi momentum, at a temperature far below their "
        "Fermi energy (kT below 1e-2 of it), and the ions carry the mass: rho = mu_e m_u n with mu_e the nucleons "
        "per electron. The check refuses a temperature not small against the Fermi energy, on its line.",
        [f"{_PKG}.fermions.degeneracy_pressure_nonrelativistic", f"{_PKG}.fermions._check_degenerate"],
        [
            f"{_F}the_nonrelativistic_pressure_is_two_fifths_of_n_times_the_fermi_energy",
            f"{_F}a14d_2_refuses_a_temperature_that_is_not_small_against_the_fermi_energy",
        ],
    ),
    Assumption(
        "A19.3",
        "Hydrogen's levels are cut at n = 10 in the partition function, and the cut is refused above 2e-3 effect",
        "Saha's equation (S) takes the neutral hydrogen atom's partition function U_0 = sum over n of 2 n^2 "
        "exp(-E_n / kT), with E_n = chi (1 - 1/n^2). The sum diverges with no lowering of the continuum, so it is cut "
        "at n = 10 (HYDROGEN_LEVEL_CUT), standing for the dissolution of the highest levels by the ions' fields. The "
        "check doubles the cut and refuses a temperature where the change in U_0 exceeds 2e-3: the cut is then not a "
        "negligible truncation, and the check states the bound on its line.",
        [f"{_PKG}.saha.hydrogen_partition_function", f"{_PKG}.saha.saha_factor"],
        [
            f"{_S}the_partition_cut_is_at_ten_and_its_effect_is_bounded_by_a19_3",
            f"{_S}a19_3_refuses_a_temperature_where_the_cut_is_not_negligible",
        ],
    ),
)

TIER = "14d"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
