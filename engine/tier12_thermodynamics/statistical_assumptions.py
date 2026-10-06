"""The assumptions of Tier 12's statistical mechanics beyond the gas of discs: proven
exponentials, the statistics of correlated runs, lattices of spins and their exact results,
and the models that follow. Each states where it is enforced and where it is checked, in
Tier 0's form. Their ids run from A12.61, leaving A12.1 to A12.60 to the gas's registry
(engine/tier12_thermodynamics/assumptions.py)."""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_PKG = "engine.tier12_thermodynamics"
_EXP = f"{_PKG}.exponential"
_MC = f"{_PKG}.montecarlo"
_ISING = f"{_PKG}.ising"
_EXACT = f"{_PKG}.ising_exact"
_TESTS = "tests/test_tier12_ising.py::"

ASSUMPTIONS = (
    Assumption(
        "A12.61",
        "Exponentials and logarithms with proven ranges",
        "e^x is summed from its series after x is reduced to k ln 2 + t with |t| at most 0.35, "
        "and ln x from the series of 2 atanh((m - 1)/(m + 1)) after x is reduced to m 2^e with "
        "m within a factor sqrt 2 of 1; in each the terms left out sum to at most twice the "
        "first of them, which widens the range. Both rise with their argument, so the range of "
        "a range is the span of the two ends' ranges. The arithmetic-geometric mean lies "
        "between every step's pair.",
        [
            f"{_EXP}.exp",
            f"{_EXP}.log",
            f"{_EXP}._exp_at",
            f"{_EXP}._log_at",
            f"{_EXP}.log_of_whole",
            f"{_EXP}.mean_of_means",
        ],
        [
            f"{_TESTS}test_exponentials_and_logarithms_hold_the_exact_values",
            f"{_TESTS}test_the_elliptic_integral_and_the_mean_of_means_hold_the_exact_values",
        ],
    ),
    Assumption(
        "A12.62",
        "A Monte Carlo average is a statistic",
        "The samples of a Markov chain are correlated. A mean's standard error is "
        "sqrt(2 tau var / n), tau the integrated autocorrelation time summed to the first lag "
        "at least six times tau (Sokal's window); a function of several means, such as a "
        "susceptibility or Binder's cumulant, takes its error from the jackknife over blocks. "
        "Each is an estimate of a spread, and a verdict reads it in standard deviations "
        "(A0.40). Every sum is correctly rounded.",
        [f"{_MC}.integrated_time", f"{_MC}.estimate", f"{_MC}.jackknife"],
        [f"{_TESTS}test_a_correlated_series_gives_back_its_own_standard_error"],
    ),
    Assumption(
        "A12.63",
        "The Ising lattice",
        "Spins of +1 and -1 sit on a hypercubic lattice of 2 or more sites a side in 1 to 4 "
        "axes, closed on itself, each coupled to its 2d nearest neighbours: "
        "E = -J sum s_i s_j - mu B sum s_i. Temperature and field are reduced, t = kT/J above "
        "zero and h = mu B/J, so the lattice has no units of its own; its energy and "
        "magnetization are whole numbers changed exactly at each flip.",
        [
            f"{_ISING}.SpinLattice",
            f"{_ISING}.neighbour_table",
            f"{_ISING}.metropolis_sweep",
            f"{_ISING}.wolff_step",
            f"{_EXACT}._reduced",
        ],
        [
            f"{_TESTS}test_a_lattice_keeps_its_energy_and_magnetization_exact_through_every_flip",
            f"{_TESTS}test_a_lattice_refuses_a_temperature_at_or_below_zero",
        ],
    ),
    Assumption(
        "A12.64",
        "Sampling at a temperature",
        "A sweep offers as many flips as there are sites, each at a site drawn at random and "
        "accepted with probability min(1, e^(-dE/kT)) (Metropolis), which keeps detailed "
        "balance with Boltzmann's weights; or grows and turns Wolff's clusters, each aligned "
        "neighbour joining with probability 1 - e^(-2J/kT), in zero field alone; a sweep of "
        "clusters is a number fixed for the stretch from 50 trial clusters, so no sweep ends at "
        "a moment the state chooses. Every random number is read from a stream the "
        "caller gives. The acceptance is binary64's exponential, within a few parts in 10^16, "
        "so the chain samples a temperature within 1e-15 of its own share of t.",
        [
            f"{_ISING}.acceptance",
            f"{_ISING}.metropolis_sweep",
            f"{_ISING}.wolff_step",
            f"{_ISING}.wolff_sweep",
            f"{_ISING}.clusters_per_sweep",
            f"{_ISING}.sweep",
        ],
        [
            f"{_TESTS}test_metropolis_on_a_4x4_torus_agrees_with_every_state_counted",
            f"{_TESTS}test_wolff_and_metropolis_sample_the_same_lattice_alike",
        ],
    ),
    Assumption(
        "A12.65",
        "The exact results a run is set against",
        "A lattice of up to 24 spins has every state counted. Kaufman's partition function of "
        "the square torus, Onsager's critical temperature and energy, Yang's magnetization and "
        "the ring's transfer matrix are summed with proven ranges, their derivatives taken by "
        "dual numbers. Weiss's mean-field magnetization is bracketed between two points where "
        "m - tanh((2d m + h)/t) is proven of opposite signs, which holds a root by continuity.",
        [
            f"{_EXACT}.density_of_states",
            f"{_EXACT}.mean_field_magnetization",
        ],
        [
            f"{_TESTS}test_kaufmans_torus_equals_every_state_counted",
            f"{_TESTS}test_onsager_and_yang_hold_their_exact_values",
            f"{_TESTS}test_the_ring_and_the_mean_field_hold_their_exact_values",
        ],
    ),
)
