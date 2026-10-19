"""The assumptions of Tier 14d's photon gas. Their ids run from A14d.1; A19.3 is held here since owner ruling note 125 moved it with its id. Each states where it is enforced
and where it is checked, in Tier 0's form."""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier14d_statistics"
_T = "tests/test_tier14d_statistics.py::test_"
_F = "tests/test_tier14d_fermions.py::test_"
_C = "tests/test_tier14d_condensation.py::test_"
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
        "The trap's level sum is expanded to second order: N_ex = zeta(3) t^3 + (3/2) zeta(2) t^2, t = kT / hbar omega_bar",
        "The sum over the trap's levels, with degeneracies (n+1)(n+2)/2, is expanded for large t = kT / (hbar omega_bar). "
        "The first omitted term is relatively 3 zeta(2) / (2 zeta(3)) times hbar omega / kT, the two zetas from their "
        "enclosures (zeta.py). The expansion breaks down where that term reaches the leading one, so the check refuses "
        "hbar omega / kT_c at or above 2 zeta(3) / (3 zeta(2)) = 0.4872, a bound derived here from the two enclosures. The leading "
        "order's model error is the first correction, Delta T_c / T_c = -zeta(2) / (2 zeta(3)^(2/3)) N^(-1/3) "
        "(Grossmann and Holthaus 1995; Dalfovo et al. 1999, Rev. Mod. Phys. 71, 463, eq. 21, to read); the next order is "
        "of order N^(-2/3) ln N, estimated, and its coefficient is to read.",
        [
            f"{_PKG}.condensation.critical_temperature_trap",
            f"{_PKG}.condensation.trap_model_error",
            f"{_PKG}.condensation.trap_breakdown_bound",
        ],
        [
            f"{_C}the_trap_refuses_too_few_atoms_for_the_continuum_limit",
            f"{_C}the_trap_accepts_eleven_atoms_at_the_edge_of_the_expansion",
            f"{_C}the_trap_model_error_is_the_finite_size_shift_zeta_two_over_two_zeta_three_two_thirds_times_n_to_the_minus_a_third",
            f"{_C}the_discrete_trap_critical_temperature_lies_within_the_model_error_of_the_leading_order",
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
