"""Pure-Python unstructured body-fitted 3D finite-volume CFD suite.

Standard library and `simulation/` only (`A0.49`, single-threaded, zero third-party numeric
packages, zero stored C source or `ctypes`).

Provides:
  - `UnstructuredMesh3D`: face-based 3D finite-volume topology and geometry built from
    `AdaptiveTetMesh3D` with exact volumes, centroids, strictly oriented face area vectors `S_f`,
    plane-intersection interpolation weights `f_x`, skewness vectors, and over-relaxed
    orthogonal/non-orthogonal decomposition `S_f = E_f + T_f`.
  - `green_gauss_gradient` and `least_squares_gradient`: unstructured cell-centered gradient
    reconstruction with skewness correction and Dirichlet boundary support.
  - `UnstructuredDiffusionFVM3D`: non-orthogonal corrected diffusion solver assembled into
    `SparseCSR` with iterative deferred correction for `T_f . grad(phi)_f`.
  - `UnstructuredIncompressibleFVM3D`: collocated cell-centered SIMPLE solver with Rhie-Chow
    face velocity interpolation and `SparseCSR` pressure-correction Poisson solve.
  - `UnstructuredCompressibleFVM3D`: 3D unstructured explicit HLLC finite-volume Riemann solver
    with ideal gas EOS, local `(n, t1, t2)` face frames, and `exact_sod_solution`.
  - Exporters: ParaView XML `.vtu` (`VTK_TETRA = 10`) and OpenFOAM ASCII `polyMesh` + case.
  - Standalone ISO C99 + OpenMP face-loop emitter (`emit_unstructured_fvm3d_c99`) and runtime
    compiler/runner (`compile_and_run_unstructured_fvm3d_c99`) using `_Pragma` guards.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from typing import Any, Callable, Mapping, Sequence

from simulation.api.interop import VTK_TETRA, _foam_header, export_vtu_mesh
from simulation.solvers.elasticity_fem3d import detect_openmp_flags, jacobi_pcg_solve
from simulation.solvers.sparse_solvers import SparseCSR
from simulation.solvers.tet_mesh3d import (
    AdaptiveTetMesh3D,
    Face,
    Tet,
    Vec3,
    _TET_FACES_LOCAL,
    _cross,
    _dot,
    _norm,
    _sub,
    tet_volume,
)

TIER = (10, "")

State5 = tuple[float, float, float, float, float]


class UnstructuredFVM3DError(ValueError):
    """Raised when unstructured 3D FVM inputs, meshes, or solves are invalid."""


def _add(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _scale(a: Vec3, s: float) -> Vec3:
    return (a[0] * s, a[1] * s, a[2] * s)


def _tangent_basis(normal: Vec3) -> tuple[Vec3, Vec3]:
    """Return orthonormal `(t1, t2)` forming a right-handed frame with unit `normal`."""
    nx, ny, nz = normal
    ref: Vec3 = (0.0, 0.0, 1.0) if abs(nz) < 0.9 else (1.0, 0.0, 0.0)
    t1_raw = _cross(ref, normal)
    mag = _norm(t1_raw)
    if mag <= 1e-30:
        ref = (0.0, 1.0, 0.0)
        t1_raw = _cross(ref, normal)
        mag = _norm(t1_raw)
    t1 = _scale(t1_raw, 1.0 / mag)
    t2 = _cross(normal, t1)
    mag2 = _norm(t2)
    t2 = _scale(t2, 1.0 / max(mag2, 1e-30))
    return (t1, t2)


def _vec_norm2(a: Sequence[float]) -> float:
    return math.sqrt(math.fsum(x * x for x in a))


def _solve_3x3(mat: list[list[float]], rhs: list[float]) -> Vec3 | None:
    """Solve a 3x3 linear system using partial-pivot Gaussian elimination."""
    a = [row[:] for row in mat]
    b = rhs[:]
    for k in range(3):
        piv = k
        best = abs(a[k][k])
        for r in range(k + 1, 3):
            v = abs(a[r][k])
            if v > best:
                best = v
                piv = r
        if best <= 1e-30:
            return None
        if piv != k:
            a[k], a[piv] = a[piv], a[k]
            b[k], b[piv] = b[piv], b[k]
        dk = a[k][k]
        for r in range(k + 1, 3):
            fac = a[r][k] / dk
            for c in range(k + 1, 3):
                a[r][c] -= fac * a[k][c]
            b[r] -= fac * b[k]
    x2 = b[2] / a[2][2]
    x1 = (b[1] - a[1][2] * x2) / a[1][1]
    x0 = (b[0] - a[0][1] * x1 - a[0][2] * x2) / a[0][0]
    return (x0, x1, x2)


def _bicgstab_solve(
    A: SparseCSR,
    b: list[float],
    *,
    tol: float = 1e-12,
    max_iter: int = 500,
    x0: list[float] | None = None,
) -> tuple[list[float], float, int]:
    """Solve general sparse `A x = b` via Jacobi-preconditioned BiCGSTAB."""
    n = A.nrows
    x = [0.0] * n if x0 is None else list(x0)
    diag = A.diagonal()
    inv_d = [1.0 / d if abs(d) > 1e-30 else 0.0 for d in diag]
    bnorm = _vec_norm2(b)
    if bnorm <= 1e-30:
        return ([0.0] * n, 0.0, 0)

    r = A.residual(x, b)
    rel = _vec_norm2(r) / bnorm
    if rel <= tol:
        return (x, rel, 0)

    r_hat = list(r)
    rho_prev = 1.0
    alpha = 1.0
    omega = 1.0
    v = [0.0] * n
    p = [0.0] * n
    target = tol * bnorm
    iters = 0

    for it in range(1, max_iter + 1):
        iters = it
        rho = math.fsum(rh * ri for rh, ri in zip(r_hat, r))
        if abs(rho) <= 1e-300:
            break
        if it == 1:
            p = list(r)
        else:
            beta = (rho / rho_prev) * (alpha / omega)
            for i in range(n):
                p[i] = r[i] + beta * (p[i] - omega * v[i])
        y = [inv_d[i] * p[i] for i in range(n)]
        v = A.matvec(y)
        r_hat_v = math.fsum(rh * vi for rh, vi in zip(r_hat, v))
        if abs(r_hat_v) <= 1e-300:
            break
        alpha = rho / r_hat_v
        s = [r[i] - alpha * v[i] for i in range(n)]
        s_norm = _vec_norm2(s)
        if s_norm <= target:
            for i in range(n):
                x[i] += alpha * y[i]
            rel = A.relative_residual(x, b)
            return (x, rel, iters)
        z = [inv_d[i] * s[i] for i in range(n)]
        t = A.matvec(z)
        tt = math.fsum(ti * ti for ti in t)
        if tt <= 1e-300:
            for i in range(n):
                x[i] += alpha * y[i]
            break
        ts = math.fsum(ti * si for ti, si in zip(t, s))
        omega = ts / tt
        for i in range(n):
            x[i] += alpha * y[i] + omega * z[i]
            r[i] = s[i] - omega * t[i]
        r_norm = _vec_norm2(r)
        rel = r_norm / bnorm
        if r_norm <= target:
            break
        if abs(omega) <= 1e-300:
            break
        rho_prev = rho

    return (x, A.relative_residual(x, b), iters)


@dataclass(frozen=True)
class BoundaryPatch:
    """Contiguous range of boundary faces belonging to one named patch."""

    name: str
    patch_type: str
    start_face: int
    n_faces: int


class UnstructuredMesh3D:
    """Face-based 3D unstructured finite-volume mesh extracted from `AdaptiveTetMesh3D`."""

    def __init__(
        self,
        nodes: Sequence[Vec3],
        tets: Sequence[Tet],
        faces: Sequence[Face],
        owners: Sequence[int],
        neighbours: Sequence[int],
        patches: Mapping[str, BoundaryPatch],
    ) -> None:
        self.nodes: list[Vec3] = [(float(p[0]), float(p[1]), float(p[2])) for p in nodes]
        self.tets: list[Tet] = [(int(t[0]), int(t[1]), int(t[2]), int(t[3])) for t in tets]
        self.faces: list[Face] = [(int(f[0]), int(f[1]), int(f[2])) for f in faces]
        self.owners: list[int] = [int(o) for o in owners]
        self.neighbours: list[int] = [int(nb) for nb in neighbours]
        self.patches: dict[str, BoundaryPatch] = dict(patches)

        self.n_cells: int = len(self.tets)
        self.n_faces: int = len(self.faces)
        self.n_internal_faces: int = len(self.neighbours)
        self.n_boundary_faces: int = self.n_faces - self.n_internal_faces

        self.face_patch: list[str | None] = [None] * self.n_faces
        for pname, patch in self.patches.items():
            for fid in range(patch.start_face, patch.start_face + patch.n_faces):
                self.face_patch[fid] = pname

        # Cell volumes and centroids.
        self.cell_volumes: list[float] = []
        self.cell_centroids: list[Vec3] = []
        for tet in self.tets:
            a, b, c, d = (self.nodes[idx] for idx in tet)
            vol = tet_volume(a, b, c, d)
            if vol <= 0.0:
                raise UnstructuredFVM3DError(f"tetrahedron {tet} has non-positive volume {vol}")
            self.cell_volumes.append(vol)
            self.cell_centroids.append(
                (
                    0.25 * (a[0] + b[0] + c[0] + d[0]),
                    0.25 * (a[1] + b[1] + c[1] + d[1]),
                    0.25 * (a[2] + b[2] + c[2] + d[2]),
                )
            )

        # Cell-to-face adjacency storing (face_id, sign) where sign=+1 owner, -1 neighbour.
        self.cell_faces: list[list[tuple[int, float]]] = [[] for _ in range(self.n_cells)]

        # Face geometry and over-relaxed non-orthogonal decomposition S_f = E_f + T_f.
        self.face_centers: list[Vec3] = []
        self.face_area_vectors: list[Vec3] = []
        self.face_areas: list[float] = []
        self.face_normals: list[Vec3] = []
        self.face_tangents: list[tuple[Vec3, Vec3]] = []
        self.d_pn: list[Vec3] = []
        self.d_pn_mag: list[float] = []
        self.e_unit: list[Vec3] = []
        self.e_vec: list[Vec3] = []
        self.e_mag: list[float] = []
        self.t_vec: list[Vec3] = []
        self.fx: list[float] = []
        self.skew_vec: list[Vec3] = []
        self.non_orth_angles_deg: list[float] = []

        for fid in range(self.n_faces):
            i0, i1, i2 = self.faces[fid]
            p0, p1, p2 = self.nodes[i0], self.nodes[i1], self.nodes[i2]
            xc = (
                (p0[0] + p1[0] + p2[0]) / 3.0,
                (p0[1] + p1[1] + p2[1]) / 3.0,
                (p0[2] + p1[2] + p2[2]) / 3.0,
            )
            sf = _scale(_cross(_sub(p1, p0), _sub(p2, p0)), 0.5)
            own = self.owners[fid]
            cp = self.cell_centroids[own]

            # Ensure outward orientation from owner.
            if _dot(sf, _sub(xc, cp)) < 0.0:
                self.faces[fid] = (i0, i2, i1)
                sf = _scale(sf, -1.0)

            area = _norm(sf)
            if area <= 1e-30:
                raise UnstructuredFVM3DError(f"face {fid} has zero area")
            nf = _scale(sf, 1.0 / area)
            t1, t2 = _tangent_basis(nf)

            self.cell_faces[own].append((fid, 1.0))
            if fid < self.n_internal_faces:
                nbr = self.neighbours[fid]
                cn = self.cell_centroids[nbr]
                self.cell_faces[nbr].append((fid, -1.0))
                dpn = _sub(cn, cp)
                dp_plane = _dot(_sub(xc, cp), nf)
                dn_plane = _dot(_sub(cn, xc), nf)
                denom_plane = dp_plane + dn_plane
                if denom_plane > 1e-30 and dp_plane > 0.0 and dn_plane > 0.0:
                    w_fx = dn_plane / denom_plane
                else:
                    dp = _norm(_sub(xc, cp))
                    dn = _norm(_sub(cn, xc))
                    w_fx = dn / max(dp + dn, 1e-30)
                xf_prime = _add(_scale(cp, w_fx), _scale(cn, 1.0 - w_fx))
                k_skew = _sub(xc, xf_prime)
            else:
                dpn = _sub(xc, cp)
                w_fx = 0.0
                k_skew = (0.0, 0.0, 0.0)

            d_mag = _norm(dpn)
            if d_mag <= 1e-30:
                raise UnstructuredFVM3DError(f"face {fid} has degenerate centroid distance")
            e_u = _scale(dpn, 1.0 / d_mag)
            sf_dot_e = _dot(sf, e_u)
            if sf_dot_e <= 1e-30 * area:
                # Guard against extreme negative/tangential projection on twisted cells.
                sf_dot_e = max(sf_dot_e, 1e-6 * area)
            e_m = (area * area) / sf_dot_e
            ef = _scale(e_u, e_m)
            tf = _sub(sf, ef)
            cos_theta = max(-1.0, min(1.0, _dot(nf, e_u)))
            angle_deg = math.degrees(math.acos(cos_theta))

            self.face_centers.append(xc)
            self.face_area_vectors.append(sf)
            self.face_areas.append(area)
            self.face_normals.append(nf)
            self.face_tangents.append((t1, t2))
            self.d_pn.append(dpn)
            self.d_pn_mag.append(d_mag)
            self.e_unit.append(e_u)
            self.e_vec.append(ef)
            self.e_mag.append(e_m)
            self.t_vec.append(tf)
            self.fx.append(w_fx)
            self.skew_vec.append(k_skew)
            self.non_orth_angles_deg.append(angle_deg)

        # Precompute least-squares gradient inverse 3x3 normal matrices per cell.
        self._lsq_inv: list[list[list[float]] | None] = [None] * self.n_cells
        self._build_lsq_matrices()

    def _build_lsq_matrices(self) -> None:
        for cid in range(self.n_cells):
            m = [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]
            for fid, sgn in self.cell_faces[cid]:
                dpn = self.d_pn[fid]
                dx = sgn * dpn[0]
                dy = sgn * dpn[1]
                dz = sgn * dpn[2]
                d2 = dx * dx + dy * dy + dz * dz
                if d2 <= 1e-30:
                    continue
                w = 1.0 / d2
                m[0][0] += w * dx * dx
                m[0][1] += w * dx * dy
                m[0][2] += w * dx * dz
                m[1][1] += w * dy * dy
                m[1][2] += w * dy * dz
                m[2][2] += w * dz * dz
            m[1][0] = m[0][1]
            m[2][0] = m[0][2]
            m[2][1] = m[1][2]
            cols = []
            ok = True
            for basis in ([1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]):
                sol = _solve_3x3(m, basis)
                if sol is None:
                    ok = False
                    break
                cols.append(sol)
            if ok:
                self._lsq_inv[cid] = [
                    [cols[0][0], cols[1][0], cols[2][0]],
                    [cols[0][1], cols[1][1], cols[2][1]],
                    [cols[0][2], cols[1][2], cols[2][2]],
                ]

    @classmethod
    def from_tet_mesh(
        cls,
        tet_mesh: AdaptiveTetMesh3D,
        boundary_classifier: Callable[[Vec3, Vec3], str] | None = None,
        patch_types: Mapping[str, str] | None = None,
    ) -> UnstructuredMesh3D:
        """Build an `UnstructuredMesh3D` from an `AdaptiveTetMesh3D` with strict face ordering."""
        nodes = tet_mesh.nodes
        tets = tet_mesh.tets
        face_map: dict[Face, list[tuple[int, Face]]] = defaultdict(list)

        for tid, tet in enumerate(tets):
            for lf0, lf1, lf2 in _TET_FACES_LOCAL:
                f = (tet[lf0], tet[lf1], tet[lf2])
                s = tuple(sorted(f))
                face_map[(s[0], s[1], s[2])].append((tid, f))

        internal_entries: list[tuple[int, int, Face]] = []
        boundary_groups: dict[str, list[tuple[int, Face]]] = defaultdict(list)

        for key in sorted(face_map):
            entries = face_map[key]
            if len(entries) == 2:
                (t0, f0), (t1, f1) = entries
                if t0 < t1:
                    internal_entries.append((t0, t1, f0))
                else:
                    internal_entries.append((t1, t0, f1))
            elif len(entries) == 1:
                tid, f = entries[0]
                p0, p1, p2 = nodes[f[0]], nodes[f[1]], nodes[f[2]]
                center = (
                    (p0[0] + p1[0] + p2[0]) / 3.0,
                    (p0[1] + p1[1] + p2[1]) / 3.0,
                    (p0[2] + p1[2] + p2[2]) / 3.0,
                )
                sf = _scale(_cross(_sub(p1, p0), _sub(p2, p0)), 0.5)
                mag = _norm(sf)
                normal = _scale(sf, 1.0 / max(mag, 1e-30))
                if boundary_classifier is not None:
                    pname = str(boundary_classifier(center, normal))
                else:
                    pname = "boundary"
                boundary_groups[pname].append((tid, f))
            else:
                raise UnstructuredFVM3DError(
                    f"non-manifold face {key} shared by {len(entries)} tetrahedra"
                )

        # OpenFOAM strict upper-triangular ordering: sorted by (owner, neighbour), owner < neighbour.
        internal_entries.sort(key=lambda item: (item[0], item[1]))
        faces: list[Face] = []
        owners: list[int] = []
        neighbours: list[int] = []

        for own, nbr, f in internal_entries:
            faces.append(f)
            owners.append(own)
            neighbours.append(nbr)

        patches: dict[str, BoundaryPatch] = {}
        type_map = dict(patch_types) if patch_types is not None else {}
        for pname in sorted(boundary_groups):
            group = sorted(boundary_groups[pname], key=lambda item: item[0])
            start_face = len(faces)
            for own, f in group:
                faces.append(f)
                owners.append(own)
            default_type = "wall" if "wall" in pname.lower() else "patch"
            ptype = type_map.get(pname, default_type)
            patches[pname] = BoundaryPatch(
                name=pname,
                patch_type=ptype,
                start_face=start_face,
                n_faces=len(group),
            )

        return cls(nodes, tets, faces, owners, neighbours, patches)

    def closure_residual(self) -> float:
        """Return max_i |sum_f S_f| / V_i across all cells (geometric closure check)."""
        max_res = 0.0
        for cid in range(self.n_cells):
            sx = sy = sz = 0.0
            for fid, sgn in self.cell_faces[cid]:
                sf = self.face_area_vectors[fid]
                sx += sgn * sf[0]
                sy += sgn * sf[1]
                sz += sgn * sf[2]
            mag = math.sqrt(sx * sx + sy * sy + sz * sz)
            rel = mag / self.cell_volumes[cid]
            if rel > max_res:
                max_res = rel
        return max_res

    def non_orthogonality_stats(self) -> dict[str, float]:
        """Return max and mean non-orthogonality angles (degrees)."""
        if not self.non_orth_angles_deg:
            return {"max_deg": 0.0, "mean_deg": 0.0}
        return {
            "max_deg": max(self.non_orth_angles_deg),
            "mean_deg": math.fsum(self.non_orth_angles_deg) / len(self.non_orth_angles_deg),
        }

    def boundary_faces_for(self, patch_name: str) -> list[int]:
        """Return face indices belonging to `patch_name`."""
        patch = self.patches.get(patch_name)
        if patch is None:
            raise UnstructuredFVM3DError(f"unknown boundary patch {patch_name!r}")
        return list(range(patch.start_face, patch.start_face + patch.n_faces))

    def cell_to_point_field(self, cell_field: Sequence[Any]) -> list[Any]:
        """Volume-weighted average of a cell scalar or 3-vector field onto mesh vertices."""
        if len(cell_field) != self.n_cells:
            raise UnstructuredFVM3DError(
                f"cell_field length {len(cell_field)} != n_cells {self.n_cells}"
            )
        is_vec = isinstance(cell_field[0], (tuple, list)) if self.n_cells > 0 else False
        n_nodes = len(self.nodes)
        w_sum = [0.0] * n_nodes
        if is_vec:
            acc = [[0.0, 0.0, 0.0] for _ in range(n_nodes)]
            for cid, tet in enumerate(self.tets):
                v = self.cell_volumes[cid]
                val = cell_field[cid]
                for nid in tet:
                    w_sum[nid] += v
                    acc[nid][0] += v * float(val[0])
                    acc[nid][1] += v * float(val[1])
                    acc[nid][2] += v * float(val[2])
            return [
                (a[0] / w, a[1] / w, a[2] / w) if w > 0.0 else (0.0, 0.0, 0.0)
                for a, w in zip(acc, w_sum)
            ]
        acc_s = [0.0] * n_nodes
        for cid, tet in enumerate(self.tets):
            v = self.cell_volumes[cid]
            val = float(cell_field[cid])
            for nid in tet:
                w_sum[nid] += v
                acc_s[nid] += v * val
        return [a / w if w > 0.0 else 0.0 for a, w in zip(acc_s, w_sum)]

    def to_vtu(
        self,
        path: str | Path,
        *,
        cell_fields: Mapping[str, Sequence[Any]] | None = None,
        point_fields: Mapping[str, Sequence[Any]] | None = None,
    ) -> Path:
        """Export tetrahedral mesh with cell/point fields to ParaView XML `.vtu`."""
        return export_vtu_mesh(
            self.nodes,
            self.tets,
            [VTK_TETRA] * self.n_cells,
            point_fields,
            cell_fields,
            path,
        )

    def export_openfoam_case(
        self,
        out_dir: str | Path,
        *,
        U: Sequence[Vec3] | None = None,
        p: Sequence[float] | None = None,
        nu: float = 1e-3,
        end_time: float = 1.0,
        delta_t: float = 0.01,
    ) -> dict[str, Any]:
        """Export native OpenFOAM ASCII `polyMesh`, `0/{U,p}`, `system/*`, and `case.foam`."""
        return export_openfoam_case(
            self, out_dir, U=U, p=p, nu=nu, end_time=end_time, delta_t=delta_t
        )


def _resolve_boundary_values(
    mesh: UnstructuredMesh3D,
    boundary_values: Mapping[int, float] | Mapping[str, float] | Callable[[Vec3], float] | None,
) -> dict[int, float]:
    """Normalize boundary face values into a dict mapping boundary face_id -> float."""
    if boundary_values is None:
        return {}
    out: dict[int, float] = {}
    if callable(boundary_values):
        for fid in range(mesh.n_internal_faces, mesh.n_faces):
            out[fid] = float(boundary_values(mesh.face_centers[fid]))
        return out
    for key, val in boundary_values.items():
        if isinstance(key, int):
            out[key] = float(val)
        elif isinstance(key, str):
            for fid in mesh.boundary_faces_for(key):
                out[fid] = float(val(mesh.face_centers[fid]) if callable(val) else val)
    return out


def least_squares_gradient(
    mesh: UnstructuredMesh3D,
    phi: Sequence[float],
    boundary_values: (
        Mapping[int, float] | Mapping[str, float] | Callable[[Vec3], float] | None
    ) = None,
    *,
    neumann_zero_grad: bool = False,
) -> list[Vec3]:
    """Compute weighted least-squares cell-centered gradient (exact for linear fields).

    When `neumann_zero_grad=True`, boundary faces absent from `boundary_values` enforce the
    zero-gradient constraint `n_f . grad(phi) = 0`, keeping corner tets full-rank SPD.
    """
    if len(phi) != mesh.n_cells:
        raise UnstructuredFVM3DError(f"phi length {len(phi)} != n_cells {mesh.n_cells}")
    bvals = _resolve_boundary_values(mesh, boundary_values)
    grads: list[Vec3] = []
    for cid in range(mesh.n_cells):
        inv = mesh._lsq_inv[cid]
        if inv is None:
            grads.append((0.0, 0.0, 0.0))
            continue
        phi_p = float(phi[cid])
        bx = by = bz = 0.0
        has_modified_stencil = False
        m = [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]
        for fid, sgn in mesh.cell_faces[cid]:
            dpn = mesh.d_pn[fid]
            dx = sgn * dpn[0]
            dy = sgn * dpn[1]
            dz = sgn * dpn[2]
            d2 = dx * dx + dy * dy + dz * dz
            if d2 <= 1e-30:
                continue
            if fid < mesh.n_internal_faces:
                nbr = mesh.neighbours[fid] if sgn > 0.0 else mesh.owners[fid]
                dphi = float(phi[nbr]) - phi_p
                w = 1.0 / d2
            elif fid in bvals:
                dphi = bvals[fid] - phi_p
                w = 1.0 / d2
            elif neumann_zero_grad:
                # Zero-gradient Neumann constraint n_f . g = 0 keeps boundary/corner cells full-rank.
                dx, dy, dz = mesh.face_normals[fid]
                dphi = 0.0
                w = 1.0
                has_modified_stencil = True
            else:
                has_modified_stencil = True
                continue
            wdp = w * dphi
            bx += wdp * dx
            by += wdp * dy
            bz += wdp * dz
            m[0][0] += w * dx * dx
            m[0][1] += w * dx * dy
            m[0][2] += w * dx * dz
            m[1][1] += w * dy * dy
            m[1][2] += w * dy * dz
            m[2][2] += w * dz * dz
        if has_modified_stencil:
            m[1][0] = m[0][1]
            m[2][0] = m[0][2]
            m[2][1] = m[1][2]
            sol = _solve_3x3(m, [bx, by, bz])
            grads.append((0.0, 0.0, 0.0) if sol is None else sol)
        else:
            grads.append(
                (
                    inv[0][0] * bx + inv[0][1] * by + inv[0][2] * bz,
                    inv[1][0] * bx + inv[1][1] * by + inv[1][2] * bz,
                    inv[2][0] * bx + inv[2][1] * by + inv[2][2] * bz,
                )
            )
    return grads


def green_gauss_gradient(
    mesh: UnstructuredMesh3D,
    phi: Sequence[float],
    boundary_values: (
        Mapping[int, float] | Mapping[str, float] | Callable[[Vec3], float] | None
    ) = None,
    *,
    skew_correctors: int = 0,
    relax: float = 0.8,
) -> list[Vec3]:
    """Compute cell-centered Green-Gauss gradient with optional skewness correction passes."""
    if len(phi) != mesh.n_cells:
        raise UnstructuredFVM3DError(f"phi length {len(phi)} != n_cells {mesh.n_cells}")
    bvals = _resolve_boundary_values(mesh, boundary_values)
    n_cells = mesh.n_cells
    n_int = mesh.n_internal_faces
    grads: list[Vec3] = [(0.0, 0.0, 0.0)] * n_cells

    for it in range(max(0, int(skew_correctors)) + 1):
        new_gx = [0.0] * n_cells
        new_gy = [0.0] * n_cells
        new_gz = [0.0] * n_cells
        for fid in range(mesh.n_faces):
            own = mesh.owners[fid]
            sf = mesh.face_area_vectors[fid]
            if fid < n_int:
                nbr = mesh.neighbours[fid]
                w = mesh.fx[fid]
                phi_f = w * float(phi[own]) + (1.0 - w) * float(phi[nbr])
                if it > 0:
                    go = grads[own]
                    gn = grads[nbr]
                    gf = (
                        w * go[0] + (1.0 - w) * gn[0],
                        w * go[1] + (1.0 - w) * gn[1],
                        w * go[2] + (1.0 - w) * gn[2],
                    )
                    phi_f += _dot(mesh.skew_vec[fid], gf)
                new_gx[own] += sf[0] * phi_f
                new_gy[own] += sf[1] * phi_f
                new_gz[own] += sf[2] * phi_f
                new_gx[nbr] -= sf[0] * phi_f
                new_gy[nbr] -= sf[1] * phi_f
                new_gz[nbr] -= sf[2] * phi_f
            else:
                if fid in bvals:
                    phi_f = bvals[fid]
                else:
                    phi_f = float(phi[own])
                    if it > 0:
                        phi_f += _dot(grads[own], mesh.d_pn[fid])
                new_gx[own] += sf[0] * phi_f
                new_gy[own] += sf[1] * phi_f
                new_gz[own] += sf[2] * phi_f

        alpha = 1.0 if it == 0 else relax
        updated: list[Vec3] = []
        for cid in range(n_cells):
            inv_v = 1.0 / mesh.cell_volumes[cid]
            gx = new_gx[cid] * inv_v
            gy = new_gy[cid] * inv_v
            gz = new_gz[cid] * inv_v
            if it > 0:
                old = grads[cid]
                gx = (1.0 - alpha) * old[0] + alpha * gx
                gy = (1.0 - alpha) * old[1] + alpha * gy
                gz = (1.0 - alpha) * old[2] + alpha * gz
            updated.append((gx, gy, gz))
        grads = updated
    return grads


def _interp_face_vector(
    mesh: UnstructuredMesh3D,
    fid: int,
    field: Sequence[Vec3],
) -> Vec3:
    own = mesh.owners[fid]
    nbr = mesh.neighbours[fid]
    w = mesh.fx[fid]
    vo = field[own]
    vn = field[nbr]
    return (
        w * vo[0] + (1.0 - w) * vn[0],
        w * vo[1] + (1.0 - w) * vn[1],
        w * vo[2] + (1.0 - w) * vn[2],
    )


def _cell_grad_vector(
    mesh: UnstructuredMesh3D,
    field: Sequence[Vec3],
    bvals_vec: Mapping[int, Vec3] | None = None,
    *,
    neumann_zero_grad: bool = False,
) -> tuple[list[Vec3], list[Vec3], list[Vec3]]:
    """Compute least-squares gradients of each component of a cell vector field."""
    bv0 = {k: v[0] for k, v in bvals_vec.items()} if bvals_vec is not None else None
    bv1 = {k: v[1] for k, v in bvals_vec.items()} if bvals_vec is not None else None
    bv2 = {k: v[2] for k, v in bvals_vec.items()} if bvals_vec is not None else None
    return (
        least_squares_gradient(
            mesh, [v[0] for v in field], bv0, neumann_zero_grad=neumann_zero_grad
        ),
        least_squares_gradient(
            mesh, [v[1] for v in field], bv1, neumann_zero_grad=neumann_zero_grad
        ),
        least_squares_gradient(
            mesh, [v[2] for v in field], bv2, neumann_zero_grad=neumann_zero_grad
        ),
    )


@dataclass(frozen=True)
class DiffusionResult3D:
    """Solution and diagnostics from `UnstructuredDiffusionFVM3D`."""

    phi: list[float]
    iterations: int
    residual: float
    matrix: SparseCSR


class UnstructuredDiffusionFVM3D:
    """Non-orthogonal corrected 3D unstructured finite-volume diffusion solver.

    Solves `-div(k grad phi) = source` with over-relaxed decomposition `S_f = E_f + T_f`
    and iterative deferred correction for the non-orthogonal term `T_f . grad(phi)_f`.
    """

    def __init__(
        self,
        mesh: UnstructuredMesh3D,
        diffusivity: float | Sequence[float] = 1.0,
    ) -> None:
        self.mesh = mesh
        if isinstance(diffusivity, (int, float)):
            kv = float(diffusivity)
            if kv <= 0.0:
                raise UnstructuredFVM3DError(f"diffusivity must be positive, got {kv}")
            self.k_cell = [kv] * mesh.n_cells
        else:
            if len(diffusivity) != mesh.n_cells:
                raise UnstructuredFVM3DError(
                    f"diffusivity length {len(diffusivity)} != n_cells {mesh.n_cells}"
                )
            self.k_cell = [float(v) for v in diffusivity]
            if any(v <= 0.0 for v in self.k_cell):
                raise UnstructuredFVM3DError("all cell diffusivities must be positive")

        self.k_face: list[float] = []
        for fid in range(mesh.n_faces):
            own = mesh.owners[fid]
            if fid < mesh.n_internal_faces:
                nbr = mesh.neighbours[fid]
                kp, kn = self.k_cell[own], self.k_cell[nbr]
                w = mesh.fx[fid]
                self.k_face.append((kp * kn) / max(w * kn + (1.0 - w) * kp, 1e-30))
            else:
                self.k_face.append(self.k_cell[own])

    def _expand_bcs(
        self,
        dirichlet: Mapping[str, float | Callable[[float, float, float], float]] | None,
        neumann: Mapping[str, float | Callable[[float, float, float], float]] | None,
        dirichlet_fn: Callable[[float, float, float], float] | float | None,
    ) -> tuple[dict[int, float], dict[int, float]]:
        d_map: dict[int, float] = {}
        n_map: dict[int, float] = {}
        if dirichlet is not None:
            for pname, spec in dirichlet.items():
                for fid in self.mesh.boundary_faces_for(pname):
                    xc = self.mesh.face_centers[fid]
                    d_map[fid] = float(spec(*xc)) if callable(spec) else float(spec)
        if neumann is not None:
            for pname, spec in neumann.items():
                for fid in self.mesh.boundary_faces_for(pname):
                    xc = self.mesh.face_centers[fid]
                    n_map[fid] = float(spec(*xc)) if callable(spec) else float(spec)
        if dirichlet_fn is not None:
            for fid in range(self.mesh.n_internal_faces, self.mesh.n_faces):
                if fid not in d_map and fid not in n_map:
                    xc = self.mesh.face_centers[fid]
                    d_map[fid] = (
                        float(dirichlet_fn(*xc)) if callable(dirichlet_fn) else float(dirichlet_fn)
                    )
        return (d_map, n_map)

    def assemble(
        self,
        d_map: Mapping[int, float],
        n_map: Mapping[int, float],
        source: float | Callable[[float, float, float], float] | Sequence[float] = 0.0,
    ) -> tuple[SparseCSR, list[float]]:
        """Assemble the orthogonal SPD `SparseCSR` matrix and base RHS vector."""
        mesh = self.mesh
        n = mesh.n_cells
        rows: list[int] = []
        cols: list[int] = []
        vals: list[float] = []
        rhs = [0.0] * n

        if callable(source):
            for cid in range(n):
                cx, cy, cz = mesh.cell_centroids[cid]
                rhs[cid] = float(source(cx, cy, cz)) * mesh.cell_volumes[cid]
        elif isinstance(source, (int, float)):
            sv = float(source)
            for cid in range(n):
                rhs[cid] = sv * mesh.cell_volumes[cid]
        else:
            for cid in range(n):
                rhs[cid] = float(source[cid]) * mesh.cell_volumes[cid]

        for fid in range(mesh.n_internal_faces):
            own = mesh.owners[fid]
            nbr = mesh.neighbours[fid]
            af = self.k_face[fid] * mesh.e_mag[fid] / mesh.d_pn_mag[fid]
            rows.extend((own, nbr, own, nbr))
            cols.extend((own, nbr, nbr, own))
            vals.extend((af, af, -af, -af))

        for fid in range(mesh.n_internal_faces, mesh.n_faces):
            own = mesh.owners[fid]
            if fid in d_map:
                ab = self.k_face[fid] * mesh.e_mag[fid] / mesh.d_pn_mag[fid]
                rows.append(own)
                cols.append(own)
                vals.append(ab)
                rhs[own] += ab * d_map[fid]
            elif fid in n_map:
                rhs[own] += n_map[fid] * mesh.face_areas[fid]

        mat = SparseCSR.from_coo(n, n, rows, cols, vals)
        return (mat, rhs)

    def solve(
        self,
        source: float | Callable[[float, float, float], float] | Sequence[float] = 0.0,
        *,
        dirichlet: Mapping[str, float | Callable[[float, float, float], float]] | None = None,
        neumann: Mapping[str, float | Callable[[float, float, float], float]] | None = None,
        dirichlet_fn: Callable[[float, float, float], float] | float | None = None,
        max_non_orth_iters: int = 30,
        tol: float = 1e-13,
        linear_tol: float = 1e-13,
        gradient_method: str = "least_squares",
    ) -> DiffusionResult3D:
        """Solve `-div(k grad phi) = source` with deferred non-orthogonal correction."""
        d_map, n_map = self._expand_bcs(dirichlet, neumann, dirichlet_fn)
        mat, rhs_base = self.assemble(d_map, n_map, source)
        mesh = self.mesh
        n = mesh.n_cells
        if not d_map:
            raise UnstructuredFVM3DError("diffusion solve requires at least one Dirichlet face")

        # Initial orthogonal solve.
        phi = jacobi_pcg_solve(mat, rhs_base, tol=linear_tol, max_iter=20000).x
        if max_non_orth_iters <= 0:
            res = mat.relative_residual(phi, rhs_base)
            return DiffusionResult3D(phi=phi, iterations=1, residual=res, matrix=mat)

        rel_change = 1.0
        iters = 0
        for it in range(1, int(max_non_orth_iters) + 1):
            iters = it
            if gradient_method == "green_gauss":
                grads = green_gauss_gradient(mesh, phi, d_map, skew_correctors=6, relax=0.8)
            else:
                grads = least_squares_gradient(mesh, phi, d_map)

            rhs = list(rhs_base)
            for fid in range(mesh.n_internal_faces):
                own = mesh.owners[fid]
                nbr = mesh.neighbours[fid]
                gf = _interp_face_vector(mesh, fid, grads)
                corr = self.k_face[fid] * _dot(mesh.t_vec[fid], gf)
                rhs[own] += corr
                rhs[nbr] -= corr
            for fid in range(mesh.n_internal_faces, mesh.n_faces):
                if fid in d_map:
                    own = mesh.owners[fid]
                    corr = self.k_face[fid] * _dot(mesh.t_vec[fid], grads[own])
                    rhs[own] += corr

            phi_new = jacobi_pcg_solve(mat, rhs, tol=linear_tol, max_iter=20000, x0=phi).x
            diff_n = _vec_norm2([a - b for a, b in zip(phi_new, phi)])
            ref_n = max(_vec_norm2(phi_new), 1e-30)
            rel_change = diff_n / ref_n
            phi = phi_new
            if rel_change <= tol:
                break

        return DiffusionResult3D(phi=phi, iterations=iters, residual=rel_change, matrix=mat)


@dataclass(frozen=True)
class SimpleResult3D:
    """Solution and convergence diagnostics from `UnstructuredIncompressibleFVM3D`."""

    U: list[Vec3]
    p: list[float]
    mass_flux: list[float]
    iterations: int
    mass_residual: float
    corrected_mass_residual: float
    velocity_residual: float
    pressure_residual: float
    converged: bool


class UnstructuredIncompressibleFVM3D:
    """Collocated cell-centered SIMPLE solver with Rhie-Chow interpolation on 3D tet meshes."""

    def __init__(
        self,
        mesh: UnstructuredMesh3D,
        *,
        rho: float = 1.0,
        mu: float = 1e-2,
    ) -> None:
        self.mesh = mesh
        self.rho = float(rho)
        self.mu = float(mu)
        if self.rho <= 0.0 or self.mu <= 0.0:
            raise UnstructuredFVM3DError("rho and mu must be strictly positive")

    def solve(
        self,
        boundary_conditions: Mapping[str, Mapping[str, Any]],
        *,
        max_iter: int = 250,
        alpha_u: float = 0.7,
        alpha_p: float = 0.3,
        n_non_orth_corr: int = 2,
        mass_tol: float = 1e-10,
        vel_tol: float = 1e-8,
        linear_tol: float = 1e-12,
        body_force: Vec3 = (0.0, 0.0, 0.0),
        initial_U: Sequence[Vec3] | None = None,
        initial_p: Sequence[float] | None = None,
        u_ref: float | None = None,
    ) -> SimpleResult3D:
        """Run steady collocated SIMPLE with Rhie-Chow face flux interpolation.

        `boundary_conditions` maps patch names to dicts such as:
          - `{"type": "inlet", "value": (u, v, w)}` or callable `(x, y, z) -> Vec3`
          - `{"type": "outlet", "pressure": 0.0}` or callable `(x, y, z) -> float`
          - `{"type": "wall", "value": (0.0, 0.0, 0.0)}`
          - `{"type": "slip"}`
        """
        mesh = self.mesh
        n_cells = mesh.n_cells
        n_int = mesh.n_internal_faces
        n_faces = mesh.n_faces
        rho = self.rho
        mu = self.mu

        # Parse per-face boundary conditions.
        face_btype: dict[int, str] = {}
        face_u_bc: dict[int, Vec3] = {}
        face_p_bc: dict[int, float] = {}
        has_pressure_outlet = False
        inlet_mdot_ref = 0.0

        for pname in mesh.patches:
            spec = boundary_conditions.get(pname, {"type": "wall"})
            btype = str(spec.get("type", "wall")).strip().lower()
            for fid in mesh.boundary_faces_for(pname):
                xc = mesh.face_centers[fid]
                sf = mesh.face_area_vectors[fid]
                face_btype[fid] = btype
                if btype in ("inlet", "velocity_inlet"):
                    val = spec.get("value", (0.0, 0.0, 0.0))
                    uv = val(*xc) if callable(val) else val
                    uv3 = (float(uv[0]), float(uv[1]), float(uv[2]))
                    face_u_bc[fid] = uv3
                    inlet_mdot_ref += abs(rho * _dot(uv3, sf))
                elif btype == "wall":
                    val = spec.get("value", (0.0, 0.0, 0.0))
                    uv = val(*xc) if callable(val) else val
                    face_u_bc[fid] = (float(uv[0]), float(uv[1]), float(uv[2]))
                elif btype in ("outlet", "pressure_outlet"):
                    pval = spec.get("pressure", spec.get("value", 0.0))
                    face_p_bc[fid] = float(pval(*xc)) if callable(pval) else float(pval)
                    has_pressure_outlet = True
                elif btype in ("slip", "symmetry"):
                    face_btype[fid] = "slip"
                else:
                    raise UnstructuredFVM3DError(
                        f"unsupported BC type {btype!r} on patch {pname!r}"
                    )

        if u_ref is not None:
            mean_area = math.fsum(mesh.face_areas) / max(1, n_faces)
            mdot_ref = max(inlet_mdot_ref, rho * float(u_ref) * mean_area, 1e-30)
        else:
            mdot_ref = max(inlet_mdot_ref, 1e-30)

        u_field: list[Vec3] = (
            [(0.0, 0.0, 0.0)] * n_cells
            if initial_U is None
            else [(float(v[0]), float(v[1]), float(v[2])) for v in initial_U]
        )
        p_field: list[float] = (
            [0.0] * n_cells if initial_p is None else [float(v) for v in initial_p]
        )
        mdot: list[float] = [0.0] * n_faces
        for fid in range(n_int, n_faces):
            if fid in face_u_bc:
                mdot[fid] = rho * _dot(face_u_bc[fid], mesh.face_area_vectors[fid])

        fx_body, fy_body, fz_body = (
            float(body_force[0]),
            float(body_force[1]),
            float(body_force[2]),
        )
        mass_res = 1.0
        corr_mass_res = 1.0
        vel_res = 1.0
        p_res = 1.0
        iters = 0
        converged = False

        for outer in range(1, int(max_iter) + 1):
            iters = outer
            u_old = u_field
            grad_p = least_squares_gradient(mesh, p_field, face_p_bc, neumann_zero_grad=True)
            gu0, gu1, gu2 = _cell_grad_vector(mesh, u_old, face_u_bc, neumann_zero_grad=True)

            # 1. Assemble momentum matrix A (identical for u, v, w) with upwind + diffusion.
            rows: list[int] = []
            cols: list[int] = []
            vals: list[float] = []
            diag_raw = [0.0] * n_cells
            rhs_u = [0.0] * n_cells
            rhs_v = [0.0] * n_cells
            rhs_w = [0.0] * n_cells

            for fid in range(n_int):
                own = mesh.owners[fid]
                nbr = mesh.neighbours[fid]
                df = mu * mesh.e_mag[fid] / mesh.d_pn_mag[fid]
                mf = mdot[fid]
                # Upwind convection coefficients.
                if mf >= 0.0:
                    app = df + mf
                    ann = df
                    apn = -df
                    anp = -df - mf
                else:
                    app = df
                    ann = df - mf
                    apn = -df + mf
                    anp = -df
                diag_raw[own] += app
                diag_raw[nbr] += ann
                rows.extend((own, nbr, own, nbr))
                cols.extend((own, nbr, nbr, own))
                vals.extend((app, ann, apn, anp))

                # Deferred non-orthogonal diffusive correction.
                tf = mesh.t_vec[fid]
                c0 = mu * _dot(tf, _interp_face_vector(mesh, fid, gu0))
                c1 = mu * _dot(tf, _interp_face_vector(mesh, fid, gu1))
                c2 = mu * _dot(tf, _interp_face_vector(mesh, fid, gu2))
                rhs_u[own] += c0
                rhs_u[nbr] -= c0
                rhs_v[own] += c1
                rhs_v[nbr] -= c1
                rhs_w[own] += c2
                rhs_w[nbr] -= c2

            for fid in range(n_int, n_faces):
                own = mesh.owners[fid]
                btype = face_btype[fid]
                if fid in face_u_bc:
                    db = mu * mesh.e_mag[fid] / mesh.d_pn_mag[fid]
                    ub = face_u_bc[fid]
                    mf = mdot[fid]
                    diag_raw[own] += db
                    rows.append(own)
                    cols.append(own)
                    vals.append(db)
                    tf = mesh.t_vec[fid]
                    rhs_u[own] += (db - mf) * ub[0] + mu * _dot(tf, gu0[own])
                    rhs_v[own] += (db - mf) * ub[1] + mu * _dot(tf, gu1[own])
                    rhs_w[own] += (db - mf) * ub[2] + mu * _dot(tf, gu2[own])
                elif btype in ("outlet", "pressure_outlet"):
                    mf = mdot[fid]
                    if mf > 0.0:
                        diag_raw[own] += mf
                        rows.append(own)
                        cols.append(own)
                        vals.append(mf)

            # Implicit Patankar under-relaxation + pressure gradient + body force.
            inv_alpha_u = 1.0 / alpha_u
            d_coeff = [0.0] * n_cells
            for cid in range(n_cells):
                vol = mesh.cell_volumes[cid]
                ap = diag_raw[cid]
                if ap <= 1e-30:
                    ap = (
                        mu
                        * mesh.face_areas[mesh.cell_faces[cid][0][0]]
                        / max(vol ** (1.0 / 3.0), 1e-12)
                    )
                ap_ur = ap * inv_alpha_u
                d_coeff[cid] = vol / ap_ur
                relax_add = ap_ur - ap
                rows.append(cid)
                cols.append(cid)
                vals.append(relax_add)
                uo = u_old[cid]
                gp = grad_p[cid]
                rhs_u[cid] += relax_add * uo[0] + (fx_body - gp[0]) * vol
                rhs_v[cid] += relax_add * uo[1] + (fy_body - gp[1]) * vol
                rhs_w[cid] += relax_add * uo[2] + (fz_body - gp[2]) * vol

            a_mom = SparseCSR.from_coo(n_cells, n_cells, rows, cols, vals)
            u0_init = [v[0] for v in u_old]
            v0_init = [v[1] for v in u_old]
            w0_init = [v[2] for v in u_old]
            u_star_x, _, _ = _bicgstab_solve(a_mom, rhs_u, tol=linear_tol, max_iter=500, x0=u0_init)
            u_star_y, _, _ = _bicgstab_solve(a_mom, rhs_v, tol=linear_tol, max_iter=500, x0=v0_init)
            u_star_z, _, _ = _bicgstab_solve(a_mom, rhs_w, tol=linear_tol, max_iter=500, x0=w0_init)
            u_star: list[Vec3] = [(u_star_x[i], u_star_y[i], u_star_z[i]) for i in range(n_cells)]

            # 2. Rhie-Chow face mass flux interpolation.
            mdot_star = [0.0] * n_faces
            for fid in range(n_int):
                own = mesh.owners[fid]
                nbr = mesh.neighbours[fid]
                w = mesh.fx[fid]
                uf = _interp_face_vector(mesh, fid, u_star)
                df_rc = w * d_coeff[own] + (1.0 - w) * d_coeff[nbr]
                gp_f = _interp_face_vector(mesh, fid, grad_p)
                ef = mesh.e_vec[fid]
                e_over_d = mesh.e_mag[fid] / mesh.d_pn_mag[fid]
                dp_orth = p_field[nbr] - p_field[own]
                rc_corr = -df_rc * (e_over_d * dp_orth - _dot(gp_f, ef))
                mdot_star[fid] = rho * (_dot(uf, mesh.face_area_vectors[fid]) + rc_corr)

            for fid in range(n_int, n_faces):
                own = mesh.owners[fid]
                if fid in face_u_bc:
                    mdot_star[fid] = rho * _dot(face_u_bc[fid], mesh.face_area_vectors[fid])
                elif face_btype[fid] == "slip":
                    mdot_star[fid] = 0.0
                elif fid in face_p_bc:
                    dp_orth = face_p_bc[fid] - p_field[own]
                    e_over_d = mesh.e_mag[fid] / mesh.d_pn_mag[fid]
                    rc_corr = -d_coeff[own] * (
                        e_over_d * dp_orth - _dot(grad_p[own], mesh.e_vec[fid])
                    )
                    mdot_star[fid] = rho * (
                        _dot(u_star[own], mesh.face_area_vectors[fid]) + rc_corr
                    )

            # Pre-correction (outer SIMPLE) continuity residual.
            div_star = [0.0] * n_cells
            for fid in range(n_int):
                own = mesh.owners[fid]
                nbr = mesh.neighbours[fid]
                mf = mdot_star[fid]
                div_star[own] += mf
                div_star[nbr] -= mf
            for fid in range(n_int, n_faces):
                div_star[mesh.owners[fid]] += mdot_star[fid]
            mass_res = max(abs(d) for d in div_star) / mdot_ref

            # 3. Assemble SPD pressure-correction Poisson matrix A_p.
            p_rows: list[int] = []
            p_cols: list[int] = []
            p_vals: list[float] = []
            b_p_base = [-d for d in div_star]
            df_face: list[float] = [0.0] * n_faces

            for fid in range(n_int):
                own = mesh.owners[fid]
                nbr = mesh.neighbours[fid]
                w = mesh.fx[fid]
                df_rc = w * d_coeff[own] + (1.0 - w) * d_coeff[nbr]
                df_face[fid] = rho * df_rc
                cf = df_face[fid] * mesh.e_mag[fid] / mesh.d_pn_mag[fid]
                p_rows.extend((own, nbr, own, nbr))
                p_cols.extend((own, nbr, nbr, own))
                p_vals.extend((cf, cf, -cf, -cf))

            for fid in range(n_int, n_faces):
                if fid in face_p_bc:
                    own = mesh.owners[fid]
                    df_face[fid] = rho * d_coeff[own]
                    cb = df_face[fid] * mesh.e_mag[fid] / mesh.d_pn_mag[fid]
                    p_rows.append(own)
                    p_cols.append(own)
                    p_vals.append(cb)

            if not has_pressure_outlet:
                # Pin reference pressure at cell 0 when all boundaries specify velocity.
                p_rows_f: list[int] = []
                p_cols_f: list[int] = []
                p_vals_f: list[float] = []
                for r, c, v in zip(p_rows, p_cols, p_vals):
                    if r == 0 or c == 0:
                        continue
                    p_rows_f.append(r)
                    p_cols_f.append(c)
                    p_vals_f.append(v)
                p_rows_f.append(0)
                p_cols_f.append(0)
                p_vals_f.append(1.0)
                p_rows, p_cols, p_vals = p_rows_f, p_cols_f, p_vals_f
                b_p_base[0] = 0.0

            a_p = SparseCSR.from_coo(n_cells, n_cells, p_rows, p_cols, p_vals)
            zero_p_bcs: dict[int, float] = {fid: 0.0 for fid in face_p_bc}
            p_prime = jacobi_pcg_solve(a_p, b_p_base, tol=linear_tol, max_iter=20000).x
            grad_pp = least_squares_gradient(mesh, p_prime, zero_p_bcs, neumann_zero_grad=True)

            for _ in range(max(0, int(n_non_orth_corr))):
                b_p = list(b_p_base)
                for fid in range(n_int):
                    own = mesh.owners[fid]
                    nbr = mesh.neighbours[fid]
                    gpp_f = _interp_face_vector(mesh, fid, grad_pp)
                    corr = df_face[fid] * _dot(mesh.t_vec[fid], gpp_f)
                    b_p[own] += corr
                    b_p[nbr] -= corr
                for fid in range(n_int, n_faces):
                    if fid in face_p_bc:
                        own = mesh.owners[fid]
                        corr = df_face[fid] * _dot(mesh.t_vec[fid], grad_pp[own])
                        b_p[own] += corr
                if not has_pressure_outlet:
                    b_p[0] = 0.0
                p_new_prime = jacobi_pcg_solve(
                    a_p, b_p, tol=linear_tol, max_iter=20000, x0=p_prime
                ).x
                pp_diff = _vec_norm2([a - b for a, b in zip(p_new_prime, p_prime)]) / max(
                    _vec_norm2(p_new_prime), 1e-30
                )
                p_prime = p_new_prime
                grad_pp = least_squares_gradient(mesh, p_prime, zero_p_bcs, neumann_zero_grad=True)
                if pp_diff <= max(linear_tol * 10.0, 1e-13):
                    break

            # 4. Update mass fluxes, pressure, and velocity.
            new_mdot = list(mdot_star)
            for fid in range(n_int):
                own = mesh.owners[fid]
                nbr = mesh.neighbours[fid]
                cf = df_face[fid] * mesh.e_mag[fid] / mesh.d_pn_mag[fid]
                gpp_f = _interp_face_vector(mesh, fid, grad_pp)
                new_mdot[fid] -= cf * (p_prime[nbr] - p_prime[own]) + df_face[fid] * _dot(
                    mesh.t_vec[fid], gpp_f
                )
            for fid in range(n_int, n_faces):
                if fid in face_p_bc:
                    own = mesh.owners[fid]
                    cb = df_face[fid] * mesh.e_mag[fid] / mesh.d_pn_mag[fid]
                    new_mdot[fid] += cb * p_prime[own] - df_face[fid] * _dot(
                        mesh.t_vec[fid], grad_pp[own]
                    )
            mdot = new_mdot

            div_corr = [0.0] * n_cells
            for fid in range(n_int):
                own = mesh.owners[fid]
                nbr = mesh.neighbours[fid]
                mf = mdot[fid]
                div_corr[own] += mf
                div_corr[nbr] -= mf
            for fid in range(n_int, n_faces):
                div_corr[mesh.owners[fid]] += mdot[fid]
            corr_mass_res = max(abs(d) for d in div_corr) / mdot_ref

            new_p = [p_field[i] + alpha_p * p_prime[i] for i in range(n_cells)]
            new_u: list[Vec3] = []
            for i in range(n_cells):
                us = u_star[i]
                gpp = grad_pp[i]
                di = d_coeff[i]
                new_u.append((us[0] - di * gpp[0], us[1] - di * gpp[1], us[2] - di * gpp[2]))

            du2 = 0.0
            u2 = 0.0
            for a, b in zip(new_u, u_old):
                du2 += (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2
                u2 += a[0] * a[0] + a[1] * a[1] + a[2] * a[2]
            vel_res = math.sqrt(du2) / max(math.sqrt(u2), 1e-30)
            p_res = _vec_norm2(p_prime) / max(_vec_norm2(new_p), 1e-30)

            u_field = new_u
            p_field = new_p

            if mass_res <= mass_tol and vel_res <= vel_tol:
                converged = True
                break

        return SimpleResult3D(
            U=u_field,
            p=p_field,
            mass_flux=mdot,
            iterations=iters,
            mass_residual=mass_res,
            corrected_mass_residual=corr_mass_res,
            velocity_residual=vel_res,
            pressure_residual=p_res,
            converged=converged,
        )


def primitive_to_conservative(
    rho: float,
    vel: Vec3,
    p: float,
    gamma: float = 1.4,
) -> State5:
    """Convert `(rho, (u, v, w), p)` to conservative `(rho, rho*u, rho*v, rho*w, E)`."""
    u, v, w = vel
    ke = 0.5 * rho * (u * u + v * v + w * w)
    energy = p / (gamma - 1.0) + ke
    return (rho, rho * u, rho * v, rho * w, energy)


def conservative_to_primitive(
    state: State5,
    gamma: float = 1.4,
) -> tuple[float, Vec3, float, float]:
    """Convert conservative state to `(rho, (u, v, w), p, sound_speed)`."""
    rho, mx, my, mz, energy = state
    if rho <= 0.0:
        raise UnstructuredFVM3DError(f"non-positive density {rho}")
    inv_rho = 1.0 / rho
    u = mx * inv_rho
    v = my * inv_rho
    w = mz * inv_rho
    ke = 0.5 * rho * (u * u + v * v + w * w)
    p = (gamma - 1.0) * (energy - ke)
    if p <= 0.0:
        raise UnstructuredFVM3DError(f"non-positive pressure {p}")
    a = math.sqrt(gamma * p * inv_rho)
    return (rho, (u, v, w), p, a)


def hllc_flux_3d(
    ul: State5,
    ur: State5,
    normal: Vec3,
    t1: Vec3,
    t2: Vec3,
    gamma: float = 1.4,
) -> State5:
    """Compute 3D HLLC Riemann flux across a face with orthonormal frame `(normal, t1, t2)`."""
    rho_l, vel_l, p_l, a_l = conservative_to_primitive(ul, gamma)
    rho_r, vel_r, p_r, a_r = conservative_to_primitive(ur, gamma)

    un_l = _dot(vel_l, normal)
    ut1_l = _dot(vel_l, t1)
    ut2_l = _dot(vel_l, t2)

    un_r = _dot(vel_r, normal)
    ut1_r = _dot(vel_r, t1)
    ut2_r = _dot(vel_r, t2)

    # Pressure-based wave-speed estimates (Toro Ch. 10, eqs. 10.61-10.70).
    rho_bar = 0.5 * (rho_l + rho_r)
    a_bar = 0.5 * (a_l + a_r)
    p_pvrs = 0.5 * (p_l + p_r) - 0.5 * (un_r - un_l) * rho_bar * a_bar
    p_star = p_pvrs if p_pvrs > 0.0 else 0.0
    gp1_2g = (gamma + 1.0) / (2.0 * gamma)
    ql = 1.0 if p_star <= p_l else math.sqrt(1.0 + gp1_2g * (p_star / p_l - 1.0))
    qr = 1.0 if p_star <= p_r else math.sqrt(1.0 + gp1_2g * (p_star / p_r - 1.0))

    sl = un_l - a_l * ql
    sr = un_r + a_r * qr
    denom = rho_l * (sl - un_l) - rho_r * (sr - un_r)
    if abs(denom) <= 1e-30:
        s_star = 0.5 * (un_l + un_r)
    else:
        s_star = (p_r - p_l + rho_l * un_l * (sl - un_l) - rho_r * un_r * (sr - un_r)) / denom

    el = ul[4]
    er = ur[4]
    if sl >= 0.0:
        f_rho = rho_l * un_l
        f_mn = rho_l * un_l * un_l + p_l
        f_mt1 = rho_l * un_l * ut1_l
        f_mt2 = rho_l * un_l * ut2_l
        f_e = un_l * (el + p_l)
    elif sr <= 0.0:
        f_rho = rho_r * un_r
        f_mn = rho_r * un_r * un_r + p_r
        f_mt1 = rho_r * un_r * ut1_r
        f_mt2 = rho_r * un_r * ut2_r
        f_e = un_r * (er + p_r)
    elif s_star >= 0.0:
        fac = rho_l * (sl - un_l) / (sl - s_star)
        u0_s = fac
        u1_s = fac * s_star
        u2_s = fac * ut1_l
        u3_s = fac * ut2_l
        u4_s = fac * (el / rho_l + (s_star - un_l) * (s_star + p_l / (rho_l * (sl - un_l))))
        f_rho = rho_l * un_l + sl * (u0_s - rho_l)
        f_mn = (rho_l * un_l * un_l + p_l) + sl * (u1_s - rho_l * un_l)
        f_mt1 = (rho_l * un_l * ut1_l) + sl * (u2_s - rho_l * ut1_l)
        f_mt2 = (rho_l * un_l * ut2_l) + sl * (u3_s - rho_l * ut2_l)
        f_e = un_l * (el + p_l) + sl * (u4_s - el)
    else:
        fac = rho_r * (sr - un_r) / (sr - s_star)
        u0_s = fac
        u1_s = fac * s_star
        u2_s = fac * ut1_r
        u3_s = fac * ut2_r
        u4_s = fac * (er / rho_r + (s_star - un_r) * (s_star + p_r / (rho_r * (sr - un_r))))
        f_rho = rho_r * un_r + sr * (u0_s - rho_r)
        f_mn = (rho_r * un_r * un_r + p_r) + sr * (u1_s - rho_r * un_r)
        f_mt1 = (rho_r * un_r * ut1_r) + sr * (u2_s - rho_r * ut1_r)
        f_mt2 = (rho_r * un_r * ut2_r) + sr * (u3_s - rho_r * ut2_r)
        f_e = un_r * (er + p_r) + sr * (u4_s - er)

    fx = f_mn * normal[0] + f_mt1 * t1[0] + f_mt2 * t2[0]
    fy = f_mn * normal[1] + f_mt1 * t1[1] + f_mt2 * t2[1]
    fz = f_mn * normal[2] + f_mt1 * t1[2] + f_mt2 * t2[2]
    return (f_rho, fx, fy, fz, f_e)


class UnstructuredCompressibleFVM3D:
    """Explicit 3D unstructured finite-volume Euler solver using the HLLC Riemann flux."""

    def __init__(
        self,
        mesh: UnstructuredMesh3D,
        *,
        gamma: float = 1.4,
    ) -> None:
        self.mesh = mesh
        self.gamma = float(gamma)
        if self.gamma <= 1.0:
            raise UnstructuredFVM3DError(f"gamma must exceed 1.0, got {gamma}")

    def total_conserved(self, state: Sequence[State5]) -> State5:
        """Return volume-integrated `(mass, mom_x, mom_y, mom_z, energy)`."""
        m = mx = my = mz = en = 0.0
        for cid, u in enumerate(state):
            v = self.mesh.cell_volumes[cid]
            m += v * u[0]
            mx += v * u[1]
            my += v * u[2]
            mz += v * u[3]
            en += v * u[4]
        return (m, mx, my, mz, en)

    def _ghost_state(
        self,
        ul: State5,
        normal: Vec3,
        btype: str,
        fixed_state: State5 | None,
    ) -> State5:
        if btype == "fixed" and fixed_state is not None:
            return fixed_state
        if btype in ("transmissive", "outflow", "zero_gradient"):
            return ul
        # Reflective / slip wall: mirror normal momentum component.
        mx, my, mz = ul[1], ul[2], ul[3]
        mn = mx * normal[0] + my * normal[1] + mz * normal[2]
        return (
            ul[0],
            mx - 2.0 * mn * normal[0],
            my - 2.0 * mn * normal[1],
            mz - 2.0 * mn * normal[2],
            ul[4],
        )

    def compute_residual(
        self,
        state: Sequence[State5],
        boundary_conditions: Mapping[str, Mapping[str, Any]] | None = None,
    ) -> list[State5]:
        """Compute explicit semi-discrete RHS `dU/dt` for every cell."""
        mesh = self.mesh
        bcs = boundary_conditions or {}
        res = [[0.0, 0.0, 0.0, 0.0, 0.0] for _ in range(mesh.n_cells)]
        gamma = self.gamma

        for fid in range(mesh.n_internal_faces):
            own = mesh.owners[fid]
            nbr = mesh.neighbours[fid]
            t1, t2 = mesh.face_tangents[fid]
            flux = hllc_flux_3d(state[own], state[nbr], mesh.face_normals[fid], t1, t2, gamma)
            area = mesh.face_areas[fid]
            ro = res[own]
            rn = res[nbr]
            for k in range(5):
                df = area * flux[k]
                ro[k] -= df
                rn[k] += df

        for fid in range(mesh.n_internal_faces, mesh.n_faces):
            own = mesh.owners[fid]
            pname = mesh.face_patch[fid]
            spec = bcs.get(pname, {"type": "wall"}) if pname is not None else {"type": "wall"}
            btype = str(spec.get("type", "wall")).strip().lower()
            fixed_st = spec.get("state")
            if fixed_st is not None:
                fixed_st = tuple(float(v) for v in fixed_st)
            normal = mesh.face_normals[fid]
            ur = self._ghost_state(state[own], normal, btype, fixed_st)
            t1, t2 = mesh.face_tangents[fid]
            flux = hllc_flux_3d(state[own], ur, normal, t1, t2, gamma)
            area = mesh.face_areas[fid]
            ro = res[own]
            for k in range(5):
                ro[k] -= area * flux[k]

        out: list[State5] = []
        for cid, r in enumerate(res):
            inv_v = 1.0 / mesh.cell_volumes[cid]
            out.append((r[0] * inv_v, r[1] * inv_v, r[2] * inv_v, r[3] * inv_v, r[4] * inv_v))
        return out

    def max_stable_dt(self, state: Sequence[State5], cfl: float = 0.5) -> float:
        """Compute global explicit CFL-limited time step."""
        mesh = self.mesh
        dt_min = math.inf
        gamma = self.gamma
        for cid in range(mesh.n_cells):
            _, vel, _, a = conservative_to_primitive(state[cid], gamma)
            sig = 0.0
            for fid, _ in mesh.cell_faces[cid]:
                un = abs(_dot(vel, mesh.face_normals[fid]))
                sig += mesh.face_areas[fid] * (un + a)
            if sig > 1e-30:
                dt_min = min(dt_min, mesh.cell_volumes[cid] / sig)
        return float(cfl) * dt_min

    def step(
        self,
        state: Sequence[State5],
        dt: float,
        boundary_conditions: Mapping[str, Mapping[str, Any]] | None = None,
    ) -> list[State5]:
        """Advance conservative state by one explicit forward-Euler HLLC step."""
        rhs = self.compute_residual(state, boundary_conditions)
        return [
            (
                u[0] + dt * r[0],
                u[1] + dt * r[1],
                u[2] + dt * r[2],
                u[3] + dt * r[3],
                u[4] + dt * r[4],
            )
            for u, r in zip(state, rhs)
        ]

    def advance(
        self,
        initial_state: Sequence[State5],
        t_end: float,
        *,
        cfl: float = 0.5,
        boundary_conditions: Mapping[str, Mapping[str, Any]] | None = None,
        max_steps: int = 10000,
    ) -> tuple[list[State5], float, int]:
        """Integrate from `t = 0` to `t_end` using adaptive CFL stepping."""
        state = list(initial_state)
        t = 0.0
        steps = 0
        while t < t_end - 1e-15 and steps < max_steps:
            dt = self.max_stable_dt(state, cfl=cfl)
            if t + dt > t_end:
                dt = t_end - t
            state = self.step(state, dt, boundary_conditions)
            t += dt
            steps += 1
        return (state, t, steps)


def exact_sod_solution(
    x: float,
    t: float,
    *,
    x0: float = 0.5,
    gamma: float = 1.4,
    left: tuple[float, float, float] = (1.0, 0.0, 1.0),
    right: tuple[float, float, float] = (0.125, 0.0, 0.1),
) -> tuple[float, float, float]:
    """Return exact 1D Sod shock tube `(rho, u, p)` at `(x, t)` via Newton star-region solve."""
    rl, ul, pl = left
    rr, ur, pr = right
    if t <= 0.0:
        return left if x < x0 else right
    al = math.sqrt(gamma * pl / rl)
    ar = math.sqrt(gamma * pr / rr)
    gm1 = gamma - 1.0
    gp1 = gamma + 1.0

    def f_and_df(p: float, rk: float, pk: float, ak: float) -> tuple[float, float]:
        if p > pk:
            ak_c = 2.0 / (gp1 * rk)
            bk_c = gm1 / gp1 * pk
            q = math.sqrt(ak_c / (p + bk_c))
            f = (p - pk) * q
            df = q * (1.0 - 0.5 * (p - pk) / (p + bk_c))
        else:
            pratio = p / pk
            f = (2.0 * ak / gm1) * (pratio ** (gm1 / (2.0 * gamma)) - 1.0)
            df = (1.0 / (rk * ak)) * (pratio ** (-gp1 / (2.0 * gamma)))
        return (f, df)

    p_star = 0.5 * (pl + pr)
    for _ in range(50):
        fl, dfl = f_and_df(p_star, rl, pl, al)
        fr, dfr = f_and_df(p_star, rr, pr, ar)
        g_val = fl + fr + (ur - ul)
        dg_val = dfl + dfr
        p_new = max(1e-12, p_star - g_val / dg_val)
        if abs(p_new - p_star) <= 1e-12 * max(1.0, p_star):
            p_star = p_new
            break
        p_star = p_new

    fl, _ = f_and_df(p_star, rl, pl, al)
    fr, _ = f_and_df(p_star, rr, pr, ar)
    u_star = 0.5 * (ul + ur) + 0.5 * (fr - fl)
    s = (x - x0) / t

    if s <= u_star:
        if p_star > pl:
            sl = ul - al * math.sqrt((gp1 / (2.0 * gamma)) * (p_star / pl) + gm1 / (2.0 * gamma))
            if s <= sl:
                return (rl, ul, pl)
            rho_sl = rl * ((p_star / pl + gm1 / gp1) / ((gm1 / gp1) * (p_star / pl) + 1.0))
            return (rho_sl, u_star, p_star)
        shl = ul - al
        if s <= shl:
            return (rl, ul, pl)
        asl = al * (p_star / pl) ** (gm1 / (2.0 * gamma))
        stl = u_star - asl
        if s > stl:
            return (rl * (p_star / pl) ** (1.0 / gamma), u_star, p_star)
        u_fan = (2.0 / gp1) * (al + 0.5 * gm1 * ul + s)
        c_fan = (2.0 / gp1) * (al + 0.5 * gm1 * (ul - s))
        fac = c_fan / al
        return (rl * fac ** (2.0 / gm1), u_fan, pl * fac ** (2.0 * gamma / gm1))

    if p_star > pr:
        sr = ur + ar * math.sqrt((gp1 / (2.0 * gamma)) * (p_star / pr) + gm1 / (2.0 * gamma))
        if s >= sr:
            return (rr, ur, pr)
        rho_sr = rr * ((p_star / pr + gm1 / gp1) / ((gm1 / gp1) * (p_star / pr) + 1.0))
        return (rho_sr, u_star, p_star)
    shr = ur + ar
    if s >= shr:
        return (rr, ur, pr)
    asr = ar * (p_star / pr) ** (gm1 / (2.0 * gamma))
    str_ = u_star + asr
    if s < str_:
        return (rr * (p_star / pr) ** (1.0 / gamma), u_star, p_star)
    u_fan = (2.0 / gp1) * (-ar + 0.5 * gm1 * ur + s)
    c_fan = (2.0 / gp1) * (ar - 0.5 * gm1 * (ur - s))
    fac = c_fan / ar
    return (rr * fac ** (2.0 / gm1), u_fan, pr * fac ** (2.0 * gamma / gm1))


def export_openfoam_case(
    mesh: UnstructuredMesh3D,
    out_dir: str | Path,
    *,
    U: Sequence[Vec3] | None = None,
    p: Sequence[float] | None = None,
    nu: float = 1e-3,
    end_time: float = 1.0,
    delta_t: float = 0.01,
) -> dict[str, Any]:
    """Write native OpenFOAM ASCII `constant/polyMesh/*`, `0/{U,p}`, `system/*`, and `case.foam`."""
    root = Path(out_dir)
    for sub in ("constant/polyMesh", "0", "system"):
        (root / sub).mkdir(parents=True, exist_ok=True)

    n_points = len(mesh.nodes)
    n_cells = mesh.n_cells
    n_faces = mesh.n_faces
    n_internal = mesh.n_internal_faces
    note = (
        f'    note            "nPoints:{n_points} nCells:{n_cells} '
        f'nFaces:{n_faces} nInternalFaces:{n_internal}";\n'
    )

    def hdr_note(cls_name: str, obj_name: str) -> str:
        return _foam_header(cls_name, obj_name, "constant/polyMesh").replace(
            "    object      ", f"{note}    object      ", 1
        )

    pts_lines = "\n".join(f"({x:.15g} {y:.15g} {z:.15g})" for x, y, z in mesh.nodes)
    points_txt = (
        _foam_header("vectorField", "points", "constant/polyMesh")
        + f"{n_points}\n(\n{pts_lines}\n)\n\n"
        + "// ************************************************************************* //\n"
    )
    faces_lines = "\n".join(f"3({a} {b} {c})" for a, b, c in mesh.faces)
    faces_txt = (
        _foam_header("faceList", "faces", "constant/polyMesh")
        + f"{n_faces}\n(\n{faces_lines}\n)\n\n"
        + "// ************************************************************************* //\n"
    )
    owner_txt = (
        hdr_note("labelList", "owner")
        + f"{n_faces}\n(\n"
        + "\n".join(str(o) for o in mesh.owners)
        + "\n)\n\n// ************************************************************************* //\n"
    )
    nbr_txt = (
        hdr_note("labelList", "neighbour")
        + f"{n_internal}\n(\n"
        + "\n".join(str(nb) for nb in mesh.neighbours)
        + "\n)\n\n// ************************************************************************* //\n"
    )

    b_entries: list[str] = []
    for pname, patch in mesh.patches.items():
        extra = (
            "        inGroups        List<word> 1(wall);\n" if patch.patch_type == "wall" else ""
        )
        b_entries.append(
            f"    {pname}\n    {{\n"
            f"        type            {patch.patch_type};\n"
            f"{extra}"
            f"        nFaces          {patch.n_faces};\n"
            f"        startFace       {patch.start_face};\n"
            "    }"
        )
    boundary_txt = (
        _foam_header("polyBoundaryMesh", "boundary", "constant/polyMesh")
        + f"{len(mesh.patches)}\n(\n"
        + "\n".join(b_entries)
        + "\n)\n\n// ************************************************************************* //\n"
    )

    (root / "constant/polyMesh/points").write_text(points_txt, encoding="utf-8")
    (root / "constant/polyMesh/faces").write_text(faces_txt, encoding="utf-8")
    (root / "constant/polyMesh/owner").write_text(owner_txt, encoding="utf-8")
    (root / "constant/polyMesh/neighbour").write_text(nbr_txt, encoding="utf-8")
    (root / "constant/polyMesh/boundary").write_text(boundary_txt, encoding="utf-8")

    # 0/U
    if U is not None:
        if len(U) != n_cells:
            raise UnstructuredFVM3DError(f"U length {len(U)} != n_cells {n_cells}")
        u_internal = (
            f"nonuniform List<vector>\n{n_cells}\n(\n"
            + "\n".join(f"({v[0]:.15g} {v[1]:.15g} {v[2]:.15g})" for v in U)
            + "\n)"
        )
    else:
        u_internal = "uniform (0 0 0)"
    u_bc_entries: list[str] = []
    for pname, patch in mesh.patches.items():
        if patch.patch_type == "wall":
            u_bc_entries.append(f"    {pname}\n    {{\n        type            noSlip;\n    }}")
        else:
            u_bc_entries.append(
                f"    {pname}\n    {{\n        type            zeroGradient;\n    }}"
            )
    u_txt = (
        _foam_header("volVectorField", "U", "0")
        + "dimensions      [0 1 -1 0 0 0 0];\n\n"
        + f"internalField   {u_internal};\n\n"
        + "boundaryField\n{\n"
        + "\n".join(u_bc_entries)
        + "\n}\n"
    )
    (root / "0/U").write_text(u_txt, encoding="utf-8")

    # 0/p
    if p is not None:
        if len(p) != n_cells:
            raise UnstructuredFVM3DError(f"p length {len(p)} != n_cells {n_cells}")
        p_internal = (
            f"nonuniform List<scalar>\n{n_cells}\n(\n"
            + "\n".join(f"{float(v):.15g}" for v in p)
            + "\n)"
        )
    else:
        p_internal = "uniform 0"
    p_bc_entries = [
        f"    {pname}\n    {{\n        type            zeroGradient;\n    }}"
        for pname in mesh.patches
    ]
    p_txt = (
        _foam_header("volScalarField", "p", "0")
        + "dimensions      [0 2 -2 0 0 0 0];\n\n"
        + f"internalField   {p_internal};\n\n"
        + "boundaryField\n{\n"
        + "\n".join(p_bc_entries)
        + "\n}\n"
    )
    (root / "0/p").write_text(p_txt, encoding="utf-8")

    # system/controlDict, fvSchemes, fvSolution
    control_txt = (
        _foam_header("dictionary", "controlDict", "system")
        + "application     simpleFoam;\n"
        + "startFrom       startTime;\nstartTime       0;\n"
        + "stopAt          endTime;\n"
        + f"endTime         {end_time:g};\n"
        + f"deltaT          {delta_t:g};\n"
        + "writeControl    timeStep;\nwriteInterval   1;\n"
        + "writeFormat     ascii;\nwritePrecision  12;\n"
    )
    schemes_txt = (
        _foam_header("dictionary", "fvSchemes", "system")
        + "ddtSchemes      { default steadyState; }\n"
        + "gradSchemes     { default Gauss linear; }\n"
        + "divSchemes      { default none; div(phi,U) bounded Gauss upwind; }\n"
        + "laplacianSchemes { default Gauss linear corrected; }\n"
        + "interpolationSchemes { default linear; }\n"
        + "snGradSchemes   { default corrected; }\n"
    )
    solution_txt = (
        _foam_header("dictionary", "fvSolution", "system")
        + "solvers\n{\n"
        + "    p { solver GAMG; tolerance 1e-10; relTol 0.01; smoother GaussSeidel; }\n"
        + "    U { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-10; relTol 0.01; }\n"
        + "}\n"
        + "SIMPLE\n{\n"
        + "    nNonOrthogonalCorrectors 2;\n"
        + "    residualControl { p 1e-8; U 1e-8; }\n"
        + "}\n"
        + "relaxationFactors\n{\n"
        + "    fields { p 0.3; }\n"
        + "    equations { U 0.7; }\n"
        + "}\n"
    )
    transport_txt = (
        _foam_header("dictionary", "transportProperties", "constant")
        + f"nu              [0 2 -1 0 0 0 0] {nu:.15g};\n"
    )
    (root / "constant/transportProperties").write_text(transport_txt, encoding="utf-8")
    (root / "system/controlDict").write_text(control_txt, encoding="utf-8")
    (root / "system/fvSchemes").write_text(schemes_txt, encoding="utf-8")
    (root / "system/fvSolution").write_text(solution_txt, encoding="utf-8")
    (root / "case.foam").write_text("", encoding="utf-8")

    return {
        "out_dir": str(root),
        "n_points": n_points,
        "n_cells": n_cells,
        "n_faces": n_faces,
        "n_internal_faces": n_internal,
        "patches": list(mesh.patches.keys()),
    }


def _fmt_c_int(values: Sequence[int], per_line: int = 12) -> str:
    if not values:
        return "0"
    lines = [
        "    " + ", ".join(str(int(v)) for v in values[i : i + per_line])
        for i in range(0, len(values), per_line)
    ]
    return ",\n".join(lines)


def _fmt_c_double(values: Sequence[float], per_line: int = 6) -> str:
    if not values:
        return "0.0"
    lines = [
        "    " + ", ".join(f"{float(v):.17g}" for v in values[i : i + per_line])
        for i in range(0, len(values), per_line)
    ]
    return ",\n".join(lines)


def _build_cell_face_csr(mesh: UnstructuredMesh3D) -> tuple[list[int], list[int], list[float]]:
    indptr = [0] * (mesh.n_cells + 1)
    face_ids: list[int] = []
    signs: list[float] = []
    for cid in range(mesh.n_cells):
        for fid, sgn in mesh.cell_faces[cid]:
            face_ids.append(fid)
            signs.append(sgn)
        indptr[cid + 1] = len(face_ids)
    return (indptr, face_ids, signs)


def emit_unstructured_fvm3d_c99(
    mesh: UnstructuredMesh3D,
    *,
    mode: str = "hllc",
    gamma: float = 1.4,
    diffusivity: float = 1.0,
    state: Sequence[State5] | None = None,
    phi: Sequence[float] | None = None,
    boundary_phi: Mapping[int, float] | None = None,
    bench_repeats: int = 1,
) -> str:
    """Emit standalone ISO C99 + OpenMP unstructured face-loop kernel (`_Pragma` guarded)."""
    if mode not in ("hllc", "diffusion"):
        raise UnstructuredFVM3DError(f"mode must be 'hllc' or 'diffusion', got {mode!r}")
    repeats = max(1, int(bench_repeats))
    nc = mesh.n_cells
    nf = mesh.n_faces
    n_int = mesh.n_internal_faces

    c2f_ptr, c2f_id, c2f_sgn = _build_cell_face_csr(mesh)
    own = mesh.owners
    nbr_full = list(mesh.neighbours) + [-1] * (nf - n_int)
    area = mesh.face_areas
    inv_vol = [1.0 / v for v in mesh.cell_volumes]

    if mode == "hllc":
        if state is None:
            st = [primitive_to_conservative(1.0, (0.0, 0.0, 0.0), 1.0, gamma)] * nc
        else:
            st = list(state)
        u_flat = [val for row in st for val in row]
        nx_a = [n[0] for n in mesh.face_normals]
        ny_a = [n[1] for n in mesh.face_normals]
        nz_a = [n[2] for n in mesh.face_normals]
        t1x_a = [t[0][0] for t in mesh.face_tangents]
        t1y_a = [t[0][1] for t in mesh.face_tangents]
        t1z_a = [t[0][2] for t in mesh.face_tangents]
        t2x_a = [t[1][0] for t in mesh.face_tangents]
        t2y_a = [t[1][1] for t in mesh.face_tangents]
        t2z_a = [t[1][2] for t in mesh.face_tangents]

        return f"""#define _POSIX_C_SOURCE 200809L
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#ifdef _OPENMP
#include <omp.h>
#define FVM_OMP(x) _Pragma(#x)
#else
#define FVM_OMP(x)
#endif

