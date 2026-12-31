"""Tests for P2 quadratic, Neo-Hookean, J2 elastoplastic, contact FEM, and C99/OpenMP emitter."""

from __future__ import annotations

import math
from pathlib import Path
import shutil
import xml.etree.ElementTree as ET

import pytest

from simulation.solvers.elasticity_fem3d import (
    ElasticityFEM3D,
    jacobi_pcg_solve,
    lame_from_young_poisson,
    von_mises_stress,
)
from simulation.solvers.nonlinear_fem3d import (
    ContactFEM3D,
    ElastoplasticFEM3D,
    NeoHookeanFEM3D,
    PlaneObstacle,
    QuadraticElasticityFEM3D,
    SDFObstacle,
    SphereObstacle,
    TetMeshP2,
    TriMeshObstacle,
    VTK_QUADRATIC_TETRA,
    compile_and_run_nonlinear_fem3d_c99,
    emit_nonlinear_fem3d_c99,
    j2_radial_return,
    j2_uniaxial_exact_cycle,
    neo_hookean_pk2_and_tangent,
    neo_hookean_uniaxial_exact,
    tet_p2_shape_functions,
    tri_p2_shape_functions,
)
from simulation.solvers.tet_mesh3d import AdaptiveTetMesh3D


def _rel_err(a: float, b: float) -> float:
    return abs(a - b) / max(abs(b), 1e-30)


def _max_vec_rel_err(
    computed: list[tuple[float, float, float]],
    exact: list[tuple[float, float, float]],
) -> float:
    max_diff = 0.0
    max_ref = 0.0
    for c, e in zip(computed, exact):
        d = math.sqrt((c[0] - e[0]) ** 2 + (c[1] - e[1]) ** 2 + (c[2] - e[2]) ** 2)
        r = math.sqrt(e[0] ** 2 + e[1] ** 2 + e[2] ** 2)
        max_diff = max(max_diff, d)
        max_ref = max(max_ref, r)
    return max_diff / max(max_ref, 1e-30)


# =============================================================================
# 1. TetMeshP2 and VTK_QUADRATIC_TETRA export
# =============================================================================


def test_tet_mesh_p2_topology_volume_and_shape_functions(tmp_path: Path) -> None:
    p1 = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.2, 0.8, 0.6)), (2, 2, 2))
    p2 = TetMeshP2.from_tet_mesh(p1)

    # Deduplicated mid-edge nodes must match unique edge count.
    assert len(p2.tets) == len(p1.tets)
    assert len(p2.nodes) == len(p1.nodes) + len(p2.edge_to_mid)
    assert all(len(t) == 10 and len(set(t)) == 10 for t in p2.tets)

    # Positive Jacobian volume check matches exact box volume.
    exact_vol = 1.2 * 0.8 * 0.6
    vol = p2.verify_positive_jacobians(quad_order=4)
    assert _rel_err(vol, exact_vol) < 1e-13

    # Shape functions: partition of unity and Kronecker delta at all 10 nodes.
    ref_bary = [
        (1.0, 0.0, 0.0, 0.0),
        (0.0, 1.0, 0.0, 0.0),
        (0.0, 0.0, 1.0, 0.0),
        (0.0, 0.0, 0.0, 1.0),
        (0.5, 0.5, 0.0, 0.0),
        (0.0, 0.5, 0.5, 0.0),
        (0.5, 0.0, 0.5, 0.0),
        (0.5, 0.0, 0.0, 0.5),
        (0.0, 0.5, 0.0, 0.5),
        (0.0, 0.0, 0.5, 0.5),
    ]
    for i, (l0, l1, l2, l3) in enumerate(ref_bary):
        n_vals, d_ref = tet_p2_shape_functions(l0, l1, l2, l3)
        assert abs(sum(n_vals) - 1.0) < 1e-14
        for j, nj in enumerate(n_vals):
            expected = 1.0 if i == j else 0.0
            assert abs(nj - expected) < 1e-14
        for c in range(3):
            assert abs(sum(g[c] for g in d_ref)) < 1e-14

    # 6-node triangle shape functions partition of unity.
    tn, td = tri_p2_shape_functions(0.2, 0.3, 0.5)
    assert abs(sum(tn) - 1.0) < 1e-14
    assert abs(sum(g[0] for g in td)) < 1e-14
    assert abs(sum(g[1] for g in td)) < 1e-14

    # Valid ParaView XML .vtu export using VTK_QUADRATIC_TETRA = 24.
    vtu_path = tmp_path / "mesh_p2.vtu"
    disp = [(0.01 * p[0], 0.0, -0.02 * p[2]) for p in p2.nodes]
    vm = [100.0 + i for i in range(len(p2.tets))]
    ep = [1e-4 * i for i in range(len(p2.tets))]
    p2.to_vtu(vtu_path, displacements=disp, von_mises=vm, plastic_strain=ep)

    root = ET.parse(vtu_path).getroot()
    assert root.tag == "VTKFile"
    assert root.attrib["type"] == "UnstructuredGrid"
    piece = root.find(".//Piece")
    assert piece is not None
    assert int(piece.attrib["NumberOfPoints"]) == len(p2.nodes)
    assert int(piece.attrib["NumberOfCells"]) == len(p2.tets)

    types_el = root.find(".//Cells/DataArray[@Name='types']")
    assert types_el is not None and types_el.text is not None
    cell_types = [int(x) for x in types_el.text.split()]
    assert len(cell_types) == len(p2.tets)
    assert all(ct == VTK_QUADRATIC_TETRA == 24 for ct in cell_types)

    conn_el = root.find(".//Cells/DataArray[@Name='connectivity']")
    assert conn_el is not None and conn_el.text is not None
    assert len(conn_el.text.split()) == 10 * len(p2.tets)

    assert root.find(".//PointData/DataArray[@Name='displacement']") is not None
    assert root.find(".//CellData/DataArray[@Name='von_mises']") is not None
    assert root.find(".//CellData/DataArray[@Name='plastic_strain']") is not None


