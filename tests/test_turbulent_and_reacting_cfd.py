"""Verification tests for turbulent RANS/LES fluid projection, compressible reacting CFD, and C99 parity."""

from __future__ import annotations

import math
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

import pytest

from simulation.language.codegen.turbulent_cfd_c_emitter import (
    emit_compressible_reacting_1d_c,
    emit_compressible_reacting_2d_c,
    emit_turbulent_fluid_c,
)
from simulation.solvers.compressible_reacting import (
    CompressibleReacting1D,
    CompressibleReacting2D,
    chapman_jouguet_speed,
    exact_sod_solution,
    sod_shock_tube,
    sutherland_viscosity,
    znd_detonation_1d,
)
from simulation.solvers.fluid_projection import (
    KAPPA_VON_KARMAN,
    LOG_LAW_B,
    LOG_LAW_YP_CRIT,
    SST_A1,
    FluidProjection2D,
    launder_spalding_yplus,
    lid_cavity,
    sst_blending,
    sst_eddy_viscosity,
    taylor_green,
    van_driest_damping,
)


def _compile_and_dump(source_code: str, tmp_dir: Path, name: str) -> tuple[float, dict[str, list[float]]]:
    cc = shutil.which("clang") or shutil.which("cc") or shutil.which("gcc")
    if not cc:
        pytest.skip("no C compiler available")
    c_path = tmp_dir / f"{name}.c"
    bin_path = tmp_dir / name
    c_path.write_text(source_code, encoding="utf-8")
    comp = subprocess.run(
        [cc, "-O3", "-std=c99", "-Wall", "-Wextra", str(c_path), "-lm", "-o", str(bin_path)],
        capture_output=True,
        text=True,
    )
    assert comp.returncode == 0, comp.stderr
    assert comp.stderr.strip() == "", f"expected zero C99 warnings, got:\n{comp.stderr}"
    run = subprocess.run([str(bin_path), "--dump"], capture_output=True, text=True, check=True)
    elapsed_ms = 0.0
    fields: dict[str, list[float]] = {}
    for line in run.stdout.splitlines():
        if line.startswith("ELAPSED_MS="):
            elapsed_ms = float(line.split("=", 1)[1])
        else:
            parts = line.split()
            if parts:
                fields[parts[0]] = [float(x) for x in parts[1:]]
    return elapsed_ms, fields


def _max_abs_diff(a: list[float], b: list[float]) -> float:
    assert len(a) == len(b)
    return max((abs(x - y) for x, y in zip(a, b)), default=0.0)


def test_laminar_backwards_compatibility() -> None:
    """Default laminar mode matches analytical Taylor-Green decay and cavity incompressibility."""
    tg = taylor_green(16, 16, nu=0.05)
    assert tg.turbulence_model == "laminar"
    assert all(val == 0.0 for val in tg.nu_t)
    e0 = tg.kinetic_energy()
    tg.advance(0.1, 0.005)
    exact_decay = math.exp(-4.0 * 0.05 * tg.t)
    assert abs(tg.kinetic_energy() / e0 - exact_decay) / exact_decay < 5e-3
    assert tg.max_divergence() < 1e-12

    cav = lid_cavity(16, 16, nu=0.01, u_lid=1.0)
    cav.advance(0.04, 0.002)
    assert cav.max_divergence() < 1e-10
    assert all(val == 0.0 for val in cav.nu_t)


def test_launder_spalding_wall_function_and_damping() -> None:
    """Newton solver satisfies u+ = (1/kappa) ln(y+) + B and Van Driest vanishes at wall."""
    assert van_driest_damping(0.0) == 0.0
    assert 0.0 < van_driest_damping(10.0) < van_driest_damping(50.0) < 1.0
    assert van_driest_damping(500.0) > 0.999999

    # Viscous sublayer case (y+ < crossover).
    yp_sub, ut_sub, up_sub = launder_spalding_yplus(0.2, 0.01, 0.002)
    assert yp_sub < LOG_LAW_YP_CRIT
    assert abs(up_sub - yp_sub) < 1e-14
    assert abs(ut_sub * 0.01 / 0.002 - yp_sub) < 1e-14

    # Log-law case (y+ > crossover).
    u_t, y_w, nu = 5.0, 0.05, 1e-4
    yp, utau, uplus = launder_spalding_yplus(u_t, y_w, nu)
    assert yp > LOG_LAW_YP_CRIT
    u_log = (1.0 / KAPPA_VON_KARMAN) * math.log(yp) + LOG_LAW_B
    assert abs(uplus - u_log) < 1e-12
    assert abs(u_t / utau - uplus) < 1e-12


