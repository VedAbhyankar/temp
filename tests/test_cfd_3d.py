"""Tests for 3D turbulent incompressible and 3D compressible reacting CFD solvers and C99 emitters."""

from __future__ import annotations

import math
from pathlib import Path
import xml.etree.ElementTree as ET

import pytest

from simulation.language.codegen.cfd_3d_c_emitter import (
    compile_c99_3d,
    emit_compressible_reacting_3d_c99,
    emit_fluid_projection_3d_c99,
    run_c99_3d,
)
from simulation.solvers.compressible_reacting_3d import (
    CompressibleReacting3D,
    hllc_flux_3d,
    reacting_blast_3d,
    sod_l1_error_3d,
    sod_shock_3d,
)
from simulation.solvers.fluid_projection_3d import FluidProjection3D


def _max_abs_diff(a: list[float], b: list[float]) -> float:
    assert len(a) == len(b)
    return max((abs(x - y) for x, y in zip(a, b)), default=0.0)


def _fluid_flat_state(solver: FluidProjection3D) -> list[float]:
    return (
        list(solver.u)
        + list(solver.v)
        + list(solver.w)
        + list(solver.p)
        + list(solver.nu_t)
        + list(solver.k_field)
        + list(solver.omega_field)
    )


def _comp_flat_state(solver: CompressibleReacting3D) -> list[float]:
    return (
        list(solver.rho)
        + list(solver.rho_u)
        + list(solver.rho_v)
        + list(solver.rho_w)
        + list(solver.energy)
        + list(solver.rho_y)
    )


def test_fluid3d_laminar_cavity_and_rbgs_agreement() -> None:
    """3D laminar lid-driven cavity preserves div(u) ~ 0 and PCG matches RBGS."""
    pcg = FluidProjection3D(
        6, 6, 6,
        nu=0.05,
        boundary="cavity",
        lid_velocity=1.0,
        turbulence_model="laminar",
        poisson_solver="pcg",
        poisson_tol=1e-11,
    )
    rbgs = FluidProjection3D(
        6, 6, 6,
        nu=0.05,
        boundary="cavity",
        lid_velocity=1.0,
        turbulence_model="laminar",
        poisson_solver="rbgs",
        poisson_tol=1e-10,
        max_poisson_iter=2000,
    )
    pcg.step(0.01, steps=15)
    rbgs.step(0.01, steps=15)

    assert pcg.max_divergence() < 1e-9
    assert rbgs.max_divergence() < 1e-8
    assert pcg.kinetic_energy() > 0.0
    assert _max_abs_diff(pcg.u, rbgs.u) < 1e-7
    assert _max_abs_diff(pcg.v, rbgs.v) < 1e-7
    assert _max_abs_diff(pcg.w, rbgs.w) < 1e-7

    # Top row flows with lid (+x); lower interior exhibits recirculation (-x).
    top_mean_u = sum(pcg.u[(3 * 6 + 5) * 6 + i] for i in range(6)) / 6.0
    low_u = min(pcg.u[(3 * 6 + j) * 6 + i] for j in range(1, 4) for i in range(1, 5))
    assert top_mean_u > 0.1
    assert low_u < 0.0


def test_fluid3d_smagorinsky_les_cavity() -> None:
    """3D Smagorinsky LES produces positive eddy viscosity with Van Driest wall damping."""
    sol = FluidProjection3D(
        6, 6, 6,
        nu=0.02,
        boundary="cavity",
        lid_velocity=1.5,
        turbulence_model="smagorinsky_les",
        wall_function=True,
    )
    sol.step(0.008, steps=5)
    assert sol.max_divergence() < 1e-9
    assert max(sol.nu_t) > 0.0
    assert any(tau > 0.0 for tau in sol.wall_shear_stress["top"])
    assert all(math.isfinite(val) for val in sol.nu_t)
    # Near-wall damping keeps bottom wall eddy viscosity lower than peak shear layer.
    bot_nut = max(sol.nu_t[(3 * 6 + 0) * 6 + i] for i in range(1, 5))
    assert bot_nut < max(sol.nu_t)