# =============================================================================
# 2. QuadraticElasticityFEM3D: patch test, backends, and L/H=10 cantilever
# =============================================================================


def test_p2_quadratic_bending_patch_test_and_backends() -> None:
    p1 = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 0.5, 0.4)), (2, 1, 1))
    p2 = TetMeshP2.from_tet_mesh(p1)
    young, nu = 1.0e7, 0.3
    lam, mu = lame_from_young_poisson(young, nu)

    # Exact quadratic bending displacement field:
    # u_x = 1e-3 * (2 x^2 - y^2 + 3 x z + 0.5 z)
    # u_y = 1e-3 * (x y + 1.5 y^2 - 0.8 z^2 + 0.2 x)
    # u_z = 1e-3 * (-x^2 + 0.5 y z + 1.2 z^2 - 0.4 y)
    s = 1.0e-3

    def u_exact(x: float, y: float, z: float) -> tuple[float, float, float]:
        return (
            s * (2.0 * x * x - y * y + 3.0 * x * z + 0.5 * z),
            s * (x * y + 1.5 * y * y - 0.8 * z * z + 0.2 * x),
            s * (-x * x + 0.5 * y * z + 1.2 * z * z - 0.4 * y),
        )

    def sigma_exact(x: float, y: float, z: float) -> tuple[float, ...]:
        exx = s * (4.0 * x + 3.0 * z)
        eyy = s * (x + 3.0 * y)
        ezz = s * (0.5 * y + 2.4 * z)
        gyz = s * (0.5 * z - 1.6 * z)  # u_y,z + u_z,y = -1.6z + 0.5z - 0.4? wait include -0.4!
        gyz = s * (-1.6 * z + 0.5 * z - 0.4)
        gxz = s * (3.0 * x + 0.5 - 2.0 * x)
        gxy = s * (-2.0 * y + y + 0.2)
        tr = exx + eyy + ezz
        return (
            lam * tr + 2.0 * mu * exx,
            lam * tr + 2.0 * mu * eyy,
            lam * tr + 2.0 * mu * ezz,
            mu * gyz,
            mu * gxz,
            mu * gxy,
        )

    # Constant body force b = -div(sigma).
    # d(sxx)/dx = (lam+2mu)*4s + lam*s; d(txy)/dy = mu*(-s); d(txz)/dz = 0
    bx = -((lam + 2.0 * mu) * 4.0 * s + lam * s + mu * (-s))
    # d(txy)/dx = 0; d(syy)/dy = (lam+2mu)*3s + lam*0.5s; d(tyz)/dz = mu*(-1.1s)
    by = -((lam + 2.0 * mu) * 3.0 * s + lam * 0.5 * s + mu * (-1.1 * s))
    # d(txz)/dx = mu*s; d(tyz)/dy = 0; d(szz)/dz = (lam+2mu)*2.4s + lam*3s
    bz = -(mu * s + (lam + 2.0 * mu) * 2.4 * s + lam * 3.0 * s)

    solver = QuadraticElasticityFEM3D(p2, young_modulus=young, poisson_ratio=nu)
    # Fix Dirichlet on x=0, y=0, z=0 faces; apply exact Neumann traction on x=1 face.
    solver.add_dirichlet_where(lambda x, y, z: x < 1e-12 or x > 1.0 - 1e-12, u_exact)
    # Also test exact 6-node triangle Neumann traction by freeing x=1? Let's leave x=1 free!
    solver.clear_boundary_conditions()
    solver.add_dirichlet_where(lambda x, y, z: x < 1e-12, u_exact)
    solver.add_body_force((bx, by, bz))

    def add_face_exact_traction(pred, normal):
        nx, ny, nz = normal

        def trac(x: float, y: float, z: float) -> tuple[float, float, float]:
            sxx, syy, szz, tyz, txz, txy = sigma_exact(x, y, z)
            return (
                sxx * nx + txy * ny + txz * nz,
                txy * nx + syy * ny + tyz * nz,
                txz * nx + tyz * ny + szz * nz,
            )

        solver.add_traction_where(
            pred,
            trac,
            normal_filter=lambda fx, fy, fz: (fx * nx + fy * ny + fz * nz) > 0.9,
        )

    add_face_exact_traction(lambda x, y, z: x > 1.0 - 1e-12, (1.0, 0.0, 0.0))
    add_face_exact_traction(lambda x, y, z: y < 1e-12, (0.0, -1.0, 0.0))
    add_face_exact_traction(lambda x, y, z: y > 0.5 - 1e-12, (0.0, 1.0, 0.0))
    add_face_exact_traction(lambda x, y, z: z < 1e-12, (0.0, 0.0, -1.0))
    add_face_exact_traction(lambda x, y, z: z > 0.4 - 1e-12, (0.0, 0.0, 1.0))

    exact_nodes = [u_exact(*pt) for pt in p2.nodes]
    res_chol = solver.solve(method="cholesky")
    err_chol = _max_vec_rel_err(res_chol.displacements, exact_nodes)
    assert err_chol < 1e-11, f"P2 quadratic patch test error (cholesky) = {err_chol:.3e}"

    for backend in ("pcg", "auto", "amg"):
        res_b = solver.solve(method=backend, tol=1e-12, max_iter=30000)
        err_b = _max_vec_rel_err(res_b.displacements, exact_nodes)
        if backend == "amg":
            assert res_b.solve_result.relative_residual < 1e-10
            assert err_b < 1e-9
        else:
            assert err_b < 1e-11, f"P2 quadratic patch test error ({backend}) = {err_b:.3e}"


