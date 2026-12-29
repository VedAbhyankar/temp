"""The equation row's solver (simulation/field_equation.py): a field equation where no action is written, discretized
by central differences and stepped by the method of lines. Each test checks a law: the exact solution of the diffusion
equation, the conservation of the total, the moments the lattice keeps exactly, the order of the error in h, and the
integrator's stability limit."""

import math

import pytest

from mathematics.analysis import symbolic as S
from simulation.solvers import field_equation as FE
from simulation.solvers.field_world import FieldWorldError, Grid

D_SYM = FE.derivative_symbol


def _heat(cells, D=1e-3, s0=0.05, c=0.0, method="rk4", length=1.0):
    grid = Grid([-length], [length], [cells])
    rhs = S.multiply(S.number(D), S.variable(D_SYM("u", (2,))))
    if c:
        rhs = S.subtract(rhs, S.multiply(S.number(c), S.variable(D_SYM("u", (1,)))))
    return FE.FieldEquations(grid, {"u": (1, rhs)}, {"u": lambda x: math.exp(-x[0] ** 2 / (2 * s0 ** 2))},
                             method=method)


def test_the_central_weights_are_fornbergs():
    assert FE.central_weights(1)[1] == [-0.5, 0, 0.5]
    assert FE.central_weights(2)[1] == [1, -2, 1]
    assert FE.central_weights(4)[1] == [1, -4, 6, -4, 1]
    # every weight set sums to zero (a derivative of a constant), and the order-th moment is order!
    for n in range(1, 7):
        offs, ws = FE.central_weights(n)
        assert sum(ws) == 0
        assert sum(w * o ** n for o, w in zip(offs, ws)) == math.factorial(n)


def test_a_gaussian_spreads_as_the_exact_solution_and_its_error_falls_as_h_squared():
    D, s0, T = 1e-3, 0.05, 1.0
    errors = []
    for cells in (50, 100, 200):
        world = _heat(cells, D, s0)
        world.attach(0.01)
        world.advance(T)
        s2 = s0 ** 2 + 2 * D * world.t
        exact = [s0 / math.sqrt(s2) * math.exp(-world.grid.place(i)[0] ** 2 / (2 * s2)) for i in range(world.N)]
        errors.append(max(abs(a - b) for a, b in zip(world.values("u"), exact)))
        # the total of the Gaussian, s0 sqrt(2 pi), kept to rounding: the stencil's weights sum to zero
        assert abs(world.total("u") / (s0 * math.sqrt(2 * math.pi)) - 1) < 1e-13
    # the error is the discretization's h^2 term: halving h quarters it (the time step's error is far below)
    for a, b in zip(errors, errors[1:]):
        assert 3.8 < a / b < 4.3
    # the lattice keeps the second moment's law exactly, d M2 / dt = 2 D M0, so the width is sqrt(s0^2 + 2 D t)
    assert abs(world.width("u") / math.sqrt(s0 ** 2 + 2 * D * world.t) - 1) < 1e-12


def test_an_advected_packet_moves_at_the_flow_speed_and_spreads_by_diffusion():
    D, s0, c, T = 2e-4, 0.05, 0.2, 2.0
    world = _heat(200, D, s0, c)
    world.attach(0.005)
    world.advance(T)
    # sum_i x_i (u_(i+1) - u_(i-1)) / 2h = -M0: the central difference moves the mean at c exactly
    assert world.centre("u")[0] == pytest.approx(c * world.t, rel=1e-11)
    assert world.width("u") == pytest.approx(math.sqrt(s0 ** 2 + 2 * D * world.t), rel=1e-11)
    assert world.total("u") == pytest.approx(s0 * math.sqrt(2 * math.pi), rel=1e-13)


def test_a_reaction_term_grows_the_total_by_the_logistic_law():
    r, u0, T = 1.5, 0.05, 3.0
    grid = Grid([0.0], [1.0], [32])
    u = S.variable("u")
    rhs = S.add(S.multiply(S.number(1e-3), S.variable(D_SYM("u", (2,)))),
                S.multiply(S.number(r), u, S.subtract(S.number(1), u)))
    world = FE.FieldEquations(grid, {"u": (1, rhs)}, {"u": lambda x: u0})
    world.attach(0.01)
    world.advance(T)
    exact = 1 / (1 + (1 / u0 - 1) * math.exp(-r * world.t))
    assert world.total("u") == pytest.approx(exact, rel=1e-8)  # RK4's error at dt = 0.01, r dt = 0.015


