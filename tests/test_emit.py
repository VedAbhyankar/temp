"""The emit stage: symbolic derivatives, the interval run-time, and the emitted step against the reference engine
(docs/project/plans/action_language.md, section 9)."""

import math
import shutil
from pathlib import Path

import pytest

from mathematics.analysis import symbolic as S
from simulation.language.codegen import emit, emit_runtime, emit_targets
from simulation.language import pipeline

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
    from tools.language import emit_check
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
    from tools.language import emit_check
    form, made = _emitted("worlds/action/catalog/BEAD_ON_A_HOOP.scene")
    assert made.method == "implicit-midpoint" and made.step is None
    made.stop_steps = 40
    done = emit_targets.run(made, "emitted-py")
    reference = emit_check.reference_states(form, 40, made)
    for k in range(40):
        for i in made.compare:
            assert done.states[k + 1][2 * i] <= reference[k][i] <= done.states[k + 1][2 * i + 1]


def _holds(name, backend="emitted-py"):
    """The reference's state after every step lies inside the back end's enclosure."""
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    from tools.language import emit_check
    form, made = _emitted(name)
    done = emit_targets.run(made, backend)
    steps = len(done.states) - 1
    reference = emit_check.reference_states(form, steps, made)
    for k in range(steps):
        state = done.states[k + 1]
        for i in made.compare:
            assert state[2 * i] <= reference[k][i] <= state[2 * i + 1], (k, made.state[i])
    return made, done


def test_a_body_with_no_mass_steps_by_euler_inside_the_emitted_step():
    made, done = _holds("worlds/tier0/BRAKING_CAR.scene")
    assert made.method == "scene"
    low, high = done.windows["w1"]
    assert low <= 4.999 and 5.001 <= high  # 30 m/s at 6 m/s^2 stops at 5 s


def test_a_body_with_a_mass_steps_by_its_action_inside_the_emitted_step():
    made, _ = _holds("worlds/tier2/CRATE_ON_THE_MOON.scene")
    assert any("by its action" in line for line in made.listing)


def test_bodies_in_gravitation_step_by_the_world_inside_the_emitted_step():
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    from tools.language import emit_check
    form, made = _emitted("tests/language/corpus/tier11c/GRAVITY_AT_LIGHT_SPEED.scene")
    assert any("stepped by the World (velocity verlet)" in line for line in made.listing)
    runner = emit_targets.PythonRunner(made)
    states, _ = runner.steps(runner.init(made.start), 20)
    reference = emit_check.reference_states(form, 20, made)
    for k in range(20):
        for i in made.compare:
            assert states[k][2 * i] <= reference[k][i] <= states[k][2 * i + 1], (k, made.state[i])


def _first_steps_hold(name, n=20):
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    from tools.language import emit_check
    form, made = _emitted(name)
    for backend in ("emitted-py", "emitted-c") if shutil.which("cc") else ("emitted-py",):
        runner = emit_targets.BACKENDS[backend][1](made)
        states, seen = runner.steps(runner.init(made.start), n)
        reference = emit_check.reference_states(form, n, made)
        for k in range(n):
            for i in made.compare:
                assert states[k][2 * i] <= reference[k][i] <= states[k][2 * i + 1], (backend, k, made.state[i])
            for o, r in made.observed_compare:
                assert seen[k][2 * o] <= reference[k][r] <= seen[k][2 * o + 1], (backend, k, made.observables[o])
    return made


def test_planets_with_a_radius_carry_a_guard_on_their_separation():
    made = _first_steps_hold("worlds/examples/EARTH_AND_MOON.scene")
    assert any(ins[0] == "guard" for ins in made.step.code)
    made.start[0] = made.start[made.state.index("Moon.x.x")]  # the Earth's centre on the Moon's: the guard fails
    made.start[1] = made.start[made.state.index("Moon.x.y")]
    runner = emit_targets.PythonRunner(made)
    with pytest.raises((ArithmeticError, ZeroDivisionError)):
        runner.steps(runner.init(made.start), 1)