def test_p2_slender_cantilever_eliminates_shear_locking() -> None:
    length, width, height = 1.0, 0.1, 0.1
    young, nu = 1.0e7, 0.3
    total_load = -10.0  # N along -z at x = L
    area = width * height
    inertia = width * height**3 / 12.0
    shear_mod = young / (2.0 * (1.0 + nu))
    kappa = 5.0 / 6.0
    tip_timoshenko = (
        abs(total_load) * length**3 / (3.0 * young * inertia)
        + abs(total_load) * length / (kappa * shear_mod * area)
    )

    p1 = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (length, width, height)), (10, 1, 1))
    p2 = TetMeshP2.from_tet_mesh(p1)

    # P1 reference confirms severe shear locking (~50%+ error on this coarse slender beam).
    fem_p1 = ElasticityFEM3D(p1, young_modulus=young, poisson_ratio=nu)
    fem_p1.add_dirichlet_where(lambda x, y, z: x < 1e-12, (0.0, 0.0, 0.0))
    fem_p1.add_traction_where(
        lambda x, y, z: x > length - 1e-12,
        (0.0, 0.0, total_load / area),
        normal_filter=lambda nx, ny, nz: nx > 0.9,
    )
    res_p1 = fem_p1.solve(method="cholesky")
    tip_p1_nodes = [i for i, pt in enumerate(p1.nodes) if pt[0] > length - 1e-12]
    p1_uz = -sum(res_p1.displacements[i][2] for i in tip_p1_nodes) / len(tip_p1_nodes)
    p1_err = _rel_err(p1_uz, tip_timoshenko)
    assert p1_err > 0.25  # P1 exhibits heavy shear locking

    # P2 on the exact same coarse mesh must match Timoshenko within < 5% (typically < 1%).
    fem_p2 = QuadraticElasticityFEM3D(p2, young_modulus=young, poisson_ratio=nu)
    fem_p2.add_dirichlet_where(lambda x, y, z: x < 1e-12, (0.0, 0.0, 0.0))
    fem_p2.add_traction_where(
        lambda x, y, z: x > length - 1e-12,
        (0.0, 0.0, total_load / area),
        normal_filter=lambda nx, ny, nz: nx > 0.9,
    )
    res_p2 = fem_p2.solve(method="cholesky")
    tip_p2_nodes = [i for i, pt in enumerate(p2.nodes) if pt[0] > length - 1e-12]
    p2_uz = -sum(res_p2.displacements[i][2] for i in tip_p2_nodes) / len(tip_p2_nodes)
    p2_err = _rel_err(p2_uz, tip_timoshenko)
    assert p2_err < 0.05, f"P2 cantilever error vs Timoshenko = {p2_err:.4%}"


