"""Tier 17c's abelian Higgs slice (slice 27, 17c.8 to 17c.12): a unit-length scalar on the sites of 17c.3's
lattice, coupled to the U(1) links by the gauge-covariant hop.

The trigger, in Tier 17c.3's vocabulary: the U(1) links of u1_lattice hold a gauge field, and nothing in
the module gives its gauge-invariant correlators a scale. The Wilson line between two sites carries a
gauge-variant end point unless a field sits there; without a scalar to couple, the only gauge-invariant
objects are the plaquettes, and their correlations are not a screening length. A charged scalar whose
potential's minimum lies away from zero is what gives the field a mass in the continuum; on the lattice
the first step is the scalar's hop along a link, and the gauge-invariant correlator Re(phi_x^* W phi_{x+r})
along the line must then fall with r. Where the scalar is absent, it does not.

The first test below failed before engine/tier17c_lattice/higgs.py existed (the commit that added it).
The line's decay is a rate of the line's own link angles and not the photon's length (A17c.11): the tests
below name it so.
"""

import math
import random

import pytest
from registry_checks import missing_tests, uncited_enforcers, unexplained

from engine.tier12_thermodynamics.montecarlo import separation
from engine.tier17c_lattice import higgs
from engine.tier17c_lattice import u1_lattice as u1
from engine.tier17c_lattice.assumptions import ASSUMPTIONS

NEW = [a for a in ASSUMPTIONS if a.id in {"A17c.8", "A17c.9", "A17c.10", "A17c.11", "A17c.12"}]


def test_a_charged_scalar_gives_the_gauge_invariant_line_a_decay_and_none_without_it():
    # A 6 by 6 torus at beta = 1. With the scalar decoupled (kappa = 0) the Wilson line's
    # correlator between the scalar's end points is zero; with the hopping (kappa = 1.5) it is
    # positive at distance 1 and falls with distance.
    decoupled = higgs.run(6, 1.0, 0.0, 1.2, 0.9, sweeps=300, settle=200,
                          uniforms=random.Random(1).random, seed=1, rmax=3)
    coupled = higgs.run(6, 1.0, 1.5, 1.2, 0.9, sweeps=300, settle=200,
                        uniforms=random.Random(2).random, seed=2, rmax=3)
    free = [higgs.line_estimate(decoupled, r) for r in (1, 2, 3)]
    tied = [higgs.line_estimate(coupled, r) for r in (1, 2, 3)]
    assert all(abs(e.mean) <= 3.0 * e.error for e in free)
    assert tied[0].mean > 3.0 * tied[0].error
    assert tied[0].mean > tied[2].mean


def _configuration(side, seed):
    rng = random.Random(seed)
    links = u1.random_links(side, rng.random)
    phases = higgs.random_phases(side, rng.random)
    return rng, links, phases


def test_a_gauge_transformation_of_links_and_scalar_leaves_the_action_unchanged():
    rng, links, phases = _configuration(4, 3)
    side, beta, kappa = 4, 2.0, 1.3
    alpha = [rng.uniform(-math.pi, math.pi) for _ in range(side * side)]
    before = higgs.action(links, phases, side, beta, kappa)
    moved_links, moved_phases = higgs.gauge_transform(links, phases, side, alpha)
    assert max(abs(p - q) for p, q in zip(phases, moved_phases)) > 0.1  # the transform is not a no-op
    after = higgs.action(moved_links, moved_phases, side, beta, kappa)
    assert abs(after - before) <= 1e-12 * side * side * (beta + kappa)  # A17c.9


def test_the_hop_and_the_plaquette_are_each_unchanged_by_the_gauge_transformation_to_rounding():
    rng, links, phases = _configuration(5, 11)
    side = 5
    alpha = [rng.uniform(-math.pi, math.pi) for _ in range(side * side)]
    moved_links, moved_phases = higgs.gauge_transform(links, phases, side, alpha)
    assert max(abs(a - b) for m1, m2 in zip(links, moved_links) for a, b in zip(m1, m2)) > 0.1
    for x in range(side * side):
        assert abs(math.cos(u1.plaquette_angle(moved_links, side, x))
                   - math.cos(u1.plaquette_angle(links, side, x))) <= 1e-13
        for mu in (0, 1):
            before = math.cos(higgs.hop_angle(links, phases, side, x, mu))
            after = math.cos(higgs.hop_angle(moved_links, moved_phases, side, x, mu))
            assert abs(after - before) <= 1e-13  # A17c.9


