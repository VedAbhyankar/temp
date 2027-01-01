"""Pure-Python 3D adaptive tetrahedral mesher and P1 Galerkin FEM solver.

Standard library only; zero numpy, scipy, or ctypes dependencies (A0.49).
Provides:
  - exact-sign orient3d and positive-volume guarantees on every tetrahedron;
  - AdaptiveTetMesh3D: Kuhn structured-box and SDF-conforming mesh generation,
    Rivara-style longest-edge bisection with zero hanging nodes, dihedral and
    radius-ratio quality metrics, boundary face extraction, and .msh v4.1 /
    .vtu / .obj / .glb / .usda export helpers;
  - FEMSolver3D: 3D P1 tetrahedral Poisson/Laplace solver with Jacobi-PCG and
    4-point Gauss quadrature for O(h^2) L2 convergence verification.
"""

from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
import heapq
import math
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Sequence

TIER = (10, "")

Vec3 = tuple[float, float, float]
Tet = tuple[int, int, int, int]
Face = tuple[int, int, int]
Edge = tuple[int, int]

# Barycentric 4-point symmetric Gauss quadrature rule (exact through degree 2).
_SQRT5 = math.sqrt(5.0)
_GAUSS_A = (5.0 + 3.0 * _SQRT5) / 20.0
_GAUSS_B = (5.0 - _SQRT5) / 20.0
_TET_GAUSS_4: tuple[tuple[float, float, float, float], ...] = (
    (_GAUSS_A, _GAUSS_B, _GAUSS_B, _GAUSS_B),
    (_GAUSS_B, _GAUSS_A, _GAUSS_B, _GAUSS_B),
    (_GAUSS_B, _GAUSS_B, _GAUSS_A, _GAUSS_B),
    (_GAUSS_B, _GAUSS_B, _GAUSS_B, _GAUSS_A),
)

# Outward-oriented local face vertex triples for a positive-volume tet (0, 1, 2, 3).
_TET_FACES_LOCAL: tuple[tuple[int, int, int], ...] = (
    (1, 2, 3),  # opposite vertex 0
    (0, 3, 2),  # opposite vertex 1
    (0, 1, 3),  # opposite vertex 2
    (0, 2, 1),  # opposite vertex 3
)

# Six local edges of a tetrahedron (u, v).
_TET_EDGES_LOCAL: tuple[tuple[int, int], ...] = (
    (0, 1),
    (0, 2),
    (0, 3),
    (1, 2),
    (1, 3),
    (2, 3),
)

# Six Kuhn (Freudenthal) tetrahedra partitioning a unit hex cell along (000 -> 111).
_KUHN_TETS: tuple[tuple[int, int, int, int], ...] = (
    (0, 1, 3, 7),
    (0, 1, 5, 7),
    (0, 2, 3, 7),
    (0, 2, 6, 7),
    (0, 4, 5, 7),
    (0, 4, 6, 7),
)


def _sub(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _dot(a: Vec3, b: Vec3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a: Vec3, b: Vec3) -> Vec3:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _norm(a: Vec3) -> float:
    return math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])


def _dist2(a: Vec3, b: Vec3) -> float:
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    dz = a[2] - b[2]
    return dx * dx + dy * dy + dz * dz


def _orient3d_exact(a: Vec3, b: Vec3, c: Vec3, d: Vec3) -> Fraction:
    """Exact rational determinant det([b - a, c - a, d - a])."""
    ax, ay, az = Fraction(a[0]), Fraction(a[1]), Fraction(a[2])
    bax, bay, baz = Fraction(b[0]) - ax, Fraction(b[1]) - ay, Fraction(b[2]) - az
    cax, cay, caz = Fraction(c[0]) - ax, Fraction(c[1]) - ay, Fraction(c[2]) - az
    dax, day, daz = Fraction(d[0]) - ax, Fraction(d[1]) - ay, Fraction(d[2]) - az
    return (
        bax * (cay * daz - caz * day)
        - bay * (cax * daz - caz * dax)
        + baz * (cax * day - cay * dax)
    )


def orient3d(a: Vec3, b: Vec3, c: Vec3, d: Vec3) -> float:
    """Return det([b - a, c - a, d - a]) with exact Fraction fallback near coplanarity."""
    bax, bay, baz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    cax, cay, caz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    dax, day, daz = d[0] - a[0], d[1] - a[1], d[2] - a[2]
    det = (
        bax * (cay * daz - caz * day)
        + bay * (caz * dax - cax * daz)
        + baz * (cax * day - cay * dax)
    )
    # Conservative Shewchuk-style error bound; fall back to exact Fraction arithmetic inside it.
    permanent = (
        (abs(bax) + abs(bay) + abs(baz))
        * (abs(cax) + abs(cay) + abs(caz))
        * (abs(dax) + abs(day) + abs(daz))
    )
    err_bound = 1e-12 * permanent
    if abs(det) > err_bound:
        return det
    exact = _orient3d_exact(a, b, c, d)
    if exact == 0:
        return 0.0
    val = float(exact)
    if val == 0.0:
        return math.copysign(1e-300, float(exact > 0) - 0.5)
    return val


def tet_volume(a: Vec3, b: Vec3, c: Vec3, d: Vec3) -> float:
    """Return signed volume orient3d(a, b, c, d) / 6."""
    return orient3d(a, b, c, d) / 6.0


def ensure_positive_volume(tet: Tet, nodes: Sequence[Vec3]) -> Tet:
    """Return a positively oriented permutation of tet, or raise ValueError if degenerate."""
    i, j, k, l_idx = tet
    s = orient3d(nodes[i], nodes[j], nodes[k], nodes[l_idx])
    if s > 0.0:
        return (i, j, k, l_idx)
    if s < 0.0:
        return (i, k, j, l_idx)
    raise ValueError(f"degenerate zero-volume tetrahedron: {tet}")


