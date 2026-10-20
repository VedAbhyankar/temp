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


def test_metropolis_acceptance_obeys_detailed_balance_for_real_moves():  # A17c.6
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


def test_the_continuum_criterion_is_a_ratio_of_the_correlation_length_to_the_spacing():  # A17c.7
    # xi/a = 12 on a side of 64 is reached; xi/a = 6.8 on a side of 32 is short of 10 (the passage needs kappa nearer
    # kappa_c, where xi/a grows); xi/a = 12 on a side of 32 is above side/4 = 8, so the torus bounds the reading.
    assert phi4.continuum_check(12.0, 64) == (12.0, "reached")
    assert phi4.continuum_check(6.8, 32) == (6.8, "short")
    assert phi4.continuum_check(12.0, 32) == (12.0, "finite size")
    with pytest.raises(ValueError):
        phi4.continuum_check(-1.0, 32)


def test_the_second_moment_of_the_gaussian_model_is_exact_on_every_torus():  # A17c.7
    # With M(p) = 2 - 2 kappa (cos p1 + cos p2), chi/F = M(p)/M(0) at p = (2 pi / L, 0), and the 2 sin(pi/L) of the
    # formula cancels against it: xi_2 = sqrt(kappa / (2 - 4 kappa)) on every side L (the derivation in correlation_length).
    for kappa in (0.1, 0.2, 0.3, 0.45):
        for side in (8, 16, 32):
            p = 2.0 * math.pi / side
            m0 = 2.0 - 4.0 * kappa
            mp = 2.0 - 2.0 * kappa * (math.cos(p) + 1.0)
            torus = math.sqrt(mp / m0 - 1.0) / (2.0 * math.sin(p / 2.0))
            assert torus == pytest.approx(phi4.gaussian_second_moment(kappa), rel=1e-12)


def test_the_gaussian_decay_length_is_the_pole_of_the_propagator():  # A17c.7
    # G(x) ~ C x^(-1/2) e^(-x/xi) with cosh(1/xi) = (1 - kappa)/kappa (a square-root branch point). Summing the modes of a
    # 64 x 64 torus, the successive ratio with the prefactor removed gives the closed form to 0.5 per cent at x = 5 and 10;
    # the 0.3 per cent left is the subleading branch point at cosh y = (1 + kappa)/kappa, which does not fall between them.
    kappa, side = 0.2, 64
    modes = []
    for a in range(side):
        for b in range(side):
            p1, p2 = 2.0 * math.pi * a / side, 2.0 * math.pi * b / side
            modes.append((p1, 2.0 - 2.0 * kappa * (math.cos(p1) + math.cos(p2))))
    g = {x: math.fsum(math.cos(p1 * x) / m for p1, m in modes) / len(modes) for x in (5, 6, 10, 11)}
    for x in (5, 10):
        y = -(math.log(g[x + 1]) - math.log(g[x])) - 0.5 * math.log(1.0 + 1.0 / x)
        assert 1.0 / y == pytest.approx(phi4.gaussian_correlation_length(kappa), rel=5e-3)


def test_the_second_moment_chain_of_the_gaussian_model_agrees_with_its_exact_value():  # A17c.7
    # lam = 0 is the Gaussian model: 30000 sweeps on an 8 x 8 torus at kappa = 0.2. The estimate lies within 3 standard
    # errors of xi_2 = sqrt(kappa / (2 - 4 kappa)) = 0.408; the exponential length 0.485 is a different number (see above).
    kappa = 0.2
    stream = random.Random(7).random
    run = phi4.run_chain(8, kappa, 0.0, 1.0, sweeps=30000, settle=2000, uniforms=stream, seed=7)
    found = phi4.correlation_length(run, blocks=20)
    assert abs(found.mean - phi4.gaussian_second_moment(kappa)) <= 3.0 * found.error


def test_a_correlation_length_needs_a_positive_second_moment_on_the_whole_series():  # A17c.7
    # With no fluctuation in m and F larger than chi, chi/F - 1 is negative on the whole series: no correlation length.
    run = {"side": 8, "m": [0.0] * 40, "m2": [0.0] * 40, "f": [1.0] * 40}
    with pytest.raises(ValueError):
        phi4.correlation_length(run, blocks=20)


def test_the_ising_limit_of_the_hopping_is_onsagers_coupling():
    # At lam -> infinity the field is pinned to +-1 and the action is Ising with K = kappa: the reference value.
    value = ising_exact.critical_temperature().value  # kT_c/J = 2 / ln(1 + sqrt 2)
    assert 1.0 / value == pytest.approx(0.5 * math.log(1.0 + math.sqrt(2.0)), rel=1e-12)
    assert phi4.ISING_KAPPA_CRITICAL == pytest.approx(1.0 / value, rel=1e-12)
