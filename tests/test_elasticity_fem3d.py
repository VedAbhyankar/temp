"""Verification tests for 3D unstructured P1 tetrahedral linear elasticity FEM."""

from __future__ import annotations

import math
from pathlib import Path
import time
import xml.etree.ElementTree as ET

import pytest

from simulation.solvers.elasticity_fem3d import (
    ElasticityFEM3D,
    ElasticityFEM3DError,
    compile_and_run_elasticity_c99,
    element_stiffness_matrix,
    element_strain_displacement,
    lame_from_young_poisson,
    von_mises_stress,
    young_poisson_from_lame,
)
from simulation.solvers.tet_mesh3d import AdaptiveTetMesh3D


def _sdf_box(x: float, y: float, z: float, hx: float, hy: float, hz: float) -> float:
    qx = abs(x) - hx
    qy = abs(y) - hy
    qz = abs(z) - hz
    ox = max(qx, 0.0)
    oy = max(qy, 0.0)
    oz = max(qz, 0.0)
    return math.sqrt(ox * ox + oy * oy + oz * oz) + min(max(qx, qy, qz), 0.0)


def _sdf_mounting_flange(x: float, y: float, z: float) -> float:
    """3D perforated mounting flange: rectangular plate with central bore hole."""
    # Plate spans x in [-2.0, 2.0], y in [-1.0, 1.0], z in [-0.25, 0.25].
    plate = _sdf_box(x, y, z, 2.0, 1.0, 0.25)
    # Central bore along z-axis with radius 0.35.
    bore = math.hypot(x, y) - 0.35
    return max(plate, -bore)


def test_lame_conversion_and_element_matrices():
    e_mod = 2.0e11
    nu = 0.29
    lam, mu = lame_from_young_poisson(e_mod, nu)
    e_back, nu_back = young_poisson_from_lame(lam, mu)
    assert math.isclose(e_back, e_mod, rel_tol=1e-13)
    assert math.isclose(nu_back, nu, rel_tol=1e-13)

    with pytest.raises(ElasticityFEM3DError):
        lame_from_young_poisson(-1.0, 0.3)
    with pytest.raises(ElasticityFEM3DError):
        lame_from_young_poisson(1.0e9, 0.5)

    mesh = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), subdivisions=(1, 1, 1))
    vol, b_mat = element_strain_displacement(mesh, 0)
    assert vol > 0.0
    assert len(b_mat) == 6
    assert all(len(row) == 12 for row in b_mat)

    ke = element_stiffness_matrix(vol, b_mat, lam, mu)
    assert len(ke) == 12
    for i in range(12):
        for j in range(12):
            assert math.isclose(ke[i][j], ke[j][i], rel_tol=1e-14, abs_tol=1e-6)

    # Constant rigid-body translation modes must lie in the nullspace of K_e.
    for comp in range(3):
        u_rb = [1.0 if (k % 3) == comp else 0.0 for k in range(12)]
        ku = [sum(ke[i][j] * u_rb[j] for j in range(12)) for i in range(12)]
        assert max(abs(v) for v in ku) <= 1e-12 * max(ke[i][i] for i in range(12))