def test_a_damped_wave_of_second_order_in_time_decays_at_the_telegraph_rate():
    # u_tt = c^2 u_xx - g u_t: a mode of wave number k decays as exp(-g t / 2) and turns at sqrt(c^2 k^2 - g^2/4)
    c, g, cells = 1.0, 0.4, 64
    grid = Grid([0.0], [1.0], [cells])
    k = 2 * math.pi
    rhs = S.subtract(S.multiply(S.number(c * c), S.variable(D_SYM("u", (2,)))),
                     S.multiply(S.number(g), S.variable(FE.rate_symbol("u"))))
    world = FE.FieldEquations(grid, {"u": (2, rhs)}, {"u": lambda x: math.cos(k * x[0])})
    h = 1.0 / cells
    lattice_k2 = (2 / h * math.sin(k * h / 2)) ** 2
    omega = math.sqrt(c * c * lattice_k2 - g * g / 4)
    world.attach(1e-3)
    world.advance(2.0)
    t = world.t
    amp = 2 / cells * sum(v * math.cos(k * i * h) for i, v in enumerate(world.values("u")))
    exact = math.exp(-g * t / 2) * (math.cos(omega * t) + g / (2 * omega) * math.sin(omega * t))
    assert amp == pytest.approx(exact, abs=1e-10)


def test_a_step_past_the_stability_limit_is_refused_and_one_below_it_runs():
    D, cells = 1e-3, 100
    h = 2.0 / cells
    lam = 4 * D / h ** 2  # the largest |lambda| of the three-point Laplacian
    rk4_limit = 2.785293563 / lam  # RK4's interval on the negative real axis
    assert _heat(cells, D).check_step(0.97 * rk4_limit / FE.MARGIN) > 0
    with pytest.raises(FieldWorldError, match="A10.38"):
        _heat(cells, D).check_step(1.0 * rk4_limit / FE.MARGIN * 1.005)
    euler = _heat(cells, D, method="forward-euler")
    euler.check_step(0.99 * h ** 2 / (2 * D) / FE.MARGIN)  # the classical limit dt <= h^2 / (2 D)
    with pytest.raises(FieldWorldError, match="A10.38"):
        euler.check_step(1.01 * h ** 2 / (2 * D))
    # pure advection: forward Euler amplifies every mode at any step; RK4 is stable below 2 sqrt(2) h / c
    with pytest.raises(FieldWorldError, match="A10.38"):
        _heat(cells, 0.0, c=1.0, method="forward-euler").check_step(1e-4)
    _heat(cells, 0.0, c=1.0).check_step(0.95 * 2 * math.sqrt(2) * h / FE.MARGIN)
    # implicit-midpoint and backward-euler are A-stable Newton-GMRES steppers; unknown names refuse (A10.37)
    assert _heat(cells, D, method="implicit-midpoint").check_step(10.0 * rk4_limit) > 0
    assert _heat(cells, D, method="backward-euler").check_step(10.0 * rk4_limit) > 0
    with pytest.raises(FieldWorldError, match="A10.37"):
        _heat(cells, method="unsupported-stepper")


def test_a_program_of_the_equation_row_runs_through_the_language():
    from simulation.language.analysis import answers, run
    from simulation.language import pipeline

    text = "\n".join([
        'scene "heat"', "", "let D = 1e-3 m^2/s", "let s0 = 0.05 m", "", "axes 1", "step 1e-2 s", "",
        "grid line", "  domain from -1 m to 1 m", "  cells 200", "  boundary periodic", "  section 1 m^2",
        "field u on line", "  start exp(-x^2 / (2 * s0^2))", "equation heat u.t = D * u.x.x", "",
        "stop at 1 s", "", "ask u.total", "ask u.width", ""])
    checked = pipeline.check(text, file="heat.scene")
    assert not checked.errors
    result = run.run(checked.form)
    total, width = answers.answer_questions(result, checked.form)
    assert total.label == "estimated"
    assert float(total.value.value) == pytest.approx(0.05 * math.sqrt(2 * math.pi), rel=1e-13)
    assert float(width.value.value) == pytest.approx(math.sqrt(0.05 ** 2 + 2e-3), rel=1e-12)
    bad = pipeline.check(text.replace("D * u.x.x", "D * u.x"), file="heat.scene")
    assert [e.code for e in bad.errors] == ["E441"]
