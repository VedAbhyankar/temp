"""The assumptions of Tier 14d's photon gas. Their ids run from A14d.1. Each states where it is enforced
and where it is checked, in Tier 0's form."""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier14d_statistics"
_T = "tests/test_tier14d_statistics.py::test_"
_F = "tests/test_tier14d_fermions.py::test_"
_C = "tests/test_tier14d_condensation.py::test_"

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
        "A14d.3",
        "A fixed number of ideal atoms: at chemical potential at or below zero the excited states hold at most zeta(3/2) "
        "per cell of lambda^3, and the rest condense",
        "N atoms are conserved, non-interacting, in a box or an isotropic harmonic trap. g_{3/2}(z) = n lambda^3 has a "
        "root with z at most 1 only while n lambda^3 is at most zeta(3/2); above that density the atoms beyond the "
        "excited states' capacity form the condensate in the ground state. The check refuses such a density in "
        "chemical_potential_for_density, and the fractions give no condensate at or above T_c, on their lines.",
        [
            f"{_PKG}.condensation.chemical_potential_for_density",
            f"{_PKG}.condensation.condensate_fraction_box",
            f"{_PKG}.condensation.condensate_fraction_trap",
        ],
        [
            f"{_C}above_zeta_three_halves_no_chemical_potential_at_or_below_zero_holds_the_atoms",
            f"{_C}the_box_condensate_is_one_minus_t_over_tc_to_the_three_halves_below_tc_and_none_above",
            f"{_C}the_trap_condensate_is_one_minus_t_over_tc_cubed_below_tc_and_none_above",
        ],
    ),
    Assumption(
        "A14d.4",
        "The trap's sums are integrals: the level spacing is small against kT_c",
        "The sums over the trap's levels are replaced by integrals over the density of states E^2 / (2 (hbar omega)^3). "
        "The first omitted term is of relative size of order hbar omega / kT_c, and the check refuses a trap whose "
        "hbar omega / kT_c is at or above the stated tolerance 0.1 (a choice, the coefficient of the omitted term to be read "
        "from Grossmann and Holthaus 1995 and Ketterle and van Druten 1996).",
        [f"{_PKG}.condensation.critical_temperature_trap"],
        [
            f"{_C}the_trap_refuses_too_few_atoms_for_the_continuum_limit",
            f"{_C}the_trap_critical_temperature_is_hbar_omega_times_n_over_zeta_three_to_the_third_power",
        ],
    ),
)

TIER = "14d"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
