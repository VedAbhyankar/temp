"""Pure-Python 3D unstructured P1 tetrahedral linear elasticity FEM solver.

Standard library, `mathematics/`, `physics/`, and `simulation/` only (`A0.49`, single-threaded,
zero third-party numeric packages).

Provides:
  - Isotropic Lamé parameter conversion `(E, nu) <-> (lambda, mu)` and 6x6 Voigt constitutive
    matrix `D` in ordering `[xx, yy, zz, yz, xz, xy]` with engineering shear strains.
  - Exact 6x12 strain-displacement matrix `B` and 12x12 element stiffness `K_e = V_e B^T D B` on
    positive-volume tetrahedra of `AdaptiveTetMesh3D`.
  - `ElasticityFEM3D`: 3 DOF/node Navier-Cauchy assembly into `SparseCSR`, Dirichlet displacement
    boundary conditions with symmetric static elimination, Neumann surface tractions, body forces,
    and linear solves via `RugeStubenAMG`, Jacobi-PCG, or `sparse_cholesky_solve`.
  - `ElasticityResult3D`: nodal displacements, per-tet Voigt strain and 3D Cauchy stress tensors,
    von Mises equivalent stress, strain energy, max displacement, and ParaView XML `.vtu` export.
  - Standalone ISO C99 + OpenMP sparse CSR Jacobi-PCG emitter (`emit_elasticity_fem3d_c99`) and
    compile/run driver (`compile_and_run_elasticity_c99`) with macOS `libomp` auto-detection.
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

from simulation.solvers.sparse_solvers import (
    RugeStubenAMG,
    SparseCSR,
    SparseSolveResult,
    sparse_cholesky_solve,
)
from simulation.solvers.tet_mesh3d import (
    AdaptiveTetMesh3D,
    Face,
    Vec3,
    _TET_GAUSS_4,
    _cross,
    _norm,
    _sub,
    _tet_shape_gradients,
)

TIER = (10, "")

Voigt6 = tuple[float, float, float, float, float, float]
Tensor3 = tuple[Vec3, Vec3, Vec3]

_HOMEBREW_LIBOMP_PREFIXES = ("/opt/homebrew/opt/libomp", "/usr/local/opt/libomp")

# 3-point symmetric Gauss quadrature on a reference triangle (exact through degree 2).
_TRI_GAUSS_3: tuple[tuple[float, float, float], ...] = (
    (2.0 / 3.0, 1.0 / 6.0, 1.0 / 6.0),
    (1.0 / 6.0, 2.0 / 3.0, 1.0 / 6.0),
    (1.0 / 6.0, 1.0 / 6.0, 2.0 / 3.0),
)


class ElasticityFEM3DError(ValueError):
    """Raised when 3D elasticity FEM inputs, material moduli, or boundary conditions are invalid."""


def lame_from_young_poisson(young_modulus: float, poisson_ratio: float) -> tuple[float, float]:
    """Convert isotropic `(E, nu)` to Lamé parameters `(lambda, mu)`."""
    e_mod = float(young_modulus)
    nu = float(poisson_ratio)
    if not math.isfinite(e_mod) or e_mod <= 0.0:
        raise ElasticityFEM3DError(f"young_modulus must be finite and positive, got {e_mod}")
    if not math.isfinite(nu) or nu <= -1.0 or nu >= 0.5:
        raise ElasticityFEM3DError(f"poisson_ratio must lie strictly in (-1, 0.5), got {nu}")
    lame_mu = e_mod / (2.0 * (1.0 + nu))
    lame_lambda = (e_mod * nu) / ((1.0 + nu) * (1.0 - 2.0 * nu))
    return (lame_lambda, lame_mu)


def young_poisson_from_lame(lame_lambda: float, lame_mu: float) -> tuple[float, float]:
    """Convert isotropic Lamé parameters `(lambda, mu)` to `(E, nu)`."""
    lam = float(lame_lambda)
    mu = float(lame_mu)
    if not math.isfinite(lam) or not math.isfinite(mu):
        raise ElasticityFEM3DError("Lame parameters must be finite")
    if mu <= 0.0 or (3.0 * lam + 2.0 * mu) <= 0.0:
        raise ElasticityFEM3DError(
            f"Lame parameters require mu > 0 and 3*lambda + 2*mu > 0, got ({lam}, {mu})"
        )
    denom = lam + mu
    e_mod = mu * (3.0 * lam + 2.0 * mu) / denom
    nu = lam / (2.0 * denom)
    return (e_mod, nu)


def isotropic_constitutive_matrix(lame_lambda: float, lame_mu: float) -> tuple[Voigt6, ...]:
    """Return the symmetric 6x6 isotropic Hooke matrix `D` in `[xx, yy, zz, yz, xz, xy]` order."""
    lam = float(lame_lambda)
    mu = float(lame_mu)
    c11 = lam + 2.0 * mu
    return (
        (c11, lam, lam, 0.0, 0.0, 0.0),
        (lam, c11, lam, 0.0, 0.0, 0.0),
        (lam, lam, c11, 0.0, 0.0, 0.0),
        (0.0, 0.0, 0.0, mu, 0.0, 0.0),
        (0.0, 0.0, 0.0, 0.0, mu, 0.0),
        (0.0, 0.0, 0.0, 0.0, 0.0, mu),
    )


def voigt_to_tensor3(voigt: Sequence[float]) -> Tensor3:
    """Convert Voigt stress `[sxx, syy, szz, tyz, txz, txy]` to a symmetric 3x3 matrix."""
    sxx, syy, szz, tyz, txz, txy = (float(v) for v in voigt)
    return (
        (sxx, txy, txz),
        (txy, syy, tyz),
        (txz, tyz, szz),
    )


def von_mises_stress(stress_voigt: Sequence[float]) -> float:
    """Compute von Mises equivalent stress from Voigt `[sxx, syy, szz, tyz, txz, txy]`."""
    sxx, syy, szz, tyz, txz, txy = (float(v) for v in stress_voigt)
    d1 = sxx - syy
    d2 = syy - szz
    d3 = szz - sxx
    val = 0.5 * (d1 * d1 + d2 * d2 + d3 * d3) + 3.0 * (tyz * tyz + txz * txz + txy * txy)
    return math.sqrt(max(0.0, val))


def _element_b_from_grads(grads: Sequence[Vec3]) -> list[list[float]]:
    """Build exact 6x12 strain-displacement matrix `B` from 4 nodal shape-function gradients."""
    b_mat = [[0.0] * 12 for _ in range(6)]
    for a in range(4):
        bx, by, bz = grads[a]
        c = 3 * a
        b_mat[0][c] = bx
        b_mat[1][c + 1] = by
        b_mat[2][c + 2] = bz
        b_mat[3][c + 1] = bz
        b_mat[3][c + 2] = by
        b_mat[4][c] = bz
        b_mat[4][c + 2] = bx
        b_mat[5][c] = by
        b_mat[5][c + 1] = bx
    return b_mat


def element_strain_displacement(
    mesh: AdaptiveTetMesh3D, tet_index: int
) -> tuple[float, list[list[float]]]:
    """Return `(volume, B_6x12)` for tetrahedron `tet_index`."""
    tet = mesh.tets[tet_index]
    nodes = mesh.nodes
    vol, grads = _tet_shape_gradients(nodes[tet[0]], nodes[tet[1]], nodes[tet[2]], nodes[tet[3]])
    return (vol, _element_b_from_grads(grads))


def element_stiffness_matrix(
    volume: float,
    b_mat: Sequence[Sequence[float]],
    lame_lambda: float,
    lame_mu: float,
) -> list[list[float]]:
    """Compute exact symmetric 12x12 element stiffness `K_e = V_e B^T D B`."""
    lam = float(lame_lambda)
    mu = float(lame_mu)
    two_mu = 2.0 * mu
    vol = float(volume)

    # Compute D @ B directly using isotropic sparsity.
    db = [[0.0] * 12 for _ in range(6)]
    for j in range(12):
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

    ke = [[0.0] * 12 for _ in range(12)]
    for i in range(12):
        b0 = b_mat[0][i]
        b1 = b_mat[1][i]
        b2 = b_mat[2][i]
        b3 = b_mat[3][i]
        b4 = b_mat[4][i]
        b5 = b_mat[5][i]
        row_i = ke[i]
        for j in range(i, 12):
            val = vol * (
                b0 * db[0][j]
                + b1 * db[1][j]
                + b2 * db[2][j]
                + b3 * db[3][j]
                + b4 * db[4][j]
                + b5 * db[5][j]
            )
            row_i[j] = val
            ke[j][i] = val
    return ke


def _face_area_and_unit_normal(mesh: AdaptiveTetMesh3D, face: Face) -> tuple[float, Vec3]:
    p0, p1, p2 = mesh.nodes[face[0]], mesh.nodes[face[1]], mesh.nodes[face[2]]
    n_vec = _cross(_sub(p1, p0), _sub(p2, p0))
    mag = _norm(n_vec)
    area = 0.5 * mag
    if mag <= 1e-30:
        return (0.0, (0.0, 0.0, 0.0))
    return (area, (n_vec[0] / mag, n_vec[1] / mag, n_vec[2] / mag))


def jacobi_pcg_solve(
    A: SparseCSR,
    b: Sequence[float],
    *,
    tol: float = 1e-12,
    max_iter: int = 20000,
    x0: Sequence[float] | None = None,
) -> SparseSolveResult:
    """Solve SPD `A x = b` via pure-Python Jacobi-preconditioned Conjugate Gradient."""
    n = A.nrows
    if A.nrows != A.ncols or len(b) != n:
        raise ElasticityFEM3DError("jacobi_pcg_solve requires square A and matching rhs length")
    b_list = [float(v) for v in b]
    if x0 is not None:
        if len(x0) != n:
            raise ElasticityFEM3DError(f"x0 length {len(x0)} differs from system size {n}")
        x = [float(v) for v in x0]
    else:
        x = [0.0] * n

    diag = A.diagonal()
    inv_diag = [1.0 / d if abs(d) > 1e-30 else 0.0 for d in diag]
    indptr = A.indptr
    indices = A.indices
    data = A.data

    bnorm = math.sqrt(math.fsum(bi * bi for bi in b_list))
    if bnorm <= 1e-30:
        return SparseSolveResult(
            x=x,
            iterations=0,
            relative_residual=0.0,
            solver="jacobi-pcg",
            residual_history=(0.0,),
            levels=1,
        )

    if x0 is not None:
        ax0 = A.matvec(x)
        r = [b_list[i] - ax0[i] for i in range(n)]
    else:
        r = list(b_list)

    r_norm = math.sqrt(math.fsum(ri * ri for ri in r))
    rel = r_norm / bnorm
    history: list[float] = [rel]
    if rel <= tol:
        return SparseSolveResult(
            x=x,
            iterations=0,
            relative_residual=rel,
            solver="jacobi-pcg",
            residual_history=tuple(history),
            levels=1,
        )

    z = [inv_diag[i] * r[i] for i in range(n)]
    p = list(z)
    rz = math.fsum(r[i] * z[i] for i in range(n))
    ap = [0.0] * n
    target = tol * bnorm
    iters = 0
    restarts = 0

    for it in range(1, max_iter + 1):
        iters = it
        for i in range(n):
            acc = 0.0
            for k in range(indptr[i], indptr[i + 1]):
                acc += data[k] * p[indices[k]]
            ap[i] = acc
        p_ap = math.fsum(p[i] * ap[i] for i in range(n))
        if p_ap <= 0.0:
            raise ElasticityFEM3DError(f"Jacobi-PCG lost positive definiteness at iteration {it}")
        alpha = rz / p_ap
        for i in range(n):
            x[i] += alpha * p[i]
            r[i] -= alpha * ap[i]
        r_norm = math.sqrt(math.fsum(ri * ri for ri in r))
        rel = r_norm / bnorm
        history.append(rel)
        if r_norm <= target:
            # Verify true residual to guard against drift on ill-conditioned elasticity systems.
            r = A.residual(x, b_list)
            true_norm = math.sqrt(math.fsum(ri * ri for ri in r))
            if true_norm <= target or restarts >= 3:
                break
            restarts += 1
            for i in range(n):
                z[i] = inv_diag[i] * r[i]
                p[i] = z[i]
            rz = math.fsum(r[i] * z[i] for i in range(n))
            continue
        for i in range(n):
            z[i] = inv_diag[i] * r[i]
        rz_new = math.fsum(r[i] * z[i] for i in range(n))
        if rz <= 1e-300:
            break
        beta = rz_new / rz
        for i in range(n):
            p[i] = z[i] + beta * p[i]
        rz = rz_new

    true_rel = A.relative_residual(x, b_list)
    return SparseSolveResult(
        x=x,
        iterations=iters,
        relative_residual=true_rel,
        solver="jacobi-pcg",
        residual_history=tuple(history),
        levels=1,
    )


@dataclass
class ElasticityResult3D:
    """Post-processed 3D linear elasticity FEM solution."""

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
    mesh: AdaptiveTetMesh3D
    system_matrix: SparseCSR
    rhs_vector: list[float]
    free_dofs: list[int]
    dirichlet_dofs: dict[int, float]

    def stress_tensors(self) -> list[Tensor3]:
        """Return per-element symmetric 3x3 Cauchy stress tensors."""
        return [voigt_to_tensor3(s) for s in self.stresses]

    def to_vtu(
        self,
        path: str | Path,
        *,
        warp_scale: float = 1.0,
        include_stress: bool = True,
    ) -> Path:
        """Export displaced mesh with `displacement` vector and `von_mises` cell array to `.vtu`."""
        from simulation.api.interop import VTK_TETRA, export_vtu_mesh

        scale = float(warp_scale)
        displaced_nodes = [
            (p[0] + scale * u[0], p[1] + scale * u[1], p[2] + scale * u[2])
            for p, u in zip(self.mesh.nodes, self.displacements)
        ]
        point_data: dict[str, Sequence[Any]] = {
            "displacement": self.displacements,
        }
        cell_data: dict[str, Sequence[Any]] = {
            "von_mises": self.von_mises,
            "strain_energy_density": self.strain_energy_density,
        }
        if include_stress:
            cell_data["cauchy_stress_voigt"] = self.stresses
        return export_vtu_mesh(
            displaced_nodes,
            self.mesh.tets,
            [VTK_TETRA] * len(self.mesh.tets),
            point_data,
            cell_data,
            path,
        )


class ElasticityFEM3D:
    """3D vector P1 tetrahedral linear elasticity FEM solver on `AdaptiveTetMesh3D`."""

    def __init__(
        self,
        mesh: AdaptiveTetMesh3D,
        *,
        young_modulus: float = 2.1e11,
        poisson_ratio: float = 0.3,
        lame_lambda: float | None = None,
        lame_mu: float | None = None,
    ) -> None:
        if not mesh.tets:
            raise ElasticityFEM3DError("ElasticityFEM3D requires a non-empty tetrahedral mesh")
        self.mesh = mesh
        if lame_lambda is not None or lame_mu is not None:
            if lame_lambda is None or lame_mu is None:
                raise ElasticityFEM3DError("provide both lame_lambda and lame_mu together")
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
        self.shear_modulus = self.lame_mu
        self.bulk_modulus = self.lame_lambda + (2.0 / 3.0) * self.lame_mu
        self.n_nodes = len(mesh.nodes)
        self.n_dofs = 3 * self.n_nodes
        self._dirichlet: dict[int, float] = {}
        self._load: list[float] = [0.0] * self.n_dofs
        self._global_k: SparseCSR | None = None
        self._tet_cache: list[tuple[float, list[list[float]]]] | None = None

    def constitutive_matrix(self) -> tuple[Voigt6, ...]:
        """Return the 6x6 isotropic Hooke matrix `D`."""
        return isotropic_constitutive_matrix(self.lame_lambda, self.lame_mu)

    def _ensure_tet_cache(self) -> list[tuple[float, list[list[float]]]]:
        if self._tet_cache is None:
            nodes = self.mesh.nodes
            cache: list[tuple[float, list[list[float]]]] = []
            for tet in self.mesh.tets:
                vol, grads = _tet_shape_gradients(
                    nodes[tet[0]], nodes[tet[1]], nodes[tet[2]], nodes[tet[3]]
                )
                cache.append((vol, _element_b_from_grads(grads)))
            self._tet_cache = cache
        return self._tet_cache

    def assemble_stiffness(self) -> SparseCSR:
        """Assemble the global symmetric `3N x 3N` stiffness matrix into `SparseCSR`."""
        if self._global_k is not None:
            return self._global_k
        tet_cache = self._ensure_tet_cache()
        lam = self.lame_lambda
        mu = self.lame_mu
        rows: list[int] = []
        cols: list[int] = []
        vals: list[float] = []

        for tet, (vol, b_mat) in zip(self.mesh.tets, tet_cache):
            ke = element_stiffness_matrix(vol, b_mat, lam, mu)
            gdofs = (
                3 * tet[0],
                3 * tet[0] + 1,
                3 * tet[0] + 2,
                3 * tet[1],
                3 * tet[1] + 1,
                3 * tet[1] + 2,
                3 * tet[2],
                3 * tet[2] + 1,
                3 * tet[2] + 2,
                3 * tet[3],
                3 * tet[3] + 1,
                3 * tet[3] + 2,
            )
            for a in range(12):
                ga = gdofs[a]
                ke_row = ke[a]
                for b in range(12):
                    v = ke_row[b]
                    if v != 0.0:
                        rows.append(ga)
                        cols.append(gdofs[b])
                        vals.append(v)

        self._global_k = SparseCSR.from_coo(self.n_dofs, self.n_dofs, rows, cols, vals)
        return self._global_k

    def clear_boundary_conditions(self) -> None:
        """Reset all Dirichlet displacements and nodal/traction/body loads."""
        self._dirichlet.clear()
        self._load = [0.0] * self.n_dofs

    def add_dirichlet_dof(self, dof: int, value: float = 0.0) -> None:
        """Prescribe displacement `value` on global DOF index `dof`."""
        idx = int(dof)
        if idx < 0 or idx >= self.n_dofs:
            raise ElasticityFEM3DError(f"DOF index {idx} out of bounds for n_dofs={self.n_dofs}")
        self._dirichlet[idx] = float(value)

    def add_dirichlet_node(
        self,
        node: int,
        displacement: Vec3 = (0.0, 0.0, 0.0),
        *,
        components: Sequence[int] = (0, 1, 2),
    ) -> None:
        """Prescribe displacement components `(0=x, 1=y, 2=z)` on `node`."""
        nid = int(node)
        if nid < 0 or nid >= self.n_nodes:
            raise ElasticityFEM3DError(f"node index {nid} out of bounds for n_nodes={self.n_nodes}")
        for comp in components:
            c = int(comp)
            if c not in (0, 1, 2):
                raise ElasticityFEM3DError(
                    f"invalid displacement component {c}; expected 0, 1, or 2"
                )
            self._dirichlet[3 * nid + c] = float(displacement[c])

    def add_dirichlet_where(
        self,
        predicate: Callable[[float, float, float], bool],
        displacement: Vec3 | Callable[[float, float, float], Vec3] = (0.0, 0.0, 0.0),
        *,
        components: Sequence[int] = (0, 1, 2),
        boundary_only: bool = False,
    ) -> int:
        """Prescribe displacement on all nodes satisfying `predicate(x, y, z)`; return node count."""
        comp_tuple = tuple(int(c) for c in components)
        for c in comp_tuple:
            if c not in (0, 1, 2):
                raise ElasticityFEM3DError(
                    f"invalid displacement component {c}; expected 0, 1, or 2"
                )
        node_ids = sorted(self.mesh.boundary_nodes()) if boundary_only else range(self.n_nodes)
        is_call = callable(displacement)
        count = 0
        for nid in node_ids:
            pt = self.mesh.nodes[nid]
            if predicate(pt[0], pt[1], pt[2]):
                disp = displacement(pt[0], pt[1], pt[2]) if is_call else displacement
                for c in comp_tuple:
                    self._dirichlet[3 * nid + c] = float(disp[c])
                count += 1
        return count

    def add_nodal_force(self, node: int, force: Vec3) -> None:
        """Add concentrated nodal force `(fx, fy, fz)` at vertex `node`."""
        nid = int(node)
        if nid < 0 or nid >= self.n_nodes:
            raise ElasticityFEM3DError(f"node index {nid} out of bounds for n_nodes={self.n_nodes}")
        base = 3 * nid
        self._load[base] += float(force[0])
        self._load[base + 1] += float(force[1])
        self._load[base + 2] += float(force[2])

    def add_traction_face(
        self,
        face: Face,
        traction: Vec3 | Callable[[float, float, float], Vec3],
    ) -> None:
        """Integrate Neumann surface traction over triangular face `(a, b, c)` into load vector."""
        a, b, c = int(face[0]), int(face[1]), int(face[2])
        area, _ = _face_area_and_unit_normal(self.mesh, (a, b, c))
        if area <= 0.0:
            return
        if callable(traction):
            pa, pb, pc = self.mesh.nodes[a], self.mesh.nodes[b], self.mesh.nodes[c]
            w = area / 3.0
            for l0, l1, l2 in _TRI_GAUSS_3:
                gx = l0 * pa[0] + l1 * pb[0] + l2 * pc[0]
                gy = l0 * pa[1] + l1 * pb[1] + l2 * pc[1]
                gz = l0 * pa[2] + l1 * pb[2] + l2 * pc[2]
                tx, ty, tz = (float(v) for v in traction(gx, gy, gz))
                for nid, lam_n in ((a, l0), (b, l1), (c, l2)):
                    base = 3 * nid
                    wl = w * lam_n
                    self._load[base] += wl * tx
                    self._load[base + 1] += wl * ty
                    self._load[base + 2] += wl * tz
        else:
            tx, ty, tz = (float(v) for v in traction)
            w = area / 3.0
            fx, fy, fz = w * tx, w * ty, w * tz
            for nid in (a, b, c):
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
        """Apply Neumann surface traction to matching boundary faces; return loaded face count."""
        nodes = self.mesh.nodes
        count = 0
        for face in self.mesh.boundary_faces():
            p0, p1, p2 = nodes[face[0]], nodes[face[1]], nodes[face[2]]
            cx = (p0[0] + p1[0] + p2[0]) / 3.0
            cy = (p0[1] + p1[1] + p2[1]) / 3.0
            cz = (p0[2] + p1[2] + p2[2]) / 3.0
            if not predicate(cx, cy, cz):
                continue
            if normal_filter is not None:
                _, normal = _face_area_and_unit_normal(self.mesh, face)
                if not normal_filter(normal[0], normal[1], normal[2]):
                    continue
            self.add_traction_face(face, traction)
            count += 1
        return count

    def add_body_force(self, force: Vec3 | Callable[[float, float, float], Vec3]) -> None:
        """Add consistent body-force load `int N_a b dV` over all tetrahedra."""
        nodes = self.mesh.nodes
        tet_cache = self._ensure_tet_cache()
        is_call = callable(force)
        const_f = (
            (0.0, 0.0, 0.0) if is_call else (float(force[0]), float(force[1]), float(force[2]))
        )
        for tet, (vol, _) in zip(self.mesh.tets, tet_cache):
            w = 0.25 * vol
            if is_call:
                p0, p1, p2, p3 = (nodes[i] for i in tet)
                for b0, b1, b2, b3 in _TET_GAUSS_4:
                    gx = b0 * p0[0] + b1 * p1[0] + b2 * p2[0] + b3 * p3[0]
                    gy = b0 * p0[1] + b1 * p1[1] + b2 * p2[1] + b3 * p3[1]
                    gz = b0 * p0[2] + b1 * p1[2] + b2 * p2[2] + b3 * p3[2]
                    fx, fy, fz = (float(v) for v in force(gx, gy, gz))
                    for nid, b_val in ((tet[0], b0), (tet[1], b1), (tet[2], b2), (tet[3], b3)):
                        base = 3 * nid
                        wb = w * b_val
                        self._load[base] += wb * fx
                        self._load[base + 1] += wb * fy
                        self._load[base + 2] += wb * fz
            else:
                fx, fy, fz = w * const_f[0], w * const_f[1], w * const_f[2]
                for nid in tet:
                    base = 3 * nid
                    self._load[base] += fx
                    self._load[base + 1] += fy
                    self._load[base + 2] += fz

    def reduced_system(self) -> tuple[SparseCSR, list[float], list[int]]:
        """Eliminate Dirichlet DOFs symmetrically, returning `(K_ff, f_ff, free_dofs)`."""
        k_full = self.assemble_stiffness()
        fixed = self._dirichlet
        free_dofs = [i for i in range(self.n_dofs) if i not in fixed]
        n_free = len(free_dofs)
        if n_free == 0:
            raise ElasticityFEM3DError("all DOFs are constrained; no free DOFs remain to solve")

        dof_to_free = [-1] * self.n_dofs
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
            rhs_val = self._load[old_i]
            for k in range(indptr_full[old_i], indptr_full[old_i + 1]):
                col = indices_full[k]
                val = data_full[k]
                new_j = dof_to_free[col]
                if new_j >= 0:
                    indices.append(new_j)
                    data.append(val)
                else:
                    rhs_val -= val * fixed[col]
            f_ff[new_i] = rhs_val
            indptr[new_i + 1] = len(indices)

        k_ff = SparseCSR(n_free, n_free, indptr, indices, data)
        return (k_ff, f_ff, free_dofs)

    def _postprocess(
        self,
        u_flat: list[float],
        solve_result: SparseSolveResult,
        k_ff: SparseCSR,
        f_ff: list[float],
        free_dofs: list[int],
    ) -> ElasticityResult3D:
        lam = self.lame_lambda
        mu = self.lame_mu
        two_mu = 2.0 * mu

        displacements: list[Vec3] = []
        max_disp = 0.0
        for i in range(self.n_nodes):
            base = 3 * i
            ux, uy, uz = u_flat[base], u_flat[base + 1], u_flat[base + 2]
            displacements.append((ux, uy, uz))
            mag = math.sqrt(ux * ux + uy * uy + uz * uz)
            if mag > max_disp:
                max_disp = mag

        strains: list[Voigt6] = []
        stresses: list[Voigt6] = []
        vm_list: list[float] = []
        sed_list: list[float] = []
        total_energy = 0.0
        max_vm = 0.0

        tet_cache = self._ensure_tet_cache()
        for tet, (vol, b_mat) in zip(self.mesh.tets, tet_cache):
            ue = (
                u_flat[3 * tet[0]],
                u_flat[3 * tet[0] + 1],
                u_flat[3 * tet[0] + 2],
                u_flat[3 * tet[1]],
                u_flat[3 * tet[1] + 1],
                u_flat[3 * tet[1] + 2],
                u_flat[3 * tet[2]],
                u_flat[3 * tet[2] + 1],
                u_flat[3 * tet[2] + 2],
                u_flat[3 * tet[3]],
                u_flat[3 * tet[3] + 1],
                u_flat[3 * tet[3] + 2],
            )
            e0 = sum(b_mat[0][j] * ue[j] for j in range(12))
            e1 = sum(b_mat[1][j] * ue[j] for j in range(12))
            e2 = sum(b_mat[2][j] * ue[j] for j in range(12))
            e3 = sum(b_mat[3][j] * ue[j] for j in range(12))
            e4 = sum(b_mat[4][j] * ue[j] for j in range(12))
            e5 = sum(b_mat[5][j] * ue[j] for j in range(12))

            tr = e0 + e1 + e2
            s0 = lam * tr + two_mu * e0
            s1 = lam * tr + two_mu * e1
            s2 = lam * tr + two_mu * e2
            s3 = mu * e3
            s4 = mu * e4
            s5 = mu * e5

            strains.append((e0, e1, e2, e3, e4, e5))
            sig = (s0, s1, s2, s3, s4, s5)
            stresses.append(sig)
            vm = von_mises_stress(sig)
            vm_list.append(vm)
            if vm > max_vm:
                max_vm = vm
            sed = 0.5 * (s0 * e0 + s1 * e1 + s2 * e2 + s3 * e3 + s4 * e4 + s5 * e5)
            sed_list.append(sed)
            total_energy += vol * sed

        return ElasticityResult3D(
            displacements=displacements,
            u_flat=u_flat,
            strains=strains,
            stresses=stresses,
            von_mises=vm_list,
            strain_energy_density=sed_list,
            strain_energy=total_energy,
            max_displacement=max_disp,
            max_von_mises=max_vm,
            solve_result=solve_result,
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
        max_iter: int = 20000,
        amg_kwargs: Mapping[str, Any] | None = None,
    ) -> ElasticityResult3D:
        """Assemble and solve the linear elasticity system, returning post-processed fields."""
        if method not in ("auto", "pcg", "amg", "cholesky"):
            raise ElasticityFEM3DError(
                f"unsupported solver method {method!r}; expected 'auto', 'pcg', 'amg', or 'cholesky'"
            )
        k_ff, f_ff, free_dofs = self.reduced_system()
        chosen = method
        if chosen == "auto":
            chosen = "cholesky" if k_ff.nrows <= 300 else "pcg"

        if chosen == "pcg":
            solve_res = jacobi_pcg_solve(k_ff, f_ff, tol=tol, max_iter=max_iter)
        elif chosen == "cholesky":
            solve_res = sparse_cholesky_solve(k_ff, f_ff, reorder=True)
        else:
            amg = RugeStubenAMG(k_ff, **(dict(amg_kwargs) if amg_kwargs else {}))
            solve_res = amg.pcg_solve(f_ff, tol=tol, max_iter=max_iter)

        u_flat = [0.0] * self.n_dofs
        for dof, val in self._dirichlet.items():
            u_flat[dof] = val
        for dof, val in zip(free_dofs, solve_res.x):
            u_flat[dof] = val

        return self._postprocess(u_flat, solve_res, k_ff, f_ff, free_dofs)

    def to_vtu(
        self,
        result: ElasticityResult3D,
        path: str | Path,
        *,
        warp_scale: float = 1.0,
        include_stress: bool = True,
    ) -> Path:
        """Export a solved `ElasticityResult3D` to ParaView XML `.vtu` format."""
        return result.to_vtu(path, warp_scale=warp_scale, include_stress=include_stress)


# =============================================================================
# Standalone ISO C99 + OpenMP sparse CSR Jacobi-PCG emitter and runtime driver
# =============================================================================


def _format_c_int_array(values: Sequence[int], per_line: int = 16) -> str:
    if not values:
        return "0"
    lines: list[str] = []
    for i in range(0, len(values), per_line):
        chunk = values[i : i + per_line]
        lines.append("    " + ", ".join(str(int(v)) for v in chunk))
    return ",\n".join(lines)


def _format_c_double_array(values: Sequence[float], per_line: int = 6) -> str:
    if not values:
        return "0.0"
    lines: list[str] = []
    for i in range(0, len(values), per_line):
        chunk = values[i : i + per_line]
        lines.append("    " + ", ".join(f"{float(v):.17g}" for v in chunk))
    return ",\n".join(lines)


def detect_openmp_flags(compiler: str = "clang") -> tuple[list[str], list[str], bool]:
    """Detect OpenMP compile and link flags, checking Homebrew `libomp` on macOS."""
    compiler_name = Path(compiler).name.lower()
    if "clang" in compiler_name:
        for prefix in _HOMEBREW_LIBOMP_PREFIXES:
            inc_dir = Path(prefix) / "include"
            lib_dir = Path(prefix) / "lib"
            if (inc_dir / "omp.h").is_file() and (
                (lib_dir / "libomp.dylib").is_file() or (lib_dir / "libomp.a").is_file()
            ):
                return (
                    ["-Xpreprocessor", "-fopenmp", f"-I{inc_dir}"],
                    [f"-L{lib_dir}", "-lomp", f"-Wl,-rpath,{lib_dir}"],
                    True,
                )
    return (["-fopenmp"], ["-fopenmp"], False)


def emit_elasticity_fem3d_c99(
    A: SparseCSR,
    b: Sequence[float],
    *,
    tol: float = 1e-13,
    max_iter: int = 20000,
    bench_repeats: int = 1,
) -> str:
    """Emit a standalone ISO C99 + OpenMP sparse CSR Jacobi-PCG solver program."""
    n = A.nrows
    if A.nrows != A.ncols or len(b) != n:
        raise ElasticityFEM3DError("emit_elasticity_fem3d_c99 requires square A and matching rhs")
    repeats = max(1, int(bench_repeats))
    nnz = A.nnz
    indptr_str = _format_c_int_array(A.indptr)
    indices_str = _format_c_int_array(A.indices)
    data_str = _format_c_double_array(A.data)
    rhs_str = _format_c_double_array(b)

    return f"""#define _POSIX_C_SOURCE 200809L
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#ifdef _OPENMP
#include <omp.h>
#define ELAST_OMP(x) _Pragma(#x)
#else
#define ELAST_OMP(x)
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

