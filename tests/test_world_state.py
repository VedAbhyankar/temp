"""Tests for codegen, WorldState, WorldRunner, emit_form field/equation refusal, and Tier 14a speed."""

from __future__ import annotations

import ctypes
import json
import math
import shutil
import tempfile
import time
from pathlib import Path

from mathematics.analysis import symbolic as S
from mathematics.core.quantity import DIMENSIONLESS, METRE, Quantity
from physics.analytical import field_theory as FT
from physics.analytical.coordinates import Coordinates
from physics.analytical.lagrangian import LagrangianSystem
from physics.quantum.waves.constants import ELECTRON_MASS, HBAR
from physics.quantum.waves.grid import Grid as WaveGrid
from physics.quantum.waves.schrodinger import crank_nicolson_step_with_bound, evolve_bounded
from simulation.solvers import codegen
from simulation.mechanics import wave_runs
from simulation.solvers.equation_world import EquationWorld, Variable
from simulation.solvers.field_equation import FieldEquations, derivative_symbol
from simulation.solvers.field_world import FieldWorld, Grid as FieldGrid
from simulation.language.codegen import emit, emit_targets
from simulation.language import pipeline
from simulation.solvers.state import (
    ActionTerm,
    CouplingTerm,
    EquationTerm,
    FieldEquationTerm,
    FieldTerm,
    WorldRunner,
    WorldState,
)


def _assert_close(actual: float, expected: float, *, rel: float = 1e-6, abs_tol: float = 1e-12):
    tol = max(abs_tol, rel * max(abs(actual), abs(expected)))
    assert abs(actual - expected) <= tol, f"{actual!r} != {expected!r} (tol={tol!r})"


def test_codegen_compiles_interval_kernel_and_caches_builds():
    assert shutil.which("cc") is not None, "a C99 compiler is needed"
    assert emit_targets.FLAGS == codegen.INTERVAL_FLAGS
    assert "-frounding-math" in codegen.INTERVAL_FLAGS
    assert "-fno-fast-math" in codegen.INTERVAL_FLAGS
    assert "-ffp-contract=off" in codegen.INTERVAL_FLAGS

    source = r"""
#include <fenv.h>
#pragma STDC FENV_ACCESS ON
void add_enclose(double a, double b, double *out) {
  int saved = fegetround();
  fesetround(FE_UPWARD);
  out[0] = -((-a) - b);
  out[1] = a + b;
  fesetround(saved);
}
"""
    with tempfile.TemporaryDirectory() as tmp:
        before = codegen.cache_stats()
        lib1 = codegen.build_interval_library(source, cache_dir=tmp)
        mid = codegen.cache_stats()
        lib2 = codegen.build_interval_library(source, cache_dir=tmp)
        after = codegen.cache_stats()

        assert mid["compiles"] == before["compiles"] + 1
        assert after["compiles"] == mid["compiles"]
        assert after["hits"] >= mid["hits"] + 1
        assert lib1 is lib2

        lib1.add_enclose.argtypes = [ctypes.c_double, ctypes.c_double, ctypes.POINTER(ctypes.c_double)]
        out = (ctypes.c_double * 2)()
        lib1.add_enclose(1.0, 1e-16, out)
        # 1.0 + 1e-16 lies strictly between 1.0 and nextafter(1.0, +inf), so lo <= 1.0 < hi.
        assert out[0] <= 1.0 < out[1], f"interval bounds failed: ({out[0]!r}, {out[1]!r})"

        float_src = "double sq(double x) { return x * x; }\n"
        flib = codegen.build_float_library(float_src, openmp=False, cache_dir=tmp)
        flib.sq.argtypes = [ctypes.c_double]
        flib.sq.restype = ctypes.c_double
        _assert_close(flib.sq(3.5), 12.25, rel=1e-15)


def _harmonic_oscillator(mass: float = 2.0, stiffness: float = 8.0) -> LagrangianSystem:
    coords = Coordinates(("x", METRE))

    def kinetic(q, q_dot, t, p):
        return 0.5 * p.m * q_dot[0] * q_dot[0]

    def potential(q, t, p):
        return 0.5 * p.k * q[0] * q[0]

    return LagrangianSystem(
        coords,
        {"m": mass, "k": stiffness},
        potential,
        kinetic=kinetic,
        masses=("m",),
        name="oscillator",
    )


