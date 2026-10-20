"""Tier 17c's assumption: the lattice's Monte Carlo is read as equilibrium sampling of a finite
periodic lattice, with the two-dimensional Ising model's critical point and exponent taken
from its crossings and its finite-size scaling. Each states where it is enforced and where it
is checked, in Tier 0's form."""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_CRIT = "engine.tier17c_lattice.criticality"
_TESTS = "tests/test_tier17c_criticality.py::"
_LAT = "engine.tier17c_lattice.u1_lattice"
_GAUGE_TESTS = "tests/test_tier17c_gauge.py::"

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
        ["engine.tier17c_lattice.bessel.bessel_i"],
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
)

TIER = "17c"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