def test_a_meeting_is_watched_on_the_gap_between_two_bodies():
    _, made = _emitted("worlds/tier0/ACHILLES_AND_THE_TORTOISE.scene")
    done = emit_targets.run(made, "emitted-py")
    assert all(window is not None for window in done.windows.values())
    assert any("-" in name for name in made.observables)


def test_gravitation_bent_to_an_inverse_cube_and_four_axes_hold_the_reference():
    made = _first_steps_hold("worlds/examples/THIRD_LAW_INVERSE_CUBE.scene")
    assert any("|^4" in line for line in made.listing)  # a = -G m d / r^4 for n = 3
    made = _first_steps_hold("worlds/tier5/FOUR_AXES_ORBITS.scene")
    assert any(".x.w" in name for name in made.state)


def test_a_force_that_ends_at_a_moment_starts_a_new_phase_of_the_step():
    made, done = _holds("worlds/tier2/SKATERS_PUSH_APART.scene")
    assert [first for first, _ in made.phases] == [0, 2000]  # the push ends at 0.5 s, after 2000 steps of 0.25 ms
    if shutil.which("cc"):
        c = emit_targets.run(made, "emitted-c")
        for i in made.compare:  # the C back end switches at the same step
            assert max(c.states[-1][2 * i], done.states[-1][2 * i]) <= min(c.states[-1][2 * i + 1],
                                                                           done.states[-1][2 * i + 1])


def test_a_scheduled_acceleration_adds_to_the_given_one_from_its_moment():
    made, done = _holds("worlds/tier0/TRIP.scene")
    assert [first for first, _ in made.phases] == [0, 1000, 3000]  # -2 m/s^2 from 10 s and -4 m/s^2 from 30 s
    low, high = done.windows["w1"]
    assert low <= 34.999 and 35.001 <= high  # 20 m/s at 30 s, then 2 - 2 - 4 = -4 m/s^2: at rest at 35 s
    made = _first_steps_hold("worlds/tier0/ROCKET.scene", 1100)  # 29.82 m/s^2 added until 10 s, then taken away
    assert [first for first, _ in made.phases] == [0, 1000]


def test_the_planet_switched_on_or_off_begins_a_phase_of_the_action_s_step():
    made, done = _holds("worlds/tier3/PULL_SWITCHED_ON_MID_FLIGHT.scene")
    assert [first for first, _ in made.phases] == [0, 1000]  # off from the start, on from 1 s after 1000 steps
    low, high = done.windows["w1"]
    assert low <= 2.0185 <= high  # rising at 10 m/s, free for 1 s, then 10 / g = 1.018 s more


def test_the_uniform_field_steps_by_the_action_and_by_the_world_s_named_integrator():
    made = _first_steps_hold("worlds/tier3/ZERO_OF_POTENTIAL.scene")
    assert any("by its action" in line for line in made.listing)
    made = _first_steps_hold("worlds/tier5/SYMPLECTIC_FALL.scene")
    assert any("stepped by the World (symplectic euler)" in line for line in made.listing)


def test_a_rayleigh_function_joins_euler_and_lagrange_under_rk4():
    made = _first_steps_hold("worlds/action/DAMPED_OSCILLATOR.scene", 200)
    assert made.method == "rk4" and any(line.startswith("R = ") for line in made.listing)
    assert made.observed_compare  # the reference's momenta p = m v, checked against the emitted p