def _edge_key_pair(u: int, v: int) -> Edge:
    return (u, v) if u < v else (v, u)


def _circumradius(a: Vec3, b: Vec3, c: Vec3, d: Vec3) -> float:
    """Compute circumradius of a non-degenerate tetrahedron via 3x3 linear solve."""
    ba = _sub(b, a)
    ca = _sub(c, a)
    da = _sub(d, a)
    rhs0 = 0.5 * _dot(ba, ba)
    rhs1 = 0.5 * _dot(ca, ca)
    rhs2 = 0.5 * _dot(da, da)
    n0 = _cross(ca, da)
    n1 = _cross(da, ba)
    n2 = _cross(ba, ca)
    det = _dot(ba, n0)
    if abs(det) <= 1e-30:
        return math.inf
    ux = (rhs0 * n0[0] + rhs1 * n1[0] + rhs2 * n2[0]) / det
    uy = (rhs0 * n0[1] + rhs1 * n1[1] + rhs2 * n2[1]) / det
    uz = (rhs0 * n0[2] + rhs1 * n1[2] + rhs2 * n2[2]) / det
    return math.sqrt(ux * ux + uy * uy + uz * uz)


def tet_quality(a: Vec3, b: Vec3, c: Vec3, d: Vec3) -> dict[str, Any]:
    """Compute volume, edge lengths, radius ratio, and 6 dihedral angles for one tet."""
    pts = (a, b, c, d)
    vol = tet_volume(a, b, c, d)
    abs_vol = abs(vol)
    edge_lens = [_norm(_sub(pts[u], pts[v])) for u, v in _TET_EDGES_LOCAL]
    l_min = min(edge_lens)
    l_max = max(edge_lens)

    # Outward normals for each of the 4 faces (assume positive orientation for sign).
    face_normals: list[Vec3] = []
    area_sum = 0.0
    if vol < 0.0:
        pts_o = (a, c, b, d)
    else:
        pts_o = pts
    for f0, f1, f2 in _TET_FACES_LOCAL:
        n_vec = _cross(_sub(pts_o[f1], pts_o[f0]), _sub(pts_o[f2], pts_o[f0]))
        mag = _norm(n_vec)
        area_sum += 0.5 * mag
        if mag > 1e-30:
            face_normals.append((n_vec[0] / mag, n_vec[1] / mag, n_vec[2] / mag))
        else:
            face_normals.append((0.0, 0.0, 0.0))

    if area_sum <= 1e-30 or abs_vol <= 1e-30:
        return {
            "volume": vol,
            "min_edge": l_min,
            "max_edge": l_max,
            "radius_ratio": 0.0,
            "aspect_ratio": math.inf,
            "dihedrals_deg": (0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
            "min_dihedral_deg": 0.0,
            "max_dihedral_deg": 180.0,
        }

    inradius = 3.0 * abs_vol / area_sum
    circ = _circumradius(a, b, c, d)
    radius_ratio = 0.0 if not math.isfinite(circ) or circ <= 1e-30 else (3.0 * inradius / circ)
    aspect_ratio = l_max / max(1e-30, inradius)

    angles: list[float] = []
    for fi in range(4):
        ni = face_normals[fi]
        for fj in range(fi + 1, 4):
            nj = face_normals[fj]
            cos_val = max(-1.0, min(1.0, -_dot(ni, nj)))
            angles.append(math.degrees(math.acos(cos_val)))
    return {
        "volume": vol,
        "min_edge": l_min,
        "max_edge": l_max,
        "radius_ratio": max(0.0, min(1.0, radius_ratio)),
        "aspect_ratio": aspect_ratio,
        "dihedrals_deg": tuple(angles),
        "min_dihedral_deg": min(angles),
        "max_dihedral_deg": max(angles),
    }


def _eval_sdf(sdf: Any, x: float, y: float, z: float) -> float:
    if callable(sdf):
        return float(sdf(x, y, z))
    return float(sdf.distance(x, y, z))


def _sdf_gradient(sdf: Any, p: Vec3, eps: float) -> Vec3:
    x, y, z = p
    inv = 0.5 / max(1e-12, eps)
    gx = (_eval_sdf(sdf, x + eps, y, z) - _eval_sdf(sdf, x - eps, y, z)) * inv
    gy = (_eval_sdf(sdf, x, y + eps, z) - _eval_sdf(sdf, x, y - eps, z)) * inv
    gz = (_eval_sdf(sdf, x, y, z + eps) - _eval_sdf(sdf, x, y, z - eps)) * inv
    return (gx, gy, gz)


class AdaptiveTetMesh3D:
    """3D conforming tetrahedral mesh with exact positive volume and Rivara LEB refinement."""

    def __init__(
        self,
        nodes: Sequence[Vec3],
        tets: Sequence[Tet],
        *,
        enforce_orientation: bool = True,
    ) -> None:
        self.nodes: list[Vec3] = [(float(p[0]), float(p[1]), float(p[2])) for p in nodes]
        if enforce_orientation:
            self.tets: list[Tet] = [
                ensure_positive_volume((int(t[0]), int(t[1]), int(t[2]), int(t[3])), self.nodes)
                for t in tets
            ]
        else:
            self.tets = [(int(t[0]), int(t[1]), int(t[2]), int(t[3])) for t in tets]
        self._boundary_faces_cache: list[Face] | None = None
        self._boundary_nodes_cache: set[int] | None = None

    def _invalidate_cache(self) -> None:
        self._boundary_faces_cache = None
        self._boundary_nodes_cache = None

    @classmethod
    def box(
        cls,
        bounds: tuple[Vec3, Vec3] = ((0.0, 0.0, 0.0), (1.0, 1.0, 1.0)),
        subdivisions: tuple[int, int, int] | int = 4,
    ) -> "AdaptiveTetMesh3D":
        """Build a conforming Kuhn-decomposed tetrahedral box mesh."""
        if isinstance(subdivisions, int):
            nx = ny = nz = max(1, int(subdivisions))
        else:
            nx, ny, nz = (max(1, int(s)) for s in subdivisions)
        (x0, y0, z0), (x1, y1, z1) = bounds
        dx = (float(x1) - float(x0)) / nx
        dy = (float(y1) - float(y0)) / ny
        dz = (float(z1) - float(z0)) / nz
        if dx <= 0.0 or dy <= 0.0 or dz <= 0.0:
            raise ValueError(f"box bounds must have positive extent: {bounds}")

        def nid(i: int, j: int, k: int) -> int:
            return (k * (ny + 1) + j) * (nx + 1) + i

        nodes: list[Vec3] = []
        for k in range(nz + 1):
            z = float(z0) + k * dz
            for j in range(ny + 1):
                y = float(y0) + j * dy
                for i in range(nx + 1):
                    x = float(x0) + i * dx
                    nodes.append((x, y, z))

        tets: list[Tet] = []
        for k in range(nz):
            for j in range(ny):
                for i in range(nx):
                    corners = (
                        nid(i, j, k),
                        nid(i + 1, j, k),
                        nid(i, j + 1, k),
                        nid(i + 1, j + 1, k),
                        nid(i, j, k + 1),
                        nid(i + 1, j, k + 1),
                        nid(i, j + 1, k + 1),
                        nid(i + 1, j + 1, k + 1),
                    )
                    for a, b, c, d in _KUHN_TETS:
                        tets.append(
                            ensure_positive_volume(
                                (corners[a], corners[b], corners[c], corners[d]), nodes
                            )
                        )
        return cls(nodes, tets, enforce_orientation=False)

    @classmethod
    def from_sdf(
        cls,
        sdf: Any,
        bounds: tuple[Vec3, Vec3],
        subdivisions: tuple[int, int, int] | int = 6,
        *,
        refine_passes: int = 1,
        project_boundary: bool = True,
        project_steps: int = 4,
        min_dihedral_floor_deg: float = 10.0,
        max_tets: int = 150_000,
    ) -> "AdaptiveTetMesh3D":
        """Generate an SDF-conforming positive-volume tetrahedral mesh inside bounds."""
        mesh = cls.box(bounds, subdivisions)
        for _ in range(max(0, int(refine_passes))):
            mesh.refine_near_sdf(sdf, max_passes=1, max_tets=max_tets)

        kept: list[Tet] = []
        for tet in mesh.tets:
            cx, cy, cz = mesh.centroid(tet)
            if _eval_sdf(sdf, cx, cy, cz) <= 0.0:
                kept.append(tet)
        if not kept:
            raise ValueError("SDF encloses no tetrahedra within the provided bounds")

        mesh = mesh._compact_subset(kept)
        if project_boundary:
            mesh._project_boundary_to_sdf(
                sdf, steps=project_steps, min_dihedral_floor_deg=min_dihedral_floor_deg
            )
        return mesh

    def _compact_subset(self, tets: Sequence[Tet]) -> "AdaptiveTetMesh3D":
        remap: dict[int, int] = {}
        new_nodes: list[Vec3] = []
        new_tets: list[Tet] = []
        for tet in tets:
            mapped: list[int] = []
            for idx in tet:
                if idx not in remap:
                    remap[idx] = len(new_nodes)
                    new_nodes.append(self.nodes[idx])
                mapped.append(remap[idx])
            new_tets.append((mapped[0], mapped[1], mapped[2], mapped[3]))
        return AdaptiveTetMesh3D(new_nodes, new_tets, enforce_orientation=False)

    def _project_boundary_to_sdf(
        self, sdf: Any, *, steps: int = 4, min_dihedral_floor_deg: float = 10.0
    ) -> None:
        bnodes = self.boundary_nodes()
        if not bnodes:
            return
        inc_tets: dict[int, list[int]] = defaultdict(list)
        for tid, tet in enumerate(self.tets):
            for idx in tet:
                if idx in bnodes:
                    inc_tets[idx].append(tid)

        # Estimate local edge scale for finite-difference SDF gradients.
        local_h: dict[int, float] = {}
        for nid in bnodes:
            lengths: list[float] = []
            for tid in inc_tets[nid]:
                tet = self.tets[tid]
                for u, v in _TET_EDGES_LOCAL:
                    if tet[u] == nid or tet[v] == nid:
                        lengths.append(math.sqrt(_dist2(self.nodes[tet[u]], self.nodes[tet[v]])))
            local_h[nid] = sum(lengths) / max(1, len(lengths))

        for _ in range(max(1, int(steps))):
            for nid in sorted(bnodes):
                p = self.nodes[nid]
                h = max(1e-6, local_h[nid])
                val = _eval_sdf(sdf, p[0], p[1], p[2])
                if abs(val) <= 1e-9 * h:
                    continue
                g = _sdf_gradient(sdf, p, 0.05 * h)
                g2 = _dot(g, g)
                if g2 <= 1e-20:
                    continue
                # Clamp single Newton step so projection stays local and smooth.
                step_mag = val / g2
                delta = (-step_mag * g[0], -step_mag * g[1], -step_mag * g[2])
                dlen = _norm(delta)
                max_step = 0.45 * h
                if dlen > max_step:
                    scale = max_step / dlen
                    delta = (delta[0] * scale, delta[1] * scale, delta[2] * scale)

                orig_min_dih = min(
                    tet_quality(
                        self.nodes[self.tets[tid][0]],
                        self.nodes[self.tets[tid][1]],
                        self.nodes[self.tets[tid][2]],
                        self.nodes[self.tets[tid][3]],
                    )["min_dihedral_deg"]
                    for tid in inc_tets[nid]
                )
                # Keep incident tets at or above the floor (or orig_min_dih when already smaller).
                floor_deg = min(orig_min_dih, max(0.0, float(min_dihedral_floor_deg)))

                alpha = 1.0
                for _bt in range(6):
                    cand = (p[0] + alpha * delta[0], p[1] + alpha * delta[1], p[2] + alpha * delta[2])
                    if abs(_eval_sdf(sdf, cand[0], cand[1], cand[2])) >= abs(val) and _bt > 0:
                        alpha *= 0.5
                        continue
                    self.nodes[nid] = cand
                    ok = True
                    for tid in inc_tets[nid]:
                        t = self.tets[tid]
                        pts = (self.nodes[t[0]], self.nodes[t[1]], self.nodes[t[2]], self.nodes[t[3]])
                        if orient3d(*pts) <= 0.0:
                            ok = False
                            break
                        if tet_quality(*pts)["min_dihedral_deg"] < floor_deg:
                            ok = False
                            break
                    if ok:
                        break
                    self.nodes[nid] = p
                    alpha *= 0.5
        self._invalidate_cache()

    def centroid(self, tet: Tet) -> Vec3:
        """Return centroid coordinates of a tetrahedron."""
        a, b, c, d = (self.nodes[i] for i in tet)
        return (
            0.25 * (a[0] + b[0] + c[0] + d[0]),
            0.25 * (a[1] + b[1] + c[1] + d[1]),
            0.25 * (a[2] + b[2] + c[2] + d[2]),
        )

    def _edge_priority(self, edge: Edge) -> tuple[float, int, int]:
        u, v = edge
        d2 = _dist2(self.nodes[u], self.nodes[v])
        # Quantized squared length with canonical vertex tie-break forms a strict total order.
        return (round(d2, 12), v, u)

    def _longest_edge(self, tet: Tet) -> Edge:
        best_edge: Edge | None = None
        best_key: tuple[float, int, int] = (-1.0, -1, -1)
        for lu, lv in _TET_EDGES_LOCAL:
            e = _edge_key_pair(tet[lu], tet[lv])
            k = self._edge_priority(e)
            if k > best_key:
                best_key = k
                best_edge = e
        assert best_edge is not None
        return best_edge

    def refine_marked(self, tet_indices: Iterable[int], *, max_tets: int = 150_000) -> int:
        """Refine marked tets via conforming Rivara longest-edge bisection (zero hanging nodes)."""
        n_tets_init = len(self.tets)
        seed_edges: set[Edge] = set()
        for tid in tet_indices:
            if 0 <= tid < n_tets_init:
                seed_edges.add(self._longest_edge(self.tets[tid]))
        if not seed_edges:
            return 0

        # Dynamic mesh tables for O(local valence) edge splitting.
        tets: list[Tet | None] = list(self.tets)
        edge_to_tets: dict[Edge, set[int]] = defaultdict(set)
        for tid, tet in enumerate(self.tets):
            for lu, lv in _TET_EDGES_LOCAL:
                edge_to_tets[_edge_key_pair(tet[lu], tet[lv])].add(tid)

        live_tets = n_tets_init
        in_queue: set[Edge] = set()
        heap: list[tuple[tuple[float, int, int], Edge]] = []

        def enqueue(edge: Edge) -> None:
            if edge not in in_queue and edge_to_tets.get(edge):
                in_queue.add(edge)
                key = self._edge_priority(edge)
                heapq.heappush(heap, ((-key[0], -key[1], -key[2]), edge))

        for edge in seed_edges:
            enqueue(edge)

        splits = 0
        midpoints: dict[Edge, int] = {}

        while heap:
            _, edge = heapq.heappop(heap)
            in_queue.discard(edge)
            incident = edge_to_tets.get(edge)
            if not incident:
                continue

            # Propagate to any strictly longer edge of an incident tetrahedron.
            propagated = False
            for tid in list(incident):
                tet = tets[tid]
                if tet is None:
                    incident.discard(tid)
                    continue
                le = self._longest_edge(tet)
                if le != edge:
                    enqueue(le)
                    propagated = True
            if propagated:
                enqueue(edge)
                continue

            if live_tets + len(incident) > max_tets:
                break

            # `edge` is now the exact longest edge of every incident tetrahedron.
            u, v = edge
            mid_idx = midpoints.get(edge)
            if mid_idx is None:
                pu, pv = self.nodes[u], self.nodes[v]
                mid_idx = len(self.nodes)
                self.nodes.append((0.5 * (pu[0] + pv[0]), 0.5 * (pu[1] + pv[1]), 0.5 * (pu[2] + pv[2])))
                midpoints[edge] = mid_idx

            incident_snapshot = list(incident)
            for tid in incident_snapshot:
                tet = tets[tid]
                if tet is None:
                    continue
                for lu, lv in _TET_EDGES_LOCAL:
                    e_old = _edge_key_pair(tet[lu], tet[lv])
                    s_old = edge_to_tets.get(e_old)
                    if s_old is not None:
                        s_old.discard(tid)
                        if not s_old:
                            del edge_to_tets[e_old]
                others = [idx for idx in tet if idx != u and idx != v]
                c_idx, d_idx = others[0], others[1]
                t1 = ensure_positive_volume((u, mid_idx, c_idx, d_idx), self.nodes)
                t2 = ensure_positive_volume((mid_idx, v, c_idx, d_idx), self.nodes)
                tets[tid] = t1
                t2_id = len(tets)
                tets.append(t2)
                for lu, lv in _TET_EDGES_LOCAL:
                    edge_to_tets[_edge_key_pair(t1[lu], t1[lv])].add(tid)
                    edge_to_tets[_edge_key_pair(t2[lu], t2[lv])].add(t2_id)
                live_tets += 1
            splits += 1

        self.tets = [t for t in tets if t is not None]
        self._invalidate_cache()
        return splits

    def refine_by_indicator(
        self,
        indicator: Callable[[float, float, float], float] | Sequence[float],
        threshold: float | None = None,
        *,
        fraction: float = 0.25,
        max_tets: int = 150_000,
    ) -> int:
        """Mark and refine tetrahedra whose error indicator exceeds threshold or top fraction."""
        if callable(indicator):
            vals = [float(indicator(*self.centroid(t))) for t in self.tets]
        else:
            vals = [float(v) for v in indicator]
            if len(vals) != len(self.tets):
                raise ValueError(f"indicator length {len(vals)} != num_tets {len(self.tets)}")
        if not vals:
            return 0
        if threshold is None:
            frac = max(0.0, min(1.0, float(fraction)))
            if frac <= 0.0:
                return 0
            k = max(1, int(math.ceil(frac * len(vals))))
            cutoff = sorted(vals, reverse=True)[k - 1]
        else:
            cutoff = float(threshold)
        marked = [i for i, v in enumerate(vals) if v >= cutoff]
        return self.refine_marked(marked, max_tets=max_tets)

    def refine_by_gradient(
        self,
        nodal_field: Sequence[float],
        *,
        threshold: float | None = None,
        fraction: float = 0.25,
        max_tets: int = 150_000,
    ) -> int:
        """Refine tetrahedra with largest h_t * ||grad u_t|| computed from a nodal scalar field."""
        grads = tet_gradients(self, nodal_field)
        indicators: list[float] = []
        for tet, g in zip(self.tets, grads):
            h_max = max(math.sqrt(_dist2(self.nodes[tet[u]], self.nodes[tet[v]])) for u, v in _TET_EDGES_LOCAL)
            indicators.append(h_max * _norm(g))
        return self.refine_by_indicator(
            indicators, threshold=threshold, fraction=fraction, max_tets=max_tets
        )

    def refine_near_sdf(
        self,
        sdf: Any,
        band: float | None = None,
        *,
        max_passes: int = 1,
        max_tets: int = 150_000,
    ) -> int:
        """Refine tetrahedra crossing or lying within band of the SDF zero level set."""
        total_splits = 0
        for _ in range(max(1, int(max_passes))):
            marked: list[int] = []
            for tid, tet in enumerate(self.tets):
                d_vals = [_eval_sdf(sdf, *self.nodes[idx]) for idx in tet]
                if min(d_vals) <= 0.0 <= max(d_vals):
                    marked.append(tid)
                    continue
                c_val = _eval_sdf(sdf, *self.centroid(tet))
                if band is None:
                    h_max = max(
                        math.sqrt(_dist2(self.nodes[tet[u]], self.nodes[tet[v]]))
                        for u, v in _TET_EDGES_LOCAL
                    )
                    if abs(c_val) <= 0.75 * h_max:
                        marked.append(tid)
                elif abs(c_val) <= float(band):
                    marked.append(tid)
            if not marked:
                break
            splits = self.refine_marked(marked, max_tets=max_tets)
            total_splits += splits
            if splits == 0:
                break
        return total_splits

    def boundary_faces(self) -> list[Face]:
        """Extract outward-oriented triangular faces shared by exactly one tetrahedron."""
        if self._boundary_faces_cache is not None:
            return list(self._boundary_faces_cache)
        face_map: dict[Face, list[Face]] = defaultdict(list)
        for tet in self.tets:
            for lf0, lf1, lf2 in _TET_FACES_LOCAL:
                f = (tet[lf0], tet[lf1], tet[lf2])
                key = tuple(sorted(f))
                face_map[(key[0], key[1], key[2])].append(f)
        out = [entries[0] for entries in face_map.values() if len(entries) == 1]
        self._boundary_faces_cache = out
        return list(out)

    def boundary_nodes(self) -> set[int]:
        """Return vertex indices lying on the mesh boundary surface."""
        if self._boundary_nodes_cache is not None:
            return set(self._boundary_nodes_cache)
        bnodes: set[int] = set()
        for a, b, c in self.boundary_faces():
            bnodes.add(a)
            bnodes.add(b)
            bnodes.add(c)
        self._boundary_nodes_cache = bnodes
        return set(bnodes)

    def check_conforming(self) -> tuple[bool, str]:
        """Verify positive volumes, manifold face sharing, and absence of hanging nodes."""
        if not self.tets:
            return (False, "mesh contains no tetrahedra")
        face_counts: dict[Face, int] = defaultdict(int)
        for tid, tet in enumerate(self.tets):
            if len(set(tet)) != 4:
                return (False, f"tet {tid} repeats a vertex index: {tet}")
            vol = tet_volume(self.nodes[tet[0]], self.nodes[tet[1]], self.nodes[tet[2]], self.nodes[tet[3]])
            if vol <= 0.0:
                return (False, f"tet {tid} has non-positive volume {vol}")
            for lf0, lf1, lf2 in _TET_FACES_LOCAL:
                s = tuple(sorted((tet[lf0], tet[lf1], tet[lf2])))
                face_counts[(s[0], s[1], s[2])] += 1

        bad_faces = [f for f, cnt in face_counts.items() if cnt not in (1, 2)]
        if bad_faces:
            return (False, f"non-manifold faces found: {len(bad_faces)} (e.g. {bad_faces[0]})")

        # Verify no vertex sits in the strict interior of an edge of another tet.
        edge_set: set[Edge] = set()
        for tet in self.tets:
            for lu, lv in _TET_EDGES_LOCAL:
                edge_set.add(_edge_key_pair(tet[lu], tet[lv]))
        # Check exact midpoint T-junctions efficiently using quantized coordinate lookup.
        coord_to_idx: dict[tuple[int, int, int], int] = {}
        scale = 1e9
        for idx, (x, y, z) in enumerate(self.nodes):
            coord_to_idx[(round(x * scale), round(y * scale), round(z * scale))] = idx
        for u, v in edge_set:
            pu, pv = self.nodes[u], self.nodes[v]
            mk = (
                round(0.5 * (pu[0] + pv[0]) * scale),
                round(0.5 * (pu[1] + pv[1]) * scale),
                round(0.5 * (pu[2] + pv[2]) * scale),
            )
            hit = coord_to_idx.get(mk)
            if hit is not None and hit != u and hit != v:
                return (False, f"hanging midpoint node {hit} detected on edge {(u, v)}")
        return (True, "conforming")

    def quality_report(self) -> dict[str, Any]:
        """Summarize mesh size, volume positivity, dihedral angles, and radius ratios."""
        if not self.tets:
            return {
                "num_nodes": len(self.nodes),
                "num_tets": 0,
                "num_boundary_faces": 0,
                "all_positive_volume": False,
                "total_volume": 0.0,
                "min_volume": 0.0,
                "min_dihedral_deg": 0.0,
                "max_dihedral_deg": 0.0,
                "mean_dihedral_deg": 0.0,
                "min_radius_ratio": 0.0,
                "mean_radius_ratio": 0.0,
                "min_edge_length": 0.0,
                "max_edge_length": 0.0,
            }
        total_vol = 0.0
        min_vol = math.inf
        min_dih = math.inf
        max_dih = -math.inf
        sum_dih = 0.0
        min_rr = math.inf
        sum_rr = 0.0
        min_e = math.inf
        max_e = 0.0
        all_pos = True
        for tet in self.tets:
            q = tet_quality(self.nodes[tet[0]], self.nodes[tet[1]], self.nodes[tet[2]], self.nodes[tet[3]])
            vol = q["volume"]
            if vol <= 0.0:
                all_pos = False
            total_vol += vol
            min_vol = min(min_vol, vol)
            min_dih = min(min_dih, q["min_dihedral_deg"])
            max_dih = max(max_dih, q["max_dihedral_deg"])
            sum_dih += sum(q["dihedrals_deg"])
            min_rr = min(min_rr, q["radius_ratio"])
            sum_rr += q["radius_ratio"]
            min_e = min(min_e, q["min_edge"])
            max_e = max(max_e, q["max_edge"])

        n = len(self.tets)
        return {
            "num_nodes": len(self.nodes),
            "num_tets": n,
            "num_boundary_faces": len(self.boundary_faces()),
            "all_positive_volume": all_pos,
            "total_volume": total_vol,
            "min_volume": min_vol,
            "min_dihedral_deg": min_dih,
            "max_dihedral_deg": max_dih,
            "mean_dihedral_deg": sum_dih / (6.0 * n),
            "min_radius_ratio": min_rr,
            "mean_radius_ratio": sum_rr / n,
            "min_edge_length": min_e,
            "max_edge_length": max_e,
        }

    def to_msh(
        self,
        path: str | Path,
        *,
        version: str = "4.1",
        volume_name: str = "volume",
        boundary_name: str = "boundary",
    ) -> Path:
        """Export tetrahedral mesh and boundary triangles to ASCII Gmsh .msh (v4.1 or v2.2)."""
        from simulation.solvers._mesh_io import export_gmsh_msh

        bfaces = self.boundary_faces()
        mesh_dict = {
            "vertices": self.nodes,
            "triangles": bfaces,
            "tetrahedra": self.tets,
            "triangle_physical_tags": [1] * len(bfaces),
            "tetrahedron_physical_tags": [2] * len(self.tets),
            "physical_names": {
                (2, 1): boundary_name,
                (3, 2): volume_name,
            },
        }
        return export_gmsh_msh(mesh_dict, path, version=version)

    def to_vtu(
        self,
        path: str | Path,
        *,
        point_data: Mapping[str, Sequence[Any]] | None = None,
        cell_data: Mapping[str, Sequence[Any]] | None = None,
    ) -> Path:
        """Export tetrahedral mesh and optional fields to ParaView XML .vtu format."""
        from simulation.solvers._mesh_io import VTK_TETRA, export_vtu_mesh

        return export_vtu_mesh(
            self.nodes,
            self.tets,
            [VTK_TETRA] * len(self.tets),
            point_data,
            cell_data,
            path,
        )

    def to_obj(self, path: str | Path, *, title: str = "AdaptiveTetMesh3D") -> Path:
        """Export outward-oriented boundary surface triangles to Wavefront .obj."""
        from simulation.solvers._mesh_io import export_obj_mesh

        return export_obj_mesh(self.nodes, self.boundary_faces(), path, title=title)

    def to_glb(self, path: str | Path) -> Path:
        """Export outward-oriented boundary surface mesh to binary glTF 2.0 (.glb)."""
        from simulation.solvers._mesh_io import export_glb_mesh

        return export_glb_mesh(
            {"vertices": self.nodes, "triangles": self.boundary_faces()},
            path,
        )

    def to_usda(
        self,
        path: str | Path,
        *,
        prim_name: str = "TetMesh",
        display_color: Vec3 = (0.28, 0.52, 0.86),
    ) -> Path:
        """Export boundary surface mesh to pure-ASCII OpenUSD (.usda)."""
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        bfaces = self.boundary_faces()
        pts_str = ", ".join(f"({x:.9g}, {y:.9g}, {z:.9g})" for x, y, z in self.nodes)
        counts_str = ", ".join(["3"] * len(bfaces))
        idx_str = ", ".join(f"{a}, {b}, {c}" for a, b, c in bfaces)
        r, g, b_col = display_color
        lines = [
            "#usda 1.0",
            "(",
            f'    defaultPrim = "{prim_name}"',
            '    upAxis = "Z"',
            ")",
            "",
            f'def Mesh "{prim_name}"',
            "{",
            '    uniform token subdivisionScheme = "none"',
            f"    int[] faceVertexCounts = [{counts_str}]",
            f"    int[] faceVertexIndices = [{idx_str}]",
            f"    point3f[] points = [{pts_str}]",
            f"    color3f[] primvars:displayColor = [({r:.4g}, {g:.4g}, {b_col:.4g})]",
            "}",
            "",
        ]
        target.write_text("\n".join(lines), encoding="utf-8")
        return target


def _tet_shape_gradients(a: Vec3, b: Vec3, c: Vec3, d: Vec3) -> tuple[float, tuple[Vec3, Vec3, Vec3, Vec3]]:
    """Return (positive_volume, (grad N_0, grad N_1, grad N_2, grad N_3)) for one positive tet."""
    pts = (a, b, c, d)
    vol6 = orient3d(a, b, c, d)
    if vol6 <= 0.0:
        raise ValueError(f"expected positive-volume tet, got 6*V = {vol6}")
    inv = -1.0 / vol6
    grads: list[Vec3] = []
    for f0, f1, f2 in _TET_FACES_LOCAL:
        n_out = _cross(_sub(pts[f1], pts[f0]), _sub(pts[f2], pts[f0]))
        grads.append((n_out[0] * inv, n_out[1] * inv, n_out[2] * inv))
    return (vol6 / 6.0, (grads[0], grads[1], grads[2], grads[3]))


def tet_gradients(mesh: AdaptiveTetMesh3D, nodal_field: Sequence[float]) -> list[Vec3]:
    """Compute constant P1 gradient vector grad u inside each tetrahedron."""
    if len(nodal_field) != len(mesh.nodes):
        raise ValueError(f"field length {len(nodal_field)} != num_nodes {len(mesh.nodes)}")
    grads_out: list[Vec3] = []
    for tet in mesh.tets:
        pts = (mesh.nodes[tet[0]], mesh.nodes[tet[1]], mesh.nodes[tet[2]], mesh.nodes[tet[3]])
        _, g = _tet_shape_gradients(*pts)
        u0, u1, u2, u3 = (float(nodal_field[i]) for i in tet)
        grads_out.append(
            (
                u0 * g[0][0] + u1 * g[1][0] + u2 * g[2][0] + u3 * g[3][0],
                u0 * g[0][1] + u1 * g[1][1] + u2 * g[2][1] + u3 * g[3][1],
                u0 * g[0][2] + u1 * g[1][2] + u2 * g[2][2] + u3 * g[3][2],
            )
        )
    return grads_out


class FEMSolver3D:
    """3D P1 tetrahedral Galerkin FEM solver for steady Poisson -div(k grad u) = f."""

    def __init__(self, mesh: AdaptiveTetMesh3D, diffusivity: float = 1.0) -> None:
        self.mesh = mesh
        self.diffusivity = float(diffusivity)
        if self.diffusivity <= 0.0:
            raise ValueError(f"diffusivity must be positive, got {diffusivity}")
        self.n = len(mesh.nodes)
        self._k_rows: list[dict[int, float]] = [{} for _ in range(self.n)]
        self._assemble_stiffness()

    def _assemble_stiffness(self) -> None:
        nodes = self.mesh.nodes
        k_val = self.diffusivity
        rows = self._k_rows
        for tet in self.mesh.tets:
            vol, grads = _tet_shape_gradients(nodes[tet[0]], nodes[tet[1]], nodes[tet[2]], nodes[tet[3]])
            scale = k_val * vol
            for a in range(4):
                ga = grads[a]
                ia = tet[a]
                row_a = rows[ia]
                for b in range(4):
                    gb = grads[b]
                    ib = tet[b]
                    entry = scale * _dot(ga, gb)
                    row_a[ib] = row_a.get(ib, 0.0) + entry

    def _pcg_solve(
        self,
        rhs: list[float],
        fixed: Mapping[int, float],
        *,
        tol: float = 1e-12,
        max_iter: int = 4000,
    ) -> list[float]:
        """Solve the Dirichlet-reduced SPD linear system using Jacobi-preconditioned CG."""
        n = self.n
        rows = self._k_rows
        u = [0.0] * n
        for bi, val in fixed.items():
            u[bi] = val

        # Symmetric elimination: shift known Dirichlet contributions to rhs.
        b_free = [0.0] * n
        free_indices: list[int] = []
        inv_diag = [0.0] * n
        for i in range(n):
            if i in fixed:
                continue
            free_indices.append(i)
            val = rhs[i]
            row = rows[i]
            for j, a_ij in row.items():
                if j in fixed:
                    val -= a_ij * fixed[j]
            b_free[i] = val
            d = row.get(i, 0.0)
            inv_diag[i] = 1.0 / d if abs(d) > 1e-30 else 0.0

        # Residual r = b_free - A u (u is 0 on free DOFs initially).
        r = [b_free[i] if i not in fixed else 0.0 for i in range(n)]
        b_norm = math.sqrt(sum(b_free[i] * b_free[i] for i in free_indices))
        if b_norm <= 1e-30:
            return u

        z = [0.0] * n
        p = [0.0] * n
        rz_old = 0.0
        for i in free_indices:
            zi = inv_diag[i] * r[i]
            z[i] = zi
            p[i] = zi
            rz_old += r[i] * zi

        target = tol * b_norm
        ap = [0.0] * n
        for _ in range(max_iter):
            p_ap = 0.0
            for i in free_indices:
                s = 0.0
                for j, a_ij in rows[i].items():
                    if j not in fixed:
                        s += a_ij * p[j]
                ap[i] = s
                p_ap += p[i] * s
            if abs(p_ap) <= 1e-30:
                break
            alpha = rz_old / p_ap
            r2 = 0.0
            for i in free_indices:
                u[i] += alpha * p[i]
                ri = r[i] - alpha * ap[i]
                r[i] = ri
                r2 += ri * ri
            if math.sqrt(r2) <= target:
                break
            rz_new = 0.0
            for i in free_indices:
                zi = inv_diag[i] * r[i]
                z[i] = zi
                rz_new += r[i] * zi
            beta = rz_new / max(1e-30, rz_old)
            for i in free_indices:
                p[i] = z[i] + beta * p[i]
            rz_old = rz_new
        return u

    def solve_poisson(
        self,
        source_fn: Callable[[float, float, float], float] | float = 0.0,
        *,
        dirichlet_fn: Callable[[float, float, float], float] | float = 0.0,
        fixed_values: Mapping[int, float] | None = None,
        tol: float = 1e-12,
        max_iter: int = 4000,
    ) -> list[float]:
        """Solve -div(k grad u) = source_fn with Dirichlet boundary values."""
        nodes = self.mesh.nodes
        rhs = [0.0] * self.n
        is_callable_src = callable(source_fn)
        const_src = 0.0 if is_callable_src else float(source_fn)

        for tet in self.mesh.tets:
            p0, p1, p2, p3 = (nodes[i] for i in tet)
            vol = tet_volume(p0, p1, p2, p3)
            w = 0.25 * vol
            if is_callable_src:
                for b0, b1, b2, b3 in _TET_GAUSS_4:
                    gx = b0 * p0[0] + b1 * p1[0] + b2 * p2[0] + b3 * p3[0]
                    gy = b0 * p0[1] + b1 * p1[1] + b2 * p2[1] + b3 * p3[1]
                    gz = b0 * p0[2] + b1 * p1[2] + b2 * p2[2] + b3 * p3[2]
                    fval = float(source_fn(gx, gy, gz))
                    rhs[tet[0]] += w * b0 * fval
                    rhs[tet[1]] += w * b1 * fval
                    rhs[tet[2]] += w * b2 * fval
                    rhs[tet[3]] += w * b3 * fval
            else:
                contrib = w * const_src
                rhs[tet[0]] += contrib
                rhs[tet[1]] += contrib
                rhs[tet[2]] += contrib
                rhs[tet[3]] += contrib

        if fixed_values is not None:
            fixed = {int(k): float(v) for k, v in fixed_values.items()}
        else:
            fixed = {}
            is_call_bc = callable(dirichlet_fn)
            const_bc = 0.0 if is_call_bc else float(dirichlet_fn)
            for bi in self.mesh.boundary_nodes():
                fixed[bi] = float(dirichlet_fn(*nodes[bi])) if is_call_bc else const_bc

        return self._pcg_solve(rhs, fixed, tol=tol, max_iter=max_iter)

    def l2_error(
        self,
        u: Sequence[float],
        exact_fn: Callable[[float, float, float], float],
        *,
        relative: bool = True,
    ) -> float:
        """Compute L2 error ||u - exact_fn||_L2 (relative by default) via 4-point Gauss quadrature."""
        nodes = self.mesh.nodes
        num = 0.0
        den = 0.0
        for tet in self.mesh.tets:
            p0, p1, p2, p3 = (nodes[i] for i in tet)
            u0, u1, u2, u3 = (float(u[i]) for i in tet)
            w = 0.25 * tet_volume(p0, p1, p2, p3)
            for b0, b1, b2, b3 in _TET_GAUSS_4:
                gx = b0 * p0[0] + b1 * p1[0] + b2 * p2[0] + b3 * p3[0]
                gy = b0 * p0[1] + b1 * p1[1] + b2 * p2[1] + b3 * p3[1]
                gz = b0 * p0[2] + b1 * p1[2] + b2 * p2[2] + b3 * p3[2]
                uh = b0 * u0 + b1 * u1 + b2 * u2 + b3 * u3
                ex = float(exact_fn(gx, gy, gz))
                diff = uh - ex
                num += w * diff * diff
                den += w * ex * ex
        if relative:
            return math.sqrt(num / max(1e-30, den))
        return math.sqrt(num)

    def max_nodal_error(
        self, u: Sequence[float], exact_fn: Callable[[float, float, float], float]
    ) -> float:
        """Return max |u_i - exact_fn(x_i)| across all nodes."""
        return max(
            abs(float(u[i]) - float(exact_fn(*pt)))
            for i, pt in enumerate(self.mesh.nodes)
        )