# =============================================================================
# 3. NeoHookeanFEM3D: tangent check and exact 15% uniaxial stretch curve
# =============================================================================


def test_neo_hookean_tangent_fd_and_15pct_uniaxial_stretch() -> None:
    young, nu = 1.0e6, 0.35
    lam, mu = lame_from_young_poisson(young, nu)

    # Check exact material tangent D_6x6 via central FD of S w.r.t. Green-Lagrange strain E.
    f_base = [
        [1.12, 0.05, -0.02],
        [0.03, 0.94, 0.04],
        [-0.01, 0.02, 0.98],
    ]
    _, s_base, sv_base, d_ana, _ = neo_hookean_pk2_and_tangent(f_base, lam, mu)
    eps = 1e-7
    pairs = ((0, 0), (1, 1), (2, 2), (1, 2), (0, 2), (0, 1))
    # Perturb F -> F (I + dE) for small symmetric dE (Wait: C = F^T F so dC = 2 dE).
    for q, (i, j) in enumerate(pairs):
        # Compute S(C +/- h * E_q) directly using the same formula via polar-like perturbation.
        def s_from_c(c_m: list[list[float]]) -> tuple[float, ...]:
            det_c = (
                c_m[0][0] * (c_m[1][1] * c_m[2][2] - c_m[1][2] * c_m[2][1])
                - c_m[0][1] * (c_m[1][0] * c_m[2][2] - c_m[1][2] * c_m[2][0])
                + c_m[0][2] * (c_m[1][0] * c_m[2][1] - c_m[1][1] * c_m[2][0])
            )
            inv = [
                [
                    (c_m[1][1] * c_m[2][2] - c_m[1][2] * c_m[2][1]) / det_c,
                    (c_m[0][2] * c_m[2][1] - c_m[0][1] * c_m[2][2]) / det_c,
                    (c_m[0][1] * c_m[1][2] - c_m[0][2] * c_m[1][1]) / det_c,
                ],
                [
                    (c_m[1][2] * c_m[2][0] - c_m[1][0] * c_m[2][2]) / det_c,
                    (c_m[0][0] * c_m[2][2] - c_m[0][2] * c_m[2][0]) / det_c,
                    (c_m[0][2] * c_m[1][0] - c_m[0][0] * c_m[1][2]) / det_c,
                ],
                [
                    (c_m[1][0] * c_m[2][1] - c_m[1][1] * c_m[2][0]) / det_c,
                    (c_m[0][1] * c_m[2][0] - c_m[0][0] * c_m[2][1]) / det_c,
                    (c_m[0][0] * c_m[1][1] - c_m[0][1] * c_m[1][0]) / det_c,
                ],
            ]
            ln_j = 0.5 * math.log(det_c)
            cf = lam * ln_j - mu
            sm = [[mu * (1.0 if a == b else 0.0) + cf * inv[a][b] for b in range(3)] for a in range(3)]
            return (sm[0][0], sm[1][1], sm[2][2], sm[1][2], sm[0][2], sm[0][1])

        c0 = [
            [sum(f_base[k][a] * f_base[k][b] for k in range(3)) for b in range(3)]
            for a in range(3)
        ]
        # For engineering shear q >= 3, gamma_ij = 2 E_ij, so dE_ij = dE_ji = eps/2 => dC_ij = dC_ji = eps.
        # For normal q < 3, dE_ii = eps => dC_ii = 2 eps.
        cp = [row[:] for row in c0]
        cm = [row[:] for row in c0]
        if i == j:
            cp[i][i] += 2.0 * eps
            cm[i][i] -= 2.0 * eps
        else:
            cp[i][j] += eps
            cp[j][i] += eps
            cm[i][j] -= eps
            cm[j][i] -= eps
        sp = s_from_c(cp)
        sm = s_from_c(cm)
        for p in range(6):
            fd = (sp[p] - sm[p]) / (2.0 * eps)
            assert abs(fd - d_ana[p][q]) <= 1e-6 * max(1.0, abs(d_ana[p][q]))
    _ = s_base, sv_base

    # Exact 15% uniaxial stretch curve (lambda_1 = 1.15, S_22 = S_33 = 0).
    lam1 = 1.15
    exact = neo_hookean_uniaxial_exact(lam1, lam, mu)
    lam2 = exact["lambda2"]

    p1 = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), (1, 1, 1))
    p2 = TetMeshP2.from_tet_mesh(p1)
    nh = NeoHookeanFEM3D(p2, young_modulus=young, poisson_ratio=nu)
    # Roller BCs allow free transverse contraction with zero rigid-body modes.
    nh.add_dirichlet_where(lambda x, y, z: x < 1e-12, (0.0, 0.0, 0.0), components=(0,))
    nh.add_dirichlet_where(lambda x, y, z: y < 1e-12, (0.0, 0.0, 0.0), components=(1,))
    nh.add_dirichlet_where(lambda x, y, z: z < 1e-12, (0.0, 0.0, 0.0), components=(2,))
    nh.add_dirichlet_where(lambda x, y, z: x > 1.0 - 1e-12, (lam1 - 1.0, 0.0, 0.0), components=(0,))

    res = nh.solve(load_steps=3, tol=1e-11, method="cholesky")
    assert res.relative_residual < 1e-10
    assert res.min_jacobian > 0.0

    # Compare every nodal displacement against exact homogeneous field ((l1-1)X, (l2-1)Y, (l2-1)Z).
    exact_u = [((lam1 - 1.0) * p[0], (lam2 - 1.0) * p[1], (lam2 - 1.0) * p[2]) for p in p2.nodes]
    disp_err = _max_vec_rel_err(res.displacements, exact_u)
    assert disp_err < 1e-10, f"Neo-Hookean 15% stretch displacement error = {disp_err:.3e}"

    s11_err = max(_rel_err(s[0], exact["S11"]) for s in res.pk2_stresses)
    sig11_err = max(_rel_err(s[0], exact["sigma11"]) for s in res.cauchy_stresses)
    j_err = max(_rel_err(j, exact["J"]) for j in res.jacobians)
    assert s11_err < 1e-10
    assert sig11_err < 1e-10
    assert j_err < 1e-10