def test_the_unitary_gauge_sets_every_scalar_to_one_and_keeps_the_action():
    _, links, phases = _configuration(4, 5)
    side, beta, kappa = 4, 1.1, 0.8
    unitary_links, unitary_phases = higgs.unitary_gauge(links, phases, side)
    for p in unitary_phases:
        assert abs(u1._wrap(p)) <= 1e-12  # A17c.10: the scalar is 1 at every site
    before = higgs.action(links, phases, side, beta, kappa)
    after = higgs.action(unitary_links, unitary_phases, side, beta, kappa)
    assert abs(after - before) <= 1e-12 * side * side


def test_the_local_change_of_a_scalar_update_is_the_change_of_its_hops():
    # Bookkeeping: the hops that contain a site give the full action's change (A17c.8).
    _, links, phases = _configuration(4, 7)
    side, beta, kappa = 4, 1.7, 1.1
    for site in range(side * side):
        full_before = higgs.action(links, phases, side, beta, kappa)
        local_before = higgs._site_hops(links, phases, side, site)
        old = phases[site]
        phases[site] = u1._wrap(old + 0.4)
        full_after = higgs.action(links, phases, side, beta, kappa)
        local_after = higgs._site_hops(links, phases, side, site)
        phases[site] = old
        assert abs((full_after - full_before) + kappa * (local_after - local_before)) <= 1e-11


def test_the_hopping_coupling_is_not_negative_and_the_action_refuses_a_negative_one():
    _, links, phases = _configuration(4, 2)
    with pytest.raises(ValueError):
        higgs.action(links, phases, 4, 1.0, -0.1)  # A17c.8
    with pytest.raises(ValueError):
        higgs.metropolis_sweep(links, phases, 4, 1.0, -0.1, 0.5, 0.5, random.Random(0).random)


def test_a_run_repeats_bit_for_bit_from_its_seed():
    first = higgs.run(4, 1.0, 0.7, 1.0, 0.8, sweeps=40, settle=20,
                      uniforms=random.Random(9).random, seed=9)
    again = higgs.run(4, 1.0, 0.7, 1.0, 0.8, sweeps=40, settle=20,
                      uniforms=random.Random(9).random, seed=9)
    assert first["plaquette"] == again["plaquette"]
    assert first["line"] == again["line"]
    assert first["seed"] == 9  # A17c.8: the seed is recorded with the series


def test_elitzur_the_gauge_orbit_of_the_scalar_averages_to_zero_on_one_action():
    # A17c.10: the orbit average is the identity sum_k cos(phi + 2 pi k / n) = 0, zero by construction, and every
    # copy of the orbit has the same action (A17c.9). It tests the identity and no ensemble.
    _, links, phases = _configuration(4, 13)
    mean, actions = higgs.elitzur_orbit_mean(links, phases, 4, 1.3, 0.9, copies=6)
    assert abs(mean) <= 1e-12
    assert max(actions) - min(actions) <= 1e-11


def test_elitzur_the_scalar_has_zero_mean_in_the_ensemble_with_single_flips_and_the_link_does_not_vanish():
    # A 4 by 4 torus at beta = 1 and kappa = 1, single flips only: the one-point function of the scalar is zero
    # within its standard error (the test of the ensemble, A17c.10); the gauge-invariant hop is not.
    series = higgs.run(4, 1.0, 1.0, 1.2, 0.9, sweeps=2000, settle=300,
                       uniforms=random.Random(21).random, seed=21, rmax=2)
    phase = higgs.phase_estimate(series)
    hop = higgs.hop_estimate(series)
    assert abs(phase.mean) <= 3.0 * phase.error  # A17c.10
    assert hop.mean > 3.0 * hop.error  # A17c.8: the gauge-invariant link is a measurable number


def test_the_line_at_beta_zero_matches_the_closed_form_within_three_standard_errors():
    # A17c.11: at beta = 0 the open line's correlator is (I_1(kappa)/I_0(kappa))^r exactly. A 6 by 6 torus, kappa = 1.
    series = higgs.run(6, 0.0, 1.0, 1.2, 0.9, sweeps=3000, settle=300,
                       uniforms=random.Random(41).random, seed=41, rmax=3)
    for r in (1, 2, 3):
        found = higgs.line_estimate(series, r)
        closed = higgs.beta_zero_line(1.0, r)
        assert separation(found, closed.lower, closed.upper) <= 3.0


def test_the_line_decay_length_of_an_exponential_correlator_is_recovered():
    # A synthetic run: C(r) = e^(-r/2) with a relative noise of 1e-4 (A17c.11).
    samples = [[math.exp(-r / 2.0) * (1.0 + 1e-4 * math.sin(0.37 * k + r)) for r in range(1, 5)]
               for k in range(200)]
    fit = higgs.line_decay_length({"rmax": 4, "line": samples})
    assert fit["error"] > 0.0
    assert abs(fit["xi"] - 2.0) <= 5.0 * fit["error"]  # A17c.11


