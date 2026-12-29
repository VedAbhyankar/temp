"""Physics verification tests for C99 2D Navier-Stokes Chorin projection and 1D/2D Crank-Nicolson quantum solvers."""

from __future__ import annotations

import math

import pytest

from simulation.solvers.field_grid import FieldWorldError
from simulation.solvers.fluid_projection import FluidProjection2D, lid_cavity, taylor_green
from simulation.solvers.quantum_c99 import (
    QuantumWave1D,
    QuantumWave2D,
    gaussian_packet_1d,
    gaussian_packet_2d,
)
from simulation.solvers.state import FluidProjectionTerm, WorldRunner, WorldState


def test_taylor_green_vortex_exact_decay_divergence_and_convergence():
    """Verify exact Taylor-Green exponential energy decay, zero divergence, O(h^2) convergence, and C99/Python parity."""
    L = 2.0 * math.pi
    nu = 0.05
    u0 = 1.0
    k = 2.0 * math.pi / L
    t_end = 0.4

    # C99 vs pure-Python parity on 16x16 grid
    fg_c = taylor_green(16, 16, L=L, nu=nu, u0=u0, backend="c99")
    fg_p = taylor_green(16, 16, L=L, nu=nu, u0=u0, backend="python")
    assert fg_c.backend == "c99" and fg_p.backend == "python"
    fg_c.advance(0.1, 0.005)
    fg_p.advance(0.1, 0.005)
    assert max(abs(a - b) for a, b in zip(fg_c.u, fg_p.u)) < 1e-11
    assert max(abs(a - b) for a, b in zip(fg_c.v, fg_p.v)) < 1e-11
    assert fg_c.max_divergence() < 1e-12

    # Spatial convergence check: 16x16 vs 32x32 against analytical E(t) = E(0) exp(-4 nu k^2 t)
    errors = []
    for n, dt in ((16, 0.005), (32, 0.0025)):
        sim = taylor_green(n, n, L=L, nu=nu, u0=u0, backend="c99")
        e0 = sim.kinetic_energy()
        sim.advance(t_end, dt)
        assert sim.max_divergence() < 1e-10
        exact_decay = math.exp(-4.0 * nu * k * k * sim.t)
        rel_e_err = abs(sim.kinetic_energy() / e0 - exact_decay) / exact_decay
        errors.append(rel_e_err)
        # Check velocity field against exact Taylor-Green solution at cell centers
        factor = math.exp(-2.0 * nu * k * k * sim.t)
        max_u_err = 0.0
        for idx, (x, y) in enumerate(sim.cell_coords()):
            u_ex = u0 * math.cos(k * x) * math.sin(k * y) * factor
            v_ex = -u0 * math.sin(k * x) * math.cos(k * y) * factor
            max_u_err = max(max_u_err, abs(sim.u[idx] - u_ex), abs(sim.v[idx] - v_ex))
        assert max_u_err < (0.04 if n == 16 else 0.012), (n, max_u_err)

    # Doubling resolution reduces relative energy error by roughly 4x (second-order accuracy)
    assert errors[1] < 0.35 * errors[0], errors