static const int N_CELLS = {nc};
static const int N_FACES = {nf};
static const int N_INTERNAL = {n_int};
static const int BENCH_REPEATS = {repeats};
static const double GAMMA = {float(gamma):.17g};

static const int FACE_OWN[{nf}] = {{
{_fmt_c_int(own)}
}};
static const int FACE_NBR[{nf}] = {{
{_fmt_c_int(nbr_full)}
}};
static const double FACE_AREA[{nf}] = {{
{_fmt_c_double(area)}
}};
static const double CELL_INV_VOL[{nc}] = {{
{_fmt_c_double(inv_vol)}
}};
static const int C2F_PTR[{nc + 1}] = {{
{_fmt_c_int(c2f_ptr)}
}};
static const int C2F_ID[{len(c2f_id)}] = {{
{_fmt_c_int(c2f_id)}
}};
static const double C2F_SIGN[{len(c2f_sgn)}] = {{
{_fmt_c_double(c2f_sgn)}
}};
static const double NX[{nf}] = {{
{_fmt_c_double(nx_a)}
}};
static const double NY[{nf}] = {{
{_fmt_c_double(ny_a)}
}};
static const double NZ[{nf}] = {{
{_fmt_c_double(nz_a)}
}};
static const double T1X[{nf}] = {{
{_fmt_c_double(t1x_a)}
}};
static const double T1Y[{nf}] = {{
{_fmt_c_double(t1y_a)}
}};
static const double T1Z[{nf}] = {{
{_fmt_c_double(t1z_a)}
}};
static const double T2X[{nf}] = {{
{_fmt_c_double(t2x_a)}
}};
static const double T2Y[{nf}] = {{
{_fmt_c_double(t2y_a)}
}};
static const double T2Z[{nf}] = {{
{_fmt_c_double(t2z_a)}
}};
static const double STATE_IN[{5 * nc}] = {{
{_fmt_c_double(u_flat)}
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

static void hllc_face(int f, double *flux_buf) {{
    int own = FACE_OWN[f];
    int nbr = FACE_NBR[f];
    double nx = NX[f], ny = NY[f], nz = NZ[f];
    double t1x = T1X[f], t1y = T1Y[f], t1z = T1Z[f];
    double t2x = T2X[f], t2y = T2Y[f], t2z = T2Z[f];
    const double *ul = &STATE_IN[5 * own];
    double ur[5];
    if (f < N_INTERNAL) {{
        const double *un = &STATE_IN[5 * nbr];
        ur[0] = un[0]; ur[1] = un[1]; ur[2] = un[2]; ur[3] = un[3]; ur[4] = un[4];
    }} else {{
        double mn = ul[1] * nx + ul[2] * ny + ul[3] * nz;
        ur[0] = ul[0];
        ur[1] = ul[1] - 2.0 * mn * nx;
        ur[2] = ul[2] - 2.0 * mn * ny;
        ur[3] = ul[3] - 2.0 * mn * nz;
        ur[4] = ul[4];
    }}
    double rl = ul[0], rr = ur[0];
    double ir_l = 1.0 / rl, ir_r = 1.0 / rr;
    double vxl = ul[1] * ir_l, vyl = ul[2] * ir_l, vzl = ul[3] * ir_l;
    double vxr = ur[1] * ir_r, vyr = ur[2] * ir_r, vzr = ur[3] * ir_r;
    double pl = (GAMMA - 1.0) * (ul[4] - 0.5 * rl * (vxl * vxl + vyl * vyl + vzl * vzl));
    double pr = (GAMMA - 1.0) * (ur[4] - 0.5 * rr * (vxr * vxr + vyr * vyr + vzr * vzr));
    double al = sqrt(GAMMA * pl * ir_l);
    double ar = sqrt(GAMMA * pr * ir_r);

    double un_l = vxl * nx + vyl * ny + vzl * nz;
    double ut1_l = vxl * t1x + vyl * t1y + vzl * t1z;
    double ut2_l = vxl * t2x + vyl * t2y + vzl * t2z;
    double un_r = vxr * nx + vyr * ny + vzr * nz;
    double ut1_r = vxr * t1x + vyr * t1y + vzr * t1z;
    double ut2_r = vxr * t2x + vyr * t2y + vzr * t2z;

    double p_pvrs = 0.5 * (pl + pr) - 0.5 * (un_r - un_l) * 0.5 * (rl + rr) * 0.5 * (al + ar);
    double p_star = p_pvrs > 0.0 ? p_pvrs : 0.0;
    double gp1_2g = (GAMMA + 1.0) / (2.0 * GAMMA);
    double ql = p_star <= pl ? 1.0 : sqrt(1.0 + gp1_2g * (p_star / pl - 1.0));
    double qr = p_star <= pr ? 1.0 : sqrt(1.0 + gp1_2g * (p_star / pr - 1.0));
    double sl = un_l - al * ql;
    double sr = un_r + ar * qr;
    double denom = rl * (sl - un_l) - rr * (sr - un_r);
    double s_star = fabs(denom) <= 1.0e-30
        ? 0.5 * (un_l + un_r)
        : (pr - pl + rl * un_l * (sl - un_l) - rr * un_r * (sr - un_r)) / denom;

    double fr, fmn, fmt1, fmt2, fe;
    if (sl >= 0.0) {{
        fr = rl * un_l;
        fmn = fr * un_l + pl;
        fmt1 = fr * ut1_l;
        fmt2 = fr * ut2_l;
        fe = un_l * (ul[4] + pl);
    }} else if (sr <= 0.0) {{
        fr = rr * un_r;
        fmn = fr * un_r + pr;
        fmt1 = fr * ut1_r;
        fmt2 = fr * ut2_r;
        fe = un_r * (ur[4] + pr);
    }} else if (s_star >= 0.0) {{
        double fac = rl * (sl - un_l) / (sl - s_star);
        double u4 = fac * (ul[4] * ir_l + (s_star - un_l) * (s_star + pl / (rl * (sl - un_l))));
        fr = rl * un_l + sl * (fac - rl);
        fmn = (rl * un_l * un_l + pl) + sl * (fac * s_star - rl * un_l);
        fmt1 = (rl * un_l * ut1_l) + sl * (fac * ut1_l - rl * ut1_l);
        fmt2 = (rl * un_l * ut2_l) + sl * (fac * ut2_l - rl * ut2_l);
        fe = un_l * (ul[4] + pl) + sl * (u4 - ul[4]);
    }} else {{
        double fac = rr * (sr - un_r) / (sr - s_star);
        double u4 = fac * (ur[4] * ir_r + (s_star - un_r) * (s_star + pr / (rr * (sr - un_r))));
        fr = rr * un_r + sr * (fac - rr);
        fmn = (rr * un_r * un_r + pr) + sr * (fac * s_star - rr * un_r);
        fmt1 = (rr * un_r * ut1_r) + sr * (fac * ut1_r - rr * ut1_r);
        fmt2 = (rr * un_r * ut2_r) + sr * (fac * ut2_r - rr * ut2_r);
        fe = un_r * (ur[4] + pr) + sr * (u4 - ur[4]);
    }}
    double a = FACE_AREA[f];
    double *out = &flux_buf[5 * f];
    out[0] = a * fr;
    out[1] = a * (fmn * nx + fmt1 * t1x + fmt2 * t2x);
    out[2] = a * (fmn * ny + fmt1 * t1y + fmt2 * t2y);
    out[3] = a * (fmn * nz + fmt1 * t1z + fmt2 * t2z);
    out[4] = a * fe;
}}

int main(int argc, char **argv) {{
    double *flux_buf = (double *)malloc((size_t)(5 * N_FACES) * sizeof(double));
    double *res = (double *)malloc((size_t)(5 * N_CELLS) * sizeof(double));
    double t0, t1;
    int rep;
    if (!flux_buf || !res) {{
        free(flux_buf);
        free(res);
        fprintf(stderr, "allocation failed\\n");
        return 1;
    }}
    t0 = wall_seconds();
    FVM_OMP(omp parallel private(rep))
    {{
        for (rep = 0; rep < BENCH_REPEATS; ++rep) {{
            int f;
            int c;
            FVM_OMP(omp for schedule(static))
            for (f = 0; f < N_FACES; ++f) {{
                hllc_face(f, flux_buf);
            }}
            FVM_OMP(omp for schedule(static))
            for (c = 0; c < N_CELLS; ++c) {{
                double acc[5] = {{0.0, 0.0, 0.0, 0.0, 0.0}};
                int s = C2F_PTR[c];
                int e = C2F_PTR[c + 1];
                int j;
                int k;
                double inv_v = CELL_INV_VOL[c];
                for (j = s; j < e; ++j) {{
                    int fid = C2F_ID[j];
                    double sgn = -C2F_SIGN[j];
                    const double *fl = &flux_buf[5 * fid];
                    for (k = 0; k < 5; ++k) {{
                        acc[k] += sgn * fl[k];
                    }}
                }}
                for (k = 0; k < 5; ++k) {{
                    res[5 * c + k] = acc[k] * inv_v;
                }}
            }}
        }}
    }}
    t1 = wall_seconds();
    if (argc > 1) {{
        int c;
        FILE *fp = fopen(argv[1], "w");
        if (!fp) {{
            free(flux_buf);
            free(res);
            return 2;
        }}
        for (c = 0; c < 5 * N_CELLS; ++c) {{
            fprintf(fp, "%.17g\\n", res[c]);
        }}
        fclose(fp);
    }}
#ifdef _OPENMP
    printf("OPENMP=1\\n");
#else
    printf("OPENMP=0\\n");
#endif
    printf("THREADS=%d\\n", active_threads());
    printf("ELAPSED_S=%.17g\\n", t1 - t0);
    printf("REPEATS=%d\\n", BENCH_REPEATS);
    free(flux_buf);
    free(res);
    return 0;
}}
"""

    # Diffusion face-loop kernel (orthogonal + non-orthogonal correction).
    phi_vec = [0.0] * nc if phi is None else [float(v) for v in phi]
    bmap = boundary_phi or {}
    has_bc = [1 if fid in bmap else 0 for fid in range(nf)]
    phi_bc = [float(bmap.get(fid, 0.0)) for fid in range(nf)]
    e_over_d = [mesh.e_mag[f] / mesh.d_pn_mag[f] for f in range(nf)]
    tx_a = [t[0] for t in mesh.t_vec]
    ty_a = [t[1] for t in mesh.t_vec]
    tz_a = [t[2] for t in mesh.t_vec]
    grads = least_squares_gradient(mesh, phi_vec, bmap)
    g_flat = [val for g in grads for val in g]
    fx_a = mesh.fx

    return f"""#define _POSIX_C_SOURCE 200809L
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#ifdef _OPENMP
#include <omp.h>
#define FVM_OMP(x) _Pragma(#x)
#else
#define FVM_OMP(x)
#endif

static const int N_CELLS = {nc};
static const int N_FACES = {nf};
static const int N_INTERNAL = {n_int};
static const int BENCH_REPEATS = {repeats};
static const double DIFF_K = {float(diffusivity):.17g};

static const int FACE_OWN[{nf}] = {{
{_fmt_c_int(own)}
}};
static const int FACE_NBR[{nf}] = {{
{_fmt_c_int(nbr_full)}
}};
static const int HAS_BC[{nf}] = {{
{_fmt_c_int(has_bc)}
}};
static const double PHI_BC[{nf}] = {{
{_fmt_c_double(phi_bc)}
}};
static const double E_OVER_D[{nf}] = {{
{_fmt_c_double(e_over_d)}
}};
static const double FX_W[{nf}] = {{
{_fmt_c_double(fx_a)}
}};
static const double TX[{nf}] = {{
{_fmt_c_double(tx_a)}
}};
static const double TY[{nf}] = {{
{_fmt_c_double(ty_a)}
}};
static const double TZ[{nf}] = {{
{_fmt_c_double(tz_a)}
}};
static const int C2F_PTR[{nc + 1}] = {{
{_fmt_c_int(c2f_ptr)}
}};
static const int C2F_ID[{len(c2f_id)}] = {{
{_fmt_c_int(c2f_id)}
}};
static const double C2F_SIGN[{len(c2f_sgn)}] = {{
{_fmt_c_double(c2f_sgn)}
}};
static const double PHI_IN[{nc}] = {{
{_fmt_c_double(phi_vec)}
}};
static const double GRAD_IN[{3 * nc}] = {{
{_fmt_c_double(g_flat)}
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

int main(int argc, char **argv) {{
    double *flux_buf = (double *)malloc((size_t)N_FACES * sizeof(double));
    double *res = (double *)malloc((size_t)N_CELLS * sizeof(double));
    double t0, t1;
    int rep;
    if (!flux_buf || !res) {{
        free(flux_buf);
        free(res);
        return 1;
    }}
    t0 = wall_seconds();
    FVM_OMP(omp parallel private(rep))
    {{
        for (rep = 0; rep < BENCH_REPEATS; ++rep) {{
            int f;
            int c;
            FVM_OMP(omp for schedule(static))
            for (f = 0; f < N_FACES; ++f) {{
                int own = FACE_OWN[f];
                if (f < N_INTERNAL) {{
                    int nbr = FACE_NBR[f];
                    double w = FX_W[f];
                    double gx = w * GRAD_IN[3 * own] + (1.0 - w) * GRAD_IN[3 * nbr];
                    double gy = w * GRAD_IN[3 * own + 1] + (1.0 - w) * GRAD_IN[3 * nbr + 1];
                    double gz = w * GRAD_IN[3 * own + 2] + (1.0 - w) * GRAD_IN[3 * nbr + 2];
                    double orth = E_OVER_D[f] * (PHI_IN[nbr] - PHI_IN[own]);
                    double nono = TX[f] * gx + TY[f] * gy + TZ[f] * gz;
                    flux_buf[f] = DIFF_K * (orth + nono);
                }} else if (HAS_BC[f]) {{
                    double orth = E_OVER_D[f] * (PHI_BC[f] - PHI_IN[own]);
                    double nono = TX[f] * GRAD_IN[3 * own] + TY[f] * GRAD_IN[3 * own + 1]
                        + TZ[f] * GRAD_IN[3 * own + 2];
                    flux_buf[f] = DIFF_K * (orth + nono);
                }} else {{
                    flux_buf[f] = 0.0;
                }}
            }}
            FVM_OMP(omp for schedule(static))
            for (c = 0; c < N_CELLS; ++c) {{
                double acc = 0.0;
                int s = C2F_PTR[c];
                int e = C2F_PTR[c + 1];
                int j;
                for (j = s; j < e; ++j) {{
                    acc += C2F_SIGN[j] * flux_buf[C2F_ID[j]];
                }}
                res[c] = acc;
            }}
        }}
    }}
    t1 = wall_seconds();
    if (argc > 1) {{
        int c;
        FILE *fp = fopen(argv[1], "w");
        if (!fp) {{
            free(flux_buf);
            free(res);
            return 2;
        }}
        for (c = 0; c < N_CELLS; ++c) {{
            fprintf(fp, "%.17g\\n", res[c]);
        }}
        fclose(fp);
    }}
#ifdef _OPENMP
    printf("OPENMP=1\\n");
#else
    printf("OPENMP=0\\n");
#endif
    printf("THREADS=%d\\n", active_threads());
    printf("ELAPSED_S=%.17g\\n", t1 - t0);
    printf("REPEATS=%d\\n", BENCH_REPEATS);
    free(flux_buf);
    free(res);
    return 0;
}}
"""


def compile_and_run_unstructured_fvm3d_c99(
    mesh: UnstructuredMesh3D,
    *,
    mode: str = "hllc",
    gamma: float = 1.4,
    diffusivity: float = 1.0,
    state: Sequence[State5] | None = None,
    phi: Sequence[float] | None = None,
    boundary_phi: Mapping[int, float] | None = None,
    use_openmp: bool = True,
    num_threads: int | None = None,
    bench_repeats: int = 1,
    compiler: str = "clang",
    reference: Sequence[float] | None = None,
    allow_serial_fallback: bool = True,
) -> dict[str, Any]:
    """Emit, compile (`-O3 -std=c99 -Wall -Wextra`), and run unstructured C99/OpenMP kernel."""
    compiler_path = shutil.which(compiler)
    if compiler_path is None:
        raise UnstructuredFVM3DError(f"C compiler {compiler!r} not found on PATH")

    c_source = emit_unstructured_fvm3d_c99(
        mesh,
        mode=mode,
        gamma=gamma,
        diffusivity=diffusivity,
        state=state,
        phi=phi,
        boundary_phi=boundary_phi,
        bench_repeats=bench_repeats,
    )

    omp_cflags: list[str] = []
    omp_ldflags: list[str] = []
    openmp_enabled = False
    if use_openmp:
        c_flags, ld_flags, found_libomp = detect_openmp_flags(compiler_path)
        if found_libomp or "gcc" in Path(compiler_path).name.lower():
            omp_cflags = c_flags
            omp_ldflags = ld_flags
            openmp_enabled = True
        elif not allow_serial_fallback:
            raise UnstructuredFVM3DError("OpenMP runtime (libomp) not found")

    with tempfile.TemporaryDirectory(prefix="unstructured_fvm3d_c99_") as tmp:
        tmp_dir = Path(tmp)
        c_path = tmp_dir / "fvm3d_kernel.c"
        exe_path = tmp_dir / "fvm3d_kernel"
        out_path = tmp_dir / "out.txt"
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
        if comp.returncode != 0 and use_openmp and allow_serial_fallback and openmp_enabled:
            openmp_enabled = False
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
            raise UnstructuredFVM3DError(
                f"C99 compilation failed (exit {comp.returncode}):\n{comp.stderr}"
            )

        env = os.environ.copy()
        if num_threads is not None:
            env["OMP_NUM_THREADS"] = str(max(1, int(num_threads)))

        run_proc = subprocess.run(
            [str(exe_path), str(out_path)],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        if run_proc.returncode != 0:
            raise UnstructuredFVM3DError(
                f"C99 executable failed (exit {run_proc.returncode}): {run_proc.stderr}"
            )

        meta: dict[str, str] = {}
        for line in run_proc.stdout.splitlines():
            if "=" in line:
                key, val = line.split("=", 1)
                meta[key.strip()] = val.strip()

        values = [float(line) for line in out_path.read_text(encoding="utf-8").splitlines() if line]
        elapsed_s = float(meta["ELAPSED_S"])
        repeats = int(meta.get("REPEATS", str(max(1, int(bench_repeats)))))

        max_abs_diff: float | None = None
        max_rel_diff: float | None = None
        if reference is not None:
            if len(reference) != len(values):
                raise UnstructuredFVM3DError(
                    f"reference length {len(reference)} != C99 output length {len(values)}"
                )
            max_abs_diff = max(abs(a - b) for a, b in zip(values, reference))
            ref_scale = max((abs(b) for b in reference), default=0.0)
            max_rel_diff = max_abs_diff / max(ref_scale, 1e-30)

        return {
            "values": values,
            "elapsed_s": elapsed_s,
            "avg_elapsed_s": elapsed_s / max(1, repeats),
            "openmp_enabled": meta.get("OPENMP", "0") == "1",
            "num_threads": int(meta.get("THREADS", "1")),
            "compiler": compiler_path,
            "compiler_warnings": comp.stderr.strip(),
            "c_source": c_source,
            "max_abs_diff": max_abs_diff,
            "max_rel_diff": max_rel_diff,
        }


def to_vtu(
    mesh: UnstructuredMesh3D,
    path: str | Path,
    *,
    cell_fields: Mapping[str, Sequence[Any]] | None = None,
    point_fields: Mapping[str, Sequence[Any]] | None = None,
) -> Path:
    """Module-level convenience wrapper for `mesh.to_vtu(...)`."""
    return mesh.to_vtu(path, cell_fields=cell_fields, point_fields=point_fields)


__all__ = [
    "BoundaryPatch",
    "DiffusionResult3D",
    "SimpleResult3D",
    "State5",
    "TIER",
    "UnstructuredCompressibleFVM3D",
    "UnstructuredDiffusionFVM3D",
    "UnstructuredFVM3DError",
    "UnstructuredIncompressibleFVM3D",
    "UnstructuredMesh3D",
    "compile_and_run_unstructured_fvm3d_c99",
    "conservative_to_primitive",
    "emit_unstructured_fvm3d_c99",
    "exact_sod_solution",
    "export_openfoam_case",
    "green_gauss_gradient",
    "hllc_flux_3d",
    "least_squares_gradient",
    "primitive_to_conservative",
    "to_vtu",
]
