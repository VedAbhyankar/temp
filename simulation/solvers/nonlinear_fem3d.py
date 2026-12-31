"""Pure-Python P2 quadratic and nonlinear 3D tetrahedral FEM solvers.

Standard library, `mathematics/`, `physics/`, and `simulation/` only (`A0.49`, single-threaded,
zero third-party numeric packages).

Provides:
  - `TetMeshP2`: 10-node quadratic isoparametric tetrahedral mesh built from any
    `AdaptiveTetMesh3D` (`TetMeshP2.from_tet_mesh(mesh)`), with deduplicated edge-midpoint nodes,
    positive Jacobian volume checks, 6-node quadratic boundary triangles, and ParaView XML `.vtu`
    export using `VTK_QUADRATIC_TETRA = 24`.
  - `QuadraticElasticityFEM3D`: 3 DOF/node linear elasticity with exact 30x30 element stiffness,
    Dirichlet elimination, 6-node quadratic triangle Neumann traction, body forces, and `pcg` /
    `cholesky` / `amg` / `auto` linear backends.
  - `NeoHookeanFEM3D`: Total Lagrangian finite-strain compressible Neo-Hookean hyperelasticity
    `W(F) = (mu/2)(I_1 - 3 - 2 ln J) + (lambda/2)(ln J)^2`, exact second Piola-Kirchhoff stress,
    exact consistent material and geometric tangent `K_T`, and damped Newton-Raphson load stepping.
  - `ElastoplasticFEM3D`: small-strain 3D J2 von Mises elastoplasticity with linear isotropic
    hardening, exact radial return mapping, per-Gauss-point history `(eps_p, alpha)`, and exact
    algorithmic consistent tangent `C_ep`.
  - `ContactFEM3D`: 3D unilateral Signorini contact plus Coulomb stick-slip friction using
    augmented-Lagrangian iterations against rigid analytical planes, spheres, SDF callables, or
    triangle meshes indexed by `AABBTree`.
  - Standalone ISO C99 + OpenMP sparse CSR Jacobi-PCG emitter (`emit_nonlinear_fem3d_c99`) and
    compile/run driver (`compile_and_run_nonlinear_fem3d_c99`) with `_Pragma` guards.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from typing import Any, Callable, Mapping, Sequence

from simulation.solvers.elasticity_fem3d import (
    _format_c_double_array,
    _format_c_int_array,
    detect_openmp_flags,
    isotropic_constitutive_matrix,
    jacobi_pcg_solve,
    lame_from_young_poisson,
    voigt_to_tensor3,
    von_mises_stress,
    young_poisson_from_lame,
)
from simulation.solvers.mesh_dynamics import AABBTree, _closest_point_triangle_bary
from simulation.solvers.sparse_solvers import (
    RugeStubenAMG,
    SparseCSR,
    SparseSolveResult,
    sparse_cholesky_solve,
    sparse_lu_solve,
)
from simulation.solvers.tet_mesh3d import (
    AdaptiveTetMesh3D,
    Edge,
    Face,
    Vec3,
    _cross,
    _dot,
    _norm,
    _sub,
    tet_volume,
)

TIER = (10, "")

VTK_QUADRATIC_TETRA = 24

Voigt6 = tuple[float, float, float, float, float, float]
Tensor3 = tuple[Vec3, Vec3, Vec3]
TetP2 = tuple[int, int, int, int, int, int, int, int, int, int]
TriP2 = tuple[int, int, int, int, int, int]
QuadPointTet = tuple[float, float, float, float, float]  # (L0, L1, L2, L3, w_norm)
QuadPointTri = tuple[float, float, float, float]  # (L0, L1, L2, w_norm)

# VTK_QUADRATIC_TETRA (24) local edge ordering connecting corner pairs (u, v).
# Local nodes 4..9 sit at midpoints of edges (0,1), (1,2), (0,2), (0,3), (1,3), (2,3).
_P2_EDGES_LOCAL: tuple[tuple[int, int], ...] = (
    (0, 1),
    (1, 2),
    (0, 2),
    (0, 3),
    (1, 3),
    (2, 3),
)

# Symmetric 4-point tetrahedral Gauss rule (exact through degree 2, all positive weights).
_SQRT5 = math.sqrt(5.0)
_G4_A = (5.0 + 3.0 * _SQRT5) / 20.0
_G4_B = (5.0 - _SQRT5) / 20.0
TET_GAUSS_4: tuple[QuadPointTet, ...] = (
    (_G4_A, _G4_B, _G4_B, _G4_B, 0.25),
    (_G4_B, _G4_A, _G4_B, _G4_B, 0.25),
    (_G4_B, _G4_B, _G4_A, _G4_B, 0.25),
    (_G4_B, _G4_B, _G4_B, _G4_A, 0.25),
)

# 5-point tetrahedral Gauss rule (exact through degree 3).
TET_GAUSS_5: tuple[QuadPointTet, ...] = (
    (0.25, 0.25, 0.25, 0.25, -0.8),
    (0.5, 1.0 / 6.0, 1.0 / 6.0, 1.0 / 6.0, 0.45),
    (1.0 / 6.0, 0.5, 1.0 / 6.0, 1.0 / 6.0, 0.45),
    (1.0 / 6.0, 1.0 / 6.0, 0.5, 1.0 / 6.0, 0.45),
    (1.0 / 6.0, 1.0 / 6.0, 1.0 / 6.0, 0.5, 0.45),
)

# 11-point Keast tetrahedral Gauss rule (exact through degree 4).
_K11_A2 = (1.0 + math.sqrt(5.0 / 14.0)) / 4.0
_K11_B2 = (1.0 - math.sqrt(5.0 / 14.0)) / 4.0
_K11_W1 = 6.0 * (343.0 / 45000.0)
_K11_W2 = 6.0 * (56.0 / 2250.0)
TET_GAUSS_11: tuple[QuadPointTet, ...] = (
    (0.25, 0.25, 0.25, 0.25, 6.0 * (-74.0 / 5625.0)),
    (11.0 / 14.0, 1.0 / 14.0, 1.0 / 14.0, 1.0 / 14.0, _K11_W1),
    (1.0 / 14.0, 11.0 / 14.0, 1.0 / 14.0, 1.0 / 14.0, _K11_W1),
    (1.0 / 14.0, 1.0 / 14.0, 11.0 / 14.0, 1.0 / 14.0, _K11_W1),
    (1.0 / 14.0, 1.0 / 14.0, 1.0 / 14.0, 11.0 / 14.0, _K11_W1),
    (_K11_A2, _K11_A2, _K11_B2, _K11_B2, _K11_W2),
    (_K11_A2, _K11_B2, _K11_A2, _K11_B2, _K11_W2),
    (_K11_A2, _K11_B2, _K11_B2, _K11_A2, _K11_W2),
    (_K11_B2, _K11_A2, _K11_A2, _K11_B2, _K11_W2),
    (_K11_B2, _K11_A2, _K11_B2, _K11_A2, _K11_W2),
    (_K11_B2, _K11_B2, _K11_A2, _K11_A2, _K11_W2),
)

# 7-point symmetric Dunavant/Radon triangle rule (exact through degree 5, all positive weights).
_S15 = math.sqrt(15.0)
_T7_A1 = (6.0 - _S15) / 21.0
_T7_B1 = (9.0 + 2.0 * _S15) / 21.0
_T7_W1 = (155.0 - _S15) / 1200.0
_T7_A2 = (6.0 + _S15) / 21.0
_T7_B2 = (9.0 - 2.0 * _S15) / 21.0
_T7_W2 = (155.0 + _S15) / 1200.0
TRI_GAUSS_7: tuple[QuadPointTri, ...] = (
    (1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0, 9.0 / 40.0),
    (_T7_A1, _T7_A1, _T7_B1, _T7_W1),
    (_T7_A1, _T7_B1, _T7_A1, _T7_W1),
    (_T7_B1, _T7_A1, _T7_A1, _T7_W1),
    (_T7_A2, _T7_A2, _T7_B2, _T7_W2),
    (_T7_A2, _T7_B2, _T7_A2, _T7_W2),
    (_T7_B2, _T7_A2, _T7_A2, _T7_W2),
)

# Voigt pair mapping for [xx, yy, zz, yz, xz, xy].
_VOIGT_PAIRS: tuple[tuple[int, int], ...] = (
    (0, 0),
    (1, 1),
    (2, 2),
    (1, 2),
    (0, 2),
    (0, 1),
)


class NonlinearFEM3DError(ValueError):
    """Raised when P2, hyperelastic, elastoplastic, contact, or C99 FEM inputs fail checks."""


def _select_tet_gauss(order: int) -> tuple[QuadPointTet, ...]:
    if order == 4:
        return TET_GAUSS_4
    if order == 5:
        return TET_GAUSS_5
    if order == 11:
        return TET_GAUSS_11
    raise NonlinearFEM3DError(f"unsupported tet quadrature rule {order}; expected 4, 5, or 11")


def _edge_key(u: int, v: int) -> Edge:
    return (u, v) if u < v else (v, u)


def _mat3_det(m: Sequence[Sequence[float]]) -> float:
    return (
        m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
        - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
        + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    )


def _mat3_inv(m: Sequence[Sequence[float]]) -> tuple[float, tuple[Vec3, Vec3, Vec3]]:
    """Return `(det(m), m^{-1})` for a 3x3 matrix."""
    c00 = m[1][1] * m[2][2] - m[1][2] * m[2][1]
    c01 = m[1][2] * m[2][0] - m[1][0] * m[2][2]
    c02 = m[1][0] * m[2][1] - m[1][1] * m[2][0]
    det = m[0][0] * c00 + m[0][1] * c01 + m[0][2] * c02
    if not math.isfinite(det) or abs(det) <= 1e-30:
        raise NonlinearFEM3DError(f"singular or degenerate 3x3 Jacobian/tensor (det={det})")
    inv_det = 1.0 / det
    c10 = m[0][2] * m[2][1] - m[0][1] * m[2][2]
    c11 = m[0][0] * m[2][2] - m[0][2] * m[2][0]
    c12 = m[0][1] * m[2][0] - m[0][0] * m[2][1]
    c20 = m[0][1] * m[1][2] - m[0][2] * m[1][1]
    c21 = m[0][2] * m[1][0] - m[0][0] * m[1][2]
    c22 = m[0][0] * m[1][1] - m[0][1] * m[1][0]
    return (
        det,
        (
            (c00 * inv_det, c10 * inv_det, c20 * inv_det),
            (c01 * inv_det, c11 * inv_det, c21 * inv_det),
            (c02 * inv_det, c12 * inv_det, c22 * inv_det),
        ),
    )


def _mat3_mul(
    a: Sequence[Sequence[float]], b: Sequence[Sequence[float]]
) -> tuple[Vec3, Vec3, Vec3]:
    return (
        (
            a[0][0] * b[0][0] + a[0][1] * b[1][0] + a[0][2] * b[2][0],
            a[0][0] * b[0][1] + a[0][1] * b[1][1] + a[0][2] * b[2][1],
            a[0][0] * b[0][2] + a[0][1] * b[1][2] + a[0][2] * b[2][2],
        ),
        (
            a[1][0] * b[0][0] + a[1][1] * b[1][0] + a[1][2] * b[2][0],
            a[1][0] * b[0][1] + a[1][1] * b[1][1] + a[1][2] * b[2][1],
            a[1][0] * b[0][2] + a[1][1] * b[1][2] + a[1][2] * b[2][2],
        ),
        (
            a[2][0] * b[0][0] + a[2][1] * b[1][0] + a[2][2] * b[2][0],
            a[2][0] * b[0][1] + a[2][1] * b[1][1] + a[2][2] * b[2][1],
            a[2][0] * b[0][2] + a[2][1] * b[1][2] + a[2][2] * b[2][2],
        ),
    )


def _vec_norm(v: Sequence[float]) -> float:
    return math.sqrt(math.fsum(x * x for x in v))


def _solve_linear_backend(
    k_ff: SparseCSR,
    f_ff: Sequence[float],
    method: str,
    *,
    tol: float = 1e-12,
    max_iter: int = 30000,
    amg_kwargs: Mapping[str, Any] | None = None,
    allow_lu_fallback: bool = False,
) -> SparseSolveResult:
    if method not in ("auto", "pcg", "cholesky", "amg", "lu"):
        raise NonlinearFEM3DError(
            f"unsupported solver method {method!r}; expected 'auto', 'pcg', 'cholesky', 'amg', or 'lu'"
        )
    f_list = [float(v) for v in f_ff]
    if method == "lu":
        return sparse_lu_solve(k_ff, f_list, reorder=True)
    if method == "auto":
        if not k_ff.is_symmetric(tol=1e-10):
            return sparse_lu_solve(k_ff, f_list, reorder=True)
        chosen = "cholesky" if k_ff.nrows <= 600 else "pcg"
    else:
        chosen = method

    try:
        if chosen == "cholesky":
            return sparse_cholesky_solve(k_ff, f_list, reorder=True)
        if chosen == "pcg":
            return jacobi_pcg_solve(k_ff, f_list, tol=tol, max_iter=max_iter)
        amg = RugeStubenAMG(k_ff, **(dict(amg_kwargs) if amg_kwargs else {}))
        return amg.pcg_solve(f_list, tol=tol, max_iter=max_iter)
    except Exception:
        if allow_lu_fallback:
            return sparse_lu_solve(k_ff, f_list, reorder=True)
        raise


def _reduce_sparse_system(
    k_full: SparseCSR,
    rhs_full: Sequence[float],
    dirichlet: Mapping[int, float],
) -> tuple[SparseCSR, list[float], list[int]]:
    n_dofs = k_full.nrows
    free_dofs = [i for i in range(n_dofs) if i not in dirichlet]
    n_free = len(free_dofs)
    if n_free == 0:
        raise NonlinearFEM3DError("all DOFs are constrained; no free DOFs remain to solve")
    dof_to_free = [-1] * n_dofs
    for new_i, old_i in enumerate(free_dofs):
        dof_to_free[old_i] = new_i

    indptr_full = k_full.indptr
    indices_full = k_full.indices
    data_full = k_full.data
    f_ff = [0.0] * n_free
    indptr = [0] * (n_free + 1)
    indices: list[int] = []
    data: list[float] = []

    for new_i, old_i in enumerate(free_dofs):
        val_rhs = float(rhs_full[old_i])
        for k in range(indptr_full[old_i], indptr_full[old_i + 1]):
            col = indices_full[k]
            v = data_full[k]
            new_j = dof_to_free[col]
            if new_j >= 0:
                indices.append(new_j)
                data.append(v)
            else:
                val_rhs -= v * dirichlet[col]
        f_ff[new_i] = val_rhs
        indptr[new_i + 1] = len(indices)

    return (SparseCSR(n_free, n_free, indptr, indices, data), f_ff, free_dofs)


def _reduce_tangent_zero_dirichlet(
    k_full: SparseCSR,
    residual_full: Sequence[float],
    dirichlet: Mapping[int, float],
) -> tuple[SparseCSR, list[float], list[int]]:
    """Restrict tangent and residual to free DOFs (Dirichlet increment is zero)."""
    n_dofs = k_full.nrows
    free_dofs = [i for i in range(n_dofs) if i not in dirichlet]
    n_free = len(free_dofs)
    if n_free == 0:
        return (SparseCSR(0, 0, [0], [], []), [], [])
    dof_to_free = [-1] * n_dofs
    for new_i, old_i in enumerate(free_dofs):
        dof_to_free[old_i] = new_i

    indptr_full = k_full.indptr
    indices_full = k_full.indices
    data_full = k_full.data
    r_ff = [float(residual_full[old_i]) for old_i in free_dofs]
    indptr = [0] * (n_free + 1)
    indices: list[int] = []
    data: list[float] = []

    for new_i, old_i in enumerate(free_dofs):
        for k in range(indptr_full[old_i], indptr_full[old_i + 1]):
            new_j = dof_to_free[indices_full[k]]
            if new_j >= 0:
                indices.append(new_j)
                data.append(data_full[k])
        indptr[new_i + 1] = len(indices)

    return (SparseCSR(n_free, n_free, indptr, indices, data), r_ff, free_dofs)


# =============================================================================
# 1. P2 Quadratic Shape Functions and TetMeshP2
# =============================================================================


def tet_p2_shape_functions(
    l0: float, l1: float, l2: float, l3: float
) -> tuple[tuple[float, ...], tuple[Vec3, ...]]:
    """Evaluate 10-node P2 tet shape functions `N_a` and reference gradients `(dN/dr, dN/ds, dN/dt)`."""
    n_vals = (
        l0 * (2.0 * l0 - 1.0),
        l1 * (2.0 * l1 - 1.0),
        l2 * (2.0 * l2 - 1.0),
        l3 * (2.0 * l3 - 1.0),
        4.0 * l0 * l1,
        4.0 * l1 * l2,
        4.0 * l0 * l2,
        4.0 * l0 * l3,
        4.0 * l1 * l3,
        4.0 * l2 * l3,
    )
    # Derivatives w.r.t. (r=L1, s=L2, t=L3) with L0 = 1 - r - s - t.
    g0 = 4.0 * l0 - 1.0
    g1 = 4.0 * l1 - 1.0
    g2 = 4.0 * l2 - 1.0
    g3 = 4.0 * l3 - 1.0
    d_ref: tuple[Vec3, ...] = (
        (-g0, -g0, -g0),  # 0
        (g1, 0.0, 0.0),  # 1
        (0.0, g2, 0.0),  # 2
        (0.0, 0.0, g3),  # 3
        (4.0 * (l0 - l1), -4.0 * l1, -4.0 * l1),  # 4: (0,1)
        (4.0 * l2, 4.0 * l1, 0.0),  # 5: (1,2)
        (-4.0 * l2, 4.0 * (l0 - l2), -4.0 * l2),  # 6: (0,2)
        (-4.0 * l3, -4.0 * l3, 4.0 * (l0 - l3)),  # 7: (0,3)
        (4.0 * l3, 0.0, 4.0 * l1),  # 8: (1,3)
        (0.0, 4.0 * l3, 4.0 * l2),  # 9: (2,3)
    )
    return (n_vals, d_ref)


def tri_p2_shape_functions(
    l0: float, l1: float, l2: float
) -> tuple[tuple[float, ...], tuple[tuple[float, float], ...]]:
    """Evaluate 6-node P2 triangle shape functions and derivatives w.r.t. `(r=L1, s=L2)`."""
    n_vals = (
        l0 * (2.0 * l0 - 1.0),
        l1 * (2.0 * l1 - 1.0),
        l2 * (2.0 * l2 - 1.0),
        4.0 * l0 * l1,
        4.0 * l1 * l2,
        4.0 * l0 * l2,
    )
    g0 = 4.0 * l0 - 1.0
    g1 = 4.0 * l1 - 1.0
    g2 = 4.0 * l2 - 1.0
    d_ref = (
        (-g0, -g0),  # 0
        (g1, 0.0),  # 1
        (0.0, g2),  # 2
        (4.0 * (l0 - l1), -4.0 * l1),  # 3: (0,1)
        (4.0 * l2, 4.0 * l1),  # 4: (1,2)
        (-4.0 * l2, 4.0 * (l0 - l2)),  # 5: (0,2)
    )
    return (n_vals, d_ref)


def _element_p2_gauss_geometry(
    coords: Sequence[Vec3],
    quad_rule: Sequence[QuadPointTet],
) -> list[tuple[float, tuple[float, ...], tuple[Vec3, ...], Vec3]]:
    """Precompute `(weight_dV, N_10, grad_N_10, x_gp)` for each Gauss point of one P2 tet."""
    out: list[tuple[float, tuple[float, ...], tuple[Vec3, ...], Vec3]] = []
    for l0, l1, l2, l3, w_norm in quad_rule:
        n_vals, d_ref = tet_p2_shape_functions(l0, l1, l2, l3)
        j00 = j01 = j02 = 0.0
        j10 = j11 = j12 = 0.0
        j20 = j21 = j22 = 0.0
        gx = gy = gz = 0.0
        for a in range(10):
            x_a, y_a, z_a = coords[a]
            na = n_vals[a]
            gx += na * x_a
            gy += na * y_a
            gz += na * z_a
            dr, ds, dt = d_ref[a]
            j00 += x_a * dr
            j01 += x_a * ds
            j02 += x_a * dt
            j10 += y_a * dr
            j11 += y_a * ds
            j12 += y_a * dt
            j20 += z_a * dr
            j21 += z_a * ds
            j22 += z_a * dt
        det_j, j_inv = _mat3_inv(((j00, j01, j02), (j10, j11, j12), (j20, j21, j22)))
        if det_j <= 0.0:
            raise NonlinearFEM3DError(f"negative or zero P2 Jacobian determinant {det_j}")
        # grad_x N = J^{-T} grad_xi N
        jt00, jt01, jt02 = j_inv[0][0], j_inv[1][0], j_inv[2][0]
        jt10, jt11, jt12 = j_inv[0][1], j_inv[1][1], j_inv[2][1]
        jt20, jt21, jt22 = j_inv[0][2], j_inv[1][2], j_inv[2][2]
        grads: list[Vec3] = []
        for a in range(10):
            dr, ds, dt = d_ref[a]
            grads.append(
                (
                    jt00 * dr + jt01 * ds + jt02 * dt,
                    jt10 * dr + jt11 * ds + jt12 * dt,
                    jt20 * dr + jt21 * ds + jt22 * dt,
                )
            )
        weight = (det_j / 6.0) * w_norm
        out.append((weight, n_vals, tuple(grads), (gx, gy, gz)))
    return out


def _build_b_p2(grads: Sequence[Vec3]) -> list[list[float]]:
    """Build 6x30 small-strain displacement matrix `B` for a 10-node P2 tetrahedron."""
    b_mat = [[0.0] * 30 for _ in range(6)]
    for a in range(10):
        gx, gy, gz = grads[a]
        c = 3 * a
        b_mat[0][c] = gx
        b_mat[1][c + 1] = gy
        b_mat[2][c + 2] = gz
        b_mat[3][c + 1] = gz
        b_mat[3][c + 2] = gy
        b_mat[4][c] = gz
        b_mat[4][c + 2] = gx
        b_mat[5][c] = gy
        b_mat[5][c + 1] = gx
    return b_mat


def _build_bl_p2(grads: Sequence[Vec3], f_mat: Sequence[Sequence[float]]) -> list[list[float]]:
    """Build 6x30 Total Lagrangian Green-Lagrange strain-displacement matrix `B_L`."""
    f00, f01, f02 = f_mat[0][0], f_mat[0][1], f_mat[0][2]
    f10, f11, f12 = f_mat[1][0], f_mat[1][1], f_mat[1][2]
    f20, f21, f22 = f_mat[2][0], f_mat[2][1], f_mat[2][2]
    b_mat = [[0.0] * 30 for _ in range(6)]
    for a in range(10):
        gx, gy, gz = grads[a]
        c = 3 * a
        # Row m = 0 (u_x)
        b_mat[0][c] = f00 * gx
        b_mat[1][c] = f01 * gy
        b_mat[2][c] = f02 * gz
        b_mat[3][c] = f01 * gz + f02 * gy
        b_mat[4][c] = f00 * gz + f02 * gx
        b_mat[5][c] = f00 * gy + f01 * gx
        # Row m = 1 (u_y)
        b_mat[0][c + 1] = f10 * gx
        b_mat[1][c + 1] = f11 * gy
        b_mat[2][c + 1] = f12 * gz
        b_mat[3][c + 1] = f11 * gz + f12 * gy
        b_mat[4][c + 1] = f10 * gz + f12 * gx
        b_mat[5][c + 1] = f10 * gy + f11 * gx
        # Row m = 2 (u_z)
        b_mat[0][c + 2] = f20 * gx
        b_mat[1][c + 2] = f21 * gy
        b_mat[2][c + 2] = f22 * gz
        b_mat[3][c + 2] = f21 * gz + f22 * gy
        b_mat[4][c + 2] = f20 * gz + f22 * gx
        b_mat[5][c + 2] = f20 * gy + f21 * gx
    return b_mat


class TetMeshP2:
    """10-node quadratic isoparametric tetrahedral mesh (`VTK_QUADRATIC_TETRA = 24`)."""

    def __init__(
        self,
        nodes: Sequence[Vec3],
        tets: Sequence[TetP2],
        *,
        edge_to_mid: Mapping[Edge, int] | None = None,
        boundary_faces_p1: Sequence[Face] | None = None,
        check_jacobians: bool = True,
    ) -> None:
        self.nodes: list[Vec3] = [(float(p[0]), float(p[1]), float(p[2])) for p in nodes]
        self.tets: list[TetP2] = [tuple(int(i) for i in t) for t in tets]  # type: ignore[misc]
        if edge_to_mid is not None:
            self.edge_to_mid: dict[Edge, int] = dict(edge_to_mid)
        else:
            emap: dict[Edge, int] = {}
            for tet in self.tets:
                for local_idx, (lu, lv) in enumerate(_P2_EDGES_LOCAL, start=4):
                    key = _edge_key(tet[lu], tet[lv])
                    emap[key] = tet[local_idx]
            self.edge_to_mid = emap

        if boundary_faces_p1 is not None:
            self._boundary_faces_p1 = list(boundary_faces_p1)
        else:
            self._boundary_faces_p1 = self._extract_boundary_faces_p1()
        self._boundary_faces_cache: list[TriP2] | None = None
        self._boundary_nodes_cache: set[int] | None = None

        if check_jacobians:
            self.verify_positive_jacobians()

    def _extract_boundary_faces_p1(self) -> list[Face]:
        local_faces = ((1, 2, 3), (0, 3, 2), (0, 1, 3), (0, 2, 1))
        face_map: dict[Face, list[Face]] = {}
        for tet in self.tets:
            for lf0, lf1, lf2 in local_faces:
                f = (tet[lf0], tet[lf1], tet[lf2])
                s = tuple(sorted(f))
                key = (s[0], s[1], s[2])
                face_map.setdefault(key, []).append(f)
        return [entries[0] for entries in face_map.values() if len(entries) == 1]

    @classmethod
    def from_tet_mesh(
        cls,
        mesh: AdaptiveTetMesh3D,
        *,
        check_jacobians: bool = True,
    ) -> TetMeshP2:
        """Promote a linear `AdaptiveTetMesh3D` to a 10-node quadratic `TetMeshP2`."""
        if not mesh.tets:
            raise NonlinearFEM3DError("cannot promote an empty AdaptiveTetMesh3D to TetMeshP2")
        nodes: list[Vec3] = [(float(p[0]), float(p[1]), float(p[2])) for p in mesh.nodes]
        edge_to_mid: dict[Edge, int] = {}
        tets_p2: list[TetP2] = []

        for tet in mesh.tets:
            c0, c1, c2, c3 = (int(i) for i in tet)
            vol = tet_volume(nodes[c0], nodes[c1], nodes[c2], nodes[c3])
            if vol <= 0.0:
                c1, c2 = c2, c1
                vol = tet_volume(nodes[c0], nodes[c1], nodes[c2], nodes[c3])
                if vol <= 0.0:
                    raise NonlinearFEM3DError(f"degenerate zero-volume tet in input mesh: {tet}")
            corners = (c0, c1, c2, c3)
            mids: list[int] = []
            for lu, lv in _P2_EDGES_LOCAL:
                ek = _edge_key(corners[lu], corners[lv])
                mid_id = edge_to_mid.get(ek)
                if mid_id is None:
                    pu, pv = nodes[ek[0]], nodes[ek[1]]
                    mid_id = len(nodes)
                    nodes.append(
                        (
                            0.5 * (pu[0] + pv[0]),
                            0.5 * (pu[1] + pv[1]),
                            0.5 * (pu[2] + pv[2]),
                        )
                    )
                    edge_to_mid[ek] = mid_id
                mids.append(mid_id)
            tets_p2.append(
                (c0, c1, c2, c3, mids[0], mids[1], mids[2], mids[3], mids[4], mids[5])
            )

        return cls(
            nodes,
            tets_p2,
            edge_to_mid=edge_to_mid,
            boundary_faces_p1=mesh.boundary_faces(),
            check_jacobians=check_jacobians,
        )

    def verify_positive_jacobians(self, *, quad_order: int = 4) -> float:
        """Check right-handed positive Jacobian determinants at every Gauss point; return volume."""
        rule = _select_tet_gauss(quad_order)
        total_vol = 0.0
        for tid, tet in enumerate(self.tets):
            coords = [self.nodes[i] for i in tet]
            if tet_volume(coords[0], coords[1], coords[2], coords[3]) <= 0.0:
                raise NonlinearFEM3DError(f"P2 tet {tid} corners are not positively oriented")
            gp_data = _element_p2_gauss_geometry(coords, rule)
            for weight, _, _, _ in gp_data:
                if quad_order == 4 and weight <= 0.0:
                    raise NonlinearFEM3DError(f"P2 tet {tid} has non-positive Gauss weight {weight}")
                total_vol += weight
        return total_vol

    def total_volume(self, *, quad_order: int = 4) -> float:
        """Compute total volume by integrating `det(J)` across all P2 tetrahedra."""
        return self.verify_positive_jacobians(quad_order=quad_order)

    def boundary_faces(self) -> list[TriP2]:
        """Return outward-oriented 6-node quadratic boundary triangles `(v0, v1, v2, m01, m12, m02)`."""
        if self._boundary_faces_cache is None:
            faces: list[TriP2] = []
            for a, b, c in self._boundary_faces_p1:
                m01 = self.edge_to_mid[_edge_key(a, b)]
                m12 = self.edge_to_mid[_edge_key(b, c)]
                m02 = self.edge_to_mid[_edge_key(a, c)]
                faces.append((a, b, c, m01, m12, m02))
            self._boundary_faces_cache = faces
        return list(self._boundary_faces_cache)

    def boundary_nodes(self) -> set[int]:
        """Return indices of all corner and mid-edge nodes on the mesh boundary surface."""
        if self._boundary_nodes_cache is None:
            bnodes: set[int] = set()
            for face in self.boundary_faces():
                for idx in face:
                    bnodes.add(idx)
            self._boundary_nodes_cache = bnodes
        return set(self._boundary_nodes_cache)

    def to_vtu(
        self,
        path: str | Path,
        *,
        displacements: Sequence[Vec3] | None = None,
        von_mises: Sequence[float] | None = None,
        plastic_strain: Sequence[float] | None = None,
        stress_voigt: Sequence[Voigt6] | None = None,
        warp_scale: float = 1.0,
    ) -> Path:
        """Write ParaView XML `.vtu` using `VTK_QUADRATIC_TETRA = 24`."""
        from simulation.api.interop import export_vtu_mesh

        scale = float(warp_scale)
        if displacements is not None:
            if len(displacements) != len(self.nodes):
                raise NonlinearFEM3DError(
                    f"displacements length {len(displacements)} != num_nodes {len(self.nodes)}"
                )
            pts = [
                (p[0] + scale * u[0], p[1] + scale * u[1], p[2] + scale * u[2])
                for p, u in zip(self.nodes, displacements)
            ]
            point_data: dict[str, Sequence[Any]] | None = {"displacement": displacements}
        else:
            pts = self.nodes
            point_data = None

        cell_data: dict[str, Sequence[Any]] = {}
        if von_mises is not None:
            if len(von_mises) != len(self.tets):
                raise NonlinearFEM3DError(
                    f"von_mises length {len(von_mises)} != num_tets {len(self.tets)}"
                )
            cell_data["von_mises"] = von_mises
        if plastic_strain is not None:
            if len(plastic_strain) != len(self.tets):
                raise NonlinearFEM3DError(
                    f"plastic_strain length {len(plastic_strain)} != num_tets {len(self.tets)}"
                )
            cell_data["plastic_strain"] = plastic_strain
        if stress_voigt is not None:
            if len(stress_voigt) != len(self.tets):
                raise NonlinearFEM3DError(
                    f"stress_voigt length {len(stress_voigt)} != num_tets {len(self.tets)}"
                )
            cell_data["stress_voigt"] = stress_voigt

        return export_vtu_mesh(
            pts,
            self.tets,
            [VTK_QUADRATIC_TETRA] * len(self.tets),
            point_data,
            cell_data if cell_data else None,
            path,
        )


def _element_dofs_p2(tet: TetP2) -> tuple[int, ...]:
    out: list[int] = []
    for nid in tet:
        base = 3 * nid
        out.append(base)
        out.append(base + 1)
        out.append(base + 2)
    return tuple(out)


def _element_stiffness_p2(
    gp_geom: Sequence[tuple[float, tuple[float, ...], tuple[Vec3, ...], Vec3]],
    lame_lambda: float,
    lame_mu: float,
) -> list[list[float]]:
    """Compute symmetric 30x30 quadratic tetrahedral element stiffness matrix."""
    lam = float(lame_lambda)
    mu = float(lame_mu)
    two_mu = 2.0 * mu
    ke = [[0.0] * 30 for _ in range(30)]
    for weight, _, grads, _ in gp_geom:
        b_mat = _build_b_p2(grads)
        db = [[0.0] * 30 for _ in range(6)]
        for j in range(30):
            e0 = b_mat[0][j]
            e1 = b_mat[1][j]
            e2 = b_mat[2][j]
            tr = e0 + e1 + e2
            db[0][j] = lam * tr + two_mu * e0
            db[1][j] = lam * tr + two_mu * e1
            db[2][j] = lam * tr + two_mu * e2
            db[3][j] = mu * b_mat[3][j]
            db[4][j] = mu * b_mat[4][j]
            db[5][j] = mu * b_mat[5][j]
        for i in range(30):
            b0 = b_mat[0][i]
            b1 = b_mat[1][i]
            b2 = b_mat[2][i]
            b3 = b_mat[3][i]
            b4 = b_mat[4][i]
            b5 = b_mat[5][i]
            row_i = ke[i]
            for j in range(i, 30):
                val = weight * (
                    b0 * db[0][j]
                    + b1 * db[1][j]
                    + b2 * db[2][j]
                    + b3 * db[3][j]
                    + b4 * db[4][j]
                    + b5 * db[5][j]
                )
                row_i[j] += val
    for i in range(30):
        for j in range(i + 1, 30):
            ke[j][i] = ke[i][j]
    return ke


def _integrate_face_traction_p2(
    nodes: Sequence[Vec3],
    face: TriP2,
    traction: Vec3 | Callable[[float, float, float], Vec3],
) -> list[tuple[int, float, float, float]]:
    """Integrate Neumann traction on a 6-node quadratic triangle face using 7-point Gauss rule."""
    coords = [nodes[i] for i in face]
    is_call = callable(traction)
    const_t = (0.0, 0.0, 0.0) if is_call else (float(traction[0]), float(traction[1]), float(traction[2]))
    f_loc = [[0.0, 0.0, 0.0] for _ in range(6)]
    for l0, l1, l2, w_norm in TRI_GAUSS_7:
        n_vals, d_ref = tri_p2_shape_functions(l0, l1, l2)
        rx = ry = rz = 0.0
        sx = sy = sz = 0.0
        gx = gy = gz = 0.0
        for a in range(6):
            xa, ya, za = coords[a]
            na = n_vals[a]
            gx += na * xa
            gy += na * ya
            gz += na * za
            dr, ds = d_ref[a]
            rx += xa * dr
            ry += ya * dr
            rz += za * dr
            sx += xa * ds
            sy += ya * ds
            sz += za * ds
        cross_v = _cross((rx, ry, rz), (sx, sy, sz))
        jac = _norm(cross_v)
        if jac <= 1e-30:
            continue
        w_area = 0.5 * jac * w_norm
        tx, ty, tz = (float(v) for v in traction(gx, gy, gz)) if is_call else const_t
        for a in range(6):
            wn = w_area * n_vals[a]
            f_loc[a][0] += wn * tx
            f_loc[a][1] += wn * ty
            f_loc[a][2] += wn * tz
    return [(face[a], f_loc[a][0], f_loc[a][1], f_loc[a][2]) for a in range(6)]


def _tri_p2_centroid_and_normal(nodes: Sequence[Vec3], face: TriP2) -> tuple[Vec3, Vec3]:
    p0, p1, p2 = nodes[face[0]], nodes[face[1]], nodes[face[2]]
    cx = (p0[0] + p1[0] + p2[0]) / 3.0
    cy = (p0[1] + p1[1] + p2[1]) / 3.0
    cz = (p0[2] + p1[2] + p2[2]) / 3.0
    n_vec = _cross(_sub(p1, p0), _sub(p2, p0))
    mag = _norm(n_vec)
    if mag <= 1e-30:
        return ((cx, cy, cz), (0.0, 0.0, 0.0))
    return ((cx, cy, cz), (n_vec[0] / mag, n_vec[1] / mag, n_vec[2] / mag))


def _apply_bc_helpers_attrs(
    obj: Any,
    mesh: TetMeshP2,
) -> None:
    obj.mesh = mesh
    obj.n_nodes = len(mesh.nodes)
    obj.n_dofs = 3 * obj.n_nodes


class _BaseP2BCMixin:
    """Shared Dirichlet, nodal, Neumann traction, and body-force builders for 10-node P2 FEM."""

    mesh: TetMeshP2
    n_nodes: int
    n_dofs: int
    _dirichlet: dict[int, float]
    _load: list[float]
    _quad_order: int

    def clear_boundary_conditions(self) -> None:
        self._dirichlet.clear()
        self._load = [0.0] * self.n_dofs

    def add_dirichlet_dof(self, dof: int, value: float = 0.0) -> None:
        idx = int(dof)
        if idx < 0 or idx >= self.n_dofs:
            raise NonlinearFEM3DError(f"DOF index {idx} out of bounds for n_dofs={self.n_dofs}")
        self._dirichlet[idx] = float(value)

    def add_dirichlet_node(
        self,
        node: int,
        displacement: Vec3 = (0.0, 0.0, 0.0),
        *,
        components: Sequence[int] = (0, 1, 2),
    ) -> None:
        nid = int(node)
        if nid < 0 or nid >= self.n_nodes:
            raise NonlinearFEM3DError(f"node index {nid} out of bounds for n_nodes={self.n_nodes}")
        for comp in components:
            c = int(comp)
            if c not in (0, 1, 2):
                raise NonlinearFEM3DError(f"invalid displacement component {c}")
            self._dirichlet[3 * nid + c] = float(displacement[c])

    def add_dirichlet_where(
        self,
        predicate: Callable[[float, float, float], bool],
        displacement: Vec3 | Callable[[float, float, float], Vec3] = (0.0, 0.0, 0.0),
        *,
        components: Sequence[int] = (0, 1, 2),
        boundary_only: bool = False,
    ) -> int:
        comp_tuple = tuple(int(c) for c in components)
        for c in comp_tuple:
            if c not in (0, 1, 2):
                raise NonlinearFEM3DError(f"invalid displacement component {c}")
        node_ids = sorted(self.mesh.boundary_nodes()) if boundary_only else range(self.n_nodes)
        is_call = callable(displacement)
        count = 0
        for nid in node_ids:
            x, y, z = self.mesh.nodes[nid]
            if predicate(x, y, z):
                disp = displacement(x, y, z) if is_call else displacement
                for c in comp_tuple:
                    self._dirichlet[3 * nid + c] = float(disp[c])
                count += 1
        return count

    def add_nodal_force(self, node: int, force: Vec3) -> None:
        nid = int(node)
        if nid < 0 or nid >= self.n_nodes:
            raise NonlinearFEM3DError(f"node index {nid} out of bounds for n_nodes={self.n_nodes}")
        base = 3 * nid
        self._load[base] += float(force[0])
        self._load[base + 1] += float(force[1])
        self._load[base + 2] += float(force[2])

    def add_traction_face(
        self,
        face: TriP2,
        traction: Vec3 | Callable[[float, float, float], Vec3],
    ) -> None:
        for nid, fx, fy, fz in _integrate_face_traction_p2(self.mesh.nodes, face, traction):
            base = 3 * nid
            self._load[base] += fx
            self._load[base + 1] += fy
            self._load[base + 2] += fz

    def add_traction_where(
        self,
        predicate: Callable[[float, float, float], bool],
        traction: Vec3 | Callable[[float, float, float], Vec3],
        *,
        normal_filter: Callable[[float, float, float], bool] | None = None,
    ) -> int:
        count = 0
        for face in self.mesh.boundary_faces():
            centroid, normal = _tri_p2_centroid_and_normal(self.mesh.nodes, face)
            if not predicate(centroid[0], centroid[1], centroid[2]):
                continue
            if normal_filter is not None and not normal_filter(normal[0], normal[1], normal[2]):
                continue
            self.add_traction_face(face, traction)
            count += 1
        return count

    def add_body_force(
        self,
        force: Vec3 | Callable[[float, float, float], Vec3],
        *,
        quad_order: int | None = None,
    ) -> None:
        order = self._quad_order if quad_order is None else int(quad_order)
        rule = _select_tet_gauss(order)
        is_call = callable(force)
        const_f = (0.0, 0.0, 0.0) if is_call else (float(force[0]), float(force[1]), float(force[2]))
        nodes = self.mesh.nodes
        for tet in self.mesh.tets:
            coords = [nodes[i] for i in tet]
            gp_geom = _element_p2_gauss_geometry(coords, rule)
            for weight, n_vals, _, (gx, gy, gz) in gp_geom:
                fx, fy, fz = (float(v) for v in force(gx, gy, gz)) if is_call else const_f
                for a in range(10):
                    wn = weight * n_vals[a]
                    base = 3 * tet[a]
                    self._load[base] += wn * fx
                    self._load[base + 1] += wn * fy
                    self._load[base + 2] += wn * fz


# =============================================================================
# 2. QuadraticElasticityFEM3D
# =============================================================================


@dataclass
class QuadraticElasticityResult3D:
    """Post-processed 3D P2 quadratic linear elasticity solution."""

    displacements: list[Vec3]
    u_flat: list[float]
    strains: list[Voigt6]
    stresses: list[Voigt6]
    von_mises: list[float]
    strain_energy_density: list[float]
    strain_energy: float
    max_displacement: float
    max_von_mises: float
    solve_result: SparseSolveResult
    mesh: TetMeshP2
    system_matrix: SparseCSR
    rhs_vector: list[float]
    free_dofs: list[int]
    dirichlet_dofs: dict[int, float]

    def stress_tensors(self) -> list[Tensor3]:
        return [voigt_to_tensor3(s) for s in self.stresses]

    def to_vtu(
        self,
        path: str | Path,
        *,
        warp_scale: float = 1.0,
        include_stress: bool = True,
    ) -> Path:
        return self.mesh.to_vtu(
            path,
            displacements=self.displacements,
            von_mises=self.von_mises,
            stress_voigt=self.stresses if include_stress else None,
            warp_scale=warp_scale,
        )


class QuadraticElasticityFEM3D(_BaseP2BCMixin):
    """3D P2 quadratic tetrahedral linear elasticity FEM solver (30x30 element stiffness)."""

    def __init__(
        self,
        mesh: TetMeshP2 | AdaptiveTetMesh3D,
        *,
        young_modulus: float = 2.1e11,
        poisson_ratio: float = 0.3,
        lame_lambda: float | None = None,
        lame_mu: float | None = None,
        quad_order: int = 4,
    ) -> None:
        p2_mesh = mesh if isinstance(mesh, TetMeshP2) else TetMeshP2.from_tet_mesh(mesh)
        if not p2_mesh.tets:
            raise NonlinearFEM3DError("QuadraticElasticityFEM3D requires a non-empty P2 mesh")
        _apply_bc_helpers_attrs(self, p2_mesh)
        self._quad_order = int(quad_order)
        self._quad_rule = _select_tet_gauss(self._quad_order)
        if lame_lambda is not None or lame_mu is not None:
            if lame_lambda is None or lame_mu is None:
                raise NonlinearFEM3DError("provide both lame_lambda and lame_mu together")
            self.lame_lambda = float(lame_lambda)
            self.lame_mu = float(lame_mu)
            self.young_modulus, self.poisson_ratio = young_poisson_from_lame(
                self.lame_lambda, self.lame_mu
            )
        else:
            self.young_modulus = float(young_modulus)
            self.poisson_ratio = float(poisson_ratio)
            self.lame_lambda, self.lame_mu = lame_from_young_poisson(
                self.young_modulus, self.poisson_ratio
            )
        self.bulk_modulus = self.lame_lambda + (2.0 / 3.0) * self.lame_mu
        self._dirichlet = {}
        self._load = [0.0] * self.n_dofs
        self._global_k: SparseCSR | None = None
        self._geom_cache: list[list[tuple[float, tuple[float, ...], tuple[Vec3, ...], Vec3]]] | None = None

    def constitutive_matrix(self) -> tuple[Voigt6, ...]:
        return isotropic_constitutive_matrix(self.lame_lambda, self.lame_mu)

    def _ensure_geom_cache(self) -> list[list[tuple[float, tuple[float, ...], tuple[Vec3, ...], Vec3]]]:
        if self._geom_cache is None:
            nodes = self.mesh.nodes
            self._geom_cache = [
                _element_p2_gauss_geometry([nodes[i] for i in tet], self._quad_rule)
                for tet in self.mesh.tets
            ]
        return self._geom_cache

    def assemble_stiffness(self) -> SparseCSR:
        if self._global_k is not None:
            return self._global_k
        geom_cache = self._ensure_geom_cache()
        rows: list[int] = []
        cols: list[int] = []
        vals: list[float] = []
        lam, mu = self.lame_lambda, self.lame_mu
        for tet, gp_geom in zip(self.mesh.tets, geom_cache):
            ke = _element_stiffness_p2(gp_geom, lam, mu)
            gdofs = _element_dofs_p2(tet)
            for a in range(30):
                ga = gdofs[a]
                ke_row = ke[a]
                for b in range(30):
                    v = ke_row[b]
                    if v != 0.0:
                        rows.append(ga)
                        cols.append(gdofs[b])
                        vals.append(v)
        self._global_k = SparseCSR.from_coo(self.n_dofs, self.n_dofs, rows, cols, vals)
        return self._global_k

    def reduced_system(self) -> tuple[SparseCSR, list[float], list[int]]:
        return _reduce_sparse_system(self.assemble_stiffness(), self._load, self._dirichlet)

    def _postprocess(
        self,
        u_flat: list[float],
        solve_res: SparseSolveResult,
        k_ff: SparseCSR,
        f_ff: list[float],
        free_dofs: list[int],
    ) -> QuadraticElasticityResult3D:
        lam = self.lame_lambda
        mu = self.lame_mu
        two_mu = 2.0 * mu
        displacements = [
            (u_flat[3 * i], u_flat[3 * i + 1], u_flat[3 * i + 2]) for i in range(self.n_nodes)
        ]
        max_disp = max((_norm(u) for u in displacements), default=0.0)

        strains: list[Voigt6] = []
        stresses: list[Voigt6] = []
        vm_list: list[float] = []
        sed_list: list[float] = []
        total_energy = 0.0
        max_vm = 0.0

        geom_cache = self._ensure_geom_cache()
        for tet, gp_geom in zip(self.mesh.tets, geom_cache):
            gdofs = _element_dofs_p2(tet)
            ue = [u_flat[d] for d in gdofs]
            e_acc = [0.0] * 6
            s_acc = [0.0] * 6
            vol_acc = 0.0
            sed_acc = 0.0
            for weight, _, grads, _ in gp_geom:
                e0 = e1 = e2 = e3 = e4 = e5 = 0.0
                for a in range(10):
                    gx, gy, gz = grads[a]
                    ux, uy, uz = ue[3 * a], ue[3 * a + 1], ue[3 * a + 2]
                    e0 += gx * ux
                    e1 += gy * uy
                    e2 += gz * uz
                    e3 += gz * uy + gy * uz
                    e4 += gz * ux + gx * uz
                    e5 += gy * ux + gx * uy
                tr = e0 + e1 + e2
                s0 = lam * tr + two_mu * e0
                s1 = lam * tr + two_mu * e1
                s2 = lam * tr + two_mu * e2
                s3 = mu * e3
                s4 = mu * e4
                s5 = mu * e5
                vol_acc += weight
                for idx, ev, sv in (
                    (0, e0, s0),
                    (1, e1, s1),
                    (2, e2, s2),
                    (3, e3, s3),
                    (4, e4, s4),
                    (5, e5, s5),
                ):
                    e_acc[idx] += weight * ev
                    s_acc[idx] += weight * sv
                sed_gp = 0.5 * (s0 * e0 + s1 * e1 + s2 * e2 + s3 * e3 + s4 * e4 + s5 * e5)
                sed_acc += weight * sed_gp

            inv_v = 1.0 / max(vol_acc, 1e-30)
            avg_e = tuple(x * inv_v for x in e_acc)
            avg_s = tuple(x * inv_v for x in s_acc)
            strains.append(avg_e)  # type: ignore[arg-type]
            stresses.append(avg_s)  # type: ignore[arg-type]
            vm = von_mises_stress(avg_s)
            vm_list.append(vm)
            if vm > max_vm:
                max_vm = vm
            sed_list.append(sed_acc * inv_v)
            total_energy += sed_acc

        return QuadraticElasticityResult3D(
            displacements=displacements,
            u_flat=u_flat,
            strains=strains,
            stresses=stresses,
            von_mises=vm_list,
            strain_energy_density=sed_list,
            strain_energy=total_energy,
            max_displacement=max_disp,
            max_von_mises=max_vm,
            solve_result=solve_res,
            mesh=self.mesh,
            system_matrix=k_ff,
            rhs_vector=f_ff,
            free_dofs=free_dofs,
            dirichlet_dofs=dict(self._dirichlet),
        )

    def solve(
        self,
        *,
        method: str = "pcg",
        tol: float = 1e-12,
        max_iter: int = 30000,
        amg_kwargs: Mapping[str, Any] | None = None,
    ) -> QuadraticElasticityResult3D:
        k_ff, f_ff, free_dofs = self.reduced_system()
        solve_res = _solve_linear_backend(
            k_ff, f_ff, method, tol=tol, max_iter=max_iter, amg_kwargs=amg_kwargs
        )
        u_flat = [0.0] * self.n_dofs
        for dof, val in self._dirichlet.items():
            u_flat[dof] = val
        for dof, val in zip(free_dofs, solve_res.x):
            u_flat[dof] = val
        return self._postprocess(u_flat, solve_res, k_ff, f_ff, free_dofs)

    def to_vtu(
        self,
        result: QuadraticElasticityResult3D,
        path: str | Path,
        *,
        warp_scale: float = 1.0,
        include_stress: bool = True,
    ) -> Path:
        return result.to_vtu(path, warp_scale=warp_scale, include_stress=include_stress)


# =============================================================================
# 3. Total Lagrangian Compressible Neo-Hookean Hyperelasticity
# =============================================================================


def neo_hookean_pk2_and_tangent(
    f_mat: Sequence[Sequence[float]],
    lame_lambda: float,
    lame_mu: float,
) -> tuple[float, Tensor3, Voigt6, list[list[float]], float]:
    """Compute `(J, S_3x3, S_voigt, D_6x6, W)` for compressible Neo-Hookean hyperelasticity.

    Strain energy: `W(F) = (mu / 2) * (I_1 - 3 - 2 ln J) + (lambda / 2) * (ln J)^2`.
    """
    lam = float(lame_lambda)
    mu = float(lame_mu)
    j_det = _mat3_det(f_mat)
    if not math.isfinite(j_det) or j_det <= 0.0:
        raise NonlinearFEM3DError(f"non-positive deformation Jacobian J={j_det}")

    # C = F^T F
    c_mat = [
        [
            f_mat[0][i] * f_mat[0][j] + f_mat[1][i] * f_mat[1][j] + f_mat[2][i] * f_mat[2][j]
            for j in range(3)
        ]
        for i in range(3)
    ]
    _, c_inv = _mat3_inv(c_mat)
    i1 = c_mat[0][0] + c_mat[1][1] + c_mat[2][2]
    ln_j = math.log(j_det)
    energy = 0.5 * mu * (i1 - 3.0 - 2.0 * ln_j) + 0.5 * lam * ln_j * ln_j

    # S = mu * (I - C^{-1}) + lambda * ln(J) * C^{-1}
    coef_cinv = lam * ln_j - mu
    s_mat = (
        (mu + coef_cinv * c_inv[0][0], coef_cinv * c_inv[0][1], coef_cinv * c_inv[0][2]),
        (coef_cinv * c_inv[1][0], mu + coef_cinv * c_inv[1][1], coef_cinv * c_inv[1][2]),
        (coef_cinv * c_inv[2][0], coef_cinv * c_inv[2][1], mu + coef_cinv * c_inv[2][2]),
    )
    s_voigt: Voigt6 = (
        s_mat[0][0],
        s_mat[1][1],
        s_mat[2][2],
        s_mat[1][2],
        s_mat[0][2],
        s_mat[0][1],
    )

    # C_IJKL = lambda C^{-1}_IJ C^{-1}_KL + (mu - lambda ln J)(C^{-1}_IK C^{-1}_JL + C^{-1}_IL C^{-1}_JK)
    beta = mu - lam * ln_j
    d_mat = [[0.0] * 6 for _ in range(6)]
    for p, (i, j) in enumerate(_VOIGT_PAIRS):
        for q in range(p, 6):
            k, l_idx = _VOIGT_PAIRS[q]
            val = lam * c_inv[i][j] * c_inv[k][l_idx] + beta * (
                c_inv[i][k] * c_inv[j][l_idx] + c_inv[i][l_idx] * c_inv[j][k]
            )
            d_mat[p][q] = val
            d_mat[q][p] = val

    return (j_det, s_mat, s_voigt, d_mat, energy)


def neo_hookean_uniaxial_exact(
    lambda1: float,
    lame_lambda: float,
    lame_mu: float,
    *,
    tol: float = 1e-14,
) -> dict[str, float]:
    """Exact closed-form compressible Neo-Hookean uniaxial state with `S_22 = S_33 = 0`.

    Solves `mu * (lambda_2^2 - 1) + lambda * ln(lambda_1 * lambda_2^2) = 0` for transverse stretch.
    """
    lam = float(lame_lambda)
    mu = float(lame_mu)
    l1 = float(lambda1)
    if l1 <= 0.0:
        raise NonlinearFEM3DError(f"stretch lambda1 must be positive, got {l1}")

    def g_fn(x: float) -> float:
        # x = lambda_2^2 > 0
        return mu * (x - 1.0) + lam * math.log(l1 * x)

    def dg_fn(x: float) -> float:
        return mu + lam / x

    x = l1 ** (-0.5) if l1 > 0.0 else 1.0
    if x <= 0.0:
        x = 1.0
    for _ in range(60):
        gv = g_fn(x)
        if abs(gv) <= tol * max(1.0, mu, abs(lam)):
            break
        dx = gv / dg_fn(x)
        x_next = x - dx
        while x_next <= 0.0:
            dx *= 0.5
            x_next = x - dx
        x = x_next
    l2 = math.sqrt(x)
    j_det = l1 * x
    ln_j = math.log(j_det)
    s11 = mu * (1.0 - 1.0 / (l1 * l1)) + lam * ln_j / (l1 * l1)
    p11 = l1 * s11
    cauchy11 = p11 / x
    i1 = l1 * l1 + 2.0 * x
    energy = 0.5 * mu * (i1 - 3.0 - 2.0 * ln_j) + 0.5 * lam * ln_j * ln_j
    return {
        "lambda1": l1,
        "lambda2": l2,
        "J": j_det,
        "S11": s11,
        "P11": p11,
        "sigma11": cauchy11,
        "strain_energy_density": energy,
    }


@dataclass
class NeoHookeanResult3D:
    """Post-processed Total Lagrangian Neo-Hookean hyperelasticity solution."""

    displacements: list[Vec3]
    u_flat: list[float]
    pk2_stresses: list[Voigt6]
    cauchy_stresses: list[Voigt6]
    von_mises: list[float]
    jacobians: list[float]
    min_jacobian: float
    strain_energy: float
    max_displacement: float
    relative_residual: float
    load_steps: int
    total_newton_iters: int
    mesh: TetMeshP2

    def to_vtu(
        self,
        path: str | Path,
        *,
        warp_scale: float = 1.0,
    ) -> Path:
        return self.mesh.to_vtu(
            path,
            displacements=self.displacements,
            von_mises=self.von_mises,
            stress_voigt=self.cauchy_stresses,
            warp_scale=warp_scale,
        )


class NeoHookeanFEM3D(_BaseP2BCMixin):
    """Total Lagrangian finite-strain compressible Neo-Hookean FEM solver on `TetMeshP2`."""

    def __init__(
        self,
        mesh: TetMeshP2 | AdaptiveTetMesh3D,
        *,
        young_modulus: float = 1.0e6,
        poisson_ratio: float = 0.3,
        lame_lambda: float | None = None,
        lame_mu: float | None = None,
        quad_order: int = 4,
    ) -> None:
        p2_mesh = mesh if isinstance(mesh, TetMeshP2) else TetMeshP2.from_tet_mesh(mesh)
        if not p2_mesh.tets:
            raise NonlinearFEM3DError("NeoHookeanFEM3D requires a non-empty P2 mesh")
        _apply_bc_helpers_attrs(self, p2_mesh)
        self._quad_order = int(quad_order)
        self._quad_rule = _select_tet_gauss(self._quad_order)
        if lame_lambda is not None or lame_mu is not None:
            if lame_lambda is None or lame_mu is None:
                raise NonlinearFEM3DError("provide both lame_lambda and lame_mu together")
            self.lame_lambda = float(lame_lambda)
            self.lame_mu = float(lame_mu)
            self.young_modulus, self.poisson_ratio = young_poisson_from_lame(
                self.lame_lambda, self.lame_mu
            )
        else:
            self.young_modulus = float(young_modulus)
            self.poisson_ratio = float(poisson_ratio)
            self.lame_lambda, self.lame_mu = lame_from_young_poisson(
                self.young_modulus, self.poisson_ratio
            )
        self._dirichlet = {}
        self._load = [0.0] * self.n_dofs
        self._geom_cache: list[list[tuple[float, tuple[float, ...], tuple[Vec3, ...], Vec3]]] | None = None

    def _ensure_geom_cache(self) -> list[list[tuple[float, tuple[float, ...], tuple[Vec3, ...], Vec3]]]:
        if self._geom_cache is None:
            nodes = self.mesh.nodes
            self._geom_cache = [
                _element_p2_gauss_geometry([nodes[i] for i in tet], self._quad_rule)
                for tet in self.mesh.tets
            ]
        return self._geom_cache

    def _assemble_internal_and_tangent(
        self,
        u_flat: Sequence[float],
        *,
        build_tangent: bool = True,
    ) -> tuple[list[float], SparseCSR | None, float]:
        geom_cache = self._ensure_geom_cache()
        f_int = [0.0] * self.n_dofs
        rows: list[int] = []
        cols: list[int] = []
        vals: list[float] = []
        lam, mu = self.lame_lambda, self.lame_mu
        min_j = math.inf

        for tet, gp_geom in zip(self.mesh.tets, geom_cache):
            gdofs = _element_dofs_p2(tet)
            ue = [u_flat[d] for d in gdofs]
            fe = [0.0] * 30
            ke = [[0.0] * 30 for _ in range(30)] if build_tangent else None

            for weight, _, grads, _ in gp_geom:
                f00, f01, f02 = 1.0, 0.0, 0.0
                f10, f11, f12 = 0.0, 1.0, 0.0
                f20, f21, f22 = 0.0, 0.0, 1.0
                for a in range(10):
                    gx, gy, gz = grads[a]
                    ux, uy, uz = ue[3 * a], ue[3 * a + 1], ue[3 * a + 2]
                    f00 += ux * gx
                    f01 += ux * gy
                    f02 += ux * gz
                    f10 += uy * gx
                    f11 += uy * gy
                    f12 += uy * gz
                    f20 += uz * gx
                    f21 += uz * gy
                    f22 += uz * gz
                f_mat = ((f00, f01, f02), (f10, f11, f12), (f20, f21, f22))
                j_det, s_mat, s_voigt, d_mat, _ = neo_hookean_pk2_and_tangent(f_mat, lam, mu)
                if j_det < min_j:
                    min_j = j_det

                b_l = _build_bl_p2(grads, f_mat)
                for i in range(30):
                    fe[i] += weight * (
                        b_l[0][i] * s_voigt[0]
                        + b_l[1][i] * s_voigt[1]
                        + b_l[2][i] * s_voigt[2]
                        + b_l[3][i] * s_voigt[3]
                        + b_l[4][i] * s_voigt[4]
                        + b_l[5][i] * s_voigt[5]
                    )

                if ke is not None:
                    db = [[0.0] * 30 for _ in range(6)]
                    for p in range(6):
                        dp = d_mat[p]
                        db_p = db[p]
                        for j in range(30):
                            db_p[j] = (
                                dp[0] * b_l[0][j]
                                + dp[1] * b_l[1][j]
                                + dp[2] * b_l[2][j]
                                + dp[3] * b_l[3][j]
                                + dp[4] * b_l[4][j]
                                + dp[5] * b_l[5][j]
                            )
                    # Material tangent B_L^T D B_L
                    for i in range(30):
                        b0 = b_l[0][i]
                        b1 = b_l[1][i]
                        b2 = b_l[2][i]
                        b3 = b_l[3][i]
                        b4 = b_l[4][i]
                        b5 = b_l[5][i]
                        ke_i = ke[i]
                        for j in range(i, 30):
                            ke_i[j] += weight * (
                                b0 * db[0][j]
                                + b1 * db[1][j]
                                + b2 * db[2][j]
                                + b3 * db[3][j]
                                + b4 * db[4][j]
                                + b5 * db[5][j]
                            )
                    # Geometric tangent delta_ij * (grad N_a)^T S (grad N_b)
                    s00, s01, s02 = s_mat[0]
                    s10, s11, s12 = s_mat[1]
                    s20, s21, s22 = s_mat[2]
                    for a in range(10):
                        gax, gay, gaz = grads[a]
                        sgx = s00 * gax + s01 * gay + s02 * gaz
                        sgy = s10 * gax + s11 * gay + s12 * gaz
                        sgz = s20 * gax + s21 * gay + s22 * gaz
                        ra = 3 * a
                        for b in range(a, 10):
                            gbx, gby, gbz = grads[b]
                            k_geo = weight * (sgx * gbx + sgy * gby + sgz * gbz)
                            rb = 3 * b
                            ke[ra][rb] += k_geo
                            ke[ra + 1][rb + 1] += k_geo
                            ke[ra + 2][rb + 2] += k_geo

            for a in range(30):
                f_int[gdofs[a]] += fe[a]
            if ke is not None:
                for i in range(30):
                    for j in range(i + 1, 30):
                        ke[j][i] = ke[i][j]
                for i in range(30):
                    gi = gdofs[i]
                    ke_i = ke[i]
                    for j in range(30):
                        v = ke_i[j]
                        if v != 0.0:
                            rows.append(gi)
                            cols.append(gdofs[j])
                            vals.append(v)

        k_mat = SparseCSR.from_coo(self.n_dofs, self.n_dofs, rows, cols, vals) if build_tangent else None
        return (f_int, k_mat, min_j)

    def _postprocess(
        self,
        u_flat: list[float],
        rel_res: float,
        load_steps: int,
        total_iters: int,
    ) -> NeoHookeanResult3D:
        lam, mu = self.lame_lambda, self.lame_mu
        geom_cache = self._ensure_geom_cache()
        displacements = [
            (u_flat[3 * i], u_flat[3 * i + 1], u_flat[3 * i + 2]) for i in range(self.n_nodes)
        ]
        max_disp = max((_norm(u) for u in displacements), default=0.0)
        pk2_list: list[Voigt6] = []
        cauchy_list: list[Voigt6] = []
        vm_list: list[float] = []
        j_list: list[float] = []
        min_j = math.inf
        total_energy = 0.0

        for tet, gp_geom in zip(self.mesh.tets, geom_cache):
            gdofs = _element_dofs_p2(tet)
            ue = [u_flat[d] for d in gdofs]
            s_acc = [0.0] * 6
            sig_acc = [0.0] * 6
            j_acc = 0.0
            vol_acc = 0.0
            for weight, _, grads, _ in gp_geom:
                f00, f01, f02 = 1.0, 0.0, 0.0
                f10, f11, f12 = 0.0, 1.0, 0.0
                f20, f21, f22 = 0.0, 0.0, 1.0
                for a in range(10):
                    gx, gy, gz = grads[a]
                    ux, uy, uz = ue[3 * a], ue[3 * a + 1], ue[3 * a + 2]
                    f00 += ux * gx
                    f01 += ux * gy
                    f02 += ux * gz
                    f10 += uy * gx
                    f11 += uy * gy
                    f12 += uy * gz
                    f20 += uz * gx
                    f21 += uz * gy
                    f22 += uz * gz
                f_mat = ((f00, f01, f02), (f10, f11, f12), (f20, f21, f22))
                j_det, s_mat, s_voigt, _, w_gp = neo_hookean_pk2_and_tangent(f_mat, lam, mu)
                fs = _mat3_mul(f_mat, s_mat)
                f_t = ((f00, f10, f20), (f01, f11, f21), (f02, f12, f22))
                sig_m = _mat3_mul(fs, f_t)
                inv_j = 1.0 / j_det
                sig_v = (
                    sig_m[0][0] * inv_j,
                    sig_m[1][1] * inv_j,
                    sig_m[2][2] * inv_j,
                    sig_m[1][2] * inv_j,
                    sig_m[0][2] * inv_j,
                    sig_m[0][1] * inv_j,
                )
                vol_acc += weight
                j_acc += weight * j_det
                if j_det < min_j:
                    min_j = j_det
                total_energy += weight * w_gp
                for idx in range(6):
                    s_acc[idx] += weight * s_voigt[idx]
                    sig_acc[idx] += weight * sig_v[idx]
            inv_v = 1.0 / max(vol_acc, 1e-30)
            avg_s = tuple(x * inv_v for x in s_acc)
            avg_sig = tuple(x * inv_v for x in sig_acc)
            pk2_list.append(avg_s)  # type: ignore[arg-type]
            cauchy_list.append(avg_sig)  # type: ignore[arg-type]
            vm_list.append(von_mises_stress(avg_sig))
            j_list.append(j_acc * inv_v)

        return NeoHookeanResult3D(
            displacements=displacements,
            u_flat=u_flat,
            pk2_stresses=pk2_list,
            cauchy_stresses=cauchy_list,
            von_mises=vm_list,
            jacobians=j_list,
            min_jacobian=min_j,
            strain_energy=total_energy,
            max_displacement=max_disp,
            relative_residual=rel_res,
            load_steps=load_steps,
            total_newton_iters=total_iters,
            mesh=self.mesh,
        )

    def solve(
        self,
        *,
        load_steps: int = 5,
        tol: float = 1e-10,
        max_newton_iter: int = 30,
        method: str = "auto",
        linear_tol: float = 1e-12,
    ) -> NeoHookeanResult3D:
        """Solve via incremental load stepping and damped Newton-Raphson."""
        n_steps = max(1, int(load_steps))
        u = [0.0] * self.n_dofs
        free_dofs = [i for i in range(self.n_dofs) if i not in self._dirichlet]
        total_iters = 0
        final_rel = 0.0

        alpha_cur = 0.0
        d_alpha = 1.0 / n_steps
        steps_done = 0

        while alpha_cur < 1.0 - 1e-14:
            alpha_try = min(1.0, alpha_cur + d_alpha)
            u_save = u[:]
            for dof, val in self._dirichlet.items():
                u[dof] = alpha_try * val
            f_ext = [alpha_try * f for f in self._load]
            f_ext_free_norm = max(
                _vec_norm([f_ext[d] for d in free_dofs]),
                1.0,
            )

            converged = False
            step_rel = math.inf
            for _nit in range(max_newton_iter):
                total_iters += 1
                try:
                    f_int, k_t, _ = self._assemble_internal_and_tangent(u, build_tangent=True)
                except NonlinearFEM3DError:
                    break
                assert k_t is not None
                res = [f_ext[i] - f_int[i] for i in range(self.n_dofs)]
                k_ff, r_ff, _ = _reduce_tangent_zero_dirichlet(k_t, res, self._dirichlet)
                if k_ff.nrows == 0:
                    step_rel = 0.0
                    converged = True
                    break
                ref_scale = max(f_ext_free_norm, _vec_norm(f_int))
                r_norm = _vec_norm(r_ff)
                step_rel = r_norm / ref_scale
                if step_rel < tol:
                    converged = True
                    break

                sol = _solve_linear_backend(
                    k_ff,
                    r_ff,
                    method,
                    tol=linear_tol,
                    allow_lu_fallback=True,
                )
                du = sol.x

                # Damped backtracking line search requiring J > 0 and residual decrease.
                ls_ok = False
                ls_alpha = 1.0
                for _bt in range(12):
                    u_cand = u[:]
                    for dof, delta in zip(free_dofs, du):
                        u_cand[dof] += ls_alpha * delta
                    try:
                        f_int_c, _, _ = self._assemble_internal_and_tangent(
                            u_cand, build_tangent=False
                        )
                    except NonlinearFEM3DError:
                        ls_alpha *= 0.5
                        continue
                    r_cand_norm = _vec_norm([f_ext[d] - f_int_c[d] for d in free_dofs])
                    cand_scale = max(f_ext_free_norm, _vec_norm(f_int_c))
                    if (
                        r_cand_norm < (1.0 - 1e-4 * ls_alpha) * r_norm
                        or r_cand_norm / cand_scale < tol
                    ):
                        u = u_cand
                        step_rel = r_cand_norm / cand_scale
                        ls_ok = True
                        break
                    ls_alpha *= 0.5
                if not ls_ok:
                    break
                if step_rel < tol:
                    converged = True
                    break

            if converged:
                alpha_cur = alpha_try
                final_rel = step_rel
                steps_done += 1
            else:
                u = u_save
                d_alpha *= 0.5
                if d_alpha < 1e-4:
                    raise NonlinearFEM3DError(
                        f"Neo-Hookean Newton-Raphson failed to converge at load factor {alpha_cur:.4f}"
                    )

        return self._postprocess(u, final_rel, steps_done, total_iters)


# =============================================================================
# 4. Small-Strain 3D J2 von Mises Elastoplasticity (Exact Radial Return)
# =============================================================================


def j2_radial_return(
    strain_voigt: Sequence[float],
    eps_p_prev: Sequence[float],
    alpha_prev: float,
    lame_lambda: float,
    lame_mu: float,
    yield_stress: float,
    hardening_modulus: float,
) -> tuple[Voigt6, Voigt6, float, list[list[float]], bool]:
    """Exact 3D J2 von Mises radial return mapping and algorithmic consistent tangent `C_ep`.

    Engineering Voigt ordering: `[xx, yy, zz, yz, xz, xy]` with shear strains `gamma = 2 * eps`.
    Returns `(stress_voigt, eps_p_new, alpha_new, C_ep_6x6, is_plastic)`.
    """
    lam = float(lame_lambda)
    mu = float(lame_mu)
    bulk = lam + (2.0 / 3.0) * mu
    sig_y0 = float(yield_stress)
    h_mod = float(hardening_modulus)
    alpha_n = float(alpha_prev)

    # Elastic trial strain (engineering Voigt).
    ee = [float(strain_voigt[i]) - float(eps_p_prev[i]) for i in range(6)]
    theta = ee[0] + ee[1] + ee[2]
    p_hyd = bulk * theta
    one_third_theta = theta / 3.0

    # Deviatoric trial stress (tensorial components).
    s0 = 2.0 * mu * (ee[0] - one_third_theta)
    s1 = 2.0 * mu * (ee[1] - one_third_theta)
    s2 = 2.0 * mu * (ee[2] - one_third_theta)
    s3 = mu * ee[3]  # 2 * mu * (gamma_yz / 2)
    s4 = mu * ee[4]
    s5 = mu * ee[5]

    s_norm = math.sqrt(s0 * s0 + s1 * s1 + s2 * s2 + 2.0 * (s3 * s3 + s4 * s4 + s5 * s5))
    sqrt_3_2 = math.sqrt(1.5)
    q_tr = sqrt_3_2 * s_norm
    sig_y_n = sig_y0 + h_mod * alpha_n
    f_tr = q_tr - sig_y_n

    if f_tr <= 1e-12 * max(1.0, sig_y_n) or s_norm <= 1e-30:
        sig = (s0 + p_hyd, s1 + p_hyd, s2 + p_hyd, s3, s4, s5)
        eps_p_new = tuple(float(v) for v in eps_p_prev)
        c_el = [list(row) for row in isotropic_constitutive_matrix(lam, mu)]
        return (sig, eps_p_new, alpha_n, c_el, False)  # type: ignore[return-value]

    denom = 3.0 * mu + h_mod
    d_gamma = f_tr / denom
    scale = 1.0 - (3.0 * mu * d_gamma) / q_tr

    # Unit tensorial flow direction n_hat = s_tr / ||s_tr||.
    inv_sn = 1.0 / s_norm
    n_hat = (s0 * inv_sn, s1 * inv_sn, s2 * inv_sn, s3 * inv_sn, s4 * inv_sn, s5 * inv_sn)

    # Updated stress.
    sig = (
        scale * s0 + p_hyd,
        scale * s1 + p_hyd,
        scale * s2 + p_hyd,
        scale * s3,
        scale * s4,
        scale * s5,
    )

    # Updated plastic strain (engineering Voigt: factor 2 on shear components).
    dp_fac = d_gamma * sqrt_3_2
    eps_p_new = (
        float(eps_p_prev[0]) + dp_fac * n_hat[0],
        float(eps_p_prev[1]) + dp_fac * n_hat[1],
        float(eps_p_prev[2]) + dp_fac * n_hat[2],
        float(eps_p_prev[3]) + 2.0 * dp_fac * n_hat[3],
        float(eps_p_prev[4]) + 2.0 * dp_fac * n_hat[4],
        float(eps_p_prev[5]) + 2.0 * dp_fac * n_hat[5],
    )
    alpha_new = alpha_n + d_gamma

    # Exact algorithmic consistent tangent in engineering Voigt notation:
    # C_ep = K (m m^T) + 2 mu beta1 (I_s - 1/3 m m^T) - 2 mu (beta1 - H / (3 mu + H)) (n_hat n_hat^T)
    beta1 = scale
    beta2 = beta1 - (h_mod / denom)
    two_mu_b1 = 2.0 * mu * beta1
    two_mu_b2 = 2.0 * mu * beta2
    vol_diag = bulk - (2.0 / 3.0) * mu * beta1
    i_s_diag = (1.0, 1.0, 1.0, 0.5, 0.5, 0.5)

    c_ep = [[0.0] * 6 for _ in range(6)]
    for i in range(6):
        ni = n_hat[i]
        for j in range(6):
            val = -two_mu_b2 * ni * n_hat[j]
            if i < 3 and j < 3:
                val += vol_diag
            if i == j:
                val += two_mu_b1 * i_s_diag[i]
            c_ep[i][j] = val

    return (sig, eps_p_new, alpha_new, c_ep, True)


def j2_uniaxial_exact_cycle(
    young_modulus: float,
    yield_stress: float,
    hardening_modulus: float,
    peak_strain: float,
) -> dict[str, float]:
    """Exact closed-form 1D uniaxial J2 isotropic-hardening load -> unload -> reload cycle."""
    e_mod = float(young_modulus)
    sig_y0 = float(yield_stress)
    h_mod = float(hardening_modulus)
    eps_max = float(peak_strain)
    eps_y0 = sig_y0 / e_mod
    if eps_max <= eps_y0:
        return {
            "peak_stress": e_mod * eps_max,
            "residual_plastic_strain": 0.0,
            "equivalent_plastic_strain": 0.0,
            "reload_yield_stress": sig_y0,
            "reload_yield_strain": eps_y0,
        }
    alpha = e_mod * (eps_max - eps_y0) / (e_mod + h_mod)
    sig_peak = sig_y0 + h_mod * alpha
    return {
        "peak_stress": sig_peak,
        "residual_plastic_strain": alpha,
        "equivalent_plastic_strain": alpha,
        "reload_yield_stress": sig_peak,
        "reload_yield_strain": alpha + sig_peak / e_mod,
    }


@dataclass
class ElastoplasticResult3D:
    """Post-processed J2 von Mises elastoplastic FEM solution."""

    displacements: list[Vec3]
    u_flat: list[float]
    stresses: list[Voigt6]
    strains: list[Voigt6]
    von_mises: list[float]
    plastic_strain: list[float]
    plastic_fraction: float
    relative_residual: float
    newton_iters: int
    mesh: TetMeshP2

    def to_vtu(
        self,
        path: str | Path,
        *,
        warp_scale: float = 1.0,
    ) -> Path:
        return self.mesh.to_vtu(
            path,
            displacements=self.displacements,
            von_mises=self.von_mises,
            plastic_strain=self.plastic_strain,
            stress_voigt=self.stresses,
            warp_scale=warp_scale,
        )


class ElastoplasticFEM3D(_BaseP2BCMixin):
    """Small-strain 3D J2 von Mises elastoplasticity FEM solver with radial return on `TetMeshP2`."""

    def __init__(
        self,
        mesh: TetMeshP2 | AdaptiveTetMesh3D,
        *,
        young_modulus: float = 2.0e11,
        poisson_ratio: float = 0.3,
        yield_stress: float = 2.5e8,
        hardening_modulus: float = 2.0e10,
        quad_order: int = 4,
    ) -> None:
        p2_mesh = mesh if isinstance(mesh, TetMeshP2) else TetMeshP2.from_tet_mesh(mesh)
        if not p2_mesh.tets:
            raise NonlinearFEM3DError("ElastoplasticFEM3D requires a non-empty P2 mesh")
        _apply_bc_helpers_attrs(self, p2_mesh)
        self._quad_order = int(quad_order)
        self._quad_rule = _select_tet_gauss(self._quad_order)
        self.young_modulus = float(young_modulus)
        self.poisson_ratio = float(poisson_ratio)
        self.lame_lambda, self.lame_mu = lame_from_young_poisson(
            self.young_modulus, self.poisson_ratio
        )
        self.yield_stress = float(yield_stress)
        self.hardening_modulus = float(hardening_modulus)
        if self.yield_stress <= 0.0:
            raise NonlinearFEM3DError("yield_stress must be positive")
        if self.hardening_modulus < 0.0:
            raise NonlinearFEM3DError("hardening_modulus must be non-negative")
        self._dirichlet = {}
        self._load = [0.0] * self.n_dofs
        self._geom_cache: list[list[tuple[float, tuple[float, ...], tuple[Vec3, ...], Vec3]]] | None = None
        self.reset_state()

    def reset_state(self) -> None:
        """Reset committed plastic strains and equivalent plastic strains at all Gauss points."""
        n_el = len(self.mesh.tets)
        n_gp = len(self._quad_rule)
        self._eps_p: list[list[Voigt6]] = [[(0.0, 0.0, 0.0, 0.0, 0.0, 0.0)] * n_gp for _ in range(n_el)]
        self._alpha: list[list[float]] = [[0.0] * n_gp for _ in range(n_el)]
        self._u_current: list[float] = [0.0] * self.n_dofs

    def _ensure_geom_cache(self) -> list[list[tuple[float, tuple[float, ...], tuple[Vec3, ...], Vec3]]]:
        if self._geom_cache is None:
            nodes = self.mesh.nodes
            self._geom_cache = [
                _element_p2_gauss_geometry([nodes[i] for i in tet], self._quad_rule)
                for tet in self.mesh.tets
            ]
        return self._geom_cache

    def _assemble_state_and_tangent(
        self,
        u_flat: Sequence[float],
        *,
        build_tangent: bool = True,
    ) -> tuple[
        list[float],
        SparseCSR | None,
        list[list[Voigt6]],
        list[list[float]],
        list[list[Voigt6]],
        list[list[Voigt6]],
        int,
    ]:
        geom_cache = self._ensure_geom_cache()
        f_int = [0.0] * self.n_dofs
        rows: list[int] = []
        cols: list[int] = []
        vals: list[float] = []
        lam, mu = self.lame_lambda, self.lame_mu
        sy0, h_mod = self.yield_stress, self.hardening_modulus

        trial_eps_p: list[list[Voigt6]] = []
        trial_alpha: list[list[float]] = []
        gp_stresses: list[list[Voigt6]] = []
        gp_strains: list[list[Voigt6]] = []
        n_plastic = 0

        for eid, (tet, gp_geom) in enumerate(zip(self.mesh.tets, geom_cache)):
            gdofs = _element_dofs_p2(tet)
            ue = [u_flat[d] for d in gdofs]
            fe = [0.0] * 30
            ke = [[0.0] * 30 for _ in range(30)] if build_tangent else None
            el_ep: list[Voigt6] = []
            el_al: list[float] = []
            el_sig: list[Voigt6] = []
            el_eps: list[Voigt6] = []

            for gid, (weight, _, grads, _) in enumerate(gp_geom):
                b_mat = _build_b_p2(grads)
                eps_v = [0.0] * 6
                for p in range(6):
                    bp = b_mat[p]
                    eps_v[p] = sum(bp[j] * ue[j] for j in range(30))
                sig, ep_new, al_new, c_ep, is_pl = j2_radial_return(
                    eps_v,
                    self._eps_p[eid][gid],
                    self._alpha[eid][gid],
                    lam,
                    mu,
                    sy0,
                    h_mod,
                )
                if is_pl:
                    n_plastic += 1
                el_ep.append(ep_new)
                el_al.append(al_new)
                el_sig.append(sig)
                el_eps.append(tuple(eps_v))  # type: ignore[arg-type]

                for i in range(30):
                    fe[i] += weight * (
                        b_mat[0][i] * sig[0]
                        + b_mat[1][i] * sig[1]
                        + b_mat[2][i] * sig[2]
                        + b_mat[3][i] * sig[3]
                        + b_mat[4][i] * sig[4]
                        + b_mat[5][i] * sig[5]
                    )

                if ke is not None:
                    cb = [[0.0] * 30 for _ in range(6)]
                    for p in range(6):
                        cp = c_ep[p]
                        cbp = cb[p]
                        for j in range(30):
                            cbp[j] = (
                                cp[0] * b_mat[0][j]
                                + cp[1] * b_mat[1][j]
                                + cp[2] * b_mat[2][j]
                                + cp[3] * b_mat[3][j]
                                + cp[4] * b_mat[4][j]
                                + cp[5] * b_mat[5][j]
                            )
                    for i in range(30):
                        b0, b1, b2 = b_mat[0][i], b_mat[1][i], b_mat[2][i]
                        b3, b4, b5 = b_mat[3][i], b_mat[4][i], b_mat[5][i]
                        ke_i = ke[i]
                        for j in range(i, 30):
                            ke_i[j] += weight * (
                                b0 * cb[0][j]
                                + b1 * cb[1][j]
                                + b2 * cb[2][j]
                                + b3 * cb[3][j]
                                + b4 * cb[4][j]
                                + b5 * cb[5][j]
                            )

            trial_eps_p.append(el_ep)
            trial_alpha.append(el_al)
            gp_stresses.append(el_sig)
            gp_strains.append(el_eps)

            for a in range(30):
                f_int[gdofs[a]] += fe[a]
            if ke is not None:
                for i in range(30):
                    for j in range(i + 1, 30):
                        ke[j][i] = ke[i][j]
                for i in range(30):
                    gi = gdofs[i]
                    ke_i = ke[i]
                    for j in range(30):
                        v = ke_i[j]
                        if v != 0.0:
                            rows.append(gi)
                            cols.append(gdofs[j])
                            vals.append(v)

        k_mat = SparseCSR.from_coo(self.n_dofs, self.n_dofs, rows, cols, vals) if build_tangent else None
        return (f_int, k_mat, trial_eps_p, trial_alpha, gp_stresses, gp_strains, n_plastic)

    def solve_step(
        self,
        *,
        tol: float = 1e-10,
        max_newton_iter: int = 30,
        method: str = "auto",
        linear_tol: float = 1e-12,
    ) -> ElastoplasticResult3D:
        """Solve one equilibrium step from the committed plastic state to current BCs and loads."""
        u = self._u_current[:]
        for dof, val in self._dirichlet.items():
            u[dof] = val
        free_dofs = [i for i in range(self.n_dofs) if i not in self._dirichlet]
        f_ext = self._load[:]
        scale_norm = max(
            _vec_norm([f_ext[d] for d in free_dofs]),
            1.0,
        )

        # Track characteristic stress-force scale across the step so unloading to zero stress stays well-scaled.
        rel_res = math.inf
        iters = 0
        last_bundle = None
        peak_scale = scale_norm
        for it in range(1, max_newton_iter + 1):
            iters = it
            bundle = self._assemble_state_and_tangent(u, build_tangent=True)
            f_int, k_t, trial_ep, trial_al, gp_sig, gp_eps, n_pl = bundle
            last_bundle = bundle
            assert k_t is not None
            res = [f_ext[i] - f_int[i] for i in range(self.n_dofs)]
            k_ff, r_ff, _ = _reduce_tangent_zero_dirichlet(k_t, res, self._dirichlet)
            if k_ff.nrows == 0:
                rel_res = 0.0
                break
            peak_scale = max(peak_scale, _vec_norm(f_int), _vec_norm(r_ff))
            rel_res = _vec_norm(r_ff) / peak_scale
            if rel_res < tol:
                break
            sol = _solve_linear_backend(k_ff, r_ff, method, tol=linear_tol, allow_lu_fallback=True)
            for dof, delta in zip(free_dofs, sol.x):
                u[dof] += delta

        if rel_res >= tol and last_bundle is not None:
            # Final residual check after last update.
            bundle = self._assemble_state_and_tangent(u, build_tangent=False)
            f_int, _, trial_ep, trial_al, gp_sig, gp_eps, n_pl = bundle
            last_bundle = bundle
            res_free = [f_ext[d] - f_int[d] for d in free_dofs]
            peak_scale = max(peak_scale, _vec_norm(f_int))
            rel_res = _vec_norm(res_free) / peak_scale

        if rel_res >= max(tol, 1e-8):
            raise NonlinearFEM3DError(
                f"Elastoplastic Newton-Raphson did not converge (rel_res={rel_res:.3e})"
            )

        assert last_bundle is not None
        _, _, trial_ep, trial_al, gp_sig, gp_eps, n_pl = last_bundle
        self._eps_p = trial_ep
        self._alpha = trial_al
        self._u_current = u[:]

        displacements = [(u[3 * i], u[3 * i + 1], u[3 * i + 2]) for i in range(self.n_nodes)]
        geom_cache = self._ensure_geom_cache()
        stresses: list[Voigt6] = []
        strains: list[Voigt6] = []
        vm_list: list[float] = []
        pl_list: list[float] = []
        total_gp = len(self.mesh.tets) * len(self._quad_rule)

        for eid, gp_geom in enumerate(geom_cache):
            vol_acc = 0.0
            s_acc = [0.0] * 6
            e_acc = [0.0] * 6
            al_acc = 0.0
            for gid, (weight, _, _, _) in enumerate(gp_geom):
                vol_acc += weight
                al_acc += weight * self._alpha[eid][gid]
                for p in range(6):
                    s_acc[p] += weight * gp_sig[eid][gid][p]
                    e_acc[p] += weight * gp_eps[eid][gid][p]
            inv_v = 1.0 / max(vol_acc, 1e-30)
            avg_s = tuple(x * inv_v for x in s_acc)
            avg_e = tuple(x * inv_v for x in e_acc)
            stresses.append(avg_s)  # type: ignore[arg-type]
            strains.append(avg_e)  # type: ignore[arg-type]
            vm_list.append(von_mises_stress(avg_s))
            pl_list.append(al_acc * inv_v)

        return ElastoplasticResult3D(
            displacements=displacements,
            u_flat=u,
            stresses=stresses,
            strains=strains,
            von_mises=vm_list,
            plastic_strain=pl_list,
            plastic_fraction=n_pl / max(1, total_gp),
            relative_residual=rel_res,
            newton_iters=iters,
            mesh=self.mesh,
        )

    def solve(
        self,
        *,
        load_steps: int = 5,
        tol: float = 1e-10,
        max_newton_iter: int = 30,
        method: str = "auto",
        linear_tol: float = 1e-12,
    ) -> ElastoplasticResult3D:
        """Reset history and solve proportionally from load factor 0 to 1."""
        self.reset_state()
        target_dir = dict(self._dirichlet)
        target_load = self._load[:]
        n_steps = max(1, int(load_steps))
        res: ElastoplasticResult3D | None = None
        for step in range(1, n_steps + 1):
            fac = step / n_steps
            self._dirichlet = {d: fac * v for d, v in target_dir.items()}
            self._load = [fac * f for f in target_load]
            res = self.solve_step(
                tol=tol,
                max_newton_iter=max_newton_iter,
                method=method,
                linear_tol=linear_tol,
            )
        self._dirichlet = target_dir
        self._load = target_load
        assert res is not None
        return res


# =============================================================================
# 5. 3D Unilateral Signorini Contact + Coulomb Stick-Slip Friction FEM
# =============================================================================


class RigidObstacle:
    """Base rigid obstacle returning `(signed_distance, unit_outward_normal)`."""

    def query(self, x: float, y: float, z: float) -> tuple[float, Vec3]:
        raise NotImplementedError


class PlaneObstacle(RigidObstacle):
    """Rigid half-space `(x - point) . normal >= 0` (admissible region on `+normal` side)."""

    def __init__(self, point: Vec3 = (0.0, 0.0, 0.0), normal: Vec3 = (0.0, 0.0, 1.0)) -> None:
        self.point = (float(point[0]), float(point[1]), float(point[2]))
        mag = _norm(normal)
        if mag <= 1e-30:
            raise NonlinearFEM3DError("PlaneObstacle normal must be non-zero")
        self.normal = (float(normal[0]) / mag, float(normal[1]) / mag, float(normal[2]) / mag)

    def query(self, x: float, y: float, z: float) -> tuple[float, Vec3]:
        dist = (
            (x - self.point[0]) * self.normal[0]
            + (y - self.point[1]) * self.normal[1]
            + (z - self.point[2]) * self.normal[2]
        )
        return (dist, self.normal)


class SphereObstacle(RigidObstacle):
    """Rigid sphere obstacle; admissible region is `||x - center|| - radius >= 0`."""

    def __init__(self, center: Vec3, radius: float) -> None:
        self.center = (float(center[0]), float(center[1]), float(center[2]))
        self.radius = float(radius)
        if self.radius <= 0.0:
            raise NonlinearFEM3DError("SphereObstacle radius must be positive")

    def query(self, x: float, y: float, z: float) -> tuple[float, Vec3]:
        dx = x - self.center[0]
        dy = y - self.center[1]
        dz = z - self.center[2]
        r = math.sqrt(dx * dx + dy * dy + dz * dz)
        if r <= 1e-30:
            return (-self.radius, (0.0, 0.0, 1.0))
        return (r - self.radius, (dx / r, dy / r, dz / r))


class SDFObstacle(RigidObstacle):
    """Rigid obstacle from `sdf(x, y, z) -> (dist, (nx, ny, nz))` or scalar `sdf(x, y, z) -> float`."""

    def __init__(self, sdf: Callable[[float, float, float], Any], *, fd_eps: float = 1e-6) -> None:
        self.sdf = sdf
        self.fd_eps = float(fd_eps)

    def query(self, x: float, y: float, z: float) -> tuple[float, Vec3]:
        val = self.sdf(x, y, z)
        if isinstance(val, tuple) and len(val) == 2:
            dist = float(val[0])
            nx, ny, nz = (float(c) for c in val[1])
            mag = math.sqrt(nx * nx + ny * ny + nz * nz)
            n = (nx / mag, ny / mag, nz / mag) if mag > 1e-30 else (0.0, 0.0, 1.0)
            return (dist, n)
        dist = float(val)
        eps = self.fd_eps
        inv = 0.5 / eps
        gx = (float(self.sdf(x + eps, y, z)) - float(self.sdf(x - eps, y, z))) * inv
        gy = (float(self.sdf(x, y + eps, z)) - float(self.sdf(x, y - eps, z))) * inv
        gz = (float(self.sdf(x, y, z + eps)) - float(self.sdf(x, y, z - eps))) * inv
        mag = math.sqrt(gx * gx + gy * gy + gz * gz)
        n = (gx / mag, gy / mag, gz / mag) if mag > 1e-30 else (0.0, 0.0, 1.0)
        return (dist, n)


class TriMeshObstacle(RigidObstacle):
    """Rigid triangle-mesh obstacle accelerated by `AABBTree`."""

    def __init__(
        self,
        triangles: Sequence[tuple[Vec3, Vec3, Vec3]],
        *,
        search_radius: float = 1.0,
    ) -> None:
        if not triangles:
            raise NonlinearFEM3DError("TriMeshObstacle requires at least one triangle")
        self.triangles = list(triangles)
        self.tree = AABBTree(self.triangles)
        self.search_radius = max(1e-6, float(search_radius))
        self._normals: list[Vec3] = []
        for a, b, c in self.triangles:
            nv = _cross(_sub(b, a), _sub(c, a))
            mag = _norm(nv)
            self._normals.append((nv[0] / mag, nv[1] / mag, nv[2] / mag) if mag > 1e-30 else (0.0, 0.0, 1.0))

    def query(self, x: float, y: float, z: float) -> tuple[float, Vec3]:
        p = (x, y, z)
        radius = self.search_radius
        hits = self.tree.query_sphere(p, radius)
        while not hits and radius < 1e6:
            radius *= 2.0
            hits = self.tree.query_sphere(p, radius)
        if not hits:
            hits = list(range(len(self.triangles)))

        best_d2 = math.inf
        best_cp: Vec3 = p
        best_tid = hits[0]
        for tid in hits:
            a, b, c = self.triangles[tid]
            cp, _, _, _ = _closest_point_triangle_bary(p, a, b, c)
            dx, dy, dz = p[0] - cp[0], p[1] - cp[1], p[2] - cp[2]
            d2 = dx * dx + dy * dy + dz * dz
            if d2 < best_d2:
                best_d2 = d2
                best_cp = cp
                best_tid = tid

        fn = self._normals[best_tid]
        diff = (p[0] - best_cp[0], p[1] - best_cp[1], p[2] - best_cp[2])
        dist_mag = math.sqrt(best_d2)
        signed = _dot(diff, fn)
        if dist_mag > 1e-12:
            if signed >= 0.0:
                return (dist_mag, (diff[0] / dist_mag, diff[1] / dist_mag, diff[2] / dist_mag))
            return (-dist_mag, fn)
        return (0.0, fn)


def _wrap_obstacle(obstacle: Any) -> RigidObstacle:
    if isinstance(obstacle, RigidObstacle):
        return obstacle
    if callable(obstacle):
        return SDFObstacle(obstacle)
    raise NonlinearFEM3DError(f"unsupported obstacle type: {type(obstacle).__name__}")


@dataclass
class ContactResult3D:
    """Post-processed Signorini-Coulomb contact FEM solution."""

    displacements: list[Vec3]
    u_flat: list[float]
    gaps: dict[int, float]
    normal_forces: dict[int, float]
    tangential_forces: dict[int, Vec3]
    node_status: dict[int, str]
    min_gap: float
    total_normal_force: float
    total_tangential_force: Vec3
    active_count: int
    stick_count: int
    slip_count: int
    relative_residual: float
    al_iterations: int
    mesh: TetMeshP2

    def to_vtu(self, path: str | Path, *, warp_scale: float = 1.0) -> Path:
        return self.mesh.to_vtu(path, displacements=self.displacements, warp_scale=warp_scale)


class ContactFEM3D(_BaseP2BCMixin):
    """3D unilateral Signorini contact and Coulomb stick-slip friction on `TetMeshP2`."""

    def __init__(
        self,
        mesh: TetMeshP2 | AdaptiveTetMesh3D,
        *,
        young_modulus: float = 1.0e6,
        poisson_ratio: float = 0.3,
        friction_coeff: float = 0.3,
        quad_order: int = 4,
    ) -> None:
        p2_mesh = mesh if isinstance(mesh, TetMeshP2) else TetMeshP2.from_tet_mesh(mesh)
        if not p2_mesh.tets:
            raise NonlinearFEM3DError("ContactFEM3D requires a non-empty P2 mesh")
        _apply_bc_helpers_attrs(self, p2_mesh)
        self._quad_order = int(quad_order)
        self._quad_rule = _select_tet_gauss(self._quad_order)
        self.young_modulus = float(young_modulus)
        self.poisson_ratio = float(poisson_ratio)
        self.lame_lambda, self.lame_mu = lame_from_young_poisson(
            self.young_modulus, self.poisson_ratio
        )
        self.friction_coeff = float(friction_coeff)
        if self.friction_coeff < 0.0:
            raise NonlinearFEM3DError("friction_coeff must be non-negative")
        self._dirichlet = {}
        self._load = [0.0] * self.n_dofs
        self._obstacles: list[RigidObstacle] = []
        self._k_base: SparseCSR | None = None
        self._candidate_nodes: list[int] | None = None

    def add_obstacle(self, obstacle: RigidObstacle | Callable[[float, float, float], Any]) -> None:
        self._obstacles.append(_wrap_obstacle(obstacle))

    def set_contact_nodes(self, nodes: Sequence[int]) -> None:
        """Restrict contact checks to the specified boundary node indices."""
        self._candidate_nodes = sorted({int(n) for n in nodes})

    def _assemble_elastic_k(self) -> SparseCSR:
        if self._k_base is None:
            nodes = self.mesh.nodes
            rows: list[int] = []
            cols: list[int] = []
            vals: list[float] = []
            lam, mu = self.lame_lambda, self.lame_mu
            for tet in self.mesh.tets:
                gp_geom = _element_p2_gauss_geometry([nodes[i] for i in tet], self._quad_rule)
                ke = _element_stiffness_p2(gp_geom, lam, mu)
                gdofs = _element_dofs_p2(tet)
                for a in range(30):
                    ga = gdofs[a]
                    ke_a = ke[a]
                    for b in range(30):
                        v = ke_a[b]
                        if v != 0.0:
                            rows.append(ga)
                            cols.append(gdofs[b])
                            vals.append(v)
            self._k_base = SparseCSR.from_coo(self.n_dofs, self.n_dofs, rows, cols, vals)
        return self._k_base

    def _query_closest_obstacle(self, x: float, y: float, z: float) -> tuple[float, Vec3]:
        best_dist = math.inf
        best_n: Vec3 = (0.0, 0.0, 1.0)
        for obs in self._obstacles:
            d, n = obs.query(x, y, z)
            if d < best_dist:
                best_dist = d
                best_n = n
        return (best_dist, best_n)

    def _default_penalties(self) -> tuple[float, float]:
        # Characteristic stiffness scale from diagonal of K_base.
        diag = self._assemble_elastic_k().diagonal()
        max_diag = max((abs(d) for d in diag), default=self.young_modulus)
        eps_n = max(10.0 * max_diag, self.young_modulus)
        eps_t = eps_n
        return (eps_n, eps_t)

    def solve(
        self,
        *,
        penalty_n: float | None = None,
        penalty_t: float | None = None,
        max_al_iter: int = 30,
        max_newton_iter: int = 20,
        tol: float = 1e-10,
        gap_tol: float = 1e-8,
        al_tol: float = 1e-8,
        method: str = "auto",
        u_ref: Sequence[float] | None = None,
    ) -> ContactResult3D:
        """Solve unilateral Signorini-Coulomb contact via augmented-Lagrangian iterations."""
        if not self._obstacles:
            raise NonlinearFEM3DError("ContactFEM3D requires at least one rigid obstacle")
        k_base = self._assemble_elastic_k()
        auto_en, auto_et = self._default_penalties()
        eps_n = auto_en if penalty_n is None else float(penalty_n)
        eps_t = auto_et if penalty_t is None else float(penalty_t)
        mu_f = self.friction_coeff

        candidates = (
            self._candidate_nodes
            if self._candidate_nodes is not None
            else sorted(self.mesh.boundary_nodes())
        )
        # Skip fully Dirichlet-constrained nodes from multiplier bookkeeping.
        contact_nodes = [
            nid
            for nid in candidates
            if not (
                3 * nid in self._dirichlet
                and 3 * nid + 1 in self._dirichlet
                and 3 * nid + 2 in self._dirichlet
            )
        ]

        u = [0.0] * self.n_dofs
        u_prev = [0.0] * self.n_dofs if u_ref is None else [float(v) for v in u_ref]
        for dof, val in self._dirichlet.items():
            u[dof] = val

        lam_n: dict[int, float] = {nid: 0.0 for nid in contact_nodes}
        lam_t: dict[int, Vec3] = {nid: (0.0, 0.0, 0.0) for nid in contact_nodes}
        free_dofs = [i for i in range(self.n_dofs) if i not in self._dirichlet]
        f_ext_norm = max(_vec_norm([self._load[d] for d in free_dofs]), 1.0)

        def eval_contact(
            u_cur: Sequence[float],
            *,
            build_tangent: bool = True,
            seed_touching: bool = False,
        ) -> tuple[
            list[float],
            list[tuple[int, int, float]],
            dict[int, float],
            dict[int, float],
            dict[int, Vec3],
            dict[int, str],
        ]:
            f_c = [0.0] * self.n_dofs
            entries: list[tuple[int, int, float]] = []
            gaps: dict[int, float] = {}
            tn_map: dict[int, float] = {}
            tt_map: dict[int, Vec3] = {}
            status_map: dict[int, str] = {}

            for nid in contact_nodes:
                b = 3 * nid
                x0, y0, z0 = self.mesh.nodes[nid]
                xc, yc, zc = x0 + u_cur[b], y0 + u_cur[b + 1], z0 + u_cur[b + 2]
                g_n, n = self._query_closest_obstacle(xc, yc, zc)
                nx, ny, nz = n
                gaps[nid] = g_n

                tn_trial = lam_n[nid] - eps_n * g_n
                if tn_trial <= 0.0:
                    tn_map[nid] = 0.0
                    tt_map[nid] = (0.0, 0.0, 0.0)
                    status_map[nid] = "open"
                    if build_tangent and seed_touching and g_n <= 1e-12:
                        n_vec = (nx, ny, nz)
                        for p in range(3):
                            for q in range(3):
                                val = eps_n * n_vec[p] * n_vec[q]
                                if val != 0.0:
                                    entries.append((b + p, b + q, val))
                    continue

                tn = tn_trial
                dux = u_cur[b] - u_prev[b]
                duy = u_cur[b + 1] - u_prev[b + 1]
                duz = u_cur[b + 2] - u_prev[b + 2]
                dun = dux * nx + duy * ny + duz * nz
                dutx, duty, dutz = dux - dun * nx, duy - dun * ny, duz - dun * nz

                ltx, lty, ltz = lam_t[nid]
                ltn = ltx * nx + lty * ny + ltz * nz
                t_trx = (ltx - ltn * nx) - eps_t * dutx
                t_try = (lty - ltn * ny) - eps_t * duty
                t_trz = (ltz - ltn * nz) - eps_t * dutz
                t_mag = math.sqrt(t_trx * t_trx + t_try * t_try + t_trz * t_trz)
                tau_max = mu_f * tn

                if tau_max <= 0.0:
                    tt = (0.0, 0.0, 0.0)
                    status = "slip"
                    sx = sy = sz = 0.0
                elif t_mag <= tau_max:
                    tt = (t_trx, t_try, t_trz)
                    status = "stick"
                    sx = sy = sz = 0.0
                else:
                    inv_t = 1.0 / t_mag
                    sx, sy, sz = t_trx * inv_t, t_try * inv_t, t_trz * inv_t
                    tt = (tau_max * sx, tau_max * sy, tau_max * sz)
                    status = "slip"

                tn_map[nid] = tn
                tt_map[nid] = tt
                status_map[nid] = status
                f_c[b] += tn * nx + tt[0]
                f_c[b + 1] += tn * ny + tt[1]
                f_c[b + 2] += tn * nz + tt[2]

                if build_tangent:
                    n_vec = (nx, ny, nz)
                    s_vec = (sx, sy, sz)
                    # K_c = -d f_c / d u
                    for p in range(3):
                        for q in range(3):
                            val = eps_n * n_vec[p] * n_vec[q]
                            if status == "stick":
                                pt = (1.0 if p == q else 0.0) - n_vec[p] * n_vec[q]
                                val += eps_t * pt
                            elif status == "slip" and tau_max > 0.0 and t_mag > 1e-30:
                                pt = (1.0 if p == q else 0.0) - n_vec[p] * n_vec[q]
                                ratio = tau_max / t_mag
                                val += eps_t * ratio * (pt - s_vec[p] * s_vec[q])
                                val += mu_f * eps_n * s_vec[p] * n_vec[q]
                            if val != 0.0:
                                entries.append((b + p, b + q, val))

            return (f_c, entries, gaps, tn_map, tt_map, status_map)

        def add_contact_tangent(k_mat: SparseCSR, entries: Sequence[tuple[int, int, float]]) -> SparseCSR:
            if not entries:
                return k_mat
            rows: list[int] = []
            cols: list[int] = []
            vals: list[float] = []
            indptr = k_mat.indptr
            indices = k_mat.indices
            data = k_mat.data
            for i in range(k_mat.nrows):
                for k in range(indptr[i], indptr[i + 1]):
                    rows.append(i)
                    cols.append(indices[k])
                    vals.append(data[k])
            for r, c, v in entries:
                rows.append(r)
                cols.append(c)
                vals.append(v)
            return SparseCSR.from_coo(k_mat.nrows, k_mat.ncols, rows, cols, vals)

        al_iters = 0
        final_rel = math.inf
        gaps: dict[int, float] = {}
        tn_map: dict[int, float] = {}
        tt_map: dict[int, Vec3] = {}
        status_map: dict[int, str] = {}

        for outer in range(1, max_al_iter + 1):
            al_iters = outer
            # Inner damped semi-smooth Newton loop for fixed multipliers (lam_n, lam_t).
            for inner in range(max_newton_iter):
                f_int = k_base.matvec(u)
                f_c, c_entries, gaps, tn_map, tt_map, status_map = eval_contact(
                    u,
                    build_tangent=True,
                    seed_touching=(outer == 1 and inner == 0),
                )
                res = [self._load[i] + f_c[i] - f_int[i] for i in range(self.n_dofs)]
                res_free = [res[d] for d in free_dofs]
                r_norm = _vec_norm(res_free)
                ref_scale = max(f_ext_norm, _vec_norm(f_int))
                final_rel = r_norm / ref_scale
                if final_rel < tol:
                    break
                k_tot = add_contact_tangent(k_base, c_entries)
                k_ff, r_ff, _ = _reduce_tangent_zero_dirichlet(k_tot, res, self._dirichlet)
                sol = _solve_linear_backend(
                    k_ff,
                    r_ff,
                    method,
                    tol=min(tol * 1e-2, 1e-12),
                    allow_lu_fallback=True,
                )
                du = sol.x

                # Backtracking line search prevents active-set flip-flop 2-cycles.
                best_u = None
                best_norm = r_norm
                ls_alpha = 1.0
                for _bt in range(10):
                    u_cand = u[:]
                    for dof, delta in zip(free_dofs, du):
                        u_cand[dof] += ls_alpha * delta
                    f_int_c = k_base.matvec(u_cand)
                    f_c_c, _, _, _, _, _ = eval_contact(u_cand, build_tangent=False)
                    r_c_norm = _vec_norm(
                        [self._load[d] + f_c_c[d] - f_int_c[d] for d in free_dofs]
                    )
                    if r_c_norm < (1.0 - 1e-4 * ls_alpha) * r_norm:
                        best_u = u_cand
                        break
                    if r_c_norm < best_norm:
                        best_norm = r_c_norm
                        best_u = u_cand
                    ls_alpha *= 0.5
                if best_u is not None:
                    u = best_u
                else:
                    for dof, delta in zip(free_dofs, du):
                        u[dof] += 0.5 * delta

            # Refresh contact state and update augmented Lagrange multipliers.
            f_int = k_base.matvec(u)
            f_c, _, gaps, tn_map, tt_map, status_map = eval_contact(u, build_tangent=False)
            res_free = [self._load[d] + f_c[d] - f_int[d] for d in free_dofs]
            ref_scale = max(f_ext_norm, _vec_norm(f_int))
            final_rel = _vec_norm(res_free) / ref_scale

            max_dlam = 0.0
            max_lam = 1.0
            for nid in contact_nodes:
                d_ln = abs(tn_map[nid] - lam_n[nid])
                lt_old = lam_t[nid]
                lt_new = tt_map[nid]
                d_lt = math.sqrt(
                    (lt_new[0] - lt_old[0]) ** 2
                    + (lt_new[1] - lt_old[1]) ** 2
                    + (lt_new[2] - lt_old[2]) ** 2
                )
                max_dlam = max(max_dlam, d_ln, d_lt)
                max_lam = max(max_lam, abs(tn_map[nid]), _norm(lt_new))
                lam_n[nid] = tn_map[nid]
                lam_t[nid] = lt_new

            min_gap_cur = min(gaps.values(), default=0.0)
            if min_gap_cur >= -gap_tol and final_rel < tol and (max_dlam / max_lam) < al_tol:
                break

        displacements = [(u[3 * i], u[3 * i + 1], u[3 * i + 2]) for i in range(self.n_nodes)]
        tot_n = sum(tn_map.values())
        tot_t = (
            sum(v[0] for v in tt_map.values()),
            sum(v[1] for v in tt_map.values()),
            sum(v[2] for v in tt_map.values()),
        )
        active_cnt = sum(1 for s in status_map.values() if s != "open")
        stick_cnt = sum(1 for s in status_map.values() if s == "stick")
        slip_cnt = sum(1 for s in status_map.values() if s == "slip")
        return ContactResult3D(
            displacements=displacements,
            u_flat=u,
            gaps=gaps,
            normal_forces=tn_map,
            tangential_forces=tt_map,
            node_status=status_map,
            min_gap=min(gaps.values(), default=0.0),
            total_normal_force=tot_n,
            total_tangential_force=tot_t,
            active_count=active_cnt,
            stick_count=stick_cnt,
            slip_count=slip_cnt,
            relative_residual=final_rel,
            al_iterations=al_iters,
            mesh=self.mesh,
        )


# =============================================================================
# 6. Standalone ISO C99 + OpenMP sparse CSR Jacobi-PCG emitter
# =============================================================================


def emit_nonlinear_fem3d_c99(
    A: SparseCSR,
    b: Sequence[float],
    *,
    tol: float = 1e-13,
    max_iter: int = 20000,
    bench_repeats: int = 1,
    x0: Sequence[float] | None = None,
) -> str:
    """Emit a warning-free standalone ISO C99 + OpenMP sparse CSR Jacobi-PCG solver."""
    n = A.nrows
    if A.nrows != A.ncols or len(b) != n:
        raise NonlinearFEM3DError("emit_nonlinear_fem3d_c99 requires square A and matching rhs")
    if x0 is not None and len(x0) != n:
        raise NonlinearFEM3DError(f"x0 length {len(x0)} differs from system size {n}")
    repeats = max(1, int(bench_repeats))
    nnz = A.nnz
    indptr_str = _format_c_int_array(A.indptr)
    indices_str = _format_c_int_array(A.indices)
    data_str = _format_c_double_array(A.data)
    rhs_str = _format_c_double_array(b)
    init_vals = [0.0] * n if x0 is None else [float(v) for v in x0]
    x0_str = _format_c_double_array(init_vals)

    return f"""#define _POSIX_C_SOURCE 200809L
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#ifdef _OPENMP
#include <omp.h>
#define NFEM_OMP(x) _Pragma(#x)
#else
#define NFEM_OMP(x)
#endif

