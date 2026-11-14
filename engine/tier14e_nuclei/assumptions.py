"""Tier 14e's engine assumptions: the binding energy from atomic masses, and the fitted formula.

The assumptions of Tiers 0 to 13b still hold; these two are the ones the nuclear binding brings.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier14e_nuclei"
_TESTS = "tests/test_tier14e_semf.py::"
_ALPHA = "tests/test_tier14e_alpha.py::"
_CHAINS = "tests/test_tier14e_chains.py::"
_SOLAR = "tests/test_tier14e_solar.py::"

ASSUMPTIONS = (
    Assumption(
        "A14e.1",
        "The electrons are counted in the atomic masses, and their binding is not subtracted",
        "A nucleus's binding energy is B = Z·Δ(H) + N·Δ(n) − Δ(atom), from the mass excesses "
        "of the atoms, with the electrons on both sides. The electrons' own binding, which the "
        "atomic masses hold, is neglected: its Thomas–Fermi estimate, 0.7687 Z^(7/3) hartree, "
        "must stay under 0.01 MeV per nucleon, or the binding energy is refused.",
        [f"{_PKG}.binding.binding_energy_mev", f"{_PKG}.binding.electron_binding_mev"],
        [
            f"{_TESTS}test_electron_binding_is_negligible_per_nucleon_for_the_trigger_nuclei",
            f"{_TESTS}test_a_nucleus_whose_electron_binding_is_not_negligible_is_refused",
        ],
    ),
    Assumption(
        "A14e.3",
        "Alpha decay is Gamow's preformed alpha, in l = 0, outside point charges",
        "The alpha is preformed in a square well of radius R = r0 A^(1/3) and tunnels through "
        "the Coulomb barrier of the daughter's point charge, 2 Z_d k / r, outside R, in the "
        "WKB approximation with l = 0; the barrier must exist (R inside the turning point) and "
        "the Q-value must be positive.",
        [f"{_PKG}.alpha.half_life_model", f"{_PKG}.alpha.gamow_integral"],
        [
            f"{_ALPHA}test_a_nonzero_angular_momentum_is_refused",
            f"{_ALPHA}test_a_radius_outside_the_barrier_is_refused",
        ],
    ),
    Assumption(
        "A14e.2",
        "The semi-empirical formula is a fit, used for A of 16 and above",
        "The five coefficients of the Bethe–Weizsäcker formula are fitted by least squares to "
        "the measured AME 2020 binding energies with A ≥ 16; the formula is refused below "
        "A = 16, outside the range its coefficients were fitted on.",
        [f"{_PKG}.semf.semf_binding_mev", f"{_PKG}.semf.fit_coefficients"],
        [
            f"{_TESTS}test_the_formula_refuses_a_nucleus_below_a_16",
            f"{_TESTS}test_a_fit_over_a_nucleus_below_a_16_is_refused",
        ],
    ),
    Assumption(
        "A14e.4",
        "A decay chain is linear, with distinct constants: each member decays only to the next",
        "The members 0 to k decay in a line, each with its own constant lambda_i > 0 to the next, the parent starting at "
        "N_0(0) and the daughters at zero (Bateman 1910). Bateman's sum needs distinct lambdas: equal ones make it "
        "singular, and are refused by name (chains._check). Transient equilibrium needs the daughter's constant above the "
        "parent's (chains.transient_ratio). Branches are the chain's own, taken as the table prints them. The counts N_k(t) "
        "are expectations: each atom decays at random, so a sample of N_0(0) atoms holds a binomial count about N_k(t), the "
        "passage from discrete atoms to a continuous population (discrete_to_continuous.md); its model error is the "
        "relative standard deviation, at most 1 / sqrt(N_k) for a member expected to hold N_k atoms, a labelled estimate.",
        [f"{_PKG}.chains.bateman", f"{_PKG}.chains._check", f"{_PKG}.chains.transient_ratio"],
        [
            f"{_CHAINS}test_equal_decay_constants_are_refused_by_name",
            f"{_CHAINS}test_the_daughter_starts_from_nothing_and_grows_in_as_the_parent_decays",
            f"{_CHAINS}test_the_bateman_solution_solves_the_chain_equations",
        ],
    ),
    Assumption(
        "A14e.5",
        "The Bateman sum's rounding is reported as the sum of its terms' magnitudes times the unit roundoff",
        "Each member's N_k(t) is a sum of exponentials whose terms may be large and cancel where the lambdas are close. "
        "chains.rounding_estimate gives, per member, the magnitude of the sum of its terms times 2^-53, a labelled "
        "estimate of the rounding (not a proven bound; the magnitudes are floats). The solution is checked against a "
        "Runge-Kutta integration of the chain's equations, relative difference below 1e-12 for the radon chain over 40 days.",
        [f"{_PKG}.chains.rounding_estimate", f"{_PKG}.chains._member"],
        [f"{_CHAINS}test_the_bateman_solution_matches_a_runge_kutta_integration_of_the_radon_chain"],
    ),
    Assumption(
        "A14e.6",
        "The pp reactivity uses the linear astrophysical S-factor, below a Gamow peak of 30 keV",
        "The pp reaction's S-factor is S(E) = S_0 (1 + (S'/S) E), with S_0 = (4.01 ± 0.04) × 10⁻²² keV b and "
        "S'/S = (11.2 ± 0.1) MeV⁻¹ (Adelberger et al. 2011, Table 1 and Eq. 19). The first omitted term, (S'/S)² E², "
        "is carried as the model error of the reactivity (+0.69 per cent at the centre's peak). The form is used only "
        "while the Gamow peak lies below 30 keV, and a non-positive temperature is refused.",
        [f"{_PKG}.solar.reactivity_cm3_per_s", f"{_PKG}.solar.gamow_peak_kev", f"{_PKG}.solar.kt_kev"],
        [
            f"{_SOLAR}test_a_nonpositive_temperature_is_refused",
            f"{_SOLAR}test_a_centre_hot_enough_for_a_peak_above_thirty_kev_is_refused",
        ],
    ),
    Assumption(
        "A14e.7",
        "The pp chain's energy per fusion is the net energy over two fusions, less the neutrino's share",
        "Four protons give He-4 with two positrons and two neutrinos, 26.731 MeV net from the atomic masses. Two pp "
        "fusions make a cycle, so each fusion releases 13.366 MeV before its neutrino; the neutrino takes between 0 and "
        "the endpoint 0.4202 MeV, from the masses. The luminosity of the Sun's core is the integral of this rate over an "
        "n = 3 polytrope of the Sun's mass and radius at μ = 0.6135 (Eddington's standard model): the model error is "
        "the difference from the standard solar model's centre, which the polytrope does not reproduce.",
        [f"{_PKG}.solar.net_energy_mev", f"{_PKG}.solar.polytrope_luminosity_w", f"{_PKG}.solar.pp_neutrino_flux_range"],
        [
            f"{_SOLAR}test_the_net_energy_of_the_chain_comes_from_the_atomic_masses",
            f"{_SOLAR}test_the_eddington_centre_shines_below_the_sun_and_the_disagreement_is_a_statement",
            f"{_SOLAR}test_the_luminosity_constraint_gives_the_pp_flux_range_of_the_photon_power",
        ],
    ),
    Assumption(
        "A14e.8",
        "The luminosity constraint's pp flux range is rectangular, and it combines with a measurement in quadrature",
        "The pp flux the photon power requires is known only to lie between 6.36 and 6.56 × 10¹⁰ cm⁻² s⁻¹, so it is "
        "treated as a rectangular distribution: its standard uncertainty is half the width over √3 (JCGM 100:2008, "
        "4.3.7), and the midpoint is the prediction. The prediction and a measured flux are treated as independent and "
        "their standard uncertainties add in quadrature (JCGM 100:2008, 5.1.2). The first omitted term is the model "
        "error of A14e.7, carried beside the range, outside it.",
        [f"{_PKG}.solar.pp_neutrino_flux_range"],
        [
            "tests/test_tier14e_solar_presets.py::test_the_luminosity_range_is_rectangular_and_combined_in_quadrature",
        ],
    ),
)

TIER = "14e"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