def test_uniaxial_tension_patch_test_unit_cube():
    """Exact 3D uniaxial tension patch test on a unit cube under sigma_xx = P."""
    e_mod = 2.0e11
    nu = 0.3
    stress_p = 1.0e6
    eps_x = stress_p / e_mod

    mesh = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), subdivisions=(2, 2, 2))
    solver = ElasticityFEM3D(mesh, young_modulus=e_mod, poisson_ratio=nu)

    # Minimal displacement constraints on x=0 eliminating all 6 rigid-body modes
    # while leaving transverse Poisson contraction free.
    solver.add_dirichlet_where(lambda x, y, z: abs(x) < 1e-12, (0.0, 0.0, 0.0), components=(0,))
    solver.add_dirichlet_where(
        lambda x, y, z: abs(x) < 1e-12 and abs(y) < 1e-12 and abs(z) < 1e-12,
        (0.0, 0.0, 0.0),
        components=(1, 2),
    )
    solver.add_dirichlet_where(
        lambda x, y, z: abs(x) < 1e-12 and abs(y) < 1e-12 and abs(z - 1.0) < 1e-12,
        (0.0, 0.0, 0.0),
        components=(1,),
    )
    loaded = solver.add_traction_where(
        lambda x, y, z: abs(x - 1.0) < 1e-12,
        (stress_p, 0.0, 0.0),
        normal_filter=lambda nx, ny, nz: nx > 0.9,
    )
    assert loaded == 8

    res = solver.solve(method="pcg", tol=1e-14, max_iter=10000)
    assert res.solve_result.relative_residual < 1e-13

    max_u_rel_err = 0.0
    for (x, y, z), (ux, uy, uz) in zip(mesh.nodes, res.displacements):
        ux_ex = eps_x * x
        uy_ex = -nu * eps_x * y
        uz_ex = -nu * eps_x * z
        err = max(abs(ux - ux_ex), abs(uy - uy_ex), abs(uz - uz_ex)) / eps_x
        if err > max_u_rel_err:
            max_u_rel_err = err
    assert max_u_rel_err < 1e-11

    max_s_rel_err = 0.0
    max_vm_rel_err = 0.0
    for sig, vm in zip(res.stresses, res.von_mises):
        sxx, syy, szz, tyz, txz, txy = sig
        s_err = (
            max(abs(sxx - stress_p), abs(syy), abs(szz), abs(tyz), abs(txz), abs(txy)) / stress_p
        )
        vm_err = abs(vm - stress_p) / stress_p
        max_s_rel_err = max(max_s_rel_err, s_err)
        max_vm_rel_err = max(max_vm_rel_err, vm_err)
    assert max_s_rel_err < 1e-11
    assert max_vm_rel_err < 1e-11

    # Verify exact elastic strain energy U = 0.5 * (P^2 / E) * V.
    expected_energy = 0.5 * (stress_p * stress_p / e_mod) * 1.0
    assert abs(res.strain_energy - expected_energy) / expected_energy < 1e-11

    # Verify skyline Cholesky direct solver agrees with PCG on the same patch test.
    res_chol = solver.solve(method="cholesky")
    assert res_chol.solve_result.relative_residual < 1e-13
    max_chol_diff = (
        max(abs(a - b) for a, b in zip(res.solve_result.x, res_chol.solve_result.x)) / eps_x
    )
    assert max_chol_diff < 1e-11

    # Verify Ruge-Stuben AMG-PCG converges cleanly on the 3D elasticity patch test.
    res_amg = solver.solve(method="amg", tol=1e-12, max_iter=200)
    assert res_amg.solve_result.relative_residual < 1e-11
    assert res_amg.solve_result.levels >= 2
    max_amg_diff = (
        max(abs(a - b) for a, b in zip(res.solve_result.x, res_amg.solve_result.x)) / eps_x
    )
    assert max_amg_diff < 1e-10