def test_lid_driven_cavity_recirculation_and_incompressibility():
    """Verify lid-driven cavity at Re = 100 produces a recirculating vortex with discrete div(u) < 1e-9."""
    cav = lid_cavity(24, 24, L=1.0, nu=0.01, u_lid=1.0, backend="c99")
    assert cav.backend == "c99"
    cav.advance(0.6, 0.002)
    assert cav.max_divergence() < 1e-9
    ke = cav.kinetic_energy()
    ens = cav.enstrophy()
    assert 0.005 < ke < 0.5 and ens > 0.5
    # Verify interior return flow (negative horizontal velocity below the driven top lid)
    mid_col = [cav.u[j * cav.nx + cav.nx // 2] for j in range(cav.ny)]
    assert max(mid_col) > 0.25 and min(mid_col) < -0.02
    walls = cav.wall_velocities()
    assert all(abs(u - 1.0) < 1e-12 for u in walls["top"][0])
    assert all(abs(v) < 1e-12 for v in walls["top"][1])
    for side in ("bottom", "left", "right"):
        assert all(abs(v) < 1e-12 for arr in walls[side] for v in arr)


def test_fluid_projection_refuses_unstable_step_and_wraps_world_state():
    """Verify A10.38 stability refusal and WorldRunner composition via FluidProjectionTerm."""
    sim = taylor_green(16, 16, nu=0.2, backend="c99")
    with pytest.raises(FieldWorldError, match="A10.38"):
        sim.step(1.0)

    term = FluidProjectionTerm("flow", taylor_green(16, 16, nu=0.05, backend="c99"))
    state = WorldState()
    runner = WorldRunner(state, [term], splitting="strang")
    e0 = runner.energies()["flow"]
    for _ in range(10):
        runner.step(0.005)
    e1 = runner.energies()["flow"]
    assert 0.0 < e1 < e0
    assert "flow" in state.fields
    assert "u" in state.fields["flow"].components and "v" in state.fields["flow"].components
    assert state.scalars["flow.max_divergence"] < 1e-10


def test_quantum_1d_free_gaussian_dispersion_and_unitarity():
    """Verify 1D Crank-Nicolson preserves unitarity, energy, drift x(t), and spreading sigma(t) across C99 and Python."""
    m, hbar = 1.0, 1.0
    x0, sigma0, p0 = -2.0, 1.0, 1.5
    dt, steps = 0.005, 200
    t_end = dt * steps

    q_c = gaussian_packet_1d(512, -16.0, 16.0, x0=x0, sigma0=sigma0, p0=p0, mass=m, hbar=hbar, backend="c99")
    q_p = gaussian_packet_1d(512, -16.0, 16.0, x0=x0, sigma0=sigma0, p0=p0, mass=m, hbar=hbar, backend="python")
    assert q_c.backend == "c99" and q_p.backend == "python"
    e0 = q_c.expectation_energy().value

    q_c.step(dt, steps=steps)
    q_p.step(dt, steps=steps)

    # C99 matches pure-Python fallback to machine precision
    max_diff = max(abs(a - b) for a, b in zip(q_c.psi, q_p.psi))
    assert max_diff < 1e-12

    # Exact unitarity proven inside outward-rounded Quantity interval
    norm_q = q_c.norm()
    assert abs(norm_q.value - 1.0) < 1e-12
    assert norm_q.lower <= 1.0 <= norm_q.upper

    # Exact expectation energy conservation
    e1 = q_c.expectation_energy().value
    assert abs(e1 - e0) / abs(e0) < 1e-11

    # Analytical center x(t) = x0 + (p0/m) t and variance sigma(t)^2 = sigma0^2 + (hbar t / (2 m sigma0))^2
    x_exact = x0 + (p0 / m) * t_end
    sig_exact = math.sqrt(sigma0 * sigma0 + (hbar * t_end / (2.0 * m * sigma0)) ** 2)
    assert abs(q_c.expectation_x().value - x_exact) < 5e-3
    assert abs(q_c.spread_x().value - sig_exact) < 5e-3


def test_quantum_1d_harmonic_coherent_state_and_periodic_bc():
    """Verify coherent state oscillates rigidly in V = 1/2 m omega^2 x^2 and periodic BC stays unitary."""
    m, hbar, omega = 1.0, 1.0, 1.5
    sigma0 = math.sqrt(hbar / (2.0 * m * omega))
    x0 = 1.2
    dt, steps = 0.005, 160
    t_end = dt * steps

    osc = gaussian_packet_1d(
        256,
        -10.0,
        10.0,
        x0=x0,
        sigma0=sigma0,
        p0=0.0,
        potential=lambda x: 0.5 * m * omega * omega * x * x,
        mass=m,
        hbar=hbar,
        boundary="dirichlet",
        backend="c99",
    )
    e_exact = 0.5 * hbar * omega + 0.5 * m * omega * omega * x0 * x0
    assert abs(osc.expectation_energy().value - e_exact) < 2e-3

    osc.step(dt, steps=steps)
    assert abs(osc.norm().value - 1.0) < 1e-12
    assert abs(osc.expectation_x().value - x0 * math.cos(omega * t_end)) < 5e-3
    assert abs(osc.spread_x().value - sigma0) < 5e-3

    # Periodic boundary Sherman-Morrison cyclic tridiagonal check
    ring = gaussian_packet_1d(
        128,
        -8.0,
        8.0,
        x0=0.0,
        sigma0=0.9,
        p0=2.0,
        mass=1.0,
        hbar=1.0,
        boundary="periodic",
        backend="c99",
    )
    ring.step(0.01, steps=100)
    assert abs(ring.norm().value - 1.0) < 1e-12


def test_quantum_2d_adi_crank_nicolson_free_packet_and_oscillator():
    """Verify 2D symmetric ADI Crank-Nicolson preserves unitarity and tracks 2D drift and harmonic motion."""
    m, hbar = 1.0, 1.0
    dt, steps = 0.01, 40
    t_end = dt * steps

    free2d = gaussian_packet_2d(
        48,
        48,
        -10.0,
        10.0,
        -10.0,
        10.0,
        x0=-1.0,
        y0=0.5,
        sigma_x=1.1,
        px0=1.2,
        py0=-0.8,
        mass=m,
        hbar=hbar,
        backend="c99",
    )
    assert free2d.backend == "c99"
    free2d.step(dt, steps=steps)
    assert abs(free2d.norm().value - 1.0) < 1e-12
    assert abs(free2d.expectation_x().value - (-1.0 + 1.2 * t_end)) < 3e-2
    assert abs(free2d.expectation_y().value - (0.5 - 0.8 * t_end)) < 3e-2

    omega = 1.0
    sigma0 = math.sqrt(hbar / (2.0 * m * omega))
    osc2d = gaussian_packet_2d(
        48,
        48,
        -8.0,
        8.0,
        -8.0,
        8.0,
        x0=1.0,
        y0=-0.6,
        sigma_x=sigma0,
        sigma_y=sigma0,
        potential=lambda x, y: 0.5 * m * omega * omega * (x * x + y * y),
        mass=m,
        hbar=hbar,
        backend="c99",
    )
    osc2d.step(0.01, steps=50)
    t_osc = 0.5
    assert abs(osc2d.norm().value - 1.0) < 1e-12
    assert abs(osc2d.expectation_x().value - 1.0 * math.cos(omega * t_osc)) < 3e-2
    assert abs(osc2d.expectation_y().value - (-0.6) * math.cos(omega * t_osc)) < 3e-2