static const int N_DOF = {n};
static const int MAX_ITER = {int(max_iter)};
static const int BENCH_REPEATS = {repeats};
static const double TOL = {float(tol):.17g};

static const int CSR_INDPTR[{n + 1}] = {{
{indptr_str}
}};

static const int CSR_INDICES[{max(1, nnz)}] = {{
{indices_str}
}};

static const double CSR_DATA[{max(1, nnz)}] = {{
{data_str}
}};

static const double RHS_B[{max(1, n)}] = {{
{rhs_str}
}};

static const double INIT_X0[{max(1, n)}] = {{
{x0_str}
}};

static double wall_seconds(void) {{
#ifdef _OPENMP
    return omp_get_wtime();
#else
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + 1.0e-9 * (double)ts.tv_nsec;
#endif
}}

static int active_threads(void) {{
#ifdef _OPENMP
    return omp_get_max_threads();
#else
    return 1;
#endif
}}

static double compute_true_residual(const double *x, double *r) {{
    double r2 = 0.0;
    int i;
    NFEM_OMP(omp parallel for schedule(static) reduction(+:r2))
    for (i = 0; i < N_DOF; ++i) {{
        int k;
        double acc = 0.0;
        int start = CSR_INDPTR[i];
        int end = CSR_INDPTR[i + 1];
        for (k = start; k < end; ++k) {{
            acc += CSR_DATA[k] * x[CSR_INDICES[k]];
        }}
        double ri = RHS_B[i] - acc;
        r[i] = ri;
        r2 += ri * ri;
    }}
    return sqrt(r2);
}}

