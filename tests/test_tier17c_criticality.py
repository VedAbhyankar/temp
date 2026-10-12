"""Tier 17c: the two-dimensional Ising model's critical point and exponent, from lattices of
8, 16 and 32 sites a side sampled by Metropolis's single flips.

The trigger: Weiss's mean field puts kT_c/J at 4 and beta at 1/2; Onsager's exact solution
puts kT_c/J at 2/ln(1 + sqrt 2) = 2.269185 and beta at 1/8, with nu = 1. The fast tests here
read Binder's crossing of the 8 and 16 lattices, each Monte Carlo average with its standard
error by the jackknife over blocks (A12.62). The slow tests add the 32 lattice, locate the
crossings of 16 with 32 and of 8 with 16 again, and set beta/nu from the finite-size scaling
of <|m|> at Onsager's T_c beside 1/8.
"""

import math
import random

import pytest
from registry_checks import missing_tests, uncited_enforcers

from engine.tier12_thermodynamics import ising, ising_exact
from engine.tier12_thermodynamics.montecarlo import separation
from engine.tier17c_lattice import criticality as crit
from engine.tier17c_lattice.assumptions import ASSUMPTIONS

ONSAGER = float(ising_exact.critical_temperature())  # 2 / ln(1 + sqrt 2)
MEAN_FIELD = 2.0 * 2  # Weiss: kT_c/J = 2d = 4 on the square lattice
FAST_GRID = [round(2.20 + 0.02 * k, 2) for k in range(8)]  # 2.20 to 2.34
SLOW_GRID = [round(2.20 + 0.02 * k, 2) for k in range(7)]  # 2.20 to 2.32


def chain(side, temperature, sweeps, settle, seed):
    """A chain read from the standard library's generator, seeded (the engine takes a stream)."""
    stream = random.Random(seed).random
    return crit.run_chain(side, temperature, sweeps, settle, stream, seed=seed)


def test_onsager_and_the_mean_field_hold_the_trigger_values():
    assert ONSAGER == pytest.approx(2.269185, abs=1e-6)
    assert MEAN_FIELD == 4.0


def test_binder_cumulant_takes_its_two_known_values():
    # A fixed |m| (all spins up or all down) gives 2/3; a Gaussian m gives 0.
    assert crit.binder(1.0, 1.0) == pytest.approx(2.0 / 3.0, abs=1e-15)
    assert crit.binder(1.0, 3.0) == pytest.approx(0.0, abs=1e-15)


def test_metropolis_acceptance_obeys_detailed_balance():  # A17c.1
    # Flipping a spin s with neighbour sum S changes the energy by 2 s S (J = 1). The two
    # moves between a state and its flipped twin must satisfy P(s -> -s) / P(-s -> s) =
    # e^(-2 s S / kT): the ratio of their Boltzmann weights.
    for temperature in (1.5, ONSAGER, 3.7):
        table = ising.acceptance(2, temperature, 0.0)
        for s in (-1, 1):
            for total in range(-4, 5, 2):
                forward = table[(s + 1) >> 1][(total + 4) >> 1]
                backward = table[(-s + 1) >> 1][(total + 4) >> 1]
                assert forward == pytest.approx(
                    backward * math.exp(-2.0 * s * total / temperature), rel=1e-12, abs=1e-300
                )


def test_a_crossing_of_two_linear_curves_is_read_back_exactly():
    temperatures = [2.0, 2.1, 2.2, 2.3, 2.4]
    curve_a = [0.1 + (t - 2.25) for t in temperatures]
    curve_b = [0.0 for _ in temperatures]
    assert crit.crossing(temperatures, curve_a, curve_b) == pytest.approx(2.15, abs=1e-12)


def test_the_grid_bias_of_a_crossing_is_the_parabolas_offset_from_the_linear_root():
    # d(T) = x + 3 x^2 with x = T - 2.25 has its one root in the grid at 2.25. The linear root
    # between 2.2 and 2.3 is 2.2425, a parabola's offset of 0.0075, which the bias reports.
    temperatures = [2.0, 2.1, 2.2, 2.3, 2.4]
    curve_a = [x + 3.0 * x * x for x in (t - 2.25 for t in temperatures)]
    curve_b = [0.0 for _ in temperatures]
    assert crit.crossing(temperatures, curve_a, curve_b) == pytest.approx(2.2425, abs=1e-12)
    assert crit.crossing_bias(temperatures, curve_a, curve_b) == pytest.approx(0.0075, abs=1e-12)


def test_a_power_law_gives_back_its_exponent():
    sizes = (8, 16, 32)
    means = [0.7 * side ** (-0.125) for side in sizes]
    assert crit.log_slope(sizes, means) == pytest.approx(-0.125, abs=1e-12)


def test_a_chain_repeats_from_its_seed_and_records_it():
    first = chain(8, 2.3, sweeps=50, settle=10, seed=5)
    again = chain(8, 2.3, sweeps=50, settle=10, seed=5)
    assert first["seed"] == 5
    assert first["m2"] == again["m2"]


def test_the_assumption_is_enforced_where_it_is_cited_and_checked_by_tests_that_exist():
    assert [a.id for a in ASSUMPTIONS] == ["A17c.1"]
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []


def test_binder_crossing_of_8_and_16_is_far_from_mean_field_and_within_3_sigma_of_onsager():
    series = {
        side: [
            chain(side, t, sweeps=20000, settle=2000, seed=1000 * side + k)
            for k, t in enumerate(FAST_GRID)
        ]
        for side in (8, 16)
    }
    found = crit.crossing_estimate(series, FAST_GRID, (8, 16))
    assert found.mean < MEAN_FIELD - 1.0
    assert separation(found, ONSAGER, ONSAGER) <= 3.0


def test_beta_over_nu_from_the_8_and_16_lattices_at_onsagers_t_c_is_far_from_mean_fields_one():
    runs = {
        side: chain(side, ONSAGER, sweeps=20000, settle=2000, seed=77 + side)
        for side in (8, 16)
    }
    found = crit.exponent_estimate(runs, (8, 16))
    assert 0.0 < found.mean < 0.5  # mean field's beta/nu = (1/2)/(1/2) = 1 is excluded


@pytest.mark.slow
def test_binder_crossings_of_16_with_32_and_8_with_16_agree_with_onsager_within_3_sigma():
    series = {
        side: [
            chain(side, t, sweeps=(30000 if side == 32 else 20000), settle=3000,
                           seed=5000 * side + k)  # fmt: skip
            for k, t in enumerate(SLOW_GRID)
        ]
        for side in (8, 16, 32)
    }
    for pair in ((8, 16), (16, 32)):
        found = crit.crossing_estimate(series, SLOW_GRID, pair)
        assert found.mean < MEAN_FIELD - 1.0
        assert separation(found, ONSAGER, ONSAGER) <= 3.0


@pytest.mark.slow
def test_finite_size_scaling_at_onsagers_t_c_gives_beta_over_nu_within_3_sigma_of_one_eighth():
    runs = {
        side: chain(side, ONSAGER, sweeps=sweeps, settle=5000, seed=900 + side)
        for side, sweeps in ((8, 100000), (16, 100000), (32, 100000))
    }
    found = crit.exponent_estimate(runs, (8, 16, 32))
    assert separation(found, 0.125, 0.125) <= 3.0