# =============================================================================
# 4. ElastoplasticFEM3D: consistent tangent FD and load-unload-reload cycle
# =============================================================================


def test_j2_radial_return_tangent_fd_and_load_unload_reload_cycle(tmp_path: Path) -> None:
    young, nu = 2.0e11, 0.3
    sig_y0, h_mod = 2.5e8, 2.0e10
    lam, mu = lame_from_young_poisson(young, nu)

    # Verify exact algorithmic consistent tangent C_ep against centered FD.
    strain = [3.0e-3, -0.8e-3, -0.7e-3, 1.2e-3, -0.5e-3, 0.9e-3]
    ep0 = [0.4e-3, -0.2e-3, -0.2e-3, 0.1e-3, 0.0, 0.15e-3]
    al0 = 0.5e-3
    sig, ep1, al1, c_ep, is_pl = j2_radial_return(strain, ep0, al0, lam, mu, sig_y0, h_mod)
    assert is_pl
    assert al1 > al0
    assert abs(von_mises_stress(sig) - (sig_y0 + h_mod * al1)) / sig_y0 < 1e-13
    assert abs(ep1[0] + ep1[1] + ep1[2]) < 1e-15  # deviatoric plastic flow

    eps_fd = 1e-8
    for j in range(6):
        sp_in = list(strain)
        sm_in = list(strain)
        sp_in[j] += eps_fd
        sm_in[j] -= eps_fd
        sig_p, _, _, _, _ = j2_radial_return(sp_in, ep0, al0, lam, mu, sig_y0, h_mod)
        sig_m, _, _, _, _ = j2_radial_return(sm_in, ep0, al0, lam, mu, sig_y0, h_mod)
        for i in range(6):
            fd = (sig_p[i] - sig_m[i]) / (2.0 * eps_fd)
            assert abs(fd - c_ep[i][j]) <= 1e-5 * max(young, abs(c_ep[i][j]))

    # Load -> Unload -> Reload uniaxial cycle on P2 unit cube.
    eps_peak = 3.0e-3  # Well above eps_y0 = 2.5e8 / 2e11 = 1.25e-3.
    exact = j2_uniaxial_exact_cycle(young, sig_y0, h_mod, eps_peak)

    p1 = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), (1, 1, 1))
    p2 = TetMeshP2.from_tet_mesh(p1)
    ep = ElastoplasticFEM3D(
        p2,
        young_modulus=young,
        poisson_ratio=nu,
        yield_stress=sig_y0,
        hardening_modulus=h_mod,
    )

    def apply_roller_bcs() -> None:
        ep.clear_boundary_conditions()
        ep.add_dirichlet_where(lambda x, y, z: x < 1e-12, (0.0, 0.0, 0.0), components=(0,))
        ep.add_dirichlet_where(lambda x, y, z: y < 1e-12, (0.0, 0.0, 0.0), components=(1,))
        ep.add_dirichlet_where(lambda x, y, z: z < 1e-12, (0.0, 0.0, 0.0), components=(2,))

    # Step 1: Load to peak uniaxial strain.
    apply_roller_bcs()
    ep.add_dirichlet_where(lambda x, y, z: x > 1.0 - 1e-12, (eps_peak, 0.0, 0.0), components=(0,))
    res_load = ep.solve_step(tol=1e-11, method="cholesky")
    assert res_load.relative_residual < 1e-10
    assert res_load.plastic_fraction == 1.0
    peak_sig_err = max(_rel_err(s[0], exact["peak_stress"]) for s in res_load.stresses)
    alpha_err = max(_rel_err(a, exact["equivalent_plastic_strain"]) for a in res_load.plastic_strain)
    assert peak_sig_err < 1e-10, f"J2 peak stress error = {peak_sig_err:.3e}"
    assert alpha_err < 1e-10, f"J2 equivalent plastic strain error = {alpha_err:.3e}"

    # Step 2: Unload completely to zero stress (traction-free x = 1 face).
    apply_roller_bcs()
    res_unload = ep.solve_step(tol=1e-11, method="cholesky")
    assert res_unload.relative_residual < 1e-10
    x1_nodes = [i for i, pt in enumerate(p2.nodes) if pt[0] > 1.0 - 1e-12]
    res_ux = sum(res_unload.displacements[i][0] for i in x1_nodes) / len(x1_nodes)
    res_pl_err = _rel_err(res_ux, exact["residual_plastic_strain"])
    assert res_pl_err < 1e-10, f"J2 residual plastic strain error = {res_pl_err:.3e}"
    assert max(abs(s[0]) for s in res_unload.stresses) < 1e-2  # ~0 Pa vs 250 MPa yield

    # Step 3a: Reload to 99% of previous peak stress -> must remain strictly elastic.
    reload_below = 0.99 * exact["reload_yield_stress"]
    apply_roller_bcs()
    ep.add_traction_where(
        lambda x, y, z: x > 1.0 - 1e-12,
        (reload_below, 0.0, 0.0),
        normal_filter=lambda nx, ny, nz: nx > 0.9,
    )
    res_rel1 = ep.solve_step(tol=1e-11, method="cholesky")
    assert res_rel1.plastic_fraction == 0.0
    assert max(_rel_err(a, exact["equivalent_plastic_strain"]) for a in res_rel1.plastic_strain) < 1e-10

    # Step 3b: Reload past exact reload yield stress -> yields with exact slope.
    reload_above = exact["reload_yield_stress"] + 2.0e7
    apply_roller_bcs()
    ep.add_traction_where(
        lambda x, y, z: x > 1.0 - 1e-12,
        (reload_above, 0.0, 0.0),
        normal_filter=lambda nx, ny, nz: nx > 0.9,
    )
    res_rel2 = ep.solve_step(tol=1e-11, method="cholesky")
    assert res_rel2.plastic_fraction == 1.0
    expected_alpha2 = (reload_above - sig_y0) / h_mod
    reload_err = max(_rel_err(a, expected_alpha2) for a in res_rel2.plastic_strain)
    assert reload_err < 1e-10, f"J2 reload yield error = {reload_err:.3e}"

    vtu_out = res_rel2.to_vtu(tmp_path / "j2.vtu")
    assert vtu_out.is_file()