def test_world_runner_evolves_oscillator_pde_and_ode_on_one_state_and_clock():
    # 1. Mechanical harmonic oscillator: m = 2, k = 8 -> omega = 2 rad/s, E = 4 J.
    osc_system = _harmonic_oscillator(mass=2.0, stiffness=8.0)
    osc_term = ActionTerm("oscillator", osc_system, initial_q=[1.0], initial_v=[0.0])

    # 2. 1D periodic diffusion PDE: u_t = D u_xx, u(x, 0) = sin(x), D = 0.05.
    diff_coeff = 0.05
    cells = 32
    grid = FieldGrid([0.0], [2.0 * math.pi], [cells], boundary="periodic")
    u_xx = S.variable(derivative_symbol("u", (2,)))
    pde = FieldEquations(
        grid,
        {"u": (1, S.multiply(S.number(diff_coeff), u_xx))},
        {"u": lambda x: math.sin(x[0])},
        method="rk4",
        name="diffusion",
    )
    pde_term = FieldEquationTerm("heat", pde)

    # 3. Scalar ODE + algebraic variable: dN/dt = -0.5 N, R - 0.5 N = 0.
    lam = 0.5
    ode = EquationWorld(
        [
            Variable("N", 10.0, DIMENSIONLESS),
            Variable("R", 5.0, DIMENSIONLESS),
        ],
        {"N": S.multiply(S.number(-lam), S.variable("v_N"))},
        [S.subtract(S.variable("v_R"), S.multiply(S.number(lam), S.variable("v_N")))],
        [],
        "time",
        name="decay",
    )
    ode_term = EquationTerm("decay", ode)

    state = WorldState()
    runner = WorldRunner(state, [osc_term, pde_term, ode_term], splitting="strang")
    trace = runner.run(steps=40, dt=0.025)

    assert len(trace) == 41
    _assert_close(state.t, 1.0, rel=1e-12)

    # Mechanical oscillator checks.
    omega = 2.0
    _assert_close(state.coords["oscillator"][0], math.cos(omega * 1.0), rel=5e-3)
    _assert_close(state.velocities["oscillator"][0], -omega * math.sin(omega * 1.0), rel=5e-3)
    _assert_close(runner.total_energy(), 4.0, rel=1e-3)

    # 1D diffusion PDE checks: discrete decay rate k_disc^2 = 2 (1 - cos h) / h^2 and conserved integral.
    h = grid.h[0]
    k_disc_sq = 2.0 * (1.0 - math.cos(h)) / (h * h)
    expected_peak = math.exp(-diff_coeff * k_disc_sq * 1.0)
    actual_peak = max(state.fields["heat"].components["u"])
    _assert_close(actual_peak, expected_peak, rel=1e-5)
    integral = sum(state.fields["heat"].components["u"]) * h
    assert abs(integral) < 1e-12

    # Scalar ODE and algebraic variable checks.
    expected_n = 10.0 * math.exp(-lam * 1.0)
    _assert_close(state.scalars["N"], expected_n, rel=1e-9)
    _assert_close(state.scalars["R"], lam * expected_n, rel=1e-9)

    # Snapshot must be clean UI-agnostic JSON-serializable plain data.
    snap = runner.snapshot()
    encoded = json.dumps(snap)
    assert "oscillator" in encoded and "heat" in encoded and "N" in encoded


