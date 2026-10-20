"""Tier 17c's gauge slice (17c.3): U(1) link variables on a periodic lattice, Wilson's action,
gauge invariance, Metropolis updates and the topological charge.

The trigger, in Tier 17c's vocabulary: 17c's lattices hold Ising spins, one of two values each,
on the sites. A field coupled to a gauge field lives on the links between sites, each carrying an
angle theta with U = exp(i theta). Tier 17c has no link variables, so the action of a gauge field
cannot be written, and the statement that it is unchanged by a gauge transformation cannot be
checked. The first test below fails on that account: the module that holds the links does not yet
exist.

The reference values below are read from a series summed in 60-digit decimal arithmetic (a scratch
script, the series of bessel.py written out in full).
"""

import math
import random
from decimal import Decimal, getcontext

from registry_checks import missing_tests, uncited_enforcers

from engine.tier12_thermodynamics.montecarlo import separation
from engine.tier17c_lattice import bessel
from engine.tier17c_lattice import u1_lattice as u1
from engine.tier17c_lattice.assumptions import ASSUMPTIONS


def _reference_bessel(order, beta):
    """I_n(beta) by the same series in 60-digit decimal arithmetic: an independent reference."""
    getcontext().prec = 60
    h = Decimal(beta) / 2
    m = abs(order)
    total, k = Decimal(0), 0
    while True:
        term = h ** (2 * k + m) / (Decimal(math.factorial(k)) * Decimal(math.factorial(k + m)))
        total += term
        if k > 10 and term < Decimal(10) ** -50:
            return total
        k += 1


def test_bessel_series_takes_the_reference_values_inside_their_ranges():
    for beta in (1.0, 2.0, 4.0):
        i_zero = bessel.bessel_i(0, beta)
        i_one = bessel.bessel_i(1, beta)
        ref_zero = float(_reference_bessel(0, beta))
        ref_one = float(_reference_bessel(1, beta))
        assert i_zero.lower <= ref_zero <= i_zero.upper
        assert i_one.lower <= ref_one <= i_one.upper
        found = u1.infinite_lattice_plaquette(beta)
        ratio = float(_reference_bessel(1, beta) / _reference_bessel(0, beta))
        assert found.lower <= ratio <= found.upper
        assert found.upper - found.lower < 1e-13


def test_the_bessel_sum_over_every_order_is_the_exponential():
    # The generating function: sum over all integers n of I_n(beta) equals e^beta (A17c.4).
    for beta in (1.0, 2.0, 4.0):
        total = sum(bessel.bessel_i(n, beta).value for n in range(-40, 41))
        assert abs(total - math.exp(beta)) <= 1e-13 * math.exp(beta)


def test_a_gauge_transformation_leaves_the_wilson_action_unchanged():
    rng = random.Random(3)
    side, beta = 4, 2.0
    links = u1.random_links(side, rng.random)
    alpha = [rng.uniform(-math.pi, math.pi) for _ in range(side * side)]
    before = u1.wilson_action(links, side, beta)
    after = u1.wilson_action(u1.gauge_transform(links, side, alpha), side, beta)
    assert abs(after - before) <= 1e-12 * side * side * beta


def test_a_gauge_transformation_leaves_every_plaquette_angle_unchanged_to_rounding():
    rng = random.Random(11)
    side = 5
    links = u1.random_links(side, rng.random)
    alpha = [rng.uniform(-math.pi, math.pi) for _ in range(side * side)]
    moved = u1.gauge_transform(links, side, alpha)
    for x in range(side * side):
        before = math.cos(u1.plaquette_angle(links, side, x))
        after = math.cos(u1.plaquette_angle(moved, side, x))
        assert abs(after - before) <= 1e-13


def test_the_topological_charge_is_an_integer_and_gauge_invariant():
    rng = random.Random(7)
    side = 6
    for _ in range(20):
        links = u1.random_links(side, rng.random)
        alpha = [rng.uniform(-math.pi, math.pi) for _ in range(side * side)]
        charge = u1.topological_charge(links, side)
        assert isinstance(charge, int)
        assert charge == u1.topological_charge(u1.gauge_transform(links, side, alpha), side)


def test_the_local_change_of_a_link_update_is_the_change_of_the_whole_action():
    # Bookkeeping check: the two plaquettes a link touches give the full action's change.
    rng = random.Random(5)
    side, beta = 4, 1.7
    links = u1.random_links(side, rng.random)
    for mu in (0, 1):
        for site in range(side * side):
            plaquettes = u1._plaquettes_on_link(side, mu, site)
            full_before = u1.wilson_action(links, side, beta)
            old = links[mu][site]
            new = u1._wrap(old + 0.3)
            local_before = sum(math.cos(u1.plaquette_angle(links, side, p)) for p in plaquettes)
            links[mu][site] = new
            local_after = sum(math.cos(u1.plaquette_angle(links, side, p)) for p in plaquettes)
            full_after = u1.wilson_action(links, side, beta)
            links[mu][site] = old
            assert abs(
                (full_after - full_before) - beta * (local_before - local_after)
            ) <= 1e-12


def test_the_infinite_lattice_plaquette_tends_to_one_minus_one_over_two_beta_at_large_beta():
    # The large-beta expansion of I_1/I_0 starts 1 - 1/(2 beta); the next term is of order
    # 1/beta^2, so 2 beta (1 - I_1/I_0) - 1 is of order 1/beta (A17c.5).
    beta = 100.0
    found = u1.infinite_lattice_plaquette(beta)
    assert abs(2.0 * beta * (1.0 - found.value) - 1.0) <= 0.01


def test_the_finite_torus_form_tends_to_the_infinite_lattice_value_as_the_volume_grows():
    for beta in (1.0, 2.0, 4.0):
        infinite = u1.infinite_lattice_plaquette(beta).value
        small = u1.torus_plaquette(beta, 4).value
        large = u1.torus_plaquette(beta, 8).value
        assert abs(large - infinite) < abs(small - infinite)
    assert abs(u1.torus_plaquette(4.0, 8).value - u1.infinite_lattice_plaquette(4.0).value) < 1e-4


def test_the_mean_plaquette_on_a_4_by_4_torus_agrees_with_the_finite_volume_form_within_3_sigma():
    # A17c.3: the chain samples the finite torus; its exact form is the prediction, and the
    # infinite lattice's I_1/I_0 is the limit whose model error the form gives.
    for beta, eps in ((1.0, 1.2), (2.0, 0.9), (4.0, 0.5)):
        seed = int(10 * beta) + 1
        series = u1.run(4, beta, eps=eps, sweeps=6000, settle=500,
                        uniforms=random.Random(seed).random, seed=seed)
        found = u1.plaquette_estimate(series)
        prediction = u1.torus_plaquette(beta, 4)
        assert separation(found, prediction.lower, prediction.upper) <= 3.0
        assert series["acceptance"] > 0.2


def test_the_assumptions_are_enforced_where_cited_and_checked_by_tests_that_exist():
    assert [a.id for a in ASSUMPTIONS] == ["A17c.1", "A17c.2", "A17c.3", "A17c.4", "A17c.5", "A17c.6", "A17c.7",
                                             "A17c.8", "A17c.9", "A17c.10", "A17c.11", "A17c.12"]
    assert uncited_enforcers(ASSUMPTIONS) == []
    assert missing_tests(ASSUMPTIONS) == []
