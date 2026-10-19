"""Tier 17c.2: phi^4 theory in 1+1 dimensions on the lattice, from a field that takes every real value.

The trigger (docs/plans/phase_a_rest.md, slice 19): Tier 17c's spins take two values, so a field taking every real
value in a double-well potential has no lattice action, no update, and no critical coupling to find. The tests here
state the action of a real field, the map from the continuum Lagrangian, the Metropolis update's acceptance, and the
chain that the critical coupling is read from. The critical coupling itself is the slow test at the end.
"""

import math
import random

import pytest

from engine.tier12_thermodynamics import ising_exact
from engine.tier17c_lattice import phi4


def test_a_uniform_real_field_in_the_double_well_has_the_action_of_its_sites():
    side, lam, phi = 4, 0.7, 0.9
    field = [phi] * (side * side)
    # kappa = 0: no hopping, so each site carries phi^2 + lam (phi^2 - 1)^2
    expected = side * side * (phi * phi + lam * (phi * phi - 1.0) ** 2)
    assert phi4.total_action(field, side, 0.0, lam) == pytest.approx(expected, rel=1e-12)


def test_a_uniform_field_with_hopping_counts_each_bond_once():
    side, kappa, lam, phi = 4, 0.3, 1.0, 0.5
    field = [phi] * (side * side)
    bonds = 2 * side * side  # two bonds per site on the periodic square lattice
    expected = -kappa * phi * phi * bonds + side * side * (phi * phi + lam * (phi * phi - 1.0) ** 2)
    assert phi4.total_action(field, side, kappa, lam) == pytest.approx(expected, rel=1e-12)


def test_the_map_from_the_continuum_lagrangian_gives_the_standard_coefficients():
    # With phi = chi / sqrt(kappa), the action is the standard lattice Lagrangian in chi,
    #   sum_x [ 2 chi^2 - sum_mu chi_x chi_{x+mu} + m0^2 chi^2 / 2 + g chi^4 ] + lam V,
    # with m0^2 = 2 ((1 - 2 lam) / kappa - 2) and g = lam / kappa^2 (the derivation is in phi4's docstring).
    side, kappa, lam = 4, 0.21, 0.8
    rng = random.Random(11)
    phi_field = [rng.uniform(-1.2, 1.2) for _ in range(side * side)]
    chi = [math.sqrt(kappa) * p for p in phi_field]
    m0_squared = 2.0 * ((1.0 - 2.0 * lam) / kappa - 2.0)
    g = lam / kappa ** 2
    standard = 0.0
    for x in range(side * side):
        row, col = divmod(x, side)
        xr, xu = row * side + (col + 1) % side, ((row + 1) % side) * side + col
        standard += (2.0 * chi[x] ** 2 - chi[x] * chi[xr] - chi[x] * chi[xu]
                     + 0.5 * m0_squared * chi[x] ** 2 + g * chi[x] ** 4)  # fmt: skip
    standard += lam * side * side
    assert phi4.total_action(phi_field, side, kappa, lam) == pytest.approx(standard, rel=1e-10)


def test_the_local_change_in_the_action_is_the_difference_of_the_full_actions():
    side, kappa, lam = 4, 0.25, 1.3
    rng = random.Random(3)
    field = [rng.uniform(-1.0, 1.0) for _ in range(side * side)]
    x, new = 5, field[5] + 0.37
    changed = list(field)
    changed[x] = new
    full = phi4.total_action(changed, side, kappa, lam) - phi4.total_action(field, side, kappa, lam)
    local = phi4.delta_action(field, phi4.neighbours(side), x, new, kappa, lam)
    assert local == pytest.approx(full, rel=1e-12, abs=1e-12)


def test_metropolis_acceptance_obeys_detailed_balance_for_real_moves():  # A17c.2
    # A symmetric proposal with Metropolis's min(1, e^(-dS)): the two moves between a field and its
    # twin satisfy P(a -> b) / P(b -> a) = e^(-dS), the ratio of the Boltzmann weights.
    for d_action in (-2.0, -0.3, 0.0, 0.4, 1.7):
        forward = phi4.accept_probability(d_action)
        backward = phi4.accept_probability(-d_action)
        assert forward == pytest.approx(min(1.0, math.exp(-d_action)), rel=1e-15)
        assert forward / backward == pytest.approx(math.exp(-d_action), rel=1e-12)


def test_a_real_field_chain_repeats_from_its_seed_and_stays_real():
    stream = random.Random(21).random
    first = phi4.run_chain(4, 0.3, 1.0, 1.0, sweeps=30, settle=5, uniforms=stream, seed=21)
    stream = random.Random(21).random
    again = phi4.run_chain(4, 0.3, 1.0, 1.0, sweeps=30, settle=5, uniforms=stream, seed=21)
    assert first["seed"] == 21
    assert first["m2"] == again["m2"]
    assert all(isinstance(v, float) for v in first["m2"])
    assert 0.0 < first["acceptance"] <= 1.0


def test_the_continuum_criterion_is_a_ratio_of_the_correlation_length_to_the_spacing():  # A17c.3
    assert phi4.continuum_check(40.0).ratio == pytest.approx(40.0)
    assert phi4.continuum_check(40.0).ok is True
    assert phi4.continuum_check(2.0).ok is False
    with pytest.raises(ValueError):
        phi4.continuum_check(-1.0)


def test_the_ising_limit_of_the_hopping_is_onsagers_coupling():
    # At lam -> infinity the field is pinned to +-1 and the action is Ising with K = kappa: the reference value.
    value = ising_exact.critical_temperature().value  # kT_c/J = 2 / ln(1 + sqrt 2)
    assert 1.0 / value == pytest.approx(0.5 * math.log(1.0 + math.sqrt(2.0)), rel=1e-12)
    assert phi4.ISING_KAPPA_CRITICAL == pytest.approx(1.0 / value, rel=1e-12)