def test_field_term_evolves_lagrangian_field_world_and_conserves_energy():
    grid = FieldGrid([0.0], [2.0 * math.pi], [24], boundary="periodic")
    phi = S.variable("phi")
    phi_t = S.variable(FT.velocity("phi"))
    phi_x = S.variable(FT.gradient("phi", 0))
    half = S.number((1, 2))
    density = S.subtract(
        S.multiply(half, S.power(phi_t, 2)),
        S.add(S.multiply(half, S.power(phi_x, 2)), S.multiply(half, S.power(phi, 2))),
    )
    fw = FieldWorld(
        grid,
        ["phi"],
        density,
        start={"phi": lambda x: math.sin(x[0])},
        rate={"phi": lambda x: 0.0},
        name="klein_gordon",
    )
    term = FieldTerm("wave", fw)
    state = WorldState()
    runner = WorldRunner(state, [term], splitting="strang")
    e0 = runner.total_energy()
    runner.run(steps=60, dt=0.02)
    e1 = runner.total_energy()
    _assert_close(e1, e0, rel=1e-3)
    assert len(state.fields["wave"].components["phi"]) == 24
    assert len(state.fields["wave"].rates["phi"]) == 24


def test_bidirectional_coupling_conserves_total_energy_across_particle_field_and_reservoir():
    # Mechanical oscillator: m = 1, k = 1, E_0 = 0.5 J.
    osc_system = _harmonic_oscillator(mass=1.0, stiffness=1.0)
    osc_term = ActionTerm("particle", osc_system, initial_q=[1.0], initial_v=[0.0])

    # 1D massless scalar wave field on a periodic ring of 16 cells, h = 1.0, starting at rest.
    cells = 16
    grid = FieldGrid([0.0], [float(cells)], [cells], boundary="periodic")
    phi_t = S.variable(FT.velocity("phi"))
    phi_x = S.variable(FT.gradient("phi", 0))
    half = S.number((1, 2))
    density = S.subtract(S.multiply(half, S.power(phi_t, 2)), S.multiply(half, S.power(phi_x, 2)))
    fw = FieldWorld(
        grid,
        ["phi"],
        density,
        start={"phi": lambda x: 0.0},
        rate={"phi": lambda x: 0.0},
        name="wave",
    )
    field_term = FieldTerm("field", fw)

    # Reversible two-way particle-field coupling H_int = g * q * phi[0] and viscous thermal bath.
    g = 0.6
    gamma = 0.25
    heat_capacity = 10.0

    def interaction_step(state: WorldState, dt: float) -> None:
        m = state.masses["particle"]
        q = state.coords["particle"][0]
        slot = state.fields["field"]
        h = slot.grid.h[0]
        phi0 = slot.components["phi"][0]
        # Exact symplectic kick of H_int = g * q * phi[0]: d(m v)/dt = -g phi[0], d(h phidot[0])/dt = -g q.
        state.velocities["particle"][0] -= dt * (g / m) * phi0
        slot.rates["phi"][0] -= dt * (g / h) * q

    def interaction_energy(state: WorldState) -> float:
        return g * state.coords["particle"][0] * state.fields["field"].components["phi"][0]

    def bath_step(state: WorldState, dt: float) -> None:
        m = state.masses["particle"]
        v = state.velocities["particle"][0]
        v_new = v * math.exp(-gamma * dt)
        dq_heat = 0.5 * m * (v * v - v_new * v_new)
        t_before = state.scalars["T_bath"]
        t_after = t_before + dq_heat / heat_capacity
        t_mid = 0.5 * (t_before + t_after)
        state.velocities["particle"][0] = v_new
        state.scalars["T_bath"] = t_after
        state.reservoirs["thermal"] += dq_heat
        state.reservoirs["entropy"] += dq_heat / t_mid

    def bath_energy(state: WorldState) -> float:
        return state.reservoirs["thermal"]

    interaction = CouplingTerm("particle_field", interaction_step, energy_fn=interaction_energy)
    bath = CouplingTerm("thermal_bath", bath_step, energy_fn=bath_energy)

    state = WorldState(
        scalars={"T_bath": 300.0},
        reservoirs={"thermal": 0.0, "entropy": 0.0},
    )
    runner = WorldRunner(state, [osc_term, field_term, interaction, bath], splitting="strang")
    e0 = runner.total_energy()
    _assert_close(e0, 0.5, rel=1e-12)

    runner.run(steps=200, dt=0.02)
    energies = runner.energies()
    e_final = runner.total_energy()

    # Field gains wave energy from particle, thermal reservoir gains heat, entropy rises, total E is conserved.
    assert energies["field"] > 0.01, f"field received too little energy: {energies}"
    assert state.reservoirs["thermal"] > 0.05, f"reservoir received too little heat: {state.reservoirs}"
    assert state.scalars["T_bath"] > 300.0
    assert state.reservoirs["entropy"] > 0.0
    _assert_close(e_final, e0, rel=1e-4)


