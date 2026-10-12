"""Tier 8, static friction that grows with the time at rest (A8.24): Dieterich's law.

Scenario: two surfaces stick for a span of time; the static coefficient, read at that rest time,
rises by the law and nothing else moves it. A pair with no repose law keeps the constant
coefficient the scene chose, whatever the rest time.
"""

import math

import pytest

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, decimal
from engine.tier8_constraints.friction import SLIDES, STICKS, Friction, ReposeLaw

MU0, B, C = 0.40, 0.05, 1.0  # a law of the scale of the repose data: plain numbers, one set


def test_a_repose_law_raises_mu_s_with_the_time_at_rest():
    law = ReposeLaw(MU0, B, C)
    times = [0.0, 1.0, 10.0, 100.0, 1000.0, 1.0e4]
    values = [law.static_at(t) for t in times]
    nominal = [q.lower / 2 + q.upper / 2 for q in values]
    assert all(later > earlier for earlier, later in zip(nominal, nominal[1:]))  # it rises
    for t, q in zip(times, values):  # each range holds the law's value at the rest time (A8.24)
        assert q.lower <= MU0 + B * math.log1p(t / C) <= q.upper
    # each decade of time adds b ln(1 + 10 t / c) - b ln(1 + t / c), the law's own difference
    for k in range(3, 5):
        exact = B * (math.log1p(10 * times[k] / C) - math.log1p(times[k] / C))
        assert abs((nominal[k + 1] - nominal[k]) - exact) < 1e-12
    # well past c the decade tends to b ln 10
    far = [ReposeLaw(MU0, B, C).static_at(t) for t in (1.0e5, 1.0e6)]
    step = far[1].lower / 2 + far[1].upper / 2 - (far[0].lower / 2 + far[0].upper / 2)
    assert abs(step - B * math.log(10.0)) < 1e-6
    assert nominal[0] == pytest.approx(MU0, abs=1e-15)  # mu0 at zero rest


def test_a_constant_mu_s_is_unchanged_by_the_time_at_rest():
    friction = Friction(decimal("0.74", DIMENSIONLESS), decimal("0.57", DIMENSIONLESS))
    assert friction.coefficient(STICKS, 0.0) is friction.static
    assert friction.coefficient(STICKS, 1.0e6) is friction.static  # A8.24: the default is constant
    assert friction.coefficient(SLIDES, 1.0e6) is friction.kinetic  # kinetic friction unchanged


def test_a_repose_pair_reads_its_static_coefficient_at_the_rest_time():
    friction = Friction(
        decimal("0.5", DIMENSIONLESS), decimal("0.3", DIMENSIONLESS), repose=ReposeLaw(0.4, B, C)
    )
    early, late = friction.coefficient(STICKS, 1.0), friction.coefficient(STICKS, 100.0)
    assert late.lower > early.upper  # the range read at 100 s lies above the one at 1 s
    assert friction.coefficient(SLIDES, 100.0) is friction.kinetic  # sliding never reads the law


def test_a_repose_law_refuses_a_bad_coefficient_or_rest_time():
    with pytest.raises(ValueError):
        ReposeLaw(-0.1, B, C)  # A8.24: a coefficient at least zero
    with pytest.raises(ValueError):
        ReposeLaw(MU0, B, 0.0)  # A8.24: a time scale above zero
    with pytest.raises(ValueError):
        ReposeLaw(MU0, B, C).static_at(-1.0)  # A8.24: a rest time at least zero
    with pytest.raises(ValueError):  # A8.3, A8.24: static at rest is at least kinetic
        Friction(
            decimal("0.5", DIMENSIONLESS), decimal("0.6", DIMENSIONLESS),
            repose=ReposeLaw(0.3, B, C),
        )  # fmt: skip


MU0_FIT, MU_INF_FIT, TAU_FIT = 0.108, 0.4647, 0.943  # the refit with mu0 = mu_k (A8.24)


def test_a_saturating_repose_law_rises_and_levels_off():
    from engine.tier8_constraints.friction import SaturatingRepose

    law = SaturatingRepose(MU0_FIT, MU_INF_FIT, TAU_FIT)
    nominal = [law.static_at(t) for t in (0.5, 2.0, 10.0, 60.0)]
    mids = [q.lower / 2 + q.upper / 2 for q in nominal]
    assert all(later > earlier for earlier, later in zip(mids, mids[1:]))  # it rises
    far = law.static_at(100.0)
    assert abs(far.lower / 2 + far.upper / 2 - MU_INF_FIT) < 1e-9  # and levels off at mu_inf
    with pytest.raises(ValueError):
        SaturatingRepose(0.5, 0.4, 1.0)  # A8.24: mu_inf at least mu0


def test_coulombs_oak_rejects_the_single_timescale_fit():
    from simulation.datasets.coulomb_repose import COULOMB_REPOSE

    # Coulomb's starts after rest (arts. 9 and 10), each with the time its rest was printed as
    starts = [
        ("III: 586 of 2474 livres, after 1/2 s", 0.5),
        ("III: 1106 of 2474 livres, after 2 s", 2.0),
        ("III: 1116 of 2474 livres, after 1 min and after 2 h", 60.0),
        ("II: 406 of 874 livres, after 1 min and after 1 h", 60.0),
        ("I: 30 of 74 livres, after 1 min and after 10 min", 60.0),
    ]
    residuals = []
    for label, t in starts:
        m = COULOMB_REPOSE[label]
        model = MU_INF_FIT - (MU_INF_FIT - MU0_FIT) * math.exp(-t / TAU_FIT)
        residuals.append((m.value.value - model) / m.sigma.value)
    chi2 = sum(r * r for r in residuals)
    assert abs(chi2 - 6042) < 30  # the refit's chi-squared, on 3 degrees of freedom
    assert max(abs(r) for r in residuals) > 5  # beyond 5 sigma: the single timescale is rejected
    assert residuals[0] < -5 and residuals[1] > 5  # the 1/2 s and 2 s starts pull it both ways


def test_mu_s_stays_at_least_mu_k_for_every_rest_time():
    """A8.3: kinetic friction is at most static at every rest time, so the law starts at mu_k."""
    from engine.tier8_constraints.friction import SaturatingRepose
    from simulation.datasets.coulomb_repose import KINETIC_MU_K

    law = SaturatingRepose(KINETIC_MU_K, MU_INF_FIT, TAU_FIT)
    for t in (0.0, 1e-6, 0.1, 1.0, 60.0, 1e4):
        q = law.static_at(t)
        assert q.lower / 2 + q.upper / 2 >= KINETIC_MU_K - 1e-15  # A8.3 at this rest time

