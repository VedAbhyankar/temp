"""Tier 14e.2: decay chains (Bateman 1910): a parent whose daughters grow in and decay away.

Tier 14e gives one half-life for one nucleus. A single half-life cannot say what radium's daughter does: radon-222 is
absent at t = 0, grows in as radium decays, and in secular equilibrium holds the activity of its parent. This file
states the three facts the slice must hold: the daughter starts from nothing and grows in, the solution solves the
chain's equations, and the activities reach the secular equilibrium the chain gives.
"""

import math

import pytest

from physics.quantum.nuclei import chains

RA226_HALF_LIFE_S = 1600.0 * 365.25 * 86400.0  # NUBASE 2020 printed 1.600 ky (A14e.4: the chain's own record)
RN222_HALF_LIFE_S = 3.8215 * 86400.0  # NUBASE 2020 printed 3.8215 d


def _lambda(half_life_s):
    return math.log(2.0) / half_life_s


def test_the_daughter_starts_from_nothing_and_grows_in_as_the_parent_decays():
    lam = [_lambda(RA226_HALF_LIFE_S), _lambda(RN222_HALF_LIFE_S)]
    at_zero = chains.bateman(lam, 1.0, 0.0)
    assert at_zero[1] == pytest.approx(0.0, abs=1e-15)  # no radon at the start
    later = chains.bateman(lam, 1.0, 10.0 * RN222_HALF_LIFE_S)
    assert later[1] > 0.0


def test_the_bateman_solution_solves_the_chain_equations():
    lam = [_lambda(RA226_HALF_LIFE_S), _lambda(RN222_HALF_LIFE_S)]
    t, h = 5.0 * RN222_HALF_LIFE_S, 1e-3 * RN222_HALF_LIFE_S
    a = chains.bateman(lam, 1.0, t - h)
    b = chains.bateman(lam, 1.0, t + h)
    now = chains.bateman(lam, 1.0, t)
    for i in range(2):
        rate = (b[i] - a[i]) / (2.0 * h)  # central difference of dN_i / dt
        outflow = lam[i] * now[i]
        inflow = lam[i - 1] * now[i - 1] if i > 0 else 0.0
        assert rate == pytest.approx(inflow - outflow, rel=1e-6, abs=1e-12 * abs(outflow) + 1e-30)


def test_in_secular_equilibrium_the_radon_activity_equals_the_radium_activity():
    lam = [_lambda(RA226_HALF_LIFE_S), _lambda(RN222_HALF_LIFE_S)]
    t = 10.0 * RN222_HALF_LIFE_S  # ten radon half-lives: 1 - 2^-10 of equilibrium
    n = chains.bateman(lam, 1.0, t)
    ratio = lam[1] * n[1] / (lam[0] * n[0])
    assert ratio == pytest.approx(1.0, abs=2e-3)


def test_equal_decay_constants_are_refused_by_name():
    with pytest.raises(ValueError, match="A14e.4"):
        chains.bateman([1.0e-7, 1.0e-7], 1.0, 1.0)


def test_the_bateman_solution_matches_a_runge_kutta_integration_of_the_radon_chain():
    from simulation.datasets.decay_chains import half_life_s

    lam = [math.log(2.0) / half_life_s(name) for name in ("Ra-226", "Rn-222", "Po-218", "Pb-214")]
    t, h = 40.0 * 86400.0, 5.0  # s: 40 days in steps of 5 s, below the stability bound of the fastest member
    y = [1.0, 0.0, 0.0, 0.0]

    def f(v):
        return [-lam[0] * v[0], lam[0] * v[0] - lam[1] * v[1], lam[1] * v[1] - lam[2] * v[2],
                lam[2] * v[2] - lam[3] * v[3]]

    for _ in range(round(t / h)):  # classical Runge-Kutta, fourth order
        k1 = f(y)
        k2 = f([y[i] + h / 2 * k1[i] for i in range(4)])
        k3 = f([y[i] + h / 2 * k2[i] for i in range(4)])
        k4 = f([y[i] + h * k3[i] for i in range(4)])
        y = [y[i] + h / 6 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]) for i in range(4)]
    exact = chains.bateman(lam, 1.0, t)
    for k in range(4):
        assert exact[k] == pytest.approx(y[k], rel=1e-12)  # the two solutions agree to 1.8e-13 measured (A14e.5)
