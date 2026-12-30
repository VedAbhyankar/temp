"""The euclidean row over a gauge field (simulation/gauge_ensemble.py): Wilson's lattice action sampled for u1, zN and
su2. In two dimensions the plaquettes of a gauge-fixed lattice are independent, so the mean plaquette is a one-plaquette
integral over the group: I1(beta)/I0(beta) for U(1), tanh(beta) for Z2, I2(beta)/I1(beta) for SU(2) (Gross and Witten,
Phys. Rev. D 21 (1980) 446), with finite-volume terms of order P^V, below 1e-20 here."""

import math
from pathlib import Path

import pytest

from mathematics.analysis import symbolic as S
from simulation.solvers.field_world import FieldWorldError
from simulation.solvers.gauge_ensemble import PLAQUETTE, GaugeEnsemble

ROOT = Path(__file__).resolve().parents[1]


def _bessel(n, x):
    """I_n(x) by its series sum (x/2)^(2k+n) / (k! (k+n)!)."""
    return math.fsum((x / 2) ** (2 * k + n) / (math.factorial(k) * math.factorial(k + n)) for k in range(60))


def _wilson(beta):
    return S.multiply(S.number(beta), S.add(S.number(1), S.multiply(S.number(-1), S.variable(PLAQUETTE))))


def _plaquette(group, beta, side, sweeps=1000, seed=1):
    ens = GaugeEnsemble(side, 2, group, _wilson(beta), 1.0, sweeps, 100, seed=seed)
    ens.run()
    return ens.estimate(ens.plaquettes)


@pytest.mark.parametrize("group, beta, exact", [
    ("u1", 2.0, _bessel(1, 2.0) / _bessel(0, 2.0)),
    ("z2", 0.8, math.tanh(0.8)),
    ("z4", 0.8, math.sinh(0.8) / (math.cosh(0.8) + 1)),
    ("su2", 2.0, _bessel(2, 2.0) / _bessel(1, 2.0)),
])
def test_the_mean_plaquette_of_two_dimensional_gauge_theories_is_the_exact_one(group, beta, exact):
    found = _plaquette(group, beta, 8)
    assert 0 < found.error < 0.01
    assert abs(found.mean - exact) < 4 * found.error, (found.mean, found.error, exact)


def test_the_language_samples_u1_on_a_torus():
    from simulation.language.analysis import answers
    from simulation.language import pipeline
    from simulation.language.analysis import run as language_run
    source = (ROOT / "worlds" / "general" / "U1_PLAQUETTE.scene").read_text()
    checked = pipeline.check(source, file="U1_PLAQUETTE.scene", folder=ROOT / "worlds" / "general")
    assert not checked.errors, checked.errors
    result = language_run.run(checked.form)
    assert result.ok, result.errors
    answer = answers.answer_questions(result, checked.form)[0]
    exact = _bessel(1, 2.0) / _bessel(0, 2.0)
    assert float(answer.value.lower) <= exact <= float(answer.value.upper)


def test_a_group_the_code_does_not_hold_and_an_action_of_another_reading_are_refused():
    with pytest.raises(FieldWorldError, match="A10.44"):
        GaugeEnsemble(4, 2, "su4", _wilson(1.0), 1.0, 100, 0)
    with pytest.raises(FieldWorldError, match="A10.44"):
        GaugeEnsemble(4, 1, "u1", _wilson(1.0), 1.0, 100, 0)
    with pytest.raises(FieldWorldError, match="A10.44"):
        GaugeEnsemble(4, 2, "u1", S.variable("phi"), 1.0, 100, 0)
