"""The euclidean row's sampler (simulation/field_ensemble.py): a lattice field weighted by exp(-S_E), sampled by
Metropolis's chain and estimated with its autocorrelation-aware errors. Each test checks a law: the free field's exact
lattice propagator, equipartition of the action over the modes, and the chain's reproducibility from its seed."""

import math

import pytest

from mathematics.analysis import symbolic as S
from physics.analytical import field_theory as FT
from simulation.solvers.field_ensemble import FieldEnsemble
from simulation.solvers.field_world import FieldWorldError, Grid


def _free(cells, m2, axes=1, sweeps=40000, seed=3, spacing=1.0):
    grid = Grid([0.0] * axes, [cells * spacing] * axes, [cells] * axes)
    phi = S.variable("phi")
    parts = [S.multiply(S.number(0.5), S.variable(FT.gradient("phi", k)), S.variable(FT.gradient("phi", k)))
             for k in range(axes)]
    density = S.add(*parts, S.multiply(S.number(0.5 * m2), phi, phi))
    return FieldEnsemble(grid, ["phi"], density, {"phi": lambda x: 0.0}, sweeps=sweeps, thermalise=2000, seed=seed)


def _propagator(cells, m2, r):
    """G(r) = (1/L) sum_k cos(k r) / (m^2 + 4 sin^2(k/2)), the free field's two-point function on a periodic lattice."""
    return sum(math.cos(2 * math.pi * k * r / cells) / (m2 + 4 * math.sin(math.pi * k / cells) ** 2)
               for k in range(cells)) / cells


def test_a_free_lattice_field_has_the_exact_propagator_and_half_a_unit_of_action_per_mode():
    cells, m2 = 32, 0.25
    ens = _free(cells, m2)
    ens.run()
    assert 0.35 < ens.acceptance < 0.65
    # equipartition: each of the N Gaussian modes holds 1/2 of S_E on average, so <S_E> = N / 2 exactly
    mean, err, tau, _w = ens.estimate(0)
    assert 0 < err < 0.2 and tau >= 0.5
    assert abs(mean - cells / 2) < 4 * err
    for r in (0, 1, 3, 8):
        mean, err, _t, _w = ens.estimate(ens.column("correlation", 0, r))
        assert abs(mean - _propagator(cells, m2, r)) < 4 * err, r
    # the 1D lattice's closed form: G(0) = coth(M L / 2) / (2 sinh M), cosh M = 1 + m^2 / 2
    M = math.acosh(1 + m2 / 2)
    assert _propagator(cells, m2, 0) == pytest.approx(1 / math.tanh(M * cells / 2) / (2 * math.sinh(M)), rel=1e-12)


def test_equipartition_holds_on_a_plane():
    ens = _free(12, 0.5, axes=2, sweeps=20000)
    mean, err, _t, _w = ens.estimate(0)
    assert abs(mean - 144 / 2) < 4 * err


def test_the_seed_reproduces_a_run_and_a_run_shorter_than_its_autocorrelation_is_refused():
    a, b = _free(16, 1.0, sweeps=2000, seed=11), _free(16, 1.0, sweeps=2000, seed=11)
    a.run()
    b.run()
    assert list(a.meas) == list(b.meas)
    c = _free(16, 1.0, sweeps=2000, seed=12)
    c.run()
    assert list(a.meas) != list(c.meas)
    slow = _free(64, 1e-6, sweeps=100, seed=1)  # a massless mode decorrelates over far more than 50 sweeps
    slow.thermalise = 0
    with pytest.raises(FieldWorldError, match="A10.40"):
        slow.estimate(slow.column("square"))
    with pytest.raises(FieldWorldError, match="A10.39"):
        _free(8, 1.0, sweeps=10)


def test_the_row_types_its_action_and_reads_no_rate():
    from simulation.language import pipeline

    text = "\n".join([
        'scene "free"', "", "axes 1", "step 1 s", "", "grid line", "  domain from 0 m to 32 m", "  cells 32",
        "  boundary periodic", "  section 1 m^2", "field phi on line", "  start 0",
        "euclidean free = (1 m^2 * phi.x^2 / 2 + phi^2 / 8) / (1 m^3)", "  sweeps 20000", "  thermalise 2000",
        "  seed 1", "", "stop at 1 s", "", "ask phi.action", ""])
    assert not pipeline.check(text, file="free.scene").errors
    wrong = pipeline.check(text.replace("/ (1 m^3)", "/ (1 m^2)"), file="free.scene")
    assert [e.code for e in wrong.errors] == ["E441"]
    rate = pipeline.check(text.replace("phi^2 / 8", "phi.t^2 * 1 s^2 / 8"), file="free.scene")
    assert [e.code for e in rate.errors] == ["E447"]
