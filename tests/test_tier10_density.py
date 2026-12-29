"""The density row's solver (physics/analytical/field_theory.py, simulation/field_world.py): fields from their
Lagrangian density, discretized variationally, stepped alone and with bodies. Each test checks a law against its
exact or discrete form."""

import math

import pytest

from mathematics.analysis import symbolic as S
from physics.analytical import field_theory as FT
from physics.electromagnetism.fields_that_move.yee import LIGHT, MU0, YeeGrid
from simulation.solvers import field_world as FW

v, num, M, A = S.variable, S.number, S.multiply, S.add


def klein_gordon(c, mu):
    return A(M(num(0.5), v("dt_phi"), v("dt_phi")), M(num(-0.5 * c * c), v("dx_phi"), v("dx_phi")),
             M(num(-0.5 * mu * mu), v("phi"), v("phi")))


def test_the_klein_gordon_run_follows_the_lattice_dispersion_and_the_continuums_within_its_model_error():
    c, mu, length, cells = 1.0, 3.0, 1.0, 64
    h = length / cells
    for n in (1, 8):
        k = 2 * math.pi * n / length
        world = FW.FieldWorld(FW.Grid([0.0], [length], [cells]), ["phi"], klein_gordon(c, mu),
                              {"phi": lambda x: math.cos(k * x[0])})
        dt = 0.2 * h
        world.check_step(dt)
        amp, crossings = None, []
        for _ in range(3000):
            before = sum(world.f[i] * math.cos(k * i * h) for i in range(cells))
            world.step(dt)
            after = sum(world.f[i] * math.cos(k * i * h) for i in range(cells))
            if before * after < 0:
                crossings.append(world.t - dt + dt * before / (before - after))
        omega = math.pi * (len(crossings) - 1) / (crossings[-1] - crossings[0])
        lattice = 2 / dt * math.asin(dt / 2 * math.sqrt(4 * c * c / h / h * math.sin(k * h / 2) ** 2 + mu * mu))
        continuum = math.sqrt(c * c * k * k + mu * mu)
        assert abs(omega / lattice - 1) < 1e-6
        # the first omitted term of the lattice's expansion, -(c k)^2 (k h)^2 / 24 over omega^2, bounds the gap
        assert abs(lattice / continuum - 1) <= 1.2 * (c * k) ** 2 * (k * h) ** 2 / 24 / continuum ** 2 + 1e-4


def _sturm_eigenvalues(diag, off, count):
    """The lowest eigenvalues of a symmetric tridiagonal matrix by bisection on Sturm's count."""
    lo, hi = min(diag) - 2 * abs(off), max(diag) + 2 * abs(off)

    def below(x):
        n, d = 0, 1.0
        for i, a in enumerate(diag):
            d = a - x - (off * off / d if i else 0.0)
            if d == 0.0:
                d = 1e-300
            n += d < 0
        return n

    out = []
    for j in range(count):
        a, b = lo, hi
        for _ in range(200):
            m = 0.5 * (a + b)
            if below(m) > j:
                b = m
            else:
                a = m
        out.append(0.5 * (a + b))
    return out


def test_schrodingers_levels_in_a_harmonic_well_are_the_runs_spectrum():
    hbar = m = w = 1.0
    u, wv, x = v("u"), v("w"), v("coord_x")
    L = A(M(num(hbar), wv, v("dt_u")), M(num(-hbar), u, v("dt_w")),
          M(num(-hbar * hbar / (2 * m)), A(M(v("dx_u"), v("dx_u")), M(v("dx_w"), v("dx_w")))),
          M(num(-0.5 * m * w * w), x, x, A(M(u, u), M(wv, wv))))
    cells, half = 120, 8.0
    grid = FW.Grid([-half], [half], [cells], "fixed")
    world = FW.FieldWorld(grid, ["u", "w"], L, {"u": lambda p: math.exp(-(p[0] - 1.5) ** 2 / 2)})
    assert world.method == "first order"
    dt, every = 0.005, 4
    FW._start_recording(world)
    norm0 = world.norm()
    for _ in range(2000):
        world.run_steps(dt, every)
        FW._record(world)
    assert abs(world.norm() / norm0 - 1) < 1e-12  # the midpoint rule keeps the norm, a quadratic invariant
    peaks = [p for p, _gap in FW.spectrum(world.correlation, dt * every)]
    h = 2 * half / cells
    nodes = [-half + i * h for i in range(1, cells)]
    discrete = _sturm_eigenvalues([hbar ** 2 / (m * h * h) + 0.5 * m * w * w * p * p for p in nodes],
                                  -hbar ** 2 / (2 * m * h * h), 4)
    for n, energy in enumerate(discrete):
        stepped = 2 / dt * math.atan(energy * dt / (2 * hbar))  # the midpoint rule's phase per step
        found = min(peaks, key=lambda p: abs(p - stepped))
        assert abs(found / stepped - 1) < 2e-4
        exact = hbar * w * (n + 0.5)
        # the lattice's first omitted term, -(h^2 / 24) <p^4> / m, <p^4> = 3 (2 n^2 + 2 n + 1) / 4 in these units
        assert abs(energy - exact) <= 1.2 * h * h / 24 * 0.75 * (2 * n * n + 2 * n + 1) + 1e-6


