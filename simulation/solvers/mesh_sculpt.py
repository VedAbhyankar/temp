"""Pure-Python 3D mesh sculpting engine with BVH spatial queries and undo/redo history.

Zero third-party numeric dependencies (`numpy`/`scipy` banned), single-threaded (`A0.49`).
Uses `AABBTree` from `simulation.solvers.mesh_dynamics` for spatial brush queries and ray
picking across all six brushes: `grab`, `inflate`, `smooth`, `pinch`, `flatten`, and `crease`.
"""

from __future__ import annotations

import math
from typing import Sequence

from simulation.solvers.mesh_dynamics import (
    AABBTree,
    ClothMesh3D,
    TetMesh3D,
    Vec3,
    compute_smooth_normals,
)

TIER = (10, "")

BRUSH_NAMES: tuple[str, ...] = (
    "grab",
    "inflate",
    "smooth",
    "pinch",
    "flatten",
    "crease",
)


def _clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _dot3(a: Vec3, b: Vec3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _sub3(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross3(a: Vec3, b: Vec3) -> Vec3:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _unit3(v: Vec3, fallback: Vec3 = (0.0, 1.0, 0.0)) -> Vec3:
    ln = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    if ln <= 1e-18:
        return fallback
    inv = 1.0 / ln
    return (v[0] * inv, v[1] * inv, v[2] * inv)


def cubic_falloff(distance: float, radius: float) -> float:
    """Smooth cubic Hermite brush falloff: 1 at center, 0 at boundary, zero slope at both."""
    if radius <= 1e-12:
        return 0.0
    u = distance / radius
    if u >= 1.0:
        return 0.0
    if u <= 0.0:
        return 1.0
    return 1.0 - u * u * (3.0 - 2.0 * u)


def _ray_aabb_hit(
    origin: Vec3, inv_dir: Vec3, bmin: Vec3, bmax: Vec3, t_max: float
) -> bool:
    t0 = 0.0
    t1 = t_max
    for axis in range(3):
        inv = inv_dir[axis]
        o = origin[axis]
        a = (bmin[axis] - o) * inv
        b = (bmax[axis] - o) * inv
        if inv < 0.0:
            a, b = b, a
        if a > t0:
            t0 = a
        if b < t1:
            t1 = b
        if t1 < t0:
            return False
    return True


def _ray_triangle_mt(
    origin: Vec3, direction: Vec3, v0: Vec3, v1: Vec3, v2: Vec3
) -> float | None:
    """Moller-Trumbore ray-triangle intersection returning positive distance t or None."""
    e1 = _sub3(v1, v0)
    e2 = _sub3(v2, v0)
    pvec = _cross3(direction, e2)
    det = _dot3(e1, pvec)
    if abs(det) < 1e-12:
        return None
    inv_det = 1.0 / det
    tvec = _sub3(origin, v0)
    u = _dot3(tvec, pvec) * inv_det
    if u < 0.0 or u > 1.0:
        return None
    qvec = _cross3(tvec, e1)
    v = _dot3(direction, qvec) * inv_det
    if v < 0.0 or u + v > 1.0:
        return None
    t = _dot3(e2, qvec) * inv_det
    if t > 1e-6:
        return t
    return None


class MeshSculptor:
    """Interactive pure-Python 3D triangle mesh sculptor with BVH queries and undo/redo."""

    def __init__(
        self,
        vertices: Sequence[Vec3],
        triangles: Sequence[tuple[int, int, int]],
        *,
        symmetry_x: bool = False,
        max_undo: int = 64,
    ) -> None:
        self.vertices: list[list[float]] = [
            [float(p[0]), float(p[1]), float(p[2])] for p in vertices
        ]
        self._rest_vertices: list[list[float]] = [p[:] for p in self.vertices]
        self.triangles: list[tuple[int, int, int]] = [
            (int(a), int(b), int(c)) for a, b, c in triangles
        ]
        self.symmetry_x: bool = bool(symmetry_x)
        self.max_undo: int = max(1, int(max_undo))
        self._undo_stack: list[list[list[float]]] = []
        self._redo_stack: list[list[list[float]]] = []
        self._stroke_active: bool = False
        self._bvh: AABBTree | None = None
        self._bvh_dirty: bool = True

        adj_sets: list[set[int]] = [set() for _ in range(len(self.vertices))]
        for a, b, c in self.triangles:
            adj_sets[a].add(b)
            adj_sets[a].add(c)
            adj_sets[b].add(a)
            adj_sets[b].add(c)
            adj_sets[c].add(a)
            adj_sets[c].add(b)
        self._neighbors: list[tuple[int, ...]] = [tuple(sorted(s)) for s in adj_sets]

    @classmethod
    def icosphere(
        cls,
        subdivisions: int = 2,
        radius: float = 1.0,
        center: Vec3 = (0.0, 0.0, 0.0),
        **kwargs,
    ) -> MeshSculptor:
        """Build a subdivided icosphere mesh suitable for general sculpting."""
        subdivisions = max(0, min(4, int(subdivisions)))
        phi = (1.0 + math.sqrt(5.0)) * 0.5
        raw_verts: list[Vec3] = [
            (-1.0, phi, 0.0),
            (1.0, phi, 0.0),
            (-1.0, -phi, 0.0),
            (1.0, -phi, 0.0),
            (0.0, -1.0, phi),
            (0.0, 1.0, phi),
            (0.0, -1.0, -phi),
            (0.0, 1.0, -phi),
            (phi, 0.0, -1.0),
            (phi, 0.0, 1.0),
            (-phi, 0.0, -1.0),
            (-phi, 0.0, 1.0),
        ]
        verts: list[Vec3] = [_unit3(v) for v in raw_verts]
        tris: list[tuple[int, int, int]] = [
            (0, 11, 5),
            (0, 5, 1),
            (0, 1, 7),
            (0, 7, 10),
            (0, 10, 11),
            (1, 5, 9),
            (5, 11, 4),
            (11, 10, 2),
            (10, 7, 6),
            (7, 1, 8),
            (3, 9, 4),
            (3, 4, 2),
            (3, 2, 6),
            (3, 6, 8),
            (3, 8, 9),
            (4, 9, 5),
            (2, 4, 11),
            (6, 2, 10),
            (8, 6, 7),
            (9, 8, 1),
        ]
        for _ in range(subdivisions):
            mid_cache: dict[tuple[int, int], int] = {}

            def midpoint(u: int, v: int) -> int:
                key = (u, v) if u < v else (v, u)
                hit = mid_cache.get(key)
                if hit is not None:
                    return hit
                pu, pv = verts[u], verts[v]
                m = _unit3(
                    ((pu[0] + pv[0]) * 0.5, (pu[1] + pv[1]) * 0.5, (pu[2] + pv[2]) * 0.5)
                )
                idx = len(verts)
                verts.append(m)
                mid_cache[key] = idx
                return idx

            next_tris: list[tuple[int, int, int]] = []
            for a, b, c in tris:
                ab = midpoint(a, b)
                bc = midpoint(b, c)
                ca = midpoint(c, a)
                next_tris.append((a, ab, ca))
                next_tris.append((b, bc, ab))
                next_tris.append((c, ca, bc))
                next_tris.append((ab, bc, ca))
            tris = next_tris

        r = float(radius)
        cx, cy, cz = float(center[0]), float(center[1]), float(center[2])
        scaled = [(cx + v[0] * r, cy + v[1] * r, cz + v[2] * r) for v in verts]
        return cls(scaled, tris, **kwargs)

    @classmethod
    def plane(
        cls,
        nx: int = 16,
        ny: int = 16,
        width: float = 3.0,
        height: float = 3.0,
        y: float = 0.0,
        **kwargs,
    ) -> MeshSculptor:
        """Build a subdivided horizontal plane mesh for relief sculpting."""
        nx = max(2, int(nx))
        ny = max(2, int(ny))
        x0 = -0.5 * float(width)
        z0 = -0.5 * float(height)
        verts: list[Vec3] = []
        for j in range(ny):
            z = z0 + (j / (ny - 1)) * float(height)
            for i in range(nx):
                x = x0 + (i / (nx - 1)) * float(width)
                verts.append((x, float(y), z))
        tris: list[tuple[int, int, int]] = []
        for j in range(ny - 1):
            for i in range(nx - 1):
                a = j * nx + i
                b = a + 1
                c = a + nx
                d = c + 1
                tris.append((a, c, b))
                tris.append((b, c, d))
        return cls(verts, tris, **kwargs)

    @classmethod
    def from_cloth(cls, cloth: ClothMesh3D, **kwargs) -> MeshSculptor:
        """Create a sculptor seeded with a cloth mesh's current surface."""
        return cls(cloth.positions3(), cloth.triangles, **kwargs)

    @classmethod
    def from_tet(cls, tet: TetMesh3D, **kwargs) -> MeshSculptor:
        """Create a sculptor seeded with a compacted boundary surface of a tet mesh."""
        used: dict[int, int] = {}
        verts: list[Vec3] = []
        tris: list[tuple[int, int, int]] = []
        for a, b, c in tet.surface_triangles:
            remapped = []
            for idx in (a, b, c):
                ni = used.get(idx)
                if ni is None:
                    ni = len(verts)
                    used[idx] = ni
                    p = tet.pos[idx]
                    verts.append((p[0], p[1], p[2]))
                remapped.append(ni)
            tris.append((remapped[0], remapped[1], remapped[2]))
        return cls(verts, tris, **kwargs)

    def positions3(self) -> list[Vec3]:
        return [(p[0], p[1], p[2]) for p in self.vertices]

    def smooth_normals(self) -> list[Vec3]:
        return compute_smooth_normals(self.positions3(), self.triangles)

    def bounds(self) -> tuple[Vec3, Vec3]:
        if not self.vertices:
            return (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)
        xs = [p[0] for p in self.vertices]
        ys = [p[1] for p in self.vertices]
        zs = [p[2] for p in self.vertices]
        return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))

    def _ensure_bvh(self) -> AABBTree:
        if self._bvh is None or self._bvh_dirty:
            tri_geom: list[tuple[Vec3, Vec3, Vec3]] = []
            vs = self.vertices
            for a, b, c in self.triangles:
                pa, pb, pc = vs[a], vs[b], vs[c]
                tri_geom.append(
                    ((pa[0], pa[1], pa[2]), (pb[0], pb[1], pb[2]), (pc[0], pc[1], pc[2]))
                )
            self._bvh = AABBTree(tri_geom, leaf_size=4)
            self._bvh_dirty = False
        return self._bvh

    def query_vertices(self, center: Vec3, radius: float) -> list[int]:
        """Return sorted unique vertex indices inside the brush sphere via AABBTree query."""
        if radius <= 0.0 or not self.vertices:
            return []
        bvh = self._ensure_bvh()
        tri_hits = bvh.query_sphere(center, radius)
        candidates: set[int] = set()
        for ti in tri_hits:
            a, b, c = self.triangles[ti]
            candidates.add(a)
            candidates.add(b)
            candidates.add(c)
        r2 = radius * radius
        cx, cy, cz = center
        inside: list[int] = []
        vs = self.vertices
        for idx in sorted(candidates):
            p = vs[idx]
            dx, dy, dz = p[0] - cx, p[1] - cy, p[2] - cz
            if dx * dx + dy * dy + dz * dz <= r2:
                inside.append(idx)
        return inside

    def pick_surface(
        self, origin: Vec3, direction: Vec3
    ) -> tuple[Vec3, Vec3, int] | None:
        """Intersect a ray with the mesh via BVH traversal. Returns (point, normal, tri_idx)."""
        bvh = self._ensure_bvh()
        if bvh.root is None:
            return None
        d = _unit3(direction, (0.0, 0.0, -1.0))
        inv_d: Vec3 = (
            1.0 / d[0] if abs(d[0]) > 1e-18 else 1e300,
            1.0 / d[1] if abs(d[1]) > 1e-18 else 1e300,
            1.0 / d[2] if abs(d[2]) > 1e-18 else 1e300,
        )
        best_t = 1e300
        best_tri = -1
        stack = [bvh.root]
        vs = self.vertices
        while stack:
            node = stack.pop()
            if not _ray_aabb_hit(origin, inv_d, node.bmin, node.bmax, best_t):
                continue
            if node.indices is not None:
                for ti in node.indices:
                    a, b, c = self.triangles[ti]
                    pa, pb, pc = vs[a], vs[b], vs[c]
                    t = _ray_triangle_mt(
                        origin,
                        d,
                        (pa[0], pa[1], pa[2]),
                        (pb[0], pb[1], pb[2]),
                        (pc[0], pc[1], pc[2]),
                    )
                    if t is not None and t < best_t:
                        best_t = t
                        best_tri = ti
            else:
                if node.left is not None:
                    stack.append(node.left)
                if node.right is not None:
                    stack.append(node.right)
        if best_tri < 0:
            return None
        hit = (
            origin[0] + d[0] * best_t,
            origin[1] + d[1] * best_t,
            origin[2] + d[2] * best_t,
        )
        a, b, c = self.triangles[best_tri]
        pa, pb, pc = vs[a], vs[b], vs[c]
        e1 = (pb[0] - pa[0], pb[1] - pa[1], pb[2] - pa[2])
        e2 = (pc[0] - pa[0], pc[1] - pa[1], pc[2] - pa[2])
        nrm = _unit3(_cross3(e1, e2), (0.0, 1.0, 0.0))
        return hit, nrm, best_tri

    def _push_undo(self) -> None:
        self._undo_stack.append([p[:] for p in self.vertices])
        if len(self._undo_stack) > self.max_undo:
            self._undo_stack.pop(0)
        self._redo_stack.clear()

    @property
    def can_undo(self) -> bool:
        return bool(self._undo_stack)

    @property
    def can_redo(self) -> bool:
        return bool(self._redo_stack)

    def begin_stroke(self) -> None:
        """Record a single undo snapshot at the start of an interactive pointer drag."""
        if not self._stroke_active:
            self._push_undo()
            self._stroke_active = True

    def end_stroke(self) -> None:
        """Finish an active interactive stroke."""
        self._stroke_active = False

    def undo(self) -> bool:
        if not self._undo_stack:
            return False
        self._redo_stack.append([p[:] for p in self.vertices])
        self.vertices = self._undo_stack.pop()
        self._bvh_dirty = True
        self._stroke_active = False
        return True

    def redo(self) -> bool:
        if not self._redo_stack:
            return False
        self._undo_stack.append([p[:] for p in self.vertices])
        self.vertices = self._redo_stack.pop()
        self._bvh_dirty = True
        self._stroke_active = False
        return True

    def reset(self) -> None:
        """Restore the initial un-sculpted mesh while preserving undo history."""
        self._push_undo()
        self.vertices = [p[:] for p in self._rest_vertices]
        self._bvh_dirty = True
        self._stroke_active = False

    def _apply_single(
        self,
        brush: str,
        center: Vec3,
        radius: float,
        strength: float,
        delta: Vec3,
        invert: bool,
        normals: list[Vec3],
        snapshot: list[list[float]],
        skip_plane_mirror: bool = False,
    ) -> int:
        verts_in = self.query_vertices(center, radius)
        if not verts_in:
            return 0
        cx, cy, cz = center
        dx_in, dy_in, dz_in = delta
        sign = -1.0 if invert else 1.0
        s = _clamp(strength, 0.0, 2.0)

        avg_n = (0.0, 0.0, 0.0)
        if brush in ("flatten", "crease"):
            nx, ny, nz = 0.0, 0.0, 0.0
            for idx in verts_in:
                ni = normals[idx]
                nx += ni[0]
                ny += ni[1]
                nz += ni[2]
            avg_n = _unit3((nx, ny, nz), (0.0, 1.0, 0.0))

        modified = 0
        for idx in verts_in:
            p0 = snapshot[idx]
            if skip_plane_mirror and abs(p0[0]) < 1e-6:
                continue
            dist = math.sqrt(
                (p0[0] - cx) ** 2 + (p0[1] - cy) ** 2 + (p0[2] - cz) ** 2
            )
            w = cubic_falloff(dist, radius)
            if w <= 0.0:
                continue
            cur = self.vertices[idx]
            if brush == "grab":
                fac = s * w
                cur[0] += dx_in * fac
                cur[1] += dy_in * fac
                cur[2] += dz_in * fac
            elif brush == "inflate":
                ni = normals[idx]
                amt = sign * s * w * radius * 0.15
                cur[0] += ni[0] * amt
                cur[1] += ni[1] * amt
                cur[2] += ni[2] * amt
            elif brush == "smooth":
                nbrs = self._neighbors[idx]
                if nbrs:
                    ax = sum(snapshot[j][0] for j in nbrs) / len(nbrs)
                    ay = sum(snapshot[j][1] for j in nbrs) / len(nbrs)
                    az = sum(snapshot[j][2] for j in nbrs) / len(nbrs)
                    fac = _clamp(s * w, 0.0, 1.0)
                    cur[0] += (ax - p0[0]) * fac
                    cur[1] += (ay - p0[1]) * fac
                    cur[2] += (az - p0[2]) * fac
            elif brush == "pinch":
                fac = _clamp(s * w * 0.45 * sign, -0.9, 0.9)
                cur[0] += (cx - p0[0]) * fac
                cur[1] += (cy - p0[1]) * fac
                cur[2] += (cz - p0[2]) * fac
            elif brush == "flatten":
                d_plane = (
                    (p0[0] - cx) * avg_n[0]
                    + (p0[1] - cy) * avg_n[1]
                    + (p0[2] - cz) * avg_n[2]
                )
                fac = _clamp(s * w, 0.0, 1.0)
                cur[0] -= avg_n[0] * d_plane * fac
                cur[1] -= avg_n[1] * d_plane * fac
                cur[2] -= avg_n[2] * d_plane * fac
            elif brush == "crease":
                pinch_f = _clamp(0.28 * s * w, 0.0, 0.9)
                carve = sign * 0.14 * radius * s * w * w
                cur[0] += (cx - p0[0]) * pinch_f - avg_n[0] * carve
                cur[1] += (cy - p0[1]) * pinch_f - avg_n[1] * carve
                cur[2] += (cz - p0[2]) * pinch_f - avg_n[2] * carve
            else:
                raise ValueError(
                    f"unknown brush {brush!r}; expected one of {BRUSH_NAMES}"
                )
            modified += 1
        return modified

    def apply_brush(
        self,
        brush: str,
        center: Vec3,
        *,
        radius: float = 0.6,
        strength: float = 0.5,
        delta: Vec3 = (0.0, 0.0, 0.0),
        invert: bool = False,
        auto_snapshot: bool = True,
    ) -> int:
        """Apply a sculpting brush stroke centered at `center`. Returns count of affected vertices."""
        if brush not in BRUSH_NAMES:
            raise ValueError(f"unknown brush {brush!r}; expected one of {BRUSH_NAMES}")
        rad = float(radius)
        if rad <= 1e-9:
            return 0
        if auto_snapshot and not self._stroke_active:
            self._push_undo()

        normals = self.smooth_normals()
        snapshot = [p[:] for p in self.vertices]
        c: Vec3 = (float(center[0]), float(center[1]), float(center[2]))
        d: Vec3 = (float(delta[0]), float(delta[1]), float(delta[2]))
        count = self._apply_single(
            brush, c, rad, float(strength), d, bool(invert), normals, snapshot, False
        )
        if self.symmetry_x and abs(c[0]) > 1e-6:
            mc: Vec3 = (-c[0], c[1], c[2])
            md: Vec3 = (-d[0], d[1], d[2])
            count += self._apply_single(
                brush, mc, rad, float(strength), md, bool(invert), normals, snapshot, True
            )
        if count > 0:
            self._bvh_dirty = True
        return count

    def export_obj(self, path: str, *, title: str = "SculptedMesh"):
        """Export the sculpted mesh as a Wavefront `.obj` file."""
        from simulation.solvers._mesh_io import export_obj_mesh

        return export_obj_mesh(self.positions3(), self.triangles, path, title=title)

    def export_usda(
        self, path: str, *, name: str = "SculptedMesh", fps: int = 30
    ):
        """Export the sculpted mesh to pure-ASCII OpenUSD (`.usda`)."""
        from simulation.solvers._mesh_io import export_mesh_dynamics_usda

        pts = self.positions3()
        zeros = [0.0] * len(pts)
        return export_mesh_dynamics_usda(
            path,
            {
                name: {
                    "points": [(0, pts)],
                    "triangles": self.triangles,
                    "scalar_name": "displacement",
                    "scalars": [
                        (
                            0,
                            [
                                math.sqrt(
                                    (p[0] - r[0]) ** 2
                                    + (p[1] - r[1]) ** 2
                                    + (p[2] - r[2]) ** 2
                                )
                                for p, r in zip(self.vertices, self._rest_vertices)
                            ]
                            if self._rest_vertices
                            else zeros,
                        )
                    ],
                }
            },
            fps=fps,
        )
