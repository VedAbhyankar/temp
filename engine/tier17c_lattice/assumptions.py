"""Tier 17c's assumption: the lattice's Monte Carlo is read as equilibrium sampling of a finite
periodic lattice, with the two-dimensional Ising model's critical point and exponent taken
from its crossings and its finite-size scaling. Each states where it is enforced and where it
is checked, in Tier 0's form."""

from engine.tier0_kinematics_scalar.assumptions import Assumption

_CRIT = "engine.tier17c_lattice.criticality"
_TESTS = "tests/test_tier17c_criticality.py::"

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
)

TIER = "17c"  # the tier that first makes these assumptions (item 111: discovered by simulation/registry.py)
LAYER = "engine"