def test_interval_trig_and_hyperbolic_intrinsics_enclose_exact_values():
    for x in (-2.0, -0.7, -0.05, 0.0, 0.35, 1.1):
        for width in (0.0, 1e-12, 0.15):
            lo, hi = x, x + width
            tl, th = emit_runtime.itan(lo, hi)
            if abs(x) < 1.2:
                for f in (0.0, 0.5, 1.0):
                    assert tl <= math.tan(lo + width * f) <= th
            al, ah = emit_runtime.iatan(lo, hi)
            shl, shh = emit_runtime.isinh(lo, hi)
            chl, chh = emit_runtime.icosh(lo, hi)
            thl, thh = emit_runtime.itanh(lo, hi)
            for f in (0.0, 0.5, 1.0):
                v = lo + width * f
                assert al <= math.atan(v) <= ah
                assert shl <= math.sinh(v) <= shh
                assert chl <= math.cosh(v) <= chh
                assert thl <= math.tanh(v) <= thh

    with pytest.raises(ZeroDivisionError):
        emit_runtime.itan(1.5, 1.7)  # crosses pi/2

    for yl, yh, xl, xh in ((0.5, 0.8, 0.4, 0.9), (0.2, 0.6, -0.9, -0.3), (-0.8, -0.2, -0.7, 0.5)):
        al, ah = emit_runtime.iatan2(yl, yh, xl, xh)
        for fy in (0.0, 0.5, 1.0):
            for fx in (0.0, 0.5, 1.0):
                assert al <= math.atan2(yl + (yh - yl) * fy, xl + (xh - xl) * fx) <= ah

    # Branch cut on the negative x-axis encloses [-pi, pi]
    bl, bh = emit_runtime.iatan2(-0.2, 0.2, -2.0, -1.0)
    assert bl <= -math.pi and bh >= math.pi
    with pytest.raises(ArithmeticError):
        emit_runtime.iatan2(-0.1, 0.1, -0.1, 0.1)


@pytest.mark.skipif(shutil.which("cc") is None, reason="no C compiler")
def test_four_dof_moving_mass_matrix_emits_to_python_c_and_wasm():
    import subprocess
    import tempfile

    # 4-link planar pendulum chain: dense 4x4 state-dependent mass matrix M(q)
    qs = [S.variable(f"q{i}") for i in range(4)]
    places = []
    cx, cy = S.ZERO, S.ZERO
    for i in range(4):
        cx = S.add(cx, S.sin(qs[i]))
        cy = S.subtract(cy, S.cos(qs[i]))
        places.append([cx, cy])
    vels = [emit.velocity(p, 4) for p in places]
    kinetic = S.add(*(S.multiply(S.number((1, 2)), emit._dot(v, v)) for v in vels))
    g = S.number(9.81)
    potential = S.add(*(S.multiply(g, p[1]) for p in places))

    model = emit.Model(
        names=[f"link{i}.theta" for i in range(4)],
        places=places,
        particles=[f"link{i}" for i in range(4)],
        potential=potential,
        kinetic=kinetic,
        start_q=[0.4, 0.3, -0.2, 0.15],
        start_rate=[0.0, 0.0, 0.0, 0.0],
        method="rk4",
    )
    made = emit.emit_rows(model, 0.002, "quadruple_pendulum")
    made.stop_steps = 50
    assert any(ins[0] == "lsolve" for ins in made.step.code)

    py_run = emit_targets.run(made, "emitted-py", enclosure="box")
    c_run = emit_targets.run(made, "emitted-c", enclosure="box")
    assert len(py_run.states) == 51 and len(c_run.states) == 51
    for i in range(8):
        pl, ph = py_run.states[-1][2 * i], py_run.states[-1][2 * i + 1]
        cl, ch = c_run.states[-1][2 * i], c_run.states[-1][2 * i + 1]
        assert max(pl, cl) <= min(ph, ch)
        assert ph - pl < 1e-8 and ch - cl < 1e-8

    # Mechanical energy E = T + U at t = 0 vs t = 0.1 s is conserved to RK4 O(h^4)
    def energy(st):
        env = {f"q{i}": 0.5 * (st[2 * i] + st[2 * i + 1]) for i in range(4)}
        env.update({f"v{i}": 0.5 * (st[2 * (4 + i)] + st[2 * (4 + i) + 1]) for i in range(4)})
        return S.evaluate(S.add(kinetic, potential), env)

    assert abs(energy(c_run.states[-1]) - energy(c_run.states[0])) < 1e-7

    # Verify wasm_source compiles cleanly under C99 strict warnings with zero errors
    wasm_c = emit_targets.wasm_source(made)
    with tempfile.NamedTemporaryFile(suffix=".c", mode="w", delete=False) as fh:
        fh.write(wasm_c)
        c_path = fh.name
    try:
        res = subprocess.run(
            ["cc", "-std=c99", "-Wall", "-Wextra", "-Wno-unused-function", "-fsyntax-only", c_path],
            capture_output=True,
            text=True,
        )
        assert res.returncode == 0, res.stderr
    finally:
        Path(c_path).unlink(missing_ok=True)