def test_maxwells_density_steps_as_the_yee_grid():
    eps0 = 1 / (MU0 * LIGHT ** 2)
    cells, h = 200, 1e-2
    L = A(M(num(eps0 / 2), v("dt_Az"), v("dt_Az")), M(num(-1 / (2 * MU0)), v("dx_Az"), v("dx_Az")))
    profile = lambda x: math.exp(-((x - 1.0) / 0.1) ** 2)  # noqa: E731
    world = FW.FieldWorld(FW.Grid([0.0], [cells * h], [cells]), ["Az"], L, {"Az": lambda p: profile(p[0])})
    yee = YeeGrid((cells,), h, 0.5, boundary="periodic", polarization="across")
    yee.paint("E", 2, lambda p: profile(p[0]))
    yee.start_at_rest()
    for _ in range(500):
        yee.step()
    world.run_steps(yee.dt, 500)
    # the density's leapfrog and Yee's obey one recurrence, A^(n+1) - 2 A^n + A^(n-1) = S^2 D+D- A^n
    assert max(abs(world.f[i] - yee.E[2][i]) for i in range(cells)) < 1e-13


def test_a_charged_sheet_is_damped_by_its_own_radiation_at_the_exact_rate():
    eps0, c = 1 / (MU0 * LIGHT ** 2), LIGHT
    h, cells, mass = 1.0, 400, 1e-9
    om0, gamma = 0.1 * c / h, 0.005 * c / h
    q = math.sqrt(4 * mass * gamma / (MU0 * c))  # gamma = mu0 c q^2 / (4 m A), A = 1 m^2
    L = A(M(num(eps0 / 2), v("dt_Ay"), v("dt_Ay")), M(num(-1 / (2 * MU0)), v("dx_Ay"), v("dx_Ay")))
    terms = [M(num(-0.5 * mass * om0 ** 2), v("X_Sheet_1"), v("X_Sheet_1")),
             M(num(q), v("V_Sheet_1"), v("S_Ay_Sheet"))]
    world = FW.FieldWorld(FW.Grid([-cells * h / 2], [cells * h / 2], [cells], "fixed"), ["Ay"], L, {},
                          bodies=[FW.Body("Sheet", mass, [0.3, 1e-3], [0.0, 0.0])], terms=terms, axes=2)
    assert world.method == "midpoint"
    dt = 0.5 * h / c
    energy = world.energy()
    peaks, last = [], (None, None)
    for _ in range(int(0.9 * cells * h / c / dt)):  # before the echo from the walls returns
        world.step(dt)
        y = world.X[1]
        if last[0] is not None and last[1] > last[0] and last[1] > y:
            peaks.append((world.t - dt, last[1]))
        last = (last[1], y)
    assert abs(world.energy() / energy - 1) < 1e-10  # field and sheet together keep the energy
    (t1, y1), (t2, y2) = peaks[1], peaks[-1]
    rate = math.log(y1 / y2) / (t2 - t1)
    assert abs(rate / gamma - 1) < 3e-3


def test_a_component_with_no_rate_is_refused_and_a_step_past_the_leapfrogs_limit_is_refused():
    with pytest.raises(FT.FieldTheoryError) as refused:
        FT.Density(A(M(v("dx_a"), v("dx_a")), M(v("dt_b"), v("dt_b"))), ["a", "b"], 1)
    assert refused.value.code == "FT5"
    world = FW.FieldWorld(FW.Grid([0.0], [1.0], [32]), ["phi"], klein_gordon(1.0, 0.0),
                          {"phi": lambda x: math.sin(2 * math.pi * x[0])})
    with pytest.raises(FW.FieldWorldError) as unstable:
        world.check_step(1.0 / 32)  # dt omega_max = 2 at c dt = h: the leapfrog's edge
    assert unstable.value.code == "A10.35"