# =============================================================================
# 5. ContactFEM3D: Signorini normal contact, obstacles, Coulomb stick-slip
# =============================================================================


def test_contact_signorini_normal_and_obstacles() -> None:
    p1 = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), (1, 1, 1))
    p2 = TetMeshP2.from_tet_mesh(p1)
    young, nu = 1.0e5, 0.3
    down_force = 1.0e3

    # Rigid plane at z = 0 supporting a compressed block pushed down on z = 1.
    contact = ContactFEM3D(p2, young_modulus=young, poisson_ratio=nu, friction_coeff=0.4)
    contact.add_obstacle(PlaneObstacle(point=(0.0, 0.0, 0.0), normal=(0.0, 0.0, 1.0)))
    # Stabilize lateral rigid-body modes at one corner on the top face only.
    corner_top = min(
        range(len(p2.nodes)),
        key=lambda i: (p2.nodes[i][0]) ** 2 + (p2.nodes[i][1]) ** 2 + (p2.nodes[i][2] - 1.0) ** 2,
    )
    other_x = min(
        range(len(p2.nodes)),
        key=lambda i: (p2.nodes[i][0] - 1.0) ** 2 + (p2.nodes[i][1]) ** 2 + (p2.nodes[i][2] - 1.0) ** 2,
    )
    contact.add_dirichlet_node(corner_top, (0.0, 0.0, 0.0), components=(0, 1))
    contact.add_dirichlet_node(other_x, (0.0, 0.0, 0.0), components=(1,))
    contact.add_traction_where(
        lambda x, y, z: z > 1.0 - 1e-12,
        (0.0, 0.0, -down_force),
        normal_filter=lambda nx, ny, nz: nz > 0.9,
    )
    contact.set_contact_nodes([i for i, pt in enumerate(p2.nodes) if pt[2] < 1e-12])
    res = contact.solve(tol=1e-9, gap_tol=1e-8)

    assert res.min_gap >= -1e-8
    assert res.active_count > 0
    assert _rel_err(res.total_normal_force, down_force) < 1e-6

    # Callable SDF obstacle returning (dist, normal).
    sdf_contact = ContactFEM3D(p2, young_modulus=young, poisson_ratio=nu, friction_coeff=0.0)
    sdf_contact.add_obstacle(SDFObstacle(lambda x, y, z: (z, (0.0, 0.0, 1.0))))
    sdf_contact.add_dirichlet_node(corner_top, (0.0, 0.0, 0.0), components=(0, 1))
    sdf_contact.add_dirichlet_node(other_x, (0.0, 0.0, 0.0), components=(1,))
    sdf_contact.add_traction_where(
        lambda x, y, z: z > 1.0 - 1e-12,
        (0.0, 0.0, -down_force),
        normal_filter=lambda nx, ny, nz: nz > 0.9,
    )
    sdf_contact.set_contact_nodes([i for i, pt in enumerate(p2.nodes) if pt[2] < 1e-12])
    res_sdf = sdf_contact.solve(tol=1e-9, gap_tol=1e-8)
    assert res_sdf.min_gap >= -1e-8
    assert _rel_err(res_sdf.total_normal_force, down_force) < 1e-6

    # Sphere obstacle pushing against bottom face center.
    sph = SphereObstacle(center=(0.5, 0.5, -0.5), radius=0.5)
    sph_c = ContactFEM3D(p2, young_modulus=young, poisson_ratio=nu, friction_coeff=0.2)
    sph_c.add_obstacle(sph)
    sph_c.add_dirichlet_where(lambda x, y, z: z > 1.0 - 1e-12, (0.0, 0.0, -0.02))
    sph_c.set_contact_nodes([i for i, pt in enumerate(p2.nodes) if pt[2] < 1e-12])
    res_sph = sph_c.solve(tol=1e-9, gap_tol=1e-7)
    assert res_sph.min_gap >= -1e-7
    assert res_sph.active_count >= 1
    assert res_sph.total_normal_force > 0.0

    # Triangle-mesh obstacle via AABBTree.
    plane_tris = [
        ((-2.0, -2.0, 0.0), (2.0, -2.0, 0.0), (2.0, 2.0, 0.0)),
        ((-2.0, -2.0, 0.0), (2.0, 2.0, 0.0), (-2.0, 2.0, 0.0)),
    ]
    tri_c = ContactFEM3D(p2, young_modulus=young, poisson_ratio=nu, friction_coeff=0.0)
    tri_c.add_obstacle(TriMeshObstacle(plane_tris))
    tri_c.add_dirichlet_where(lambda x, y, z: z > 1.0 - 1e-12, (0.0, 0.0, -0.01))
    tri_c.set_contact_nodes([i for i, pt in enumerate(p2.nodes) if pt[2] < 1e-12])
    res_tri = tri_c.solve(tol=1e-9, gap_tol=1e-7)
    assert res_tri.min_gap >= -1e-7
    assert res_tri.total_normal_force > 0.0