def test_fluid3d_k_omega_sst_cavity() -> None:
    """3D k-omega SST keeps k, omega positive, F1/F2 bounded in [0, 1], and div(u) ~ 0."""
    sol = FluidProjection3D(
        6, 6, 6,
        nu=0.02,
        boundary="cavity",
        lid_velocity=1.2,
        turbulence_model="k_omega_sst",
    )
    sol.step(0.008, steps=5)
    assert sol.max_divergence() < 1e-9
    assert min(sol.k_field) >= 1e-12
    assert min(sol.omega_field) >= 1e-6
    assert all(0.0 <= f <= 1.0 for f in sol.sst_f1)
    assert all(0.0 <= f <= 1.0 for f in sol.sst_f2)
    assert max(sol.nu_t) > 0.0


def test_fluid3d_channel_solid_obstacle_and_vortex_diagnostics() -> None:
    """3D channel with solid obstacle conserves global mass flux and reports vortex cores."""
    nx, ny, nz = 12, 6, 6
    sol = FluidProjection3D(
        nx, ny, nz,
        Lx=2.0, Ly=1.0, Lz=1.0,
        nu=0.04,
        boundary="channel",
        inflow_velocity=1.0,
        turbulence_model="smagorinsky_les",
    )
    # Place a 2x2x2 cube obstacle centered in the channel.
    solid = [0] * (nx * ny * nz)
    for k in (2, 3):
        for j in (2, 3):
            for i in (3, 4):
                solid[(k * ny + j) * nx + i] = 1
    sol.set_solid(solid)
    sol.step(0.008, steps=6)

    assert sol.max_divergence() < 1e-9
    q_in, q_out = sol.boundary_flux()
    assert q_in > 0.0
    assert abs(q_out - q_in) / q_in < 1e-9

    # Zero velocity inside solid cells.
    for idx, flag in enumerate(solid):
        if flag:
            assert sol.u[idx] == 0.0
            assert sol.v[idx] == 0.0
            assert sol.w[idx] == 0.0

    vort_mag = sol.vorticity_magnitude()
    q_crit = sol.q_criterion()
    assert max(vort_mag) > 0.5
    assert max(q_crit) > 0.0
    assert any(tau > 0.0 for tau in sol.wall_shear_stress["bottom"])
    assert any(tau > 0.0 for tau in sol.wall_shear_stress["front"])


def test_vtu_exports_are_valid_xml(tmp_path: Path) -> None:
    """Both 3D solvers export valid VTK XML .vtu hexahedral meshes with required fields."""
    fluid = FluidProjection3D(5, 4, 4, boundary="cavity", lid_velocity=1.0, turbulence_model="k_omega_sst")
    fluid.step(0.005, steps=2)
    f_vtu = fluid.to_vtu(tmp_path / "fluid3d.vtu")
    f_root = ET.parse(f_vtu).getroot()
    assert f_root.tag == "VTKFile"
    f_piece = f_root.find("./UnstructuredGrid/Piece")
    assert f_piece is not None
    assert int(f_piece.attrib["NumberOfPoints"]) == 6 * 5 * 5
    assert int(f_piece.attrib["NumberOfCells"]) == 5 * 4 * 4
    f_names = {el.attrib["Name"] for el in f_root.findall("./UnstructuredGrid/Piece/CellData/DataArray")}
    assert {"velocity", "pressure", "vorticity_magnitude", "q_criterion", "nu_t", "solid", "k", "omega"} <= f_names

    comp = reacting_blast_3d(6, 6, 6)
    comp.step(0.005, steps=2)
    c_vtu = comp.to_vtu(tmp_path / "comp3d.vtu")
    c_root = ET.parse(c_vtu).getroot()
    c_piece = c_root.find("./UnstructuredGrid/Piece")
    assert c_piece is not None
    assert int(c_piece.attrib["NumberOfPoints"]) == 7 * 7 * 7
    assert int(c_piece.attrib["NumberOfCells"]) == 6 * 6 * 6
    c_names = {el.attrib["Name"] for el in c_root.findall("./UnstructuredGrid/Piece/CellData/DataArray")}
    assert {"density", "velocity", "pressure", "temperature", "progress"} <= c_names


