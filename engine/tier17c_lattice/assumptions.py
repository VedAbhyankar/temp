"""Tier 17c's assumption: the lattice's Monte Carlo is read as equilibrium sampling of a finite
periodic lattice, with the two-dimensional Ising model's critical point and exponent taken
from its crossings and its finite-size scaling. Each states where it is enforced and where it
is checked, in Tier 0's form."""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_CRIT = "engine.tier17c_lattice.criticality"
_TESTS = "tests/test_tier17c_criticality.py::"
_CRIT_PHI4 = "engine.tier17c_lattice.phi4"
_TESTS_PHI4 = "tests/test_tier17c_phi4.py::"

ASSUMPTIONS = (
    Assumption(
        "A17c.1",
        "Equilibrium sampling of finite lattices, with Metropolis detailed balance",
        "Each chain is a Markov chain of Metropolis single flips (A12.64) on a periodic side x "
        "side lattice, sampled after its settling sweeps, which are taken as its equilibrium: "
        "the block errors of the jackknife (A12.62) are read as the measure of what remains. "
        "Metropolis's acceptance min(1, e^(-dE/kT)) obeys detailed balance with the Boltzmann "
        "weight, checked to 1e-12 on each flip. Finite size: the crossing and the exponent are "
        "read from sides of 8, 16 and 32, and their corrections of order 1/L are not in the "
        "error bars. A chain repeats bit for bit from its recorded seed.",
        [f"{_CRIT}.run_chain", f"{_CRIT}.log_slope", f"{_CRIT}.crossing_estimate"],
        [
            f"{_TESTS}test_metropolis_acceptance_obeys_detailed_balance",
            f"{_TESTS}test_a_chain_repeats_from_its_seed_and_records_it",
            f"{_TESTS}test_a_power_law_gives_back_its_exponent",
        ],
    ),
    Assumption(
        "A17c.2",
        "The phi^4 lattice action of a real field, with its map from the continuum Lagrangian",
        "A real field phi on a periodic side x side lattice (spacing 1) has the action S = sum_x [-kappa sum_mu "
        "phi_x phi_{x+mu} + phi_x^2 + lam (phi_x^2 - 1)^2], with the bond counted once, kappa >= 0 and lam >= 0. "
        "Its map from the standard lattice Lagrangian, phi = chi / sqrt(kappa), gives m0^2 = 2((1 - 2 lam)/kappa - 2) "
        "and g = lam/kappa^2, checked to 1e-10. The Metropolis moves (symmetric proposals, acceptance "
        "min(1, e^(-dS))) obey detailed balance, and the chain repeats from its seed. Each run's autocorrelation "
        "time is measured by Sokal's window, and its error is inflated by sqrt(1 + 2 tau/b) for blocks b.",
        [f"{_CRIT_PHI4}.total_action", f"{_CRIT_PHI4}.run_chain", f"{_CRIT_PHI4}.integrated_autocorrelation_time"],
        [
            f"{_TESTS_PHI4}test_the_map_from_the_continuum_lagrangian_gives_the_standard_coefficients",
            f"{_TESTS_PHI4}test_metropolis_acceptance_obeys_detailed_balance_for_real_moves",
            f"{_TESTS_PHI4}test_a_real_field_chain_repeats_from_its_seed_and_stays_real",
        ],
    ),
    Assumption(
        "A17c.3",
        "The lattice spacing to zero: the correlation length in lattice units, xi/a, against 10",
        "The continuum passage (discrete_to_continuous.md, section 2) is read from the correlation length in lattice "
        "units, xi/a, with xi = 1/ln(C(1)/C(2)) from the correlator along one axis. The criterion is xi/a >= 10, "
        "which holds the O(a^2) relative error of this action, (a/xi)^2, below 1 per cent; the model error is "
        "O(a^2) for the nearest-neighbour action (a labelled order, read from the stencil's truncation). The correlator must "
        "be positive for its log to be read, and a correlation length must be positive and finite.",
        [f"{_CRIT_PHI4}.continuum_check", f"{_CRIT_PHI4}.correlation_length"],
        [f"{_TESTS_PHI4}test_the_continuum_criterion_is_a_ratio_of_the_correlation_length_to_the_spacing"],
    ),
)

TIER = "17c"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
