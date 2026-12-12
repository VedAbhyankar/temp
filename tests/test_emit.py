"""The emit stage: symbolic derivatives, the interval run-time, and the emitted step against the reference engine
(docs/project/plans/action_language.md, section 9)."""

import math
import shutil
from pathlib import Path

import pytest

from mathematics import symbolic as S
from simulation.language import emit, emit_runtime, emit_targets, pipeline

ROOT = Path(__file__).resolve().parents[1]


def test_the_derivative_of_the_inverse_distance_is_the_pull():
    x, y = S.variable("x"), S.variable("y")
    u = S.divide(S.number(-3.0), S.sqrt(S.add(S.power(x, 2), S.power(y, 2))))
    force = S.negate(S.derivative(u, "x"))
    assert S.evaluate(force, {"x": 1.0, "y": 2.0}) == pytest.approx(-3.0 / 5.0 ** 1.5, rel=1e-15)


def test_a_rod_has_a_constant_mass_by_pythagoras():
    th, length = S.variable("th"), S.number(1.5)
    place = [S.multiply(length, S.sin(th)), S.negate(S.multiply(length, S.cos(th)))]
    mass = S.add(*(S.power(S.derivative(c, "th"), 2) for c in place))
    assert mass == S.number((9, 4))


def test_the_root_of_a_square_is_not_folded():
    x = S.variable("x")
    assert S.power(S.power(x, 2), (1, 2)) != x  # sqrt(x^2) = |x| (rule 5)


def test_every_float_constant_folds_exactly():
    assert S.multiply(S.number(0.1), S.number(3.0)) == S.number((3 * 3602879701896397, 36028797018963968))


def test_the_interval_sine_encloses_the_sine():
    for x in (0.0, 1e-9, 0.7, 1.5707963267948966, 3.0, -2.5, 40.0, 1000.3):
        for width in (0.0, 1e-12, 0.3):
            lo, hi = emit_runtime.isin(x, x + width)
            assert all(lo <= math.sin(x + width * f) <= hi for f in (0.0, 0.5, 1.0))
            lo, hi = emit_runtime.icos(x, x + width)
            assert all(lo <= math.cos(x + width * f) <= hi for f in (0.0, 0.5, 1.0))


def _emitted(name):
    path = ROOT / name
    checked = pipeline.check(path.read_text(encoding="utf-8"), file=str(path), folder=path.parent)
    return checked.form, emit.emit_form(checked.form, path.stem)


def test_the_emitted_rod_encloses_the_reference_and_its_turn():
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    import emit_check
    form, made = _emitted("worlds/action/ROD_PENDULUM.scene")
    done = emit_targets.run(made, "emitted-py")
    steps = len(done.states) - 1
    reference = emit_check.reference_states(form, steps, made)
    for k in range(steps):
        state = done.states[k + 1]
        for i in made.compare:
            assert state[2 * i] <= reference[k][i] <= state[2 * i + 1]
    low, high = done.windows["turn"]
    assert low <= 1.0290895128 and 1.0290895133 <= high  # the reference's window lies in the emitted step's


@pytest.mark.skipif(shutil.which("cc") is None, reason="no C compiler")
def test_the_c_back_end_agrees_with_the_python_back_end():
    _, made = _emitted("worlds/examples/DRIFT_PROTON_AND_ALPHA.scene")
    py, c = emit_targets.run(made, "emitted-py"), emit_targets.run(made, "emitted-c")
    for i in range(0, len(py.states[-1]), 2):  # the two enclosures meet
        assert max(py.states[-1][i], c.states[-1][i]) <= min(py.states[-1][i + 1], c.states[-1][i + 1])


def test_an_unknown_integrator_is_refused_with_its_reason():
    with pytest.raises(emit.NotEmitted, match="forward-euler"):
        emit.equations(emit.Model(["a"], [], [], S.ZERO, method="forward-euler"))


@pytest.mark.skipif(shutil.which("cc") is None, reason="no C compiler")
def test_lohner_keeps_the_orbit_narrow_where_the_box_wraps():
    _, made = _emitted("worlds/action/KEPLER_ORBIT.scene")
    widths = {}
    for enclosure in ("box", "lohner"):
        last = emit_targets.run(made, "emitted-c", enclosure=enclosure).states[-1]
        widths[enclosure] = max(last[2 * i + 1] - last[2 * i] for i in made.compare)
    assert widths["lohner"] < 1e-6 * widths["box"]


@pytest.mark.skipif(shutil.which("cc") is None, reason="no C compiler")
def test_the_chaotic_pendulum_loses_its_frame_and_the_regular_ones_keep_theirs():
    _, made = _emitted("worlds/action/DRIVEN_PENDULUM.scene")
    assert made.blocks() == [[0, 3], [1, 4], [2, 5]]
    found = emit_targets.run(made, "emitted-c").lyapunov()
    assert [lost is None for _, _, lost in found] == [True, True, False]
    assert found[2][1] > 5 * max(found[0][1], found[1][1])


def test_the_implicit_hoop_encloses_the_reference_by_krawczyk():
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    import emit_check
    form, made = _emitted("worlds/action/catalog/BEAD_ON_A_HOOP.scene")
    assert made.method == "implicit-midpoint" and made.step is None
    made.stop_steps = 40
    done = emit_targets.run(made, "emitted-py")
    reference = emit_check.reference_states(form, 40, made)
    for k in range(40):
        for i in made.compare:
            assert done.states[k + 1][2 * i] <= reference[k][i] <= done.states[k + 1][2 * i + 1]