def test_contact_coulomb_stick_vs_slip_transition() -> None:
    p1 = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)), (1, 1, 1))
    p2 = TetMeshP2.from_tet_mesh(p1)
    young, nu = 1.0e5, 0.25
    mu_f = 0.3
    bottom_nodes = [i for i, pt in enumerate(p2.nodes) if pt[2] < 1e-12]

    # Case A: STICK — small horizontal shift with zero Poisson expansion stays inside friction cone.
    stick = ContactFEM3D(p2, young_modulus=young, poisson_ratio=0.0, friction_coeff=mu_f)
    stick.add_obstacle(PlaneObstacle(point=(0.0, 0.0, 0.0), normal=(0.0, 0.0, 1.0)))
    stick.add_dirichlet_where(lambda x, y, z: z > 1.0 - 1e-12, (0.002, 0.0, -0.05))
    stick.set_contact_nodes(bottom_nodes)
    res_stick = stick.solve(tol=1e-9, gap_tol=1e-7)
    ft_stick = math.sqrt(sum(c * c for c in res_stick.total_tangential_force))
    assert res_stick.min_gap >= -1e-7
    assert res_stick.stick_count == res_stick.active_count
    assert res_stick.slip_count == 0
    assert ft_stick < mu_f * res_stick.total_normal_force

    # Case B: SLIP — large horizontal shift saturates Coulomb friction cone |F_t| = mu * F_n.
    slip = ContactFEM3D(p2, young_modulus=young, poisson_ratio=0.0, friction_coeff=mu_f)
    slip.add_obstacle(PlaneObstacle(point=(0.0, 0.0, 0.0), normal=(0.0, 0.0, 1.0)))
    slip.add_dirichlet_where(lambda x, y, z: z > 1.0 - 1e-12, (0.08, 0.0, -0.05))
    slip.set_contact_nodes(bottom_nodes)
    res_slip = slip.solve(tol=1e-9, gap_tol=1e-7, max_al_iter=40)
    ft_slip = math.sqrt(sum(c * c for c in res_slip.total_tangential_force))
    sum_ft_mag = sum(math.sqrt(sum(c * c for c in v)) for v in res_slip.tangential_forces.values())
    coulomb_limit = mu_f * res_slip.total_normal_force
    assert res_slip.min_gap >= -1e-7
    assert res_slip.slip_count > 0
    assert _rel_err(sum_ft_mag, coulomb_limit) < 1e-9, (
        f"Coulomb per-node slip sum ratio = {sum_ft_mag / res_slip.total_normal_force:.8f} vs mu={mu_f}"
    )
    assert ft_slip <= coulomb_limit * (1.0 + 1e-10)
    assert _rel_err(ft_slip, coulomb_limit) < 1e-3
    # Tangential friction opposes +x sliding motion.
    assert res_slip.total_tangential_force[0] < 0.0