def test_hllc_3d_reduces_to_uniform_flux() -> None:
    """3D HLLC flux reproduces exact Euler flux for identical left/right states."""
    rho, un, ut1, ut2, p, y = 1.2, 0.8, -0.3, 0.5, 1.5, 0.25
    gamma, q = 1.4, 2.0
    e_tot = p / (gamma - 1.0) + 0.5 * rho * (un * un + ut1 * ut1 + ut2 * ut2) + rho * q * (1.0 - y)
    f = hllc_flux_3d(rho, un, ut1, ut2, p, y, rho, un, ut1, ut2, p, y, gamma, q)
    expected = (
        rho * un,
        rho * un * un + p,
        rho * un * ut1,
        rho * un * ut2,
        (e_tot + p) * un,
        rho * y * un,
    )
    assert _max_abs_diff(list(f), list(expected)) < 1e-13


def test_sod_shock_3d_accuracy_and_transverse_uniformity() -> None:
    """3D planar Sod shock matches exact Riemann solution with zero transverse variation."""
    sol = sod_shock_3d(nx=80, ny=3, nz=3)
    sol.advance(0.15, cfl=0.3)
    l1_rho = sod_l1_error_3d(sol)
    assert l1_rho < 0.025

    rho, _, v, w, _, _ = sol.primitives()
    assert max(abs(val) for val in v) < 1e-14
    assert max(abs(val) for val in w) < 1e-14
    # Every (j, k) line matches the (0, 0) line.
    for k in range(3):
        for j in range(3):
            for i in range(80):
                assert abs(rho[(k * 3 + j) * 80 + i] - rho[i]) < 1e-14


def test_reacting_blast_3d_symmetry_and_conservation() -> None:
    """3D spherical reacting blast is octant-symmetric and conserves mass and energy."""
    sol = reacting_blast_3d(nx=10, ny=10, nz=10, length=2.0)
    m0 = sol.total_mass()
    e0 = sol.total_energy()
    y0_mean = sum(sol.progress()) / 1000.0
    sol.advance(0.08, cfl=0.25)

    m1 = sol.total_mass()
    e1 = sol.total_energy()
    y1_mean = sum(sol.progress()) / 1000.0
    assert abs(m1 - m0) / m0 < 1e-12
    assert abs(e1 - e0) / e0 < 1e-12
    assert y1_mean > y0_mean

    rho, u, v, w, p, y = sol.primitives()
    n = 10
    sym_err = 0.0
    for k in range(n):
        for j in range(n):
            for i in range(n):
                a = (k * n + j) * n + i
                bx = (k * n + j) * n + (n - 1 - i)
                by = (k * n + (n - 1 - j)) * n + i
                bz = ((n - 1 - k) * n + j) * n + i
                px = (i * n + j) * n + k
                sym_err = max(
                    sym_err,
                    abs(rho[a] - rho[bx]),
                    abs(rho[a] - rho[by]),
                    abs(rho[a] - rho[bz]),
                    abs(p[a] - p[px]),
                    abs(y[a] - y[px]),
                    abs(u[a] + u[bx]),
                    abs(v[a] + v[by]),
                    abs(w[a] + w[bz]),
                )
    assert sym_err < 1e-12