def test_sst_blending_and_bradshaw_limiter() -> None:
    """Verify Menter SST F1/F2 limits, CD_kw floor, and Bradshaw eddy-viscosity cap."""
    f1_wall, f2_wall, cd_wall = sst_blending(1e-3, 1e4, 1e-4, 1e-5, -5.0)
    assert 0.99 < f1_wall <= 1.0
    assert 0.99 < f2_wall <= 1.0
    assert cd_wall == 1e-10

    f1_far, f2_far, cd_far = sst_blending(1e-2, 10.0, 10.0, 1e-5, 1e2)
    assert 0.0 <= f1_far < 0.05
    assert 0.0 <= f2_far < 0.05
    assert cd_far > 1.0

    # Bradshaw limiter activates when |S| * F2 > a1 * omega.
    k_val, w_val, s_high = 0.2, 5.0, 100.0
    nu_t = sst_eddy_viscosity(k_val, w_val, s_high, 1.0)
    assert abs(nu_t - (SST_A1 * k_val / s_high)) < 1e-14
    assert nu_t < k_val / w_val


def test_turbulence_models_cavity_positivity_and_snapshots() -> None:
    """All three turbulence models maintain positivity, incompressibility, and nonzero tau_w."""
    for model in ("smagorinsky_les", "k_epsilon", "k_omega_sst"):
        sim = FluidProjection2D(
            16,
            16,
            Lx=1.0,
            Ly=1.0,
            nu=0.005,
            rho=1.0,
            boundary="cavity",
            lid_velocity=1.0,
            turbulence_model=model,
            wall_function=True,
        )
        sim.step(0.001, steps=20)
        assert sim.max_divergence() < 1e-9
        assert all(math.isfinite(val) and val >= 0.0 for val in sim.nu_t)
        assert max(sim.nu_t) > 0.0
        assert len(sim.wall_shear_stress["top"]) == 16
        assert any(abs(val) > 0.0 for val in sim.wall_shear_stress["top"])
        if model == "k_epsilon":
            assert all(val > 0.0 for val in sim.k_field)
            assert all(val > 0.0 for val in sim.eps_field)
        elif model == "k_omega_sst":
            assert all(val > 0.0 for val in sim.k_field)
            assert all(val > 0.0 for val in sim.omega_field)
            assert all(0.0 <= val <= 1.0 for val in sim.sst_f1)
            assert all(0.0 <= val <= 1.0 for val in sim.sst_f2)

    # Periodic decaying vortex: Smagorinsky LES dissipates more KE than laminar.
    lam = FluidProjection2D.taylor_green(16, 16, nu=1e-3)
    u0, v0 = lam.u_face, lam.v_face
    les = FluidProjection2D(
        16,
        16,
        Lx=2.0 * math.pi,
        Ly=2.0 * math.pi,
        nu=1e-3,
        boundary="periodic",
        u_face=u0,
        v_face=v0,
        turbulence_model="smagorinsky_les",
    )
    lam.step(0.01, steps=20)
    les.step(0.01, steps=20)
    assert les.kinetic_energy() < lam.kinetic_energy()


def test_sod_shock_tube_vs_exact_riemann() -> None:
    """MUSCL-Hancock HLLC matches exact Sod Riemann solution closely and conserves mass."""
    sim = sod_shock_tube(400)
    m0 = sim.total_mass()
    e0 = sim.total_energy()
    sim.advance(0.2, cfl=0.4)
    xs = sim.cell_centers()
    rho, u, p, y = sim.primitives()
    l1_rho = l1_u = l1_p = 0.0
    for i, x in enumerate(xs):
        re, ue, pe = exact_sod_solution(x, sim.t)
        l1_rho += abs(rho[i] - re) * sim.dx
        l1_u += abs(u[i] - ue) * sim.dx
        l1_p += abs(p[i] - pe) * sim.dx
    assert min(rho) > 0.0 and min(p) > 0.0
    assert all(val == 0.0 for val in y)
    assert l1_rho < 0.015, l1_rho
    assert l1_u < 0.02, l1_u
    assert l1_p < 0.015, l1_p
    assert abs(sim.total_mass() - m0) < 1e-10
    assert abs(sim.total_energy() - e0) < 1e-10


