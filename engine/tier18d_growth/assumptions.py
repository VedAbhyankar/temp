"""Every assumption Tier 18d's engine adds (the linear growth of structure and the Jeans length), with where it is enforced
and checked. A18.7 to A18.10 are Tier 18d's own. A18.1 (18a) and A18.4 (18c) are used as they are stated there.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_GROWTH = "engine.tier18d_growth.growth"
_JEANS = "engine.tier18d_growth.jeans"
_TESTS = "tests/test_tier18d_growth.py::"

ASSUMPTIONS = (
    Assumption(
        "A18.7",
        "The overdensity is linear, sub-horizon and Newtonian, and starts in matter domination as the growing mode",
        "A small fractional overdensity delta of matter grows by delta'' + 2 H delta' = 4 pi G rho_m delta (Jeans 1902; "
        "Lifshitz 1946) on scales well inside the horizon, where pressure and general relativity's corrections are "
        "negligible; delta << 1 keeps the equation linear. Radiation is in the expansion H(z) only: its own perturbations "
        "are not followed. The start is the growing mode delta = delta' = a_start, exact in Einstein-de Sitter and "
        "correct in LambdaCDM up to the radiation-era correction (A18.10's start sensitivity). The check refuses a start that "
        "is not in matter domination, a_start Omega_m <= Omega_r, on its line.",
        [f"{_GROWTH}._check_start", f"{_GROWTH}.growth_factor_with_error", f"{_GROWTH}.growth_rate_with_error"],
        [
            f"{_TESTS}test_an_einstein_de_sitter_overdensity_grows_exactly_as_the_scale_factor",
            f"{_TESTS}test_the_growth_factor_is_normalised_to_one_today",
            f"{_TESTS}test_the_growth_equation_uses_the_expansion_of_tier_eighteen_a",
        ],
    ),
    Assumption(
        "A18.8",
        "The growth rate is approximated by f = Omega_m(a)^0.55 (Linder 2005), carried with its residual as its model error",
        "The growth rate f = d ln D / d ln a is close to Omega_m(a)^gamma with gamma = 0.55 in LambdaCDM (Linder 2005, "
        "PRD 72, 043529, to read). The approximation is a model: its residual against the integrated growth is the "
        "model error, carried beside the rate and not dropped (docs/guides/data.md). The check refuses a matter share outside "
        "(0, 1], where the power is not defined, and a growth factor that is not monotone over the Planck box.",
        [f"{_GROWTH}.linder_rate", f"{_GROWTH}.growth_rate_model_error", f"{_GROWTH}.growth_factor_range"],
        [
            f"{_TESTS}test_the_linder_approximation_is_a_model_with_a_carried_residual",
            f"{_TESTS}test_the_growth_rate_today_is_below_omega_m_to_the_five_fifths",
            f"{_TESTS}test_the_planck_box_ranges_contain_the_centre_values",
        ],
    ),
    Assumption(
        "A18.9",
        "The baryons are a continuum fluid where the Jeans length exceeds the particle spacing, with the sound speeds of "
        "the photon-baryon fluid before decoupling and the adiabatic gas after it",
        "A fluid of sound speed c_s and density rho has the Jeans length c_s sqrt(pi / (G rho)) (Jeans 1902). Before "
        "recombination the baryons are loaded on the photons, c_s = c / sqrt(3 (1 + R)) (Peebles 1980, to read), and "
        "after decoupling they cool adiabatically, c_s^2 = (5/3) k T_b / (mu m_p), with mu from 18c's x_e. Decoupling is at "
        "Planck's measured z_* = 1089.92 (Table 2). Saha's tau = 1 redshift is set aside, since 18c shows it to break down. The continuum "
        "is a sum-to-integral passage from particles to a density (discrete_to_continuous.md, section 1): the check refuses "
        "a Jeans length not above the particle spacing n^(-1/3), and a baryon temperature asked above the decoupling "
        "redshift, on their lines.",
        [f"{_JEANS}.check_continuum", f"{_JEANS}.baryon_temperature", f"{_JEANS}.jeans_length"],
        [
            f"{_TESTS}test_a_fluid_is_refused_where_its_jeans_length_is_below_the_particle_spacing",
            f"{_TESTS}test_the_sound_speed_before_recombination_is_c_over_root_three_times_the_baryon_load",
            f"{_TESTS}test_the_sound_speed_after_recombination_is_the_adiabatic_gas_of_the_baryons",
            f"{_TESTS}test_the_jeans_length_is_the_sound_speed_times_the_free_fall_time_over_pi_root_two",
        ],
    ),
    Assumption(
        "A18.10",
        "The integrator's error is declared: RK4 of order 4, its step-doubling estimate refused above 1e-6 relative",
        "The growth equation is integrated in x = ln a with Tier 10's classical Runge-Kutta of order 4 (A10.7 and its "
        "order). Its error is the step-doubling estimate |fine - coarse| / (2^4 - 1) on the same range, and is carried "
        "with the value; a growth factor whose error exceeds 1e-6 relative is refused on its line. The start's own error "
        "is not in that estimate: initial_condition_sensitivity carries it beside the value as a labelled estimate.",
        [f"{_GROWTH}.growth_factor_with_error", f"{_GROWTH}.solve_error_against_exact", f"{_GROWTH}.initial_condition_sensitivity"],
        [
            f"{_TESTS}test_the_rk4_error_falls_as_the_fourth_power_of_the_step",
            f"{_TESTS}test_the_growth_rate_in_einstein_de_sitter_is_one",
        ],
    ),
)

TIER = "18d"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