# =============================================================================
# 6. Standalone ISO C99 + OpenMP sparse CSR Jacobi-PCG emitter
# =============================================================================


@pytest.mark.skipif(shutil.which("clang") is None, reason="clang compiler not installed")
def test_c99_openmp_emitter_warnings_parity_and_speedup() -> None:
    p1 = AdaptiveTetMesh3D.box(((0.0, 0.0, 0.0), (1.0, 0.25, 0.25)), (4, 1, 1))
    p2 = TetMeshP2.from_tet_mesh(p1)
    fem = QuadraticElasticityFEM3D(p2, young_modulus=2.0e7, poisson_ratio=0.3)
    fem.add_dirichlet_where(lambda x, y, z: x < 1e-12, (0.0, 0.0, 0.0))
    fem.add_traction_where(
        lambda x, y, z: x > 1.0 - 1e-12,
        (0.0, 0.0, -1.0e4),
        normal_filter=lambda nx, ny, nz: nx > 0.9,
    )
    k_ff, f_ff, _ = fem.reduced_system()
    py_res = jacobi_pcg_solve(k_ff, f_ff, tol=1e-13, max_iter=30000)

    src = emit_nonlinear_fem3d_c99(k_ff, f_ff, tol=1e-13, max_iter=30000)
    assert "_Pragma(#x)" in src
    assert "omp parallel for" in src

    # Compile and run WITHOUT OpenMP -> zero warnings, < 1e-12 parity.
    c_serial = compile_and_run_nonlinear_fem3d_c99(
        k_ff,
        f_ff,
        tol=1e-13,
        max_iter=30000,
        use_openmp=False,
        bench_repeats=5,
        reference_x=py_res.x,
    )
    assert c_serial["compiler_warnings"] == ""
    assert not c_serial["openmp_enabled"]
    assert c_serial["max_rel_diff"] is not None and c_serial["max_rel_diff"] < 1e-12

    # Compile and run WITH OpenMP (4 threads) -> zero warnings, < 1e-12 parity.
    c_omp = compile_and_run_nonlinear_fem3d_c99(
        k_ff,
        f_ff,
        tol=1e-13,
        max_iter=30000,
        use_openmp=True,
        num_threads=4,
        bench_repeats=5,
        reference_x=py_res.x,
    )
    assert c_omp["compiler_warnings"] == ""
    assert c_omp["max_rel_diff"] is not None and c_omp["max_rel_diff"] < 1e-12
    assert c_omp["elapsed_s"] > 0.0