static int pcg_solve_once(
    double *x,
    double *r,
    double *z,
    double *p,
    double *ap,
    const double *inv_diag,
    double bnorm,
    double *out_rel
) {{
    int i;
    int iters = 0;
    int restarts = 0;
    double target = TOL * bnorm;
    double r_norm;
    double rz = 0.0;

    if (bnorm <= 1.0e-30) {{
        NFEM_OMP(omp parallel for schedule(static))
        for (i = 0; i < N_DOF; ++i) {{
            x[i] = 0.0;
        }}
        *out_rel = 0.0;
        return 0;
    }}

    NFEM_OMP(omp parallel for schedule(static))
    for (i = 0; i < N_DOF; ++i) {{
        x[i] = INIT_X0[i];
    }}

    r_norm = compute_true_residual(x, r);
    if (r_norm <= target) {{
        *out_rel = r_norm / bnorm;
        return 0;
    }}

    NFEM_OMP(omp parallel for schedule(static) reduction(+:rz))
    for (i = 0; i < N_DOF; ++i) {{
        double zi = inv_diag[i] * r[i];
        z[i] = zi;
        p[i] = zi;
        rz += r[i] * zi;
    }}

    for (iters = 1; iters <= MAX_ITER; ++iters) {{
        double p_ap = 0.0;
        double r2 = 0.0;
        double rz_new = 0.0;
        double alpha;
        double beta;

        NFEM_OMP(omp parallel for schedule(static) reduction(+:p_ap))
        for (i = 0; i < N_DOF; ++i) {{
            int k;
            double acc = 0.0;
            int start = CSR_INDPTR[i];
            int end = CSR_INDPTR[i + 1];
            for (k = start; k < end; ++k) {{
                acc += CSR_DATA[k] * p[CSR_INDICES[k]];
            }}
            ap[i] = acc;
            p_ap += p[i] * acc;
        }}

        if (p_ap <= 0.0) {{
            break;
        }}
        alpha = rz / p_ap;

        NFEM_OMP(omp parallel for schedule(static) reduction(+:r2))
        for (i = 0; i < N_DOF; ++i) {{
            double ri = r[i] - alpha * ap[i];
            x[i] += alpha * p[i];
            r[i] = ri;
            r2 += ri * ri;
        }}

        if (sqrt(r2) <= target) {{
            double true_norm = compute_true_residual(x, r);
            if (true_norm <= target || restarts >= 3) {{
                break;
            }}
            restarts += 1;
            rz = 0.0;
            NFEM_OMP(omp parallel for schedule(static) reduction(+:rz))
            for (i = 0; i < N_DOF; ++i) {{
                double zi = inv_diag[i] * r[i];
                z[i] = zi;
                p[i] = zi;
                rz += r[i] * zi;
            }}
            continue;
        }}

        NFEM_OMP(omp parallel for schedule(static) reduction(+:rz_new))
        for (i = 0; i < N_DOF; ++i) {{
            double zi = inv_diag[i] * r[i];
            z[i] = zi;
            rz_new += r[i] * zi;
        }}

        if (fabs(rz) <= 1.0e-300) {{
            break;
        }}
        beta = rz_new / rz;

        NFEM_OMP(omp parallel for schedule(static))
        for (i = 0; i < N_DOF; ++i) {{
            p[i] = z[i] + beta * p[i];
        }}
        rz = rz_new;
    }}

    r_norm = compute_true_residual(x, r);
    *out_rel = r_norm / (bnorm > 1.0e-30 ? bnorm : 1.0e-30);
    return iters > MAX_ITER ? MAX_ITER : iters;
}}