def test_strang_splitting_converges_second_order_vs_lie_trotter_first_order():
    # Non-commuting 2x2 linear system y' = (A + B) y with A = [[0, 1], [-2, 0]], B = [[0, 0], [0, -1]].
    # Exact solution from y(0) = (1, 0): eigenvalues (-1 +- i sqrt(7)) / 2.
    omega_exact = math.sqrt(7.0) / 2.0
    t_end = 1.0
    exact_q = math.exp(-0.5 * t_end) * (
        math.cos(omega_exact * t_end) + math.sin(omega_exact * t_end) / (2.0 * omega_exact)
    )
    exact_v = -2.0 * math.exp(-0.5 * t_end) * math.sin(omega_exact * t_end) / omega_exact

    omega_a = math.sqrt(2.0)

    def step_a(q, v, t, dt):
        c, s = math.cos(omega_a * dt), math.sin(omega_a * dt)
        return [q[0] * c + (v[0] / omega_a) * s], [-omega_a * q[0] * s + v[0] * c]

    def step_b(state: WorldState, dt: float) -> None:
        state.velocities["y"][0] *= math.exp(-dt)

    errors = {"lie_trotter": [], "strang": []}
    for splitting in ("lie_trotter", "strang"):
        for steps in (20, 40, 80):
            dt = t_end / steps
            state = WorldState(coords={"y": [1.0]}, velocities={"y": [0.0]})
            term_a = ActionTerm("rot", coord_key="y", stepper=step_a)
            term_b = CouplingTerm("damp", step_b)
            runner = WorldRunner(state, [term_a, term_b], splitting=splitting)
            runner.run(steps=steps, dt=dt, record_every=0)
            err = math.hypot(state.coords["y"][0] - exact_q, state.velocities["y"][0] - exact_v)
            errors[splitting].append(err)

    lt_r1 = errors["lie_trotter"][0] / errors["lie_trotter"][1]
    lt_r2 = errors["lie_trotter"][1] / errors["lie_trotter"][2]
    st_r1 = errors["strang"][0] / errors["strang"][1]
    st_r2 = errors["strang"][1] / errors["strang"][2]

    assert 1.85 < lt_r1 < 2.15 and 1.9 < lt_r2 < 2.1, f"Lie-Trotter ratios: {lt_r1}, {lt_r2}"
    assert 3.85 < st_r1 < 4.15 and 3.9 < st_r2 < 4.1, f"Strang ratios: {st_r1}, {st_r2}"
    assert errors["strang"][-1] < 0.05 * errors["lie_trotter"][-1]


