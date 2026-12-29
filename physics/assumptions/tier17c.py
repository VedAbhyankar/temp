"""Tier 17c's assumption: the lattice's Monte Carlo is read as equilibrium sampling of a finite
periodic lattice, with the two-dimensional Ising model's critical point and exponent taken
from its crossings and its finite-size scaling. Each states where it is enforced and where it
is checked, in Tier 0's form."""

from physics.assumptions.tier0 import Assumption

_CRIT = "physics.fields.monte_carlo.criticality"
_TESTS = "tests/test_tier17c_criticality.py::"
_CRIT_PHI4 = "physics.fields.monte_carlo.phi4"
_TESTS_PHI4 = "tests/test_tier17c_phi4.py::"
_LAT = "physics.fields.lattice.u1_lattice"
_GAUGE_TESTS = "tests/test_tier17c_gauge.py::"
_HIGGS = "physics.fields.lattice.higgs"
_HIGGS_TESTS = "tests/test_tier17c_higgs.py::"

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
        "U(1) links are angles, and Wilson's action is gauge invariant to rounding",
        "A link is U = exp(i theta) with theta a binary64 angle; the plaquette angle is the sum of "
        "four angles, so a gauge transformation theta -> theta + alpha(x) - alpha(x + mu) leaves "
        "it unchanged in exact arithmetic and to rounding in binary64 (about 1e-15 per plaquette, "
        "tested at 1e-13). The topological charge is an integer on a periodic lattice, checked to "
        "1e-9. The link update is Metropolis with a symmetric proposal, so it obeys detailed "
        "balance with exp(-S) on the Haar measure of the links.",
        [
            f"{_LAT}.wilson_action",
            f"{_LAT}.gauge_transform",
            f"{_LAT}.metropolis_sweep",
            f"{_LAT}.topological_charge",
        ],
        [
            f"{_GAUGE_TESTS}test_a_gauge_transformation_leaves_the_wilson_action_unchanged",
            f"{_GAUGE_TESTS}test_the_topological_charge_is_an_integer_and_gauge_invariant",
            f"{_GAUGE_TESTS}test_the_local_change_of_a_link_update_is_the_change_of_the_whole_action",
        ],
    ),
    Assumption(
        "A17c.3",
        "The mean plaquette of a finite torus is the exact form, and I_1/I_0 is its limit",
        "On a periodic V-site torus the mean plaquette is the exact finite-volume form of the "
        "derivation in u1_lattice (the sums over the winding number n of I_n^(V-1)(I_(n-1) + "
        "I_(n+1))/2 over sum I_n^V), which the chains are compared with; the infinite-lattice value "
        "I_1(beta)/I_0(beta) is its limit as V grows, and the difference of the two is the model "
        "error of the infinite-volume value on the torus, computed from the exact form with its "
        "tails bounded (A17c.4). The derivation's step that the holonomies integrate to a constant "
        "and that one identity constrains the plaquettes is the gauge choice of a maximal tree.",
        [f"{_LAT}.torus_plaquette", f"{_LAT}.infinite_lattice_plaquette"],
        [
            f"{_GAUGE_TESTS}test_the_finite_torus_form_tends_to_the_infinite_lattice_value_as_the_volume_grows",
            f"{_GAUGE_TESTS}test_the_mean_plaquette_on_a_4_by_4_torus_agrees_with_the_finite_volume_form_within_3_sigma",
        ],
    ),
    Assumption(
        "A17c.4",
        "Bessel functions by their power series, cut with a bounded tail",
        "I_n(x) for an integer n and x >= 0 is the power series sum_k h^(2k+|n|)/(k!(k+|n|)!), h = "
        "x/2, cut where the next term is below 2^-60 of the sum and the ratio is at most 1/2; the "
        "tail is then at most the last term, and the range is widened by Quantity's rounding. "
        "The orders beyond N are bounded by I_n <= h^n e^(h^2)/n!, and the sum over every order is "
        "e^x (the generating function at t = 1).",
        ["mathematics.special.bessel_i.bessel_i"],
        [
            f"{_GAUGE_TESTS}test_bessel_series_takes_the_reference_values_inside_their_ranges",
            f"{_GAUGE_TESTS}test_the_bessel_sum_over_every_order_is_the_exponential",
        ],
    ),
    Assumption(
        "A17c.5",
        "The lattice spacing to zero: the infinite-lattice plaquette at large beta",
        "The continuum limit is the passage a -> 0 at fixed physical area, with beta growing as "
        "1/(e^2 a^2) up to a normalization fixed by the continuum action. Its criterion is the "
        "large-beta expansion of the plaquette, 1 - 1/(2 beta) + O(1/beta^2) (the first term "
        "checked numerically in the tests, its source to read). The model error of the passage "
        "is the omitted O(1/beta^2) term; this slice does not compute it. No code checks the "
        "passage itself, only that the formula is taken at beta above zero.",
        [f"{_LAT}.infinite_lattice_plaquette"],
        [f"{_GAUGE_TESTS}test_the_infinite_lattice_plaquette_tends_to_one_minus_one_over_two_beta_at_large_beta"],
    ),
    Assumption(
        "A17c.6",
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
        "A17c.7",
        "The continuum passage is kappa to kappa_c, where the second-moment correlation length grows",
        "The continuum passage (discrete_to_continuous.md, section 2) is taken as kappa approaching kappa_c, the "
        "critical point of the infinite lattice, where the correlation length in lattice units, xi_2/a, grows without "
        "bound. xi_2 is the second-moment correlation length of the connected correlator (the derivation is in "
        "phi4.correlation_length). The criterion is xi_2/a >= 10, which holds the O(a^2) relative error of this "
        "action, (a/xi)^2, below 1 per cent; the model error is O(a^2) for the nearest-neighbour action (a labelled "
        "order, read from the stencil's truncation). On a periodic side L the correlation length is bounded by the "
        "side, so the criterion is read where xi_2 is finite and below L/4 (the symmetric phase short of kappa_c); "
        "at the crossing the binding limit is the finite size, carried by the drift of the crossing estimate, and "
        "a shortfall of xi_2/a there is no failure of the passage. The second moment must be positive for its root to "
        "be read, and a correlation length must be positive and finite.",
        [f"{_CRIT_PHI4}.continuum_check", f"{_CRIT_PHI4}.correlation_length"],
        [
            f"{_TESTS_PHI4}test_the_continuum_criterion_is_a_ratio_of_the_correlation_length_to_the_spacing",
            f"{_TESTS_PHI4}test_the_second_moment_chain_of_the_gaussian_model_agrees_with_its_exact_value",
            f"{_TESTS_PHI4}test_a_correlation_length_needs_a_positive_second_moment_on_the_whole_series",
        ],
    ),
    Assumption(
        "A17c.8",
        "The scalar's London-limit action, its Metropolis chain and its seed",
        "Checked by the tests named here. The scalar is a unit phase on each site (rho = 1, the London limit), the hop "
        "is -kappa Re(phi_x^* U phi_{x+mu}) with kappa not negative, and the Boltzmann weight is exp(-S) with S the "
        "Wilson action plus the hop (higgs.py's docstring: the map beta = 1/(e^2 a^2), kappa = K). Both fields are "
        "updated by symmetric Metropolis proposals, so the chain obeys detailed balance, checked as the bookkeeping of "
        "one scalar's hops. A run repeats bit for bit from its recorded seed.",
        [f"{_HIGGS}.action", f"{_HIGGS}.hop_angle", f"{_HIGGS}.metropolis_sweep"],
        [
            f"{_HIGGS_TESTS}test_a_charged_scalar_gives_the_gauge_invariant_line_a_decay_and_none_without_it",
            f"{_HIGGS_TESTS}test_the_local_change_of_a_scalar_update_is_the_change_of_its_hops",
            f"{_HIGGS_TESTS}test_the_hopping_coupling_is_not_negative_and_the_action_refuses_a_negative_one",
            f"{_HIGGS_TESTS}test_a_run_repeats_bit_for_bit_from_its_seed",
        ],
    ),
    Assumption(
        "A17c.9",
        "Gauge covariance: the scalar and the links transform together, to rounding",
        "Checked by the tests named here. Under phi_x -> phi_x + alpha(x) and theta_mu(x) -> theta_mu(x) + alpha(x) - "
        "alpha(x + mu) (the convention of A17c.2), the hop's angle and the plaquette's angle are unchanged in exact "
        "arithmetic, and in binary64 by rounding only: the action changes by about 1e-15 per site, tested at 1e-12 per "
        "site, and the hop and plaquette at 1e-13.",
        [f"{_HIGGS}.gauge_transform_phases", f"{_HIGGS}.gauge_transform"],
        [
            f"{_HIGGS_TESTS}test_a_gauge_transformation_of_links_and_scalar_leaves_the_action_unchanged",
            f"{_HIGGS_TESTS}test_the_hop_and_the_plaquette_are_each_unchanged_by_the_gauge_transformation_to_rounding",
        ],
    ),
    Assumption(
        "A17c.10",
        "Elitzur's zero: the gauge-variant one-point function, tested on the ensemble with single flips only",
        "Checked by the tests named here. The gauge-variant one-point function Re phi_x has zero average over the gauge "
        "orbit of a configuration, by the identity sum_k cos(phi + 2 pi k / n) = 0 for n >= 2, which is zero by "
        "construction and tests no ensemble. The ensemble's zero is tested by the single-flip chain alone (no orbit "
        "moves), within its standard error. A run with orbit_moves adds a constant gauge angle to every scalar after "
        "each sweep, a gauge transformation that holds gauge-variant averages to zero by construction, so it is not a "
        "test of the ensemble. The unitary gauge (phi = 1 everywhere) is a gauge fixing that the action does not feel; "
        "a gauge-variant value in it is not a physical result (Elitzur 1975, to read in docs/project/sources/TO_READ.md).",
        [f"{_HIGGS}.elitzur_orbit_mean", f"{_HIGGS}.unitary_gauge", f"{_HIGGS}.run"],
        [
            f"{_HIGGS_TESTS}test_elitzur_the_gauge_orbit_of_the_scalar_averages_to_zero_on_one_action",
            f"{_HIGGS_TESTS}test_elitzur_the_scalar_has_zero_mean_in_the_ensemble_with_single_flips_and_the_link_does_not_vanish",
            f"{_HIGGS_TESTS}test_the_unitary_gauge_sets_every_scalar_to_one_and_keeps_the_action",
        ],
    ),
    Assumption(
        "A17c.11",
        "The line's decay length, the plaquette channel's cosh rate, and the tree-level comparison",
        "Checked by the tests named here. Three gauge-invariant readings, none of them the photon's length. (i) The "
        "open Wilson line with the scalar at its ends, C(r), is read as exp(-r/xi_line) over the distances where it is "
        "SIGMA_CUT (3) standard errors above zero, by weighted least squares of ln C against r with weights (C/error)^2; "
        "the covariance between distances is not used and the pure exponential form is assumed. At beta = 0 it is "
        "exactly (I_1(kappa)/I_0(kappa))^r, which the chain is checked against. (ii) The connected correlators of the "
        "plaquette and of the hop on the torus are read as A cosh(m (r - L/2)) by weighted least squares over a grid of "
        "m, with m a rate of the plaquette channel. cos P is even under charge conjugation (theta -> -theta, phi -> "
        "-phi), and the photon's field strength, sin P at leading order, is odd, so this channel is not the photon's; "
        "the per-sample mean subtraction makes the sum of a connected correlator over every displacement on the torus "
        "zero, an offset of order -var/V at every distance. (iii) The tree-level "
        "m a = sqrt(kappa/beta) is a leading order: its loop corrections are its model error, computed nowhere here. On a finite "
        "torus in two dimensions no transition is shown, and the instantons of the topological charge are not separated.",
        [
            f"{_HIGGS}.line_decay_length",
            f"{_HIGGS}.line_correlators",
            f"{_HIGGS}.plaquette_mass",
            f"{_HIGGS}.beta_zero_line",
            f"{_HIGGS}.tree_level_mass_in_lattice_units",
            f"{_HIGGS}.connected_correlators",
            f"{_HIGGS}.run",
        ],
        [
            f"{_HIGGS_TESTS}test_the_line_at_beta_zero_matches_the_closed_form_within_three_standard_errors",
            f"{_HIGGS_TESTS}test_the_line_decay_length_of_an_exponential_correlator_is_recovered",
            f"{_HIGGS_TESTS}test_the_line_decay_length_is_refused_for_a_correlator_above_its_noise_at_fewer_than_two_distances",
            f"{_HIGGS_TESTS}test_the_line_decay_length_is_refused_for_a_correlator_that_does_not_fall",
            f"{_HIGGS_TESTS}test_the_plaquette_channel_rate_of_a_cosh_is_recovered_on_the_torus",
            f"{_HIGGS_TESTS}test_the_connected_correlators_without_the_scalar_fall_as_the_volume_grows",
            f"{_HIGGS_TESTS}test_the_tree_level_mass_is_the_square_root_of_kappa_over_beta",
            f"{_HIGGS_TESTS}test_the_run_refuses_a_correlator_beyond_half_the_torus",
            f"{_HIGGS_TESTS}test_the_line_decay_length_grows_with_the_hopping_on_an_8_by_8_torus",
        ],
    ),
    Assumption(
        "A17c.12",
        "The passage to zero lattice spacing: labelled choices for its criterion, and its model error left open",
        "Checked by the tests named here. The passage a -> 0 at fixed physical length takes beta = 1/(e^2 a^2) to grow "
        "while kappa = K stays fixed (dimensionless in two dimensions). Its criterion, checked by passage_criterion, is a "
        "correlation length of at least 3 sites and a torus side of at least 4 correlation lengths. Both thresholds are "
        "labelled choices; none derived: the lattice artefact (a/xi)^2 is 0.11 at xi = 3 sites, and the torus's leading "
        "finite-size term e^(-L/xi) is 0.018 at L = 4 xi, the orders they are read against. The criterion applies only to "
        "the photon's length, and no run here gives one, so no continuum value is given and the passage is open.",
        [f"{_HIGGS}.passage_criterion"],
        [f"{_HIGGS_TESTS}test_the_passage_to_zero_spacing_is_refused_until_its_criterion_holds"],
    ),
)

TIER = "17c"  # the tier that first makes these assumptions (item 111: discovered by simulation/epistemic/registry.py)
LAYER = "engine"