def test_cantilever_beam_tip_deflection_vs_beam_theory():
    """3D end-loaded cantilever beam deflection compared with Euler-Bernoulli and Timoshenko."""
    length = 2.0
    width = 0.5
    height = 0.5
    e_mod = 7.0e10
    nu = 0.3
    shear_mod = e_mod / (2.0 * (1.0 + nu))
    load_p = 1.0e4
    area = width * height
    inertia = width * (height**3) / 12.0
    shear_coeff = 5.0 / 6.0

    # Euler-Bernoulli and Timoshenko closed-form tip deflections.
    delta_eb = load_p * (length**3) / (3.0 * e_mod * inertia)
    delta_timo = delta_eb + (load_p * length) / (shear_coeff * shear_mod * area)

    def _run_cantilever(subdivisions: tuple[int, int, int]) -> tuple[float, float, float]:
        mesh = AdaptiveTetMesh3D.box(
            ((0.0, 0.0, 0.0), (length, width, height)),
            subdivisions=subdivisions,
        )
        solver = ElasticityFEM3D(mesh, young_modulus=e_mod, poisson_ratio=nu)
        clamped = solver.add_dirichlet_where(
            lambda x, y, z: abs(x) < 1e-12,
            (0.0, 0.0, 0.0),
            components=(0, 1, 2),
        )
        assert clamped > 0

        traction_z = -load_p / area
        loaded = solver.add_traction_where(
            lambda x, y, z: abs(x - length) < 1e-12,
            (0.0, 0.0, traction_z),
            normal_filter=lambda nx, ny, nz: nx > 0.9,
        )
        assert loaded > 0

        res = solver.solve(method="pcg", tol=1e-11, max_iter=15000)
        assert res.solve_result.relative_residual < 1e-10
        tip_uz = [
            disp[2]
            for (x, y, z), disp in zip(mesh.nodes, res.displacements)
            if abs(x - length) < 1e-12
        ]
        mean_tip = -sum(tip_uz) / len(tip_uz)
        work_energy = 0.5 * sum(fi * ui for fi, ui in zip(res.rhs_vector, res.solve_result.x))
        assert abs(res.strain_energy - work_energy) / max(work_energy, 1e-30) < 1e-10
        eb_err = abs(mean_tip - delta_eb) / delta_eb
        timo_err = abs(mean_tip - delta_timo) / delta_timo
        return (mean_tip, eb_err, timo_err)

    d_coarse, eb_coarse, ti_coarse = _run_cantilever((8, 3, 3))
    d_fine, eb_fine, ti_fine = _run_cantilever((16, 4, 4))

    # P1 tetrahedra converge monotonically from below (classic linear-tet shear locking relaxes).
    assert d_coarse < d_fine < delta_timo
    assert eb_fine < eb_coarse
    assert ti_fine < ti_coarse
    assert eb_fine < 0.22
    assert ti_fine < 0.25


def test_perforated_mounting_flange_scf_and_vtu(tmp_path: Path):
    """3D perforated CAD mounting flange tension test verifying SCF > 1 and valid .vtu export."""
    e_mod = 2.1e11
    nu = 0.3
    nominal_stress = 1.0e7

    mesh = AdaptiveTetMesh3D.from_sdf(
        _sdf_mounting_flange,
        bounds=((-2.0, -1.0, -0.25), (2.0, 1.0, 0.25)),
        subdivisions=(12, 6, 2),
        refine_passes=0,
        project_boundary=True,
        project_steps=4,
    )
    report = mesh.quality_report()
    assert report["all_positive_volume"] is True
    assert report["num_tets"] > 100

    # Verify the bore hole was carved out (solid plate volume 4.0 minus cylinder pi*0.35^2*0.5).
    exact_vol = 4.0 - math.pi * (0.35**2) * 0.5
    assert abs(report["total_volume"] - exact_vol) / exact_vol < 0.02
    assert report["total_volume"] < 3.92

    solver = ElasticityFEM3D(mesh, young_modulus=e_mod, poisson_ratio=nu)
    x_min = min(p[0] for p in mesh.nodes)
    x_max = max(p[0] for p in mesh.nodes)
    tol_x = 0.08

    # Fix x=x_min symmetrically in x and eliminate rigid body y, z motion.
    n_fix = solver.add_dirichlet_where(
        lambda x, y, z: abs(x - x_min) < tol_x,
        (0.0, 0.0, 0.0),
        components=(0,),
    )
    assert n_fix > 0
    # Anchor one center-line node on x_min in y and z so Poisson contraction stays free.
    anchor = min(
        (i for i, p in enumerate(mesh.nodes) if abs(p[0] - x_min) < tol_x),
        key=lambda i: mesh.nodes[i][1] ** 2 + mesh.nodes[i][2] ** 2,
    )
    solver.add_dirichlet_node(anchor, (0.0, 0.0, 0.0), components=(1, 2))
    anti_rot = min(
        (i for i, p in enumerate(mesh.nodes) if abs(p[0] - x_min) < tol_x and i != anchor),
        key=lambda i: (mesh.nodes[i][1] ** 2) + (abs(mesh.nodes[i][2] - 0.25) ** 2),
    )
    solver.add_dirichlet_node(anti_rot, (0.0, 0.0, 0.0), components=(1,))

    loaded = solver.add_traction_where(
        lambda x, y, z: abs(x - x_max) < tol_x,
        (nominal_stress, 0.0, 0.0),
        normal_filter=lambda nx, ny, nz: nx > 0.7,
    )
    assert loaded > 0

    res = solver.solve(method="pcg", tol=1e-11, max_iter=10000)
    assert res.solve_result.relative_residual < 1e-10
    assert res.max_displacement > 0.0
    assert res.strain_energy > 0.0

    scf = res.max_von_mises / nominal_stress
    assert scf > 1.5

    # Export to ParaView XML .vtu and validate structure and arrays.
    vtu_path = tmp_path / "flange_elasticity.vtu"
    out_path = res.to_vtu(vtu_path, warp_scale=1.0)
    assert out_path.is_file()
    tree = ET.parse(out_path)
    root = tree.getroot()
    assert root.tag == "VTKFile"
    assert root.attrib["type"] == "UnstructuredGrid"
    piece = root.find("./UnstructuredGrid/Piece")
    assert piece is not None
    assert int(piece.attrib["NumberOfPoints"]) == len(mesh.nodes)
    assert int(piece.attrib["NumberOfCells"]) == len(mesh.tets)
    point_arrays = {el.attrib["Name"]: el for el in piece.findall("./PointData/DataArray")}
    cell_arrays = {el.attrib["Name"]: el for el in piece.findall("./CellData/DataArray")}
    assert "displacement" in point_arrays
    assert point_arrays["displacement"].attrib["NumberOfComponents"] == "3"
    assert "von_mises" in cell_arrays
    assert cell_arrays["von_mises"].attrib["NumberOfComponents"] == "1"
    assert "cauchy_stress_voigt" in cell_arrays
    assert cell_arrays["cauchy_stress_voigt"].attrib["NumberOfComponents"] == "6"