def test_c99_openmp_fluid_3d_zero_warnings_and_parity(tmp_path: Path) -> None:
    """Emitted 3D fluid C99+OpenMP compiles with 0 warnings and matches Python < 1e-12."""
    # Periodic Smagorinsky LES exercises branch wraparound under clang -O3.
    nx, ny, nz = 6, 6, 6
    u_init = [
        math.sin(2.0 * math.pi * (i + 0.5) / nx) * math.cos(2.0 * math.pi * (j + 0.5) / ny)
        for k in range(nz) for j in range(ny) for i in range(nx)
    ]
    v_init = [
        -math.cos(2.0 * math.pi * (i + 0.5) / nx) * math.sin(2.0 * math.pi * (j + 0.5) / ny)
        for k in range(nz) for j in range(ny) for i in range(nx)
    ]
    w_init = [
        0.2 * math.sin(2.0 * math.pi * (k + 0.5) / nz)
        for k in range(nz) for j in range(ny) for i in range(nx)
    ]
    les_py = FluidProjection3D(
        nx, ny, nz,
        nu=0.04,
        boundary="periodic",
        turbulence_model="smagorinsky_les",
        u=u_init, v=v_init, w=w_init,
    )
    dt = 0.005
    steps = 3
    emitted_les = emit_fluid_projection_3d_c99(les_py, dt, steps, name="les_per_3d")
    bin_les = compile_c99_3d(emitted_les, tmp_path, openmp=True, opt_level="-O3")
    les_py.step(dt, steps=steps)
    _, dump1 = run_c99_3d(bin_les, omp_threads=1, dump_path=tmp_path / "les1.bin")
    _, dump4 = run_c99_3d(bin_les, omp_threads=4, dump_path=tmp_path / "les4.bin")
    py_vec = _fluid_flat_state(les_py)
    assert _max_abs_diff(py_vec, dump1) < 1e-12
    assert _max_abs_diff(py_vec, dump4) < 1e-12

    # Channel with solid obstacle + k-omega SST exercises walls, solid mask, and SST transport.
    ch_py = FluidProjection3D(
        8, 5, 5,
        Lx=1.6, Ly=1.0, Lz=1.0,
        nu=0.04,
        boundary="channel",
        inflow_velocity=1.0,
        turbulence_model="k_omega_sst",
    )
    mask = [0] * (8 * 5 * 5)
    mask[(2 * 5 + 2) * 8 + 3] = 1
    mask[(2 * 5 + 2) * 8 + 4] = 1
    ch_py.set_solid(mask)
    emitted_ch = emit_fluid_projection_3d_c99(ch_py, dt, steps, name="sst_ch_3d")
    bin_ch = compile_c99_3d(emitted_ch, tmp_path, openmp=True, opt_level="-O3")
    ch_py.step(dt, steps=steps)
    _, ch_d1 = run_c99_3d(bin_ch, omp_threads=1, dump_path=tmp_path / "ch1.bin")
    _, ch_d4 = run_c99_3d(bin_ch, omp_threads=4, dump_path=tmp_path / "ch4.bin")
    ch_vec = _fluid_flat_state(ch_py)
    assert _max_abs_diff(ch_vec, ch_d1) < 1e-12
    assert _max_abs_diff(ch_vec, ch_d4) < 1e-12


def test_c99_openmp_compressible_3d_zero_warnings_and_parity(tmp_path: Path) -> None:
    """Emitted 3D reacting C99+OpenMP compiles with 0 warnings and matches Python < 1e-12."""
    sol_py = reacting_blast_3d(nx=8, ny=8, nz=8, length=2.0, viscous=True)
    dt = 0.008
    steps = 3
    emitted = emit_compressible_reacting_3d_c99(sol_py, dt, steps, name="blast_visc_3d")
    binary = compile_c99_3d(emitted, tmp_path, openmp=True, opt_level="-O3")
    sol_py.step(dt, steps=steps)
    _, d1 = run_c99_3d(binary, omp_threads=1, dump_path=tmp_path / "c1.bin")
    _, d4 = run_c99_3d(binary, omp_threads=4, dump_path=tmp_path / "c4.bin")
    py_vec = _comp_flat_state(sol_py)
    assert _max_abs_diff(py_vec, d1) < 1e-12
    assert _max_abs_diff(py_vec, d4) < 1e-12

    # Periodic BC check to confirm branch wraparound compiles and matches under -O3.
    per_py = CompressibleReacting3D(6, 6, 6, boundary="periodic", gamma=1.4)
    coords = per_py.cell_coords()
    per_py.set_primitives(
        [1.0 + 0.2 * math.sin(2.0 * math.pi * x) for x, _, _ in coords],
        [0.5 for _ in coords],
        [0.1 for _ in coords],
        [-0.2 for _ in coords],
        [1.0 + 0.1 * math.cos(2.0 * math.pi * z) for _, _, z in coords],
    )
    emitted_p = emit_compressible_reacting_3d_c99(per_py, 0.005, 3, name="comp_per_3d")
    bin_p = compile_c99_3d(emitted_p, tmp_path, openmp=True, opt_level="-O3")
    per_py.step(0.005, steps=3)
    _, p4 = run_c99_3d(bin_p, omp_threads=4, dump_path=tmp_path / "cp4.bin")
    assert _max_abs_diff(_comp_flat_state(per_py), p4) < 1e-12