def test_schrodinger_evolve_bounded_matches_step_by_step_and_runs_faster():
    mass = ELECTRON_MASS.value
    nm = 1e-9
    n = 31
    dx = 0.2 * nm
    grid = WaveGrid(-0.5 * (n - 1) * dx, dx, n)
    points = grid.points()
    # Nonzero harmonic potential so every diagonal band entry is distinct.
    omega = 1e14
    potential = [0.5 * mass * omega * omega * x * x for x in points]
    sigma = 1.0 * nm
    k0 = 2.0 / nm
    psi0 = [
        math.exp(-(x * x) / (4.0 * sigma * sigma)) * complex(math.cos(k0 * x), math.sin(k0 * x))
        for x in points
    ]
    dt = 2.0 * mass * sigma * sigma / HBAR.value / 500.0
    steps = 5

    # Reference step-by-step via crank_nicolson_step_with_bound.
    ref_psi = list(psi0)
    ref_radius = 0.0
    ref_history = [(0, ref_psi, ref_radius)]
    for k in range(1, steps + 1):
        ref_psi, bound = crank_nicolson_step_with_bound(grid, ref_psi, potential, mass, dt)
        ref_radius = (Quantity(ref_radius) + Quantity(bound)).upper
        ref_history.append((k, ref_psi, ref_radius))

    fast_history = list(evolve_bounded(grid, list(psi0), potential, mass, dt, steps))
    assert len(fast_history) == len(ref_history)
    for (k_f, psi_f, rad_f), (k_r, psi_r, rad_r) in zip(fast_history, ref_history):
        assert k_f == k_r
        assert psi_f == psi_r, f"wave function differed at step {k_f}"
        assert rad_f == rad_r, f"error bound differed at step {k_f}: {rad_f!r} != {rad_r!r}"

    # Timing check on a slightly larger benchmark (n=51, steps=20).
    nb = 51
    grid_b = WaveGrid(-0.5 * (nb - 1) * dx, dx, nb)
    pot_b = [0.5 * mass * omega * omega * x * x for x in grid_b.points()]
    psi_b = [
        math.exp(-(x * x) / (4.0 * sigma * sigma)) * complex(math.cos(k0 * x), math.sin(k0 * x))
        for x in grid_b.points()
    ]
    bench_steps = 20

    t0 = time.perf_counter()
    p = list(psi_b)
    r = 0.0
    for _ in range(bench_steps):
        p, b = crank_nicolson_step_with_bound(grid_b, p, pot_b, mass, dt)
        r = (Quantity(r) + Quantity(b)).upper
    t_ref = time.perf_counter() - t0

    t1 = time.perf_counter()
    last_psi, last_r = None, 0.0
    for _, last_psi, last_r in evolve_bounded(grid_b, list(psi_b), pot_b, mass, dt, bench_steps):
        pass
    t_fast = time.perf_counter() - t1

    assert last_psi == p and last_r == r
    assert t_fast < t_ref, f"evolve_bounded ({t_fast:.4f}s) slower than baseline ({t_ref:.4f}s)"


def test_wave_runs_exposes_lru_cache_controls():
    assert callable(getattr(wave_runs.free_packet, "cache_info", None))
    assert callable(getattr(wave_runs.free_packet, "cache_clear", None))
    assert callable(getattr(wave_runs.box_levels, "cache_info", None))
    assert callable(getattr(wave_runs.box_levels, "cache_clear", None))


def test_emit_form_refuses_field_and_equation_systems_clearly():
    root = Path(__file__).resolve().parents[1]
    cases = (
        ("worlds/fields/KLEIN_GORDON_DISPERSION.scene", "add_field_system", "field_world"),
        ("worlds/fields/DAMPED_STRING_TELEGRAPH.scene", "add_field_system", "field_equation"),
        ("worlds/equations/RADON_INGROWTH.scene", "add_equation_system", "equation_world"),
    )
    for rel_path, call_name, backend in cases:
        path = root / rel_path
        checked = pipeline.check(path.read_text(encoding="utf-8"), file=str(path), folder=path.parent)
        assert not checked.errors, f"{rel_path} failed check: {checked.errors}"
        try:
            emit.emit_form(checked.form, path.stem)
        except emit.NotEmitted as err:
            msg = str(err)
            assert call_name in msg, msg
            assert backend in msg, msg
            assert "has no place in the action yet" not in msg, msg
        else:
            raise AssertionError(f"emit_form accepted {rel_path}")


ALL_TESTS = (
    test_codegen_compiles_interval_kernel_and_caches_builds,
    test_world_runner_evolves_oscillator_pde_and_ode_on_one_state_and_clock,
    test_field_term_evolves_lagrangian_field_world_and_conserves_energy,
    test_bidirectional_coupling_conserves_total_energy_across_particle_field_and_reservoir,
    test_strang_splitting_converges_second_order_vs_lie_trotter_first_order,
    test_schrodinger_evolve_bounded_matches_step_by_step_and_runs_faster,
    test_wave_runs_exposes_lru_cache_controls,
    test_emit_form_refuses_field_and_equation_systems_clearly,
)


if __name__ == "__main__":
    for fn in ALL_TESTS:
        t0 = time.perf_counter()
        fn()
        dt_ms = (time.perf_counter() - t0) * 1000.0
        print(f"PASS {fn.__name__} ({dt_ms:.1f} ms)")
    print(f"All {len(ALL_TESTS)} tests passed.")