def test_znd_detonation_cj_speed_and_sutherland_viscosity() -> None:
    """1D ZND detonation propagates at theoretical Chapman-Jouguet speed D_CJ."""
    # Check Sutherland law at reference and elevated temperatures.
    mu_ref = sutherland_viscosity(273.15)
    mu_hot = sutherland_viscosity(1000.0)
    assert abs(mu_ref - 1.716e-5) < 1e-12
    assert mu_hot > mu_ref

    p0, rho0, q_heat, gamma = 1.0, 1.0, 10.0, 1.4
    cj = chapman_jouguet_speed(p0, rho0, q_heat, gamma=gamma)
    d_cj = cj["D_CJ"]
    sim = znd_detonation_1d(320, length=20.0, p0=p0, rho0=rho0, q_heat=q_heat, gamma=gamma)
    xs = sim.cell_centers()

    def _shock_x(sol: CompressibleReacting1D) -> float:
        p_arr = sol.pressure()
        thresh = p0 * 1.5
        for i in range(sol.nx - 1, -1, -1):
            if p_arr[i] > thresh:
                return xs[i]
        return xs[0]

    sim.advance(1.5, cfl=0.35)
    t1, x1 = sim.t, _shock_x(sim)
    sim.advance(3.5, cfl=0.35)
    t2, x2 = sim.t, _shock_x(sim)
    d_meas = (x2 - x1) / (t2 - t1)
    rel_err = abs(d_meas - d_cj) / d_cj
    assert rel_err < 0.03, f"measured D={d_meas:.4f} vs theoretical D_CJ={d_cj:.4f} (rel_err={rel_err:.4%})"

    y_arr = sim.progress()
    assert all(0.0 <= yv <= 1.0 for yv in y_arr)
    assert max(y_arr) > 0.99
    assert min(sim.rho) > 0.0 and min(sim.pressure()) > 0.0

    # Viscous 1D reacting tube runs cleanly with Sutherland viscosity.
    vsim = CompressibleReacting1D(
        64, 0.0, 1.0, gamma=1.4, r_gas=287.05, q_heat=1e5, pre_exp=5e3, act_energy=3e5, viscous=True
    )
    vsim.set_primitives(
        [1.2 if i < 16 else 1.0 for i in range(64)],
        [0.0] * 64,
        [2e5 if i < 16 else 1e5 for i in range(64)],
        [1.0 if i < 16 else 0.0 for i in range(64)],
    )
    vsim.step(1e-6, steps=10)
    assert all(math.isfinite(r) and r > 0.0 for r in vsim.rho)
    assert all(math.isfinite(p) and p > 0.0 for p in vsim.pressure())


def test_2d_reacting_blast_symmetry_positivity_and_conservation() -> None:
    """2D reacting circular blast preserves exact reflection/diagonal symmetry and conservation."""
    nx = ny = 32
    sim = CompressibleReacting2D(
        nx,
        ny,
        -1.0,
        1.0,
        -1.0,
        1.0,
        gamma=1.4,
        r_gas=1.0,
        q_heat=4.0,
        pre_exp=80.0,
        act_energy=6.0,
        t_ign=1.3,
        boundary="reflective",
    )
    rho0, u0, v0, p0, y0 = [], [], [], [], []
    for x, y in sim.cell_coords():
        r = math.hypot(x, y)
        if r < 0.25:
            rho0.append(1.5)
            p0.append(8.0)
            y0.append(0.8)
        else:
            rho0.append(1.0)
            p0.append(1.0)
            y0.append(0.0)
        u0.append(0.0)
        v0.append(0.0)
    sim.set_primitives(rho0, u0, v0, p0, y0)
    m0 = sim.total_mass()
    e0 = sim.total_energy()
    sim.advance(0.18, cfl=0.35)

    rho, u, v, p, y = sim.primitives()
    assert min(rho) > 0.0 and min(p) > 0.0
    assert all(0.0 <= yv <= 1.0 for yv in y)
    assert max(y) > 0.99
    assert abs(sim.total_mass() - m0) / m0 < 1e-12
    assert abs(sim.total_energy() - e0) / e0 < 1e-12

    max_diag = 0.0
    max_x_sym = 0.0
    max_y_sym = 0.0
    for j in range(ny):
        for i in range(nx):
            k = j * nx + i
            kd = i * nx + j
            kx = j * nx + (nx - 1 - i)
            ky = (ny - 1 - j) * nx + i
            max_diag = max(max_diag, abs(rho[k] - rho[kd]), abs(p[k] - p[kd]), abs(y[k] - y[kd]))
            max_x_sym = max(max_x_sym, abs(rho[k] - rho[kx]), abs(u[k] + u[kx]), abs(v[k] - v[kx]))
            max_y_sym = max(max_y_sym, abs(rho[k] - rho[ky]), abs(u[k] - u[ky]), abs(v[k] + v[ky]))
    assert max_diag < 1e-11, max_diag
    assert max_x_sym < 1e-11, max_x_sym
    assert max_y_sym < 1e-11, max_y_sym


