"""Tier 14e's engine assumptions: the binding energy from atomic masses, and the fitted formula.

The assumptions of Tiers 0 to 13b still hold; these two are the ones the nuclear binding brings.
"""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier14e_nuclei"
_TESTS = "tests/test_tier14e_semf.py::"
_ALPHA = "tests/test_tier14e_alpha.py::"
_CHAINS = "tests/test_tier14e_chains.py::"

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
)

TIER = "14e"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
