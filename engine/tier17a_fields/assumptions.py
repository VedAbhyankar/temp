"""Every assumption Tier 17a's engine adds, with where it is enforced and checked.

The assumptions of Tiers 0 to 9 still hold.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier17a_fields"
_TESTS = "tests/test_tier17a_fields.py::"
_MASSIVE = "tests/test_tier17a_massive.py::"
_TRIGGER = "tests/test_tier17a_massive_and_plates.py::"
_BESSEL = "tests/test_tier17a_bessel.py::"

ASSUMPTIONS = (
    Assumption(
        "A17a.1",
        "a free scalar field on a 1+1 lattice",
        "The field is free, with no self-interaction, so each of its modes is an independent harmonic "
        "oscillator. Its ends are Dirichlet, u = 0 at the sites 0 and N + 1, and the lattice has N sites at "
        "spacing a, which cuts the wavenumbers off above pi / a. The modes are Tier 9's fixed-end chain (A9.16) "
        "with sqrt(k/m) = c / a. The box's length is L = (N + 1) a. A lattice has at least one site and a "
        "spacing above zero. The closed forms of this assumption are massless; a mass is admitted by A17a.2 and "
        "periodic ends by A17a.3, each a logged relaxation of this one, and at m = 0 they reduce to these forms.",
        [
            f"{_PKG}.casimir._check",
            f"{_PKG}.casimir.continuum_casimir_energy",
        ],
        [
            f"{_TESTS}test_a_lattice_with_no_sites_or_no_spacing_is_refused_by_assumption_a17a_1",
            f"{_TESTS}test_a_classical_chain_has_zero_ground_energy_but_its_quantized_modes_do_not",
            f"{_TESTS}test_the_lattice_modes_are_the_tier_9_chains_fixed_end_modes",
        ],
    ),
    Assumption(
        "A17a.2",
        "a field of non-negative mass m, with its Poisson sums over K_1",
        "The field's mass m is at least zero, so that Omega = m c^2 / hbar and mu = m c / hbar are real. The "
        "continuum Casimir energies are the Poisson sums over K_1 at the arguments 2 p mu L (Dirichlet) and "
        "p mu L (periodic), which converge for mu L above zero; K_1 is evaluated above zero only, by its integral "
        "representation with a step of 0.1, shrunk as sqrt(28 / x) above x = 28, whose error is estimated "
        "below 1e-30 relative (bessel.py). At m = 0 the energy is "
        "the closed form of massless_casimir_energy. The linear term m c^2 / 4 (Dirichlet) or m c^2 / 2 (periodic) "
        "is L-independent and does not enter the force.",
        [
            f"{_PKG}.massive._check_mass",
            f"{_PKG}.bessel.k1",
            f"{_PKG}.massive.casimir_energy",
        ],
        [
            f"{_TRIGGER}test_a_massive_field_with_dirichlet_ends_approaches_the_17a_casimir_energy_as_m_L_goes_to_zero",
            f"{_MASSIVE}test_a_negative_mass_is_refused_by_assumption_a17a_2",
            f"{_MASSIVE}test_the_dirichlet_casimir_energy_falls_as_exp_minus_2_m_L_at_large_m_L",
            f"{_BESSEL}test_k1_at_zero_or_below_is_refused_by_assumption_a17a_2",
        ],
    ),
    Assumption(
        "A17a.3",
        "Dirichlet or periodic ends, with at least one site (two when periodic)",
        "The ends are Dirichlet (u = 0 at the sites 0 and N + 1, so L = (N + 1) a) or periodic (the chain of N "
        "sites closed on itself, so L = N a, with the zero mode at omega = Omega). A periodic chain has at least "
        "two sites, and any other name for the ends is refused. Its modes are k_n a / 2 = n pi / (2 M) with "
        "M = N + 1 (Dirichlet) and n pi / N (periodic), with the lattice's dispersion omega^2 = Omega^2 + "
        "(2c/a)^2 sin^2(k a / 2).",
        [
            f"{_PKG}.massive._check_ends",
            f"{_PKG}.massive._check_name",
            f"{_PKG}.massive.lattice_length",
        ],
        [
            f"{_MASSIVE}test_a_periodic_chain_with_one_site_or_an_unknown_end_is_refused_by_assumption_a17a_3",
            f"{_TRIGGER}test_a_massive_field_with_periodic_ends_approaches_minus_pi_hbar_c_over_6_L_as_m_L_goes_to_zero",
            f"{_MASSIVE}test_the_periodic_chain_has_its_zero_mode_at_omega_and_every_mode_above_it",
        ],
    ),
    Assumption(
        "A17a.4",
        "the sphere beside a plate, by the proximity-force approximation, with d below R",
        "A sphere of radius R beside a plate, at closest separation d, has the force 2 pi R E(d), the proximity-force "
        "approximation (Derjaguin 1934, unread), where E(d) = -pi^2 hbar c / (720 d^3) per area is the "
        "electromagnetic plates' energy. It is the leading term of an expansion in d / R, whose first correction is "
        "of relative order d / R (its coefficient is not read for this tier). Refused where d is not above zero or "
        "d >= R, where the expansion breaks down.",
        [
            f"{_PKG}.sphere_plate._check",
            f"{_PKG}.sphere_plate.plate_energy_per_area",
            f"{_PKG}.sphere_plate.model_order",
        ],
        [
            f"{_MASSIVE}test_a_sphere_at_or_beyond_its_radius_is_refused_by_assumption_a17a_4",
            f"{_MASSIVE}test_the_pfa_force_is_the_negative_slope_of_the_sphere_energy",
            f"{_MASSIVE}test_the_pfa_force_at_lamoreaux_s_closest_approach_with_its_order_of_model_error",
        ],
    ),
    Assumption(
        "A17a.5",
        "the chain's passage to the continuum, with the spacing below the Compton wavelength",
        "The lattice's regulated Casimir energy converges to the continuum's as the spacing goes to zero, with "
        "error of order (a / L)^2 + (a mu)^2, and the criterion is a / L and a mu both small. The passage is refused "
        "where a mu >= 1 (the spacing is at or above the Compton wavelength 1 / mu), where the expansion breaks down. "
        "Each lattice frequency lies below its continuum value by a relative amount at most (k a)^2 / 12 in omega^2 "
        "(continuum_limit and dispersion_error_bound).",
        [
            f"{_PKG}.massive.continuum_limit",
            f"{_PKG}.massive.dispersion_error_bound",
        ],
        [
            f"{_MASSIVE}test_a_spacing_at_or_above_the_compton_wavelength_is_refused_by_assumption_a17a_5",
            f"{_MASSIVE}test_the_lattice_dispersion_lies_within_the_bound_k_a_squared_over_12_of_the_continuum",
            f"{_MASSIVE}test_the_lattice_casimir_energy_converges_to_the_continuum_at_the_second_order_in_a_over_L",
        ],
    ),
)

TIER = 17  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