def test_c99_emitters_zero_warnings_and_machine_parity() -> None:
    """All turbulent RANS/LES and 1D/2D reacting C99 emitters compile cleanly with < 1e-12 parity."""
    with tempfile.TemporaryDirectory(prefix="pe_tcfd_") as td:
        tmp = Path(td)

        # 1. Turbulent FluidProjection2D C99 parity for LES, k-epsilon, and k-omega SST.
        for model in ("smagorinsky_les", "k_epsilon", "k_omega_sst"):
            sim = FluidProjection2D(
                12,
                12,
                Lx=1.0,
                Ly=1.0,
                nu=0.01,
                rho=1.0,
                boundary="cavity",
                lid_velocity=1.0,
                turbulence_model=model,
                wall_function=True,
            )
            dt, steps = 0.001, 10
            em = emit_turbulent_fluid_c(sim, dt, steps, name=f"Fluid_{model}")
            t0 = time.perf_counter()
            sim.step(dt, steps=steps)
            py_ms = (time.perf_counter() - t0) * 1000.0
            c_ms, data = _compile_and_dump(em.source_code, tmp, f"fluid_{model}")
            assert c_ms >= 0.0 and py_ms > 0.0
            assert _max_abs_diff(sim.u, data["U"]) < 1e-12
            assert _max_abs_diff(sim.v, data["V"]) < 1e-12
            assert _max_abs_diff(sim.p, data["P"]) < 1e-12
            assert _max_abs_diff(sim.nu_t, data["NUT"]) < 1e-12
            assert _max_abs_diff(sim.k_field, data["K"]) < 1e-12
            assert _max_abs_diff(sim.eps_field, data["EPS"]) < 1e-12
            assert _max_abs_diff(sim.omega_field, data["OMEGA"]) < 1e-12

        # 2. CompressibleReacting1D C99 parity with active Arrhenius heat release.
        r1 = znd_detonation_1d(80, length=10.0)
        dt1, steps1 = 0.004, 25
        em1 = emit_compressible_reacting_1d_c(r1, dt1, steps1)
        r1.step(dt1, steps=steps1)
        _, d1 = _compile_and_dump(em1.source_code, tmp, "react_1d")
        assert _max_abs_diff(r1.rho, d1["RHO"]) < 1e-12
        assert _max_abs_diff(r1.rho_u, d1["RU"]) < 1e-12
        assert _max_abs_diff(r1.energy, d1["E"]) < 1e-12
        assert _max_abs_diff(r1.rho_y, d1["RY"]) < 1e-12

        # 3. CompressibleReacting2D C99 parity with active Arrhenius heat release.
        r2 = CompressibleReacting2D(
            12,
            12,
            -1.0,
            1.0,
            -1.0,
            1.0,
            gamma=1.4,
            r_gas=1.0,
            q_heat=4.0,
            pre_exp=80.0,
            act_energy=6.0,
            t_ign=1.3,
            boundary="reflective",
        )
        rr, uu, vv, pp, yy = [], [], [], [], []
        for x, y in r2.cell_coords():
            hot = math.hypot(x, y) < 0.35
            rr.append(1.4 if hot else 1.0)
            uu.append(0.0)
            vv.append(0.0)
            pp.append(6.0 if hot else 1.0)
            yy.append(0.7 if hot else 0.0)
        r2.set_primitives(rr, uu, vv, pp, yy)
        dt2, steps2 = 0.008, 12
        em2 = emit_compressible_reacting_2d_c(r2, dt2, steps2)
        r2.step(dt2, steps=steps2)
        _, d2 = _compile_and_dump(em2.source_code, tmp, "react_2d")
        assert _max_abs_diff(r2.rho, d2["RHO"]) < 1e-12
        assert _max_abs_diff(r2.rho_u, d2["RU"]) < 1e-12
        assert _max_abs_diff(r2.rho_v, d2["RV"]) < 1e-12
        assert _max_abs_diff(r2.energy, d2["E"]) < 1e-12
        assert _max_abs_diff(r2.rho_y, d2["RY"]) < 1e-12