def test_the_line_decay_length_is_refused_for_a_correlator_above_its_noise_at_fewer_than_two_distances():
    samples = [[1e-3 * math.sin(0.5 * k * (r + 1)) for r in range(1, 4)] for k in range(200)]
    with pytest.raises(ValueError):
        higgs.line_decay_length({"rmax": 3, "line": samples})  # A17c.11


def test_the_line_decay_length_is_refused_for_a_correlator_that_does_not_fall():
    samples = [[math.exp(r / 2.0) * (1.0 + 1e-4 * math.sin(0.37 * k + r)) for r in range(1, 4)]
               for k in range(200)]
    with pytest.raises(ValueError):
        higgs.line_decay_length({"rmax": 3, "line": samples})  # A17c.11


def test_the_plaquette_channel_rate_of_a_cosh_is_recovered_on_the_torus():
    # A synthetic torus of side 8: C_P(r) = 0.3 cosh(0.8 (r - 4)) with a relative noise of 1e-4 (A17c.11).
    samples = [[0.3 * math.cosh(0.8 * (r - 4.0)) * (1.0 + 1e-4 * math.sin(0.37 * k + r))
                for r in range(1, 5)] for k in range(200)]
    series = {"side": 8, "rmax": 4, "plaquette_corr": samples}
    fit = higgs.plaquette_mass(series)
    assert abs(fit["mass"] - 0.8) <= 3.0 * fit["error"] + 0.002  # A17c.11


def test_the_connected_correlators_without_the_scalar_fall_as_the_volume_grows():
    # Without the scalar the plaquette sum telescopes to zero exactly (u1_lattice's torus form), so the connected
    # plaquette and hop correlators are finite-volume effects that fall with the number of sites (A17c.11).
    small = higgs.run(4, 1.0, 0.0, 1.2, 0.9, sweeps=2000, settle=300,
                      uniforms=random.Random(51).random, seed=51, rmax=2)
    large = higgs.run(8, 1.0, 0.0, 1.2, 0.9, sweeps=2000, settle=300,
                      uniforms=random.Random(52).random, seed=52, rmax=2)
    for key in (higgs.plaquette_correlator_estimate, higgs.hop_correlator_estimate):
        a, b = key(small, 1), key(large, 1)
        assert abs(b.mean) < abs(a.mean)
        assert abs(a.mean) > 3.0 * a.error  # the effect is measured on the smaller torus


def test_the_tree_level_mass_is_the_square_root_of_kappa_over_beta():
    assert abs(higgs.tree_level_mass_in_lattice_units(1.5, 1.0) - math.sqrt(1.5)) <= 1e-15
    with pytest.raises(ValueError):
        higgs.tree_level_mass_in_lattice_units(1.5, 0.0)  # A17c.11


def test_the_run_refuses_a_correlator_beyond_half_the_torus():
    with pytest.raises(ValueError):
        higgs.run(6, 1.0, 1.0, 1.0, 1.0, sweeps=2, settle=0,
                  uniforms=random.Random(0).random, rmax=4)  # A17c.11


def test_the_passage_to_zero_spacing_is_refused_until_its_criterion_holds():
    # A17c.12: the labelled choices, a correlation length of at least 3 sites and a side of at least 4 of them.
    assert higgs.passage_criterion(2.0, 16)["met"] is False
    assert higgs.passage_criterion(3.0, 8)["met"] is False
    assert higgs.passage_criterion(3.0, 12)["met"] is True
    with pytest.raises(ValueError):
        higgs.passage_criterion(0.0, 8)


@pytest.mark.slow
def test_the_line_decay_length_grows_with_the_hopping_on_an_8_by_8_torus():
    # The line's decay length against the hop (A17c.11): a rate of the line's link angles, growing with kappa.
    weak = higgs.line_decay_length(higgs.run(8, 1.0, 0.5, 1.2, 0.9, sweeps=4000, settle=500,
                                             uniforms=random.Random(31).random, seed=31, rmax=4,
                                             orbit_moves=True))
    strong = higgs.line_decay_length(higgs.run(8, 1.0, 2.0, 1.2, 0.9, sweeps=4000, settle=500,
                                               uniforms=random.Random(32).random, seed=32, rmax=4,
                                               orbit_moves=True))
    assert strong["xi"] - weak["xi"] > 3.0 * math.hypot(strong["error"], weak["error"])


def test_the_new_assumptions_are_enforced_where_cited_and_checked_by_tests_that_exist():
    assert [a.id for a in NEW] == ["A17c.8", "A17c.9", "A17c.10", "A17c.11", "A17c.12"]
    assert uncited_enforcers(NEW) == []
    assert missing_tests(NEW) == []
    assert unexplained(NEW) == []