static double compute_rel_residual(const double *x, double bnorm) {{
    double r2 = 0.0;
    int i;
    ELAST_OMP(omp parallel for schedule(static) reduction(+:r2))
    for (i = 0; i < N_DOF; ++i) {{
        int k;
        double acc = 0.0;
        int start = CSR_INDPTR[i];
        int end = CSR_INDPTR[i + 1];
        for (k = start; k < end; ++k) {{
            acc += CSR_DATA[k] * x[CSR_INDICES[k]];
        }}
        double ri = RHS_B[i] - acc;
        r2 += ri * ri;
    }}
    return sqrt(r2) / (bnorm > 1.0e-30 ? bnorm : 1.0e-30);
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
    double target = TOL * bnorm;
    double rz = 0.0;

    if (bnorm <= 1.0e-30) {{
        ELAST_OMP(omp parallel for schedule(static))
        for (i = 0; i < N_DOF; ++i) {{
            x[i] = 0.0;
        }}
        *out_rel = 0.0;
        return 0;
    }}

    ELAST_OMP(omp parallel for schedule(static) reduction(+:rz))
    for (i = 0; i < N_DOF; ++i) {{
        double ri = RHS_B[i];
        double zi = inv_diag[i] * ri;
        x[i] = 0.0;
        r[i] = ri;
        z[i] = zi;
        p[i] = zi;
        rz += ri * zi;
    }}

    for (iters = 1; iters <= MAX_ITER; ++iters) {{
        double p_ap = 0.0;
        double r2 = 0.0;
        double rz_new = 0.0;
        double alpha;
        double beta;

        ELAST_OMP(omp parallel for schedule(static) reduction(+:p_ap))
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

        ELAST_OMP(omp parallel for schedule(static) reduction(+:r2))
        for (i = 0; i < N_DOF; ++i) {{
            double ri = r[i] - alpha * ap[i];
            x[i] += alpha * p[i];
            r[i] = ri;
            r2 += ri * ri;
        }}

        if (sqrt(r2) <= target) {{
            break;
        }}

        ELAST_OMP(omp parallel for schedule(static) reduction(+:rz_new))
        for (i = 0; i < N_DOF; ++i) {{
            double zi = inv_diag[i] * r[i];
            z[i] = zi;
            rz_new += r[i] * zi;
        }}

        if (fabs(rz) <= 1.0e-300) {{
            break;
        }}
        beta = rz_new / rz;

        ELAST_OMP(omp parallel for schedule(static))
        for (i = 0; i < N_DOF; ++i) {{
            p[i] = z[i] + beta * p[i];
        }}
        rz = rz_new;
    }}

    *out_rel = compute_rel_residual(x, bnorm);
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

    ELAST_OMP(omp parallel for schedule(static) reduction(+:bnorm2))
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


def compile_and_run_elasticity_c99(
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
) -> dict[str, Any]:
    """Emit, compile (`-O3 -std=c99 -Wall -Wextra`), and run C99/OpenMP CSR Jacobi-PCG."""
    compiler_path = shutil.which(compiler)
    if compiler_path is None:
        raise ElasticityFEM3DError(f"C compiler {compiler!r} not found on PATH")

    c_source = emit_elasticity_fem3d_c99(
        A, b, tol=tol, max_iter=max_iter, bench_repeats=bench_repeats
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
            raise ElasticityFEM3DError("OpenMP runtime (libomp) not found")

    with tempfile.TemporaryDirectory(prefix="elasticity_fem3d_c99_") as tmp:
        tmp_dir = Path(tmp)
        c_path = tmp_dir / "elasticity_pcg.c"
        exe_path = tmp_dir / "elasticity_pcg"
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
            raise ElasticityFEM3DError(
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
            raise ElasticityFEM3DError(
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
                raise ElasticityFEM3DError(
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
    "ElasticityFEM3D",
    "ElasticityFEM3DError",
    "ElasticityResult3D",
    "TIER",
    "Tensor3",
    "Voigt6",
    "compile_and_run_elasticity_c99",
    "detect_openmp_flags",
    "element_stiffness_matrix",
    "element_strain_displacement",
    "emit_elasticity_fem3d_c99",
    "isotropic_constitutive_matrix",
    "jacobi_pcg_solve",
    "lame_from_young_poisson",
    "voigt_to_tensor3",
    "von_mises_stress",
    "young_poisson_from_lame",
]