int main(int argc, char **argv) {{
    double *x = (double *)calloc((size_t)N_DOF, sizeof(double));
    double *r = (double *)calloc((size_t)N_DOF, sizeof(double));
    double *z = (double *)calloc((size_t)N_DOF, sizeof(double));
    double *p = (double *)calloc((size_t)N_DOF, sizeof(double));
    double *ap = (double *)calloc((size_t)N_DOF, sizeof(double));
    double *inv_diag = (double *)calloc((size_t)N_DOF, sizeof(double));
    double bnorm2 = 0.0;
    double bnorm;
    double rel_res = 0.0;
    double t0;
    double t1;
    int iters = 0;
    int i;
    int rep;

    if (!x || !r || !z || !p || !ap || !inv_diag) {{
        free(x);
        free(r);
        free(z);
        free(p);
        free(ap);
        free(inv_diag);
        fprintf(stderr, "allocation failed\\n");
        return 1;
    }}

    NFEM_OMP(omp parallel for schedule(static) reduction(+:bnorm2))
    for (i = 0; i < N_DOF; ++i) {{
        int k;
        double d = 0.0;
        int start = CSR_INDPTR[i];
        int end = CSR_INDPTR[i + 1];
        for (k = start; k < end; ++k) {{
            if (CSR_INDICES[k] == i) {{
                d = CSR_DATA[k];
                break;
            }}
        }}
        inv_diag[i] = (fabs(d) > 1.0e-30) ? (1.0 / d) : 0.0;
        bnorm2 += RHS_B[i] * RHS_B[i];
    }}
    bnorm = sqrt(bnorm2);

    t0 = wall_seconds();
    for (rep = 0; rep < BENCH_REPEATS; ++rep) {{
        iters = pcg_solve_once(x, r, z, p, ap, inv_diag, bnorm, &rel_res);
    }}
    t1 = wall_seconds();

    if (argc > 1) {{
        FILE *fp = fopen(argv[1], "w");
        if (!fp) {{
            free(x);
            free(r);
            free(z);
            free(p);
            free(ap);
            free(inv_diag);
            fprintf(stderr, "failed to open output file %s\\n", argv[1]);
            return 2;
        }}
        for (i = 0; i < N_DOF; ++i) {{
            fprintf(fp, "%.17g\\n", x[i]);
        }}
        fclose(fp);
    }}

#ifdef _OPENMP
    printf("OPENMP=1\\n");
#else
    printf("OPENMP=0\\n");
#endif
    printf("THREADS=%d\\n", active_threads());
    printf("ITERS=%d\\n", iters);
    printf("REL_RES=%.17g\\n", rel_res);
    printf("ELAPSED_S=%.17g\\n", t1 - t0);
    printf("REPEATS=%d\\n", BENCH_REPEATS);

    free(x);
    free(r);
    free(z);
    free(p);
    free(ap);
    free(inv_diag);
    return 0;
}}
"""


def compile_and_run_nonlinear_fem3d_c99(
    A: SparseCSR,
    b: Sequence[float],
    *,
    tol: float = 1e-13,
    max_iter: int = 20000,
    use_openmp: bool = True,
    num_threads: int | None = None,
    bench_repeats: int = 1,
    compiler: str = "clang",
    reference_x: Sequence[float] | None = None,
    allow_serial_fallback: bool = True,
    x0: Sequence[float] | None = None,
) -> dict[str, Any]:
    """Emit, compile (`-O3 -std=c99 -Wall -Wextra`), and run C99/OpenMP CSR Jacobi-PCG."""
    compiler_path = shutil.which(compiler)
    if compiler_path is None:
        raise NonlinearFEM3DError(f"C compiler {compiler!r} not found on PATH")

    c_source = emit_nonlinear_fem3d_c99(
        A, b, tol=tol, max_iter=max_iter, bench_repeats=bench_repeats, x0=x0
    )
    omp_cflags: list[str] = []
    omp_ldflags: list[str] = []
    omp_requested = bool(use_openmp)
    openmp_enabled = False
    if omp_requested:
        c_flags, ld_flags, found_libomp = detect_openmp_flags(compiler_path)
        if found_libomp or "gcc" in Path(compiler_path).name.lower():
            omp_cflags = c_flags
            omp_ldflags = ld_flags
            openmp_enabled = True
        elif not allow_serial_fallback:
            raise NonlinearFEM3DError("OpenMP runtime (libomp) not found")

    with tempfile.TemporaryDirectory(prefix="nonlinear_fem3d_c99_") as tmp:
        tmp_dir = Path(tmp)
        c_path = tmp_dir / "nonlinear_fem3d_pcg.c"
        exe_path = tmp_dir / "nonlinear_fem3d_pcg"
        sol_path = tmp_dir / "solution.txt"
        c_path.write_text(c_source, encoding="utf-8")

        cmd = [
            compiler_path,
            "-O3",
            "-std=c99",
            "-Wall",
            "-Wextra",
            *omp_cflags,
            str(c_path),
            *omp_ldflags,
            "-lm",
            "-o",
            str(exe_path),
        ]
        comp = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if comp.returncode != 0 and omp_requested and allow_serial_fallback and openmp_enabled:
            openmp_enabled = False
            omp_cflags = []
            omp_ldflags = []
            cmd = [
                compiler_path,
                "-O3",
                "-std=c99",
                "-Wall",
                "-Wextra",
                str(c_path),
                "-lm",
                "-o",
                str(exe_path),
            ]
            comp = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if comp.returncode != 0:
            raise NonlinearFEM3DError(
                f"C99 compilation failed (exit {comp.returncode}): {' '.join(cmd)}\n{comp.stderr}"
            )

        env = os.environ.copy()
        if num_threads is not None:
            env["OMP_NUM_THREADS"] = str(max(1, int(num_threads)))

        run_proc = subprocess.run(
            [str(exe_path), str(sol_path)],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        if run_proc.returncode != 0:
            raise NonlinearFEM3DError(
                f"C99 executable failed (exit {run_proc.returncode}): {run_proc.stderr}"
            )

        meta: dict[str, str] = {}
        for line in run_proc.stdout.splitlines():
            if "=" in line:
                key, val = line.split("=", 1)
                meta[key.strip()] = val.strip()

        x_out = [float(line) for line in sol_path.read_text(encoding="utf-8").splitlines() if line]
        elapsed_s = float(meta["ELAPSED_S"])
        repeats = int(meta.get("REPEATS", str(max(1, int(bench_repeats)))))

        max_abs_diff: float | None = None
        max_rel_diff: float | None = None
        if reference_x is not None:
            if len(reference_x) != len(x_out):
                raise NonlinearFEM3DError(
                    f"reference_x length {len(reference_x)} differs from C99 output {len(x_out)}"
                )
            max_abs_diff = max(abs(a - b_val) for a, b_val in zip(x_out, reference_x))
            ref_norm = max(abs(b_val) for b_val in reference_x) if reference_x else 0.0
            max_rel_diff = max_abs_diff / max(ref_norm, 1e-30)

        return {
            "x": x_out,
            "iterations": int(meta["ITERS"]),
            "relative_residual": float(meta["REL_RES"]),
            "elapsed_s": elapsed_s,
            "avg_elapsed_s": elapsed_s / max(1, repeats),
            "openmp_enabled": meta.get("OPENMP", "0") == "1",
            "num_threads": int(meta.get("THREADS", "1")),
            "compiler": compiler_path,
            "compile_cmd": cmd,
            "compiler_warnings": comp.stderr.strip(),
            "c_source": c_source,
            "max_abs_diff": max_abs_diff,
            "max_rel_diff": max_rel_diff,
        }


__all__ = [
    "ContactFEM3D",
    "ContactResult3D",
    "ElastoplasticFEM3D",
    "ElastoplasticResult3D",
    "NeoHookeanFEM3D",
    "NeoHookeanResult3D",
    "NonlinearFEM3DError",
    "PlaneObstacle",
    "QuadraticElasticityFEM3D",
    "QuadraticElasticityResult3D",
    "RigidObstacle",
    "SDFObstacle",
    "SphereObstacle",
    "TET_GAUSS_4",
    "TET_GAUSS_5",
    "TET_GAUSS_11",
    "TIER",
    "TRI_GAUSS_7",
    "TetMeshP2",
    "TriMeshObstacle",
    "TriP2",
    "TetP2",
    "VTK_QUADRATIC_TETRA",
    "compile_and_run_nonlinear_fem3d_c99",
    "emit_nonlinear_fem3d_c99",
    "j2_radial_return",
    "j2_uniaxial_exact_cycle",
    "neo_hookean_pk2_and_tangent",
    "neo_hookean_uniaxial_exact",
    "tet_p2_shape_functions",
    "tri_p2_shape_functions",
]