def test_c99_openmp_sparse_pcg_parity_and_speedup():
    """Live ISO C99 + OpenMP sparse CSR Jacobi-PCG: 0 warnings, < 1e-12 parity, faster than Python."""
    mesh = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (2.0, 1.0, 1.0)), subdivisions=(10, 5, 5))
    solver = ElasticityFEM3D(mesh, young_modulus=2.0e11, poisson_ratio=0.3)
    solver.add_dirichlet_where(
        lambda x, y, z: abs(x) < 1e-12, (0.0, 0.0, 0.0), components=(0, 1, 2)
    )
    solver.add_traction_where(
        lambda x, y, z: abs(x - 2.0) < 1e-12,
        (0.0, -5.0e6, 0.0),
        normal_filter=lambda nx, ny, nz: nx > 0.9,
    )

    k_ff, f_ff, _ = solver.reduced_system()
    t0 = time.perf_counter()
    res_py = solver.solve(method="pcg", tol=1e-13, max_iter=15000)
    py_elapsed = time.perf_counter() - t0
    assert res_py.solve_result.relative_residual < 1e-12

    c_serial = compile_and_run_elasticity_c99(
        k_ff,
        f_ff,
        tol=1e-13,
        max_iter=15000,
        use_openmp=False,
        bench_repeats=5,
        reference_x=res_py.solve_result.x,
    )
    assert c_serial["compiler_warnings"] == ""
    assert c_serial["relative_residual"] < 1e-12
    assert c_serial["max_rel_diff"] is not None
    assert c_serial["max_rel_diff"] < 1e-12
    assert py_elapsed / c_serial["avg_elapsed_s"] > 30.0

    c_omp = compile_and_run_elasticity_c99(
        k_ff,
        f_ff,
        tol=1e-13,
        max_iter=15000,
        use_openmp=True,
        num_threads=4,
        bench_repeats=5,
        reference_x=res_py.solve_result.x,
    )
    assert c_omp["compiler_warnings"] == ""
    assert c_omp["relative_residual"] < 1e-12
    assert c_omp["max_rel_diff"] is not None
    assert c_omp["max_rel_diff"] < 1e-12
    assert py_elapsed / c_omp["avg_elapsed_s"] > 10.0
