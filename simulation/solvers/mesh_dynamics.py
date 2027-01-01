"""Pure-Python 2D, 3D, and 4D deformable mesh dynamics via XPBD (Extended Position-Based Dynamics).

Zero third-party numeric dependencies (`numpy`/`scipy` banned) and zero C99/`ctypes` in core
packages; strictly single-threaded per `A0.49`.

Provides:
  - `AABBTree`: lightweight axis-aligned bounding-box BVH broadphase for 3D triangle obstacles.
  - `Mesh2D`: 2D dynamic triangle-mesh deformable body with edge distance, signed-area
    preservation, wall/box/circle collisions, Coulomb friction, restitution, and stress scalars.
  - `ClothMesh3D`: 3D triangle-mesh cloth with structural, shear, and dihedral/opposite-vertex
    bending constraints, floor/sphere/box/BVH-triangle collisions, friction, restitution,
    smooth vertex normals, and von Mises-like stress/strain output.
  - `TetMesh3D`: 3D tetrahedral elastic soft body with edge distance, exact signed-volume
    preservation, boundary-surface extraction, collisions, and per-element/per-vertex stress.
  - `Mesh4D`: 4D Euclidean `(x, y, z, w)` elastic/rotating hypercube (tesseract) and 4-simplex
    (pentachoron) solver with double-plane SO(4) rotation (`XW` + `YZ`), 4D spring and exact
    4-simplex signed-volume constraints, 4D hyperbox/hypersphere collisions, and live
    stereographic or hyperplane 4D-to-3D projection colored by `w`.

Reference: Macklin, Muller, Chentanez (2016), "XPBD: Position-Based Simulation of Compliant
Constrained Dynamics", MIG 2016.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

Vec2 = tuple[float, float]
Vec3 = tuple[float, float, float]
Vec4 = tuple[float, float, float, float]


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


def _closest_point_triangle(p: Vec3, a: Vec3, b: Vec3, c: Vec3) -> Vec3:
    """Closest point on triangle (a, b, c) to point p (Ericson, Real-Time Collision Detection)."""
    cp, _u, _v, _w = _closest_point_triangle_bary(p, a, b, c)
    return cp


def _closest_point_triangle_bary(
    p: Vec3, a: Vec3, b: Vec3, c: Vec3
) -> tuple[Vec3, float, float, float]:
    """Closest point and barycentric coordinates (u, v, w) on triangle (a, b, c) to point p."""
    ab = _sub3(b, a)
    ac = _sub3(c, a)
    ap = _sub3(p, a)
    d1 = _dot3(ab, ap)
    d2 = _dot3(ac, ap)
    if d1 <= 0.0 and d2 <= 0.0:
        return a, 1.0, 0.0, 0.0

    bp = _sub3(p, b)
    d3 = _dot3(ab, bp)
    d4 = _dot3(ac, bp)
    if d3 >= 0.0 and d4 <= d3:
        return b, 0.0, 1.0, 0.0

    vc = d1 * d4 - d3 * d2
    if vc <= 0.0 and d1 >= 0.0 and d3 <= 0.0:
        v = d1 / (d1 - d3) if abs(d1 - d3) > 1e-18 else 0.0
        return (a[0] + v * ab[0], a[1] + v * ab[1], a[2] + v * ab[2]), 1.0 - v, v, 0.0

    cp = _sub3(p, c)
    d5 = _dot3(ab, cp)
    d6 = _dot3(ac, cp)
    if d6 >= 0.0 and d5 <= d6:
        return c, 0.0, 0.0, 1.0

    vb = d5 * d2 - d1 * d6
    if vb <= 0.0 and d2 >= 0.0 and d6 <= 0.0:
        w = d2 / (d2 - d6) if abs(d2 - d6) > 1e-18 else 0.0
        return (a[0] + w * ac[0], a[1] + w * ac[1], a[2] + w * ac[2]), 1.0 - w, 0.0, w

    va = d3 * d6 - d5 * d4
    if va <= 0.0 and (d4 - d3) >= 0.0 and (d5 - d6) >= 0.0:
        denom = (d4 - d3) + (d5 - d6)
        w = (d4 - d3) / denom if abs(denom) > 1e-18 else 0.0
        return (
            (b[0] + w * (c[0] - b[0]), b[1] + w * (c[1] - b[1]), b[2] + w * (c[2] - b[2])),
            0.0,
            1.0 - w,
            w,
        )

    denom = 1.0 / max(1e-18, va + vb + vc)
    v = vb * denom
    w = vc * denom
    u = 1.0 - v - w
    return (
        (
            a[0] + ab[0] * v + ac[0] * w,
            a[1] + ab[1] * v + ac[1] * w,
            a[2] + ab[2] * v + ac[2] * w,
        ),
        u,
        v,
        w,
    )


def _closest_points_segments(
    p1: Vec3, q1: Vec3, p2: Vec3, q2: Vec3
) -> tuple[float, float, Vec3, Vec3]:
    """Closest points between segments [p1, q1] and [p2, q2] (Ericson, Section 5.1.9)."""
    d1 = _sub3(q1, p1)
    d2 = _sub3(q2, p2)
    r = _sub3(p1, p2)
    a = _dot3(d1, d1)
    e = _dot3(d2, d2)
    f = _dot3(d2, r)
    eps = 1e-18
    if a <= eps and e <= eps:
        return 0.0, 0.0, p1, p2
    if a <= eps:
        s = 0.0
        t = _clamp(f / e, 0.0, 1.0)
    else:
        c = _dot3(d1, r)
        if e <= eps:
            t = 0.0
            s = _clamp(-c / a, 0.0, 1.0)
        else:
            b = _dot3(d1, d2)
            denom = a * e - b * b
            if denom != 0.0:
                s = _clamp((b * f - c * e) / denom, 0.0, 1.0)
            else:
                s = 0.0
            t = (b * s + f) / e
            if t < 0.0:
                t = 0.0
                s = _clamp(-c / a, 0.0, 1.0)
            elif t > 1.0:
                t = 1.0
                s = _clamp((b - c) / a, 0.0, 1.0)
    c1 = (p1[0] + d1[0] * s, p1[1] + d1[1] * s, p1[2] + d1[2] * s)
    c2 = (p2[0] + d2[0] * t, p2[1] + d2[1] * t, p2[2] + d2[2] * t)
    return s, t, c1, c2


def _greedy_edge_colors(n_items: int, vertex_tuples: Sequence[Sequence[int]]) -> list[list[int]]:
    """Partition constraints into conflict-free color batches (no shared vertex in a batch)."""
    used_by_vert: list[set[int]] = []
    max_v = -1
    for vt in vertex_tuples:
        for v in vt:
            if v > max_v:
                max_v = v
    if max_v < 0:
        return []
    used_by_vert = [set() for _ in range(max_v + 1)]
    colors: list[list[int]] = []
    for idx in range(n_items):
        vt = vertex_tuples[idx]
        c = 0
        while any(c in used_by_vert[v] for v in vt):
            c += 1
        if c == len(colors):
            colors.append([])
        colors[c].append(idx)
        for v in vt:
            used_by_vert[v].add(c)
    return colors


@dataclass
class _BVHNode:
    bmin: Vec3
    bmax: Vec3
    left: _BVHNode | None = None
    right: _BVHNode | None = None
    indices: list[int] | None = None


class AABBTree:
    """Axis-aligned bounding-box hierarchy (BVH) for fast 3D triangle obstacle queries."""

    def __init__(self, triangles: Sequence[tuple[Vec3, Vec3, Vec3]], leaf_size: int = 4) -> None:
        self.triangles: list[tuple[Vec3, Vec3, Vec3]] = list(triangles)
        self._leaf_size = max(1, int(leaf_size))
        self._aabbs: list[tuple[Vec3, Vec3]] = []
        self._centers: list[Vec3] = []
        for a, b, c in self.triangles:
            mn = (min(a[0], b[0], c[0]), min(a[1], b[1], c[1]), min(a[2], b[2], c[2]))
            mx = (max(a[0], b[0], c[0]), max(a[1], b[1], c[1]), max(a[2], b[2], c[2]))
            self._aabbs.append((mn, mx))
            self._centers.append(((mn[0] + mx[0]) * 0.5, (mn[1] + mx[1]) * 0.5, (mn[2] + mx[2]) * 0.5))
        self.root: _BVHNode | None = (
            self._build(list(range(len(self.triangles)))) if self.triangles else None
        )

    def _build(self, idxs: list[int]) -> _BVHNode:
        mnx = min(self._aabbs[i][0][0] for i in idxs)
        mny = min(self._aabbs[i][0][1] for i in idxs)
        mnz = min(self._aabbs[i][0][2] for i in idxs)
        mxx = max(self._aabbs[i][1][0] for i in idxs)
        mxy = max(self._aabbs[i][1][1] for i in idxs)
        mxz = max(self._aabbs[i][1][2] for i in idxs)
        if len(idxs) <= self._leaf_size:
            return _BVHNode((mnx, mny, mnz), (mxx, mxy, mxz), indices=idxs)
        ex, ey, ez = mxx - mnx, mxy - mny, mxz - mnz
        axis = 0 if (ex >= ey and ex >= ez) else (1 if ey >= ez else 2)
        idxs.sort(key=lambda i: self._centers[i][axis])
        mid = len(idxs) // 2
        return _BVHNode(
            (mnx, mny, mnz),
            (mxx, mxy, mxz),
            left=self._build(idxs[:mid]),
            right=self._build(idxs[mid:]),
        )

    def query_sphere(self, center: Vec3, radius: float) -> list[int]:
        """Return indices of triangles whose AABB overlaps the given sphere."""
        if self.root is None:
            return []
        cx, cy, cz = center
        r2 = radius * radius
        hits: list[int] = []
        stack = [self.root]
        while stack:
            node = stack.pop()
            qx = _clamp(cx, node.bmin[0], node.bmax[0])
            qy = _clamp(cy, node.bmin[1], node.bmax[1])
            qz = _clamp(cz, node.bmin[2], node.bmax[2])
            dx, dy, dz = cx - qx, cy - qy, cz - qz
            if dx * dx + dy * dy + dz * dz > r2:
                continue
            if node.indices is not None:
                hits.extend(node.indices)
            else:
                if node.left is not None:
                    stack.append(node.left)
                if node.right is not None:
                    stack.append(node.right)
        return hits

    def query_aabb(self, bmin: Vec3, bmax: Vec3) -> list[int]:
        """Return indices of triangles whose AABB overlaps `[bmin, bmax]`."""
        if self.root is None:
            return []
        hits: list[int] = []
        stack = [self.root]
        while stack:
            node = stack.pop()
            if (
                node.bmax[0] < bmin[0]
                or node.bmin[0] > bmax[0]
                or node.bmax[1] < bmin[1]
                or node.bmin[1] > bmax[1]
                or node.bmax[2] < bmin[2]
                or node.bmin[2] > bmax[2]
            ):
                continue
            if node.indices is not None:
                hits.extend(node.indices)
            else:
                if node.left is not None:
                    stack.append(node.left)
                if node.right is not None:
                    stack.append(node.right)
        return hits


@dataclass(frozen=True)
class SphereObstacle3D:
    center: Vec3
    radius: float


@dataclass(frozen=True)
class BoxObstacle3D:
    bmin: Vec3
    bmax: Vec3


@dataclass(frozen=True)
class CircleObstacle2D:
    cx: float
    cy: float
    radius: float


@dataclass(frozen=True)
class BoxObstacle2D:
    xmin: float
    ymin: float
    xmax: float
    ymax: float


def compute_smooth_normals(
    positions: Sequence[Vec3], triangles: Sequence[tuple[int, int, int]]
) -> list[Vec3]:
    """Area-weighted smooth per-vertex normals for a 3D triangle mesh."""
    n = len(positions)
    nx = [0.0] * n
    ny = [0.0] * n
    nz = [0.0] * n
    for i, j, k in triangles:
        p0, p1, p2 = positions[i], positions[j], positions[k]
        e1x, e1y, e1z = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        e2x, e2y, e2z = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
        fx = e1y * e2z - e1z * e2y
        fy = e1z * e2x - e1x * e2z
        fz = e1x * e2y - e1y * e2x
        for v in (i, j, k):
            nx[v] += fx
            ny[v] += fy
            nz[v] += fz
    out: list[Vec3] = []
    for v in range(n):
        ln = math.sqrt(nx[v] * nx[v] + ny[v] * ny[v] + nz[v] * nz[v])
        if ln > 1e-18:
            out.append((nx[v] / ln, ny[v] / ln, nz[v] / ln))
        else:
            out.append((0.0, 1.0, 0.0))
    return out


class Mesh2D:
    """2D dynamic triangle-mesh deformable body using XPBD distance + signed-area constraints."""

    def __init__(
        self,
        vertices: Sequence[Vec2],
        triangles: Sequence[tuple[int, int, int]],
        *,
        mass_per_vertex: float = 1.0,
        pinned: Sequence[int] = (),
        stiffness: float = 8000.0,
        area_stiffness: float = 12000.0,
        damping: float = 0.02,
        gravity: Vec2 = (0.0, -9.81),
        restitution: float = 0.45,
        friction: float = 0.35,
        bounds: tuple[float, float, float, float] | None = (-4.0, 0.0, 4.0, 6.0),
    ) -> None:
        self.pos: list[list[float]] = [[float(x), float(y)] for x, y in vertices]
        self.prev: list[list[float]] = [p[:] for p in self.pos]
        self.vel: list[list[float]] = [[0.0, 0.0] for _ in vertices]
        self.rest_pos: list[Vec2] = [(float(x), float(y)) for x, y in vertices]
        n = len(self.pos)
        pin_set = set(pinned)
        inv_m = 1.0 / max(1e-9, float(mass_per_vertex))
        self.inv_m: list[float] = [0.0 if i in pin_set else inv_m for i in range(n)]
        self.mass: list[float] = [0.0 if i in pin_set else float(mass_per_vertex) for i in range(n)]

        # Ensure positive signed rest area
        self.triangles: list[tuple[int, int, int]] = []
        self.rest_areas: list[float] = []
        for i, j, k in triangles:
            a = self._signed_area(i, j, k)
            if a < 0.0:
                j, k = k, j
                a = -a
            self.triangles.append((i, j, k))
            self.rest_areas.append(a)
        self.rest_total_area = sum(self.rest_areas)

        edge_set: set[tuple[int, int]] = set()
        for i, j, k in self.triangles:
            for u, v in ((i, j), (j, k), (k, i)):
                edge_set.add((u, v) if u < v else (v, u))
        self.edges: list[tuple[int, int, float]] = []
        for u, v in sorted(edge_set):
            dx = self.pos[v][0] - self.pos[u][0]
            dy = self.pos[v][1] - self.pos[u][1]
            self.edges.append((u, v, math.hypot(dx, dy)))
        self.edge_colors = _greedy_edge_colors(len(self.edges), [(u, v) for u, v, _ in self.edges])

        self.stiffness = max(1e-6, float(stiffness))
        self.area_stiffness = max(1e-6, float(area_stiffness))
        self.damping = _clamp(float(damping), 0.0, 0.99)
        self.gravity = (float(gravity[0]), float(gravity[1]))
        self.restitution = _clamp(float(restitution), 0.0, 1.0)
        self.friction = max(0.0, float(friction))
        self.bounds = bounds
        self.circles: list[CircleObstacle2D] = []
        self.boxes: list[BoxObstacle2D] = []
        self.contact_count = 0
        self.t = 0.0
        self._edge_strain: list[float] = [0.0] * len(self.edges)

    @classmethod
    def rectangle(
        cls,
        nx: int = 8,
        ny: int = 4,
        width: float = 2.4,
        height: float = 1.2,
        center: Vec2 = (0.0, 2.0),
        **kwargs,
    ) -> Mesh2D:
        nx = max(2, int(nx))
        ny = max(2, int(ny))
        x0 = center[0] - 0.5 * width
        y0 = center[1] - 0.5 * height
        verts: list[Vec2] = []
        for j in range(ny):
            y = y0 + (j / (ny - 1)) * height
            for i in range(nx):
                x = x0 + (i / (nx - 1)) * width
                verts.append((x, y))
        tris: list[tuple[int, int, int]] = []
        for j in range(ny - 1):
            for i in range(nx - 1):
                a = j * nx + i
                b = a + 1
                c = a + nx
                d = c + 1
                if (i + j) % 2 == 0:
                    tris.append((a, b, d))
                    tris.append((a, d, c))
                else:
                    tris.append((a, b, c))
                    tris.append((b, d, c))
        return cls(verts, tris, **kwargs)

    def add_circle_obstacle(self, cx: float, cy: float, radius: float) -> None:
        self.circles.append(CircleObstacle2D(float(cx), float(cy), float(radius)))

    def add_box_obstacle(self, xmin: float, ymin: float, xmax: float, ymax: float) -> None:
        self.boxes.append(BoxObstacle2D(float(xmin), float(ymin), float(xmax), float(ymax)))

    def _signed_area(self, i: int, j: int, k: int) -> float:
        p0, p1, p2 = self.pos[i], self.pos[j], self.pos[k]
        return 0.5 * ((p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0]))

    def total_area(self) -> float:
        return sum(self._signed_area(i, j, k) for i, j, k in self.triangles)

    def volume_drift(self) -> float:
        if self.rest_total_area <= 1e-18:
            return 0.0
        return abs(self.total_area() - self.rest_total_area) / self.rest_total_area

    def _solve_contact_2d(self, idx: int, nx: float, ny: float, depth: float, dt: float) -> None:
        if depth <= 0.0 or self.inv_m[idx] == 0.0:
            return
        p = self.pos[idx]
        v = self.vel[idx]
        p[0] += nx * depth
        p[1] += ny * depth
        vn = v[0] * nx + v[1] * ny
        if vn < 0.0:
            tx, ty = -ny, nx
            vt = v[0] * tx + v[1] * ty
            new_vn = -self.restitution * vn
            jn = (1.0 + self.restitution) * (-vn)
            max_ft = self.friction * jn
            if abs(vt) <= max_ft:
                new_vt = 0.0
            else:
                new_vt = vt - math.copysign(max_ft, vt)
            v[0] = new_vn * nx + new_vt * tx
            v[1] = new_vn * ny + new_vt * ty
            # Adjust prev so XPBD velocity reconstruction preserves bounce + friction
            self.prev[idx][0] = p[0] - v[0] * dt
            self.prev[idx][1] = p[1] - v[1] * dt
        self.contact_count += 1

    def step(self, dt: float, substeps: int = 8, iterations: int = 2) -> None:
        if dt <= 0.0:
            return
        substeps = max(1, int(substeps))
        iterations = max(1, int(iterations))
        h = float(dt) / substeps
        alpha_d = 1.0 / (self.stiffness * h * h)
        alpha_a = 1.0 / (self.area_stiffness * h * h)
        damp = max(0.0, 1.0 - self.damping * h)
        gx, gy = self.gravity
        n = len(self.pos)
        contacts_total = 0

        for _ in range(substeps):
            self.contact_count = 0
            for i in range(n):
                if self.inv_m[i] == 0.0:
                    continue
                v = self.vel[i]
                p = self.pos[i]
                self.prev[i][0] = p[0]
                self.prev[i][1] = p[1]
                v[0] = (v[0] + gx * h) * damp
                v[1] = (v[1] + gy * h) * damp
                p[0] += v[0] * h
                p[1] += v[1] * h

            lamb_d = [0.0] * len(self.edges)
            lamb_a = [0.0] * len(self.triangles)
            for _it in range(iterations):
                for batch in self.edge_colors:
                    for e_idx in batch:
                        u, v, rest = self.edges[e_idx]
                        wu, wv = self.inv_m[u], self.inv_m[v]
                        wsum = wu + wv
                        if wsum == 0.0:
                            continue
                        dx = self.pos[v][0] - self.pos[u][0]
                        dy = self.pos[v][1] - self.pos[u][1]
                        ln = math.hypot(dx, dy)
                        if ln < 1e-12:
                            continue
                        c = ln - rest
                        dl = -(c + alpha_d * lamb_d[e_idx]) / (wsum + alpha_d)
                        lamb_d[e_idx] += dl
                        nx, ny = dx / ln, dy / ln
                        self.pos[u][0] -= wu * dl * nx
                        self.pos[u][1] -= wu * dl * ny
                        self.pos[v][0] += wv * dl * nx
                        self.pos[v][1] += wv * dl * ny

                for t_idx, (i, j, k) in enumerate(self.triangles):
                    w0, w1, w2 = self.inv_m[i], self.inv_m[j], self.inv_m[k]
                    if w0 + w1 + w2 == 0.0:
                        continue
                    p0, p1, p2 = self.pos[i], self.pos[j], self.pos[k]
                    area = 0.5 * ((p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0]))
                    c = area - self.rest_areas[t_idx]
                    g0x, g0y = 0.5 * (p1[1] - p2[1]), 0.5 * (p2[0] - p1[0])
                    g1x, g1y = 0.5 * (p2[1] - p0[1]), 0.5 * (p0[0] - p2[0])
                    g2x, g2y = 0.5 * (p0[1] - p1[1]), 0.5 * (p1[0] - p0[0])
                    denom = (
                        w0 * (g0x * g0x + g0y * g0y)
                        + w1 * (g1x * g1x + g1y * g1y)
                        + w2 * (g2x * g2x + g2y * g2y)
                        + alpha_a
                    )
                    if denom < 1e-18:
                        continue
                    dl = -(c + alpha_a * lamb_a[t_idx]) / denom
                    lamb_a[t_idx] += dl
                    p0[0] += w0 * dl * g0x
                    p0[1] += w0 * dl * g0y
                    p1[0] += w1 * dl * g1x
                    p1[1] += w1 * dl * g1y
                    p2[0] += w2 * dl * g2x
                    p2[1] += w2 * dl * g2y

            for i in range(n):
                if self.inv_m[i] == 0.0:
                    continue
                self.vel[i][0] = (self.pos[i][0] - self.prev[i][0]) / h
                self.vel[i][1] = (self.pos[i][1] - self.prev[i][1]) / h

            # Collisions (walls, circles, boxes)
            for i in range(n):
                if self.inv_m[i] == 0.0:
                    continue
                p = self.pos[i]
                if self.bounds is not None:
                    xmin, ymin, xmax, ymax = self.bounds
                    if p[1] < ymin:
                        self._solve_contact_2d(i, 0.0, 1.0, ymin - p[1], h)
                    elif p[1] > ymax:
                        self._solve_contact_2d(i, 0.0, -1.0, p[1] - ymax, h)
                    if p[0] < xmin:
                        self._solve_contact_2d(i, 1.0, 0.0, xmin - p[0], h)
                    elif p[0] > xmax:
                        self._solve_contact_2d(i, -1.0, 0.0, p[0] - xmax, h)
                for c in self.circles:
                    dx, dy = p[0] - c.cx, p[1] - c.cy
                    d = math.hypot(dx, dy)
                    if d < c.radius:
                        nx, ny = (dx / d, dy / d) if d > 1e-12 else (0.0, 1.0)
                        self._solve_contact_2d(i, nx, ny, c.radius - d, h)
                for b in self.boxes:
                    if b.xmin <= p[0] <= b.xmax and b.ymin <= p[1] <= b.ymax:
                        dl = p[0] - b.xmin
                        dr = b.xmax - p[0]
                        db = p[1] - b.ymin
                        dt_d = b.ymax - p[1]
                        m = min(dl, dr, db, dt_d)
                        if m == dt_d:
                            self._solve_contact_2d(i, 0.0, 1.0, dt_d, h)
                        elif m == db:
                            self._solve_contact_2d(i, 0.0, -1.0, db, h)
                        elif m == dl:
                            self._solve_contact_2d(i, -1.0, 0.0, dl, h)
                        else:
                            self._solve_contact_2d(i, 1.0, 0.0, dr, h)
            contacts_total = max(contacts_total, self.contact_count)

        self.contact_count = contacts_total
        self.t += float(dt)
        for e_idx, (u, v, rest) in enumerate(self.edges):
            ln = math.hypot(self.pos[v][0] - self.pos[u][0], self.pos[v][1] - self.pos[u][1])
            self._edge_strain[e_idx] = abs(ln - rest) / max(1e-9, rest)

    def vertex_stress(self) -> list[float]:
        n = len(self.pos)
        acc = [0.0] * n
        cnt = [0] * n
        for e_idx, (u, v, _rest) in enumerate(self.edges):
            s = self.stiffness * self._edge_strain[e_idx]
            acc[u] += s
            acc[v] += s
            cnt[u] += 1
            cnt[v] += 1
        return [acc[i] / max(1, cnt[i]) for i in range(n)]

    def max_stress(self) -> float:
        vs = self.vertex_stress()
        return max(vs) if vs else 0.0

    def energy(self) -> float:
        ke = 0.0
        pe_g = 0.0
        gy = self.gravity[1]
        for i in range(len(self.pos)):
            m = self.mass[i]
            if m <= 0.0:
                continue
            ke += 0.5 * m * (self.vel[i][0] ** 2 + self.vel[i][1] ** 2)
            pe_g += -m * gy * self.pos[i][1]
        pe_e = 0.0
        for u, v, rest in self.edges:
            ln = math.hypot(self.pos[v][0] - self.pos[u][0], self.pos[v][1] - self.pos[u][1])
            d = ln - rest
            pe_e += 0.5 * self.stiffness * d * d
        return ke + pe_g + pe_e

    def export_obj(self, path: str, *, title: str = "Mesh2D"):
        """Export the current 2D mesh state as a Wavefront `.obj` file."""
        from simulation.solvers._mesh_io import export_obj_mesh

        return export_obj_mesh([(p[0], p[1]) for p in self.pos], self.triangles, path, title=title)

    def export_usda(
        self,
        path: str,
        *,
        frames: Sequence[tuple[int, Sequence[Sequence[float]], Sequence[float]]] | None = None,
        name: str = "Mesh2D",
        fps: int = 30,
    ):
        """Export 2D mesh geometry and stress primvars to pure-ASCII OpenUSD (`.usda`)."""
        from simulation.solvers._mesh_io import export_mesh_dynamics_usda

        if frames is not None:
            pts_f = [(int(fi), [(float(p[0]), float(p[1]), 0.0) for p in pos]) for fi, pos, _ in frames]
            sc_f = [(int(fi), [float(s) for s in sc]) for fi, _, sc in frames]
        else:
            pts_f = [(0, [(float(p[0]), float(p[1]), 0.0) for p in self.pos])]
            sc_f = [(0, self.vertex_stress())]
        return export_mesh_dynamics_usda(
            path,
            {name: {"points": pts_f, "triangles": self.triangles, "scalar_name": "stress", "scalars": sc_f}},
            fps=fps,
        )


class _Mesh3DBase:
    """Shared collision, BVH obstacle, energy, and stress helpers for 3D XPBD meshes."""

    def __init__(
        self,
        vertices: Sequence[Vec3],
        *,
        mass_per_vertex: float = 1.0,
        pinned: Sequence[int] = (),
        stiffness: float = 4000.0,
        damping: float = 0.02,
        gravity: Vec3 = (0.0, -9.81, 0.0),
        restitution: float = 0.4,
        friction: float = 0.35,
        floor_y: float | None = 0.0,
        contact_radius: float = 0.04,
    ) -> None:
        self.pos: list[list[float]] = [[float(x), float(y), float(z)] for x, y, z in vertices]
        self.prev: list[list[float]] = [p[:] for p in self.pos]
        self.vel: list[list[float]] = [[0.0, 0.0, 0.0] for _ in vertices]
        n = len(self.pos)
        pin_set = set(pinned)
        inv_m = 1.0 / max(1e-9, float(mass_per_vertex))
        self.inv_m: list[float] = [0.0 if i in pin_set else inv_m for i in range(n)]
        self.mass: list[float] = [0.0 if i in pin_set else float(mass_per_vertex) for i in range(n)]
        self.stiffness = max(1e-6, float(stiffness))
        self.damping = _clamp(float(damping), 0.0, 0.99)
        self.gravity: Vec3 = (float(gravity[0]), float(gravity[1]), float(gravity[2]))
        self.restitution = _clamp(float(restitution), 0.0, 1.0)
        self.friction = max(0.0, float(friction))
        self.floor_y = floor_y
        self.contact_radius = max(0.0, float(contact_radius))
        self.spheres: list[SphereObstacle3D] = []
        self.boxes: list[BoxObstacle3D] = []
        self._tri_obstacles: list[tuple[Vec3, Vec3, Vec3]] = []
        self._tri_bvh: AABBTree | None = None
        self.contact_count = 0
        self.t = 0.0
        self.edges: list[tuple[int, int, float]] = []
        self._edge_strain: list[float] = []

    def add_sphere_obstacle(self, center: Vec3, radius: float) -> None:
        self.spheres.append(SphereObstacle3D((float(center[0]), float(center[1]), float(center[2])), float(radius)))

    def add_box_obstacle(self, bmin: Vec3, bmax: Vec3) -> None:
        self.boxes.append(
            BoxObstacle3D(
                (float(bmin[0]), float(bmin[1]), float(bmin[2])),
                (float(bmax[0]), float(bmax[1]), float(bmax[2])),
            )
        )

    def add_triangle_obstacles(self, triangles: Sequence[tuple[Vec3, Vec3, Vec3]]) -> None:
        self._tri_obstacles.extend(triangles)
        self._tri_bvh = AABBTree(self._tri_obstacles) if self._tri_obstacles else None

    def _apply_contact_3d(self, idx: int, nx: float, ny: float, nz: float, depth: float, h: float) -> None:
        if depth <= 0.0 or self.inv_m[idx] == 0.0:
            return
        p = self.pos[idx]
        v = self.vel[idx]
        p[0] += nx * depth
        p[1] += ny * depth
        p[2] += nz * depth
        vn = v[0] * nx + v[1] * ny + v[2] * nz
        if vn < 0.0:
            vtx = v[0] - vn * nx
            vty = v[1] - vn * ny
            vtz = v[2] - vn * nz
            vt_len = math.sqrt(vtx * vtx + vty * vty + vtz * vtz)
            new_vn = -self.restitution * vn
            jn = (1.0 + self.restitution) * (-vn)
            max_ft = self.friction * jn
            if vt_len <= max_ft or vt_len < 1e-12:
                scale = 0.0
            else:
                scale = (vt_len - max_ft) / vt_len
            v[0] = new_vn * nx + vtx * scale
            v[1] = new_vn * ny + vty * scale
            v[2] = new_vn * nz + vtz * scale
            self.prev[idx][0] = p[0] - v[0] * h
            self.prev[idx][1] = p[1] - v[1] * h
            self.prev[idx][2] = p[2] - v[2] * h
        self.contact_count += 1

    def _resolve_collisions_3d(self, h: float) -> None:
        rad = self.contact_radius
        for i in range(len(self.pos)):
            if self.inv_m[i] == 0.0:
                continue
            p = self.pos[i]
            if self.floor_y is not None and p[1] < self.floor_y + rad:
                self._apply_contact_3d(i, 0.0, 1.0, 0.0, (self.floor_y + rad) - p[1], h)
            for s in self.spheres:
                dx = p[0] - s.center[0]
                dy = p[1] - s.center[1]
                dz = p[2] - s.center[2]
                d = math.sqrt(dx * dx + dy * dy + dz * dz)
                r_eff = s.radius + rad
                if d < r_eff:
                    if d > 1e-12:
                        nx, ny, nz = dx / d, dy / d, dz / d
                    else:
                        nx, ny, nz = 0.0, 1.0, 0.0
                    self._apply_contact_3d(i, nx, ny, nz, r_eff - d, h)
            for b in self.boxes:
                if (
                    b.bmin[0] - rad <= p[0] <= b.bmax[0] + rad
                    and b.bmin[1] - rad <= p[1] <= b.bmax[1] + rad
                    and b.bmin[2] - rad <= p[2] <= b.bmax[2] + rad
                ):
                    dists = (
                        (p[0] - (b.bmin[0] - rad), (-1.0, 0.0, 0.0)),
                        ((b.bmax[0] + rad) - p[0], (1.0, 0.0, 0.0)),
                        (p[1] - (b.bmin[1] - rad), (0.0, -1.0, 0.0)),
                        ((b.bmax[1] + rad) - p[1], (0.0, 1.0, 0.0)),
                        (p[2] - (b.bmin[2] - rad), (0.0, 0.0, -1.0)),
                        ((b.bmax[2] + rad) - p[2], (0.0, 0.0, 1.0)),
                    )
                    depth, nrm = min(dists, key=lambda x: x[0])
                    self._apply_contact_3d(i, nrm[0], nrm[1], nrm[2], depth, h)
            if self._tri_bvh is not None and rad > 0.0:
                pt: Vec3 = (p[0], p[1], p[2])
                for ti in self._tri_bvh.query_sphere(pt, rad * 1.25):
                    a, b_v, c = self._tri_obstacles[ti]
                    cp = _closest_point_triangle(pt, a, b_v, c)
                    dx, dy, dz = p[0] - cp[0], p[1] - cp[1], p[2] - cp[2]
                    d = math.sqrt(dx * dx + dy * dy + dz * dz)
                    if d < rad:
                        if d > 1e-12:
                            nx, ny, nz = dx / d, dy / d, dz / d
                        else:
                            fn = _cross3(_sub3(b_v, a), _sub3(c, a))
                            fl = math.sqrt(_dot3(fn, fn))
                            nx, ny, nz = (fn[0] / fl, fn[1] / fl, fn[2] / fl) if fl > 1e-12 else (0.0, 1.0, 0.0)
                        self._apply_contact_3d(i, nx, ny, nz, rad - d, h)
                        pt = (p[0], p[1], p[2])

    def _update_edge_strains(self) -> None:
        if len(self._edge_strain) != len(self.edges):
            self._edge_strain = [0.0] * len(self.edges)
        for idx, (u, v, rest) in enumerate(self.edges):
            dx = self.pos[v][0] - self.pos[u][0]
            dy = self.pos[v][1] - self.pos[u][1]
            dz = self.pos[v][2] - self.pos[u][2]
            ln = math.sqrt(dx * dx + dy * dy + dz * dz)
            self._edge_strain[idx] = abs(ln - rest) / max(1e-9, rest)

    def vertex_stress(self) -> list[float]:
        n = len(self.pos)
        acc = [0.0] * n
        cnt = [0] * n
        for idx, (u, v, _rest) in enumerate(self.edges):
            s = self.stiffness * self._edge_strain[idx]
            acc[u] += s
            acc[v] += s
            cnt[u] += 1
            cnt[v] += 1
        return [acc[i] / max(1, cnt[i]) for i in range(n)]

    def max_stress(self) -> float:
        vs = self.vertex_stress()
        return max(vs) if vs else 0.0

    def energy(self) -> float:
        ke = 0.0
        pe_g = 0.0
        gx, gy, gz = self.gravity
        for i in range(len(self.pos)):
            m = self.mass[i]
            if m <= 0.0:
                continue
            vx, vy, vz = self.vel[i]
            ke += 0.5 * m * (vx * vx + vy * vy + vz * vz)
            pe_g += -m * (gx * self.pos[i][0] + gy * self.pos[i][1] + gz * self.pos[i][2])
        pe_e = 0.0
        for u, v, rest in self.edges:
            dx = self.pos[v][0] - self.pos[u][0]
            dy = self.pos[v][1] - self.pos[u][1]
            dz = self.pos[v][2] - self.pos[u][2]
            d = math.sqrt(dx * dx + dy * dy + dz * dz) - rest
            pe_e += 0.5 * self.stiffness * d * d
        return ke + pe_g + pe_e

    def positions3(self) -> list[Vec3]:
        return [(p[0], p[1], p[2]) for p in self.pos]


class ClothMesh3D(_Mesh3DBase):
    """3D triangle-mesh cloth with XPBD structural, shear, and bending constraints."""

    def __init__(
        self,
        vertices: Sequence[Vec3],
        triangles: Sequence[tuple[int, int, int]],
        *,
        mass_per_vertex: float = 0.25,
        pinned: Sequence[int] = (),
        stiffness: float = 6500.0,
        bend_stiffness: float = 650.0,
        damping: float = 0.35,
        gravity: Vec3 = (0.0, -9.81, 0.0),
        restitution: float = 0.2,
        friction: float = 0.55,
        floor_y: float | None = 0.0,
        contact_radius: float = 0.045,
        self_collision: bool = False,
        thickness: float = 0.02,
        self_friction: float = 0.2,
    ) -> None:
        super().__init__(
            vertices,
            mass_per_vertex=mass_per_vertex,
            pinned=pinned,
            stiffness=stiffness,
            damping=damping,
            gravity=gravity,
            restitution=restitution,
            friction=friction,
            floor_y=floor_y,
            contact_radius=contact_radius,
        )
        self.triangles: list[tuple[int, int, int]] = [(int(i), int(j), int(k)) for i, j, k in triangles]
        self.bend_stiffness = max(1e-6, float(bend_stiffness))
        self.self_collision: bool = bool(self_collision)
        self.thickness: float = max(0.0, float(thickness))
        self.self_friction: float = max(0.0, float(self_friction))
        self.self_contact_count: int = 0

        edge_to_opp: dict[tuple[int, int], list[int]] = {}
        for i, j, k in self.triangles:
            for (u, v), opp in (((i, j), k), ((j, k), i), ((k, i), j)):
                key = (u, v) if u < v else (v, u)
                edge_to_opp.setdefault(key, []).append(opp)

        self.edges = []
        for u, v in sorted(edge_to_opp.keys()):
            dx = self.pos[v][0] - self.pos[u][0]
            dy = self.pos[v][1] - self.pos[u][1]
            dz = self.pos[v][2] - self.pos[u][2]
            self.edges.append((u, v, math.sqrt(dx * dx + dy * dy + dz * dz)))
        self.edge_colors = _greedy_edge_colors(len(self.edges), [(u, v) for u, v, _ in self.edges])

        self.bend_edges: list[tuple[int, int, float]] = []
        seen_bend: set[tuple[int, int]] = set()
        for opps in edge_to_opp.values():
            if len(opps) == 2:
                a, b = opps
                key = (a, b) if a < b else (b, a)
                if key not in seen_bend and key not in edge_to_opp:
                    seen_bend.add(key)
                    dx = self.pos[b][0] - self.pos[a][0]
                    dy = self.pos[b][1] - self.pos[a][1]
                    dz = self.pos[b][2] - self.pos[a][2]
                    self.bend_edges.append((a, b, math.sqrt(dx * dx + dy * dy + dz * dz)))
        self.bend_colors = _greedy_edge_colors(
            len(self.bend_edges), [(u, v) for u, v, _ in self.bend_edges]
        )
        self.rest_area = self.surface_area()
        self._edge_strain = [0.0] * len(self.edges)

    @classmethod
    def grid(
        cls,
        nx: int = 16,
        ny: int = 16,
        width: float = 4.2,
        height: float = 4.2,
        y: float = 3.2,
        center_xz: Vec2 = (0.0, 0.0),
        pin_corners: bool = False,
        **kwargs,
    ) -> ClothMesh3D:
        nx = max(2, int(nx))
        ny = max(2, int(ny))
        x0 = center_xz[0] - 0.5 * width
        z0 = center_xz[1] - 0.5 * height
        verts: list[Vec3] = []
        for j in range(ny):
            z = z0 + (j / (ny - 1)) * height
            for i in range(nx):
                x = x0 + (i / (nx - 1)) * width
                verts.append((x, float(y), z))
        tris: list[tuple[int, int, int]] = []
        for j in range(ny - 1):
            for i in range(nx - 1):
                a = j * nx + i
                b = a + 1
                c = a + nx
                d = c + 1
                if (i + j) % 2 == 0:
                    tris.append((a, c, b))
                    tris.append((b, c, d))
                else:
                    tris.append((a, c, d))
                    tris.append((a, d, b))
        pinned = [0, nx - 1] if pin_corners else []
        return cls(verts, tris, pinned=pinned, **kwargs)

    def surface_area(self) -> float:
        total = 0.0
        for i, j, k in self.triangles:
            p0, p1, p2 = self.pos[i], self.pos[j], self.pos[k]
            e1 = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
            e2 = (p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2])
            cr = _cross3(e1, e2)
            total += 0.5 * math.sqrt(_dot3(cr, cr))
        return total

    def volume_drift(self) -> float:
        """Fractional surface-area drift for 2-manifold cloth."""
        if self.rest_area <= 1e-18:
            return 0.0
        return abs(self.surface_area() - self.rest_area) / self.rest_area

    def smooth_normals(self) -> list[Vec3]:
        return compute_smooth_normals(self.positions3(), self.triangles)

    def _resolve_self_collisions(self, h: float) -> None:
        """Dynamic AABBTree self-collision repulsion + Coulomb friction (VT and EE)."""
        th = self.thickness
        if th <= 0.0 or not self.triangles:
            self.self_contact_count = 0
            return
        pos = self.pos
        vel = self.vel
        prev = self.prev
        inv_m = self.inv_m
        mu = self.self_friction
        n_v = len(pos)
        n_e = len(self.edges)
        q_pad = th * 2.0
        contacts = 0

        # Build dynamic BVH over cloth triangles
        tri_geom: list[tuple[Vec3, Vec3, Vec3]] = []
        for a, b, c in self.triangles:
            pa, pb, pc = pos[a], pos[b], pos[c]
            tri_geom.append(
                ((pa[0], pa[1], pa[2]), (pb[0], pb[1], pb[2]), (pc[0], pc[1], pc[2]))
            )
        tri_bvh = AABBTree(tri_geom, leaf_size=4)

        # Vertex-triangle self-collision pass
        for i in range(n_v):
            wp = inv_m[i]
            pi = pos[i]
            pt: Vec3 = (pi[0], pi[1], pi[2])
            hits = tri_bvh.query_sphere(pt, q_pad)
            hits.sort()
            for ti in hits:
                a, b, c = self.triangles[ti]
                if i == a or i == b or i == c:
                    continue
                wa, wb, wc = inv_m[a], inv_m[b], inv_m[c]
                if wp == 0.0 and wa == 0.0 and wb == 0.0 and wc == 0.0:
                    continue
                pa_l, pb_l, pc_l = pos[a], pos[b], pos[c]
                pa_t: Vec3 = (pa_l[0], pa_l[1], pa_l[2])
                pb_t: Vec3 = (pb_l[0], pb_l[1], pb_l[2])
                pc_t: Vec3 = (pc_l[0], pc_l[1], pc_l[2])
                pt = (pi[0], pi[1], pi[2])
                cp, u, v_b, w_b = _closest_point_triangle_bary(pt, pa_t, pb_t, pc_t)
                dx = pi[0] - cp[0]
                dy = pi[1] - cp[1]
                dz = pi[2] - cp[2]
                dist = math.sqrt(dx * dx + dy * dy + dz * dz)
                if dist >= th:
                    continue
                if dist > 1e-12:
                    inv_d = 1.0 / dist
                    nx, ny, nz = dx * inv_d, dy * inv_d, dz * inv_d
                else:
                    fn = _cross3(_sub3(pb_t, pa_t), _sub3(pc_t, pa_t))
                    fl = math.sqrt(_dot3(fn, fn))
                    if fl > 1e-12:
                        nx, ny, nz = fn[0] / fl, fn[1] / fl, fn[2] / fl
                    else:
                        nx, ny, nz = 0.0, 1.0, 0.0
                denom = wp + wa * u * u + wb * v_b * v_b + wc * w_b * w_b
                if denom <= 1e-18:
                    continue
                pen = th - dist
                s_corr = pen / denom
                if wp > 0.0:
                    pi[0] += wp * s_corr * nx
                    pi[1] += wp * s_corr * ny
                    pi[2] += wp * s_corr * nz
                if wa > 0.0:
                    pa_l[0] -= wa * u * s_corr * nx
                    pa_l[1] -= wa * u * s_corr * ny
                    pa_l[2] -= wa * u * s_corr * nz
                if wb > 0.0:
                    pb_l[0] -= wb * v_b * s_corr * nx
                    pb_l[1] -= wb * v_b * s_corr * ny
                    pb_l[2] -= wb * v_b * s_corr * nz
                if wc > 0.0:
                    pc_l[0] -= wc * w_b * s_corr * nx
                    pc_l[1] -= wc * w_b * s_corr * ny
                    pc_l[2] -= wc * w_b * s_corr * nz

                # Coulomb friction + normal damping on relative velocity
                va, vb, vc = vel[a], vel[b], vel[c]
                vi = vel[i]
                vrx = vi[0] - (u * va[0] + v_b * vb[0] + w_b * vc[0])
                vry = vi[1] - (u * va[1] + v_b * vb[1] + w_b * vc[1])
                vrz = vi[2] - (u * va[2] + v_b * vb[2] + w_b * vc[2])
                vn = vrx * nx + vry * ny + vrz * nz
                if vn < 0.0:
                    vtx = vrx - vn * nx
                    vty = vry - vn * ny
                    vtz = vrz - vn * nz
                    vt_len = math.sqrt(vtx * vtx + vty * vty + vtz * vtz)
                    jn = (-vn) / denom
                    dvx, dvy, dvz = jn * nx, jn * ny, jn * nz
                    if vt_len > 1e-12 and mu > 0.0:
                        jt_max = mu * jn
                        jt_req = vt_len / denom
                        jt = jt_max if jt_max < jt_req else jt_req
                        inv_vt = 1.0 / vt_len
                        dvx -= jt * vtx * inv_vt
                        dvy -= jt * vty * inv_vt
                        dvz -= jt * vtz * inv_vt
                    if wp > 0.0:
                        vi[0] += wp * dvx
                        vi[1] += wp * dvy
                        vi[2] += wp * dvz
                        prev[i][0] = pi[0] - vi[0] * h
                        prev[i][1] = pi[1] - vi[1] * h
                        prev[i][2] = pi[2] - vi[2] * h
                    if wa > 0.0:
                        va[0] -= wa * u * dvx
                        va[1] -= wa * u * dvy
                        va[2] -= wa * u * dvz
                        prev[a][0] = pa_l[0] - va[0] * h
                        prev[a][1] = pa_l[1] - va[1] * h
                        prev[a][2] = pa_l[2] - va[2] * h
                    if wb > 0.0:
                        vb[0] -= wb * v_b * dvx
                        vb[1] -= wb * v_b * dvy
                        vb[2] -= wb * v_b * dvz
                        prev[b][0] = pb_l[0] - vb[0] * h
                        prev[b][1] = pb_l[1] - vb[1] * h
                        prev[b][2] = pb_l[2] - vb[2] * h
                    if wc > 0.0:
                        vc[0] -= wc * w_b * dvx
                        vc[1] -= wc * w_b * dvy
                        vc[2] -= wc * w_b * dvz
                        prev[c][0] = pc_l[0] - vc[0] * h
                        prev[c][1] = pc_l[1] - vc[1] * h
                        prev[c][2] = pc_l[2] - vc[2] * h
                contacts += 1

        # Build dynamic BVH over cloth edges for edge-edge self-collision
        edge_geom: list[tuple[Vec3, Vec3, Vec3]] = []
        for u_i, v_i, _rest in self.edges:
            pu, pv = pos[u_i], pos[v_i]
            p_u: Vec3 = (pu[0], pu[1], pu[2])
            p_v: Vec3 = (pv[0], pv[1], pv[2])
            edge_geom.append((p_u, p_v, p_v))
        edge_bvh = AABBTree(edge_geom, leaf_size=4)

        for e1 in range(n_e):
            i0, i1, _r1 = self.edges[e1]
            p0l, p1l = pos[i0], pos[i1]
            bmin = (
                (p0l[0] if p0l[0] < p1l[0] else p1l[0]) - q_pad,
                (p0l[1] if p0l[1] < p1l[1] else p1l[1]) - q_pad,
                (p0l[2] if p0l[2] < p1l[2] else p1l[2]) - q_pad,
            )
            bmax = (
                (p0l[0] if p0l[0] > p1l[0] else p1l[0]) + q_pad,
                (p0l[1] if p0l[1] > p1l[1] else p1l[1]) + q_pad,
                (p0l[2] if p0l[2] > p1l[2] else p1l[2]) + q_pad,
            )
            hits = edge_bvh.query_aabb(bmin, bmax)
            hits.sort()
            w0, w1 = inv_m[i0], inv_m[i1]
            for e2 in hits:
                if e2 <= e1:
                    continue
                j0, j1, _r2 = self.edges[e2]
                if i0 == j0 or i0 == j1 or i1 == j0 or i1 == j1:
                    continue
                w2, w3 = inv_m[j0], inv_m[j1]
                if w0 == 0.0 and w1 == 0.0 and w2 == 0.0 and w3 == 0.0:
                    continue
                q0l, q1l = pos[j0], pos[j1]
                p0t: Vec3 = (p0l[0], p0l[1], p0l[2])
                p1t: Vec3 = (p1l[0], p1l[1], p1l[2])
                q0t: Vec3 = (q0l[0], q0l[1], q0l[2])
                q1t: Vec3 = (q1l[0], q1l[1], q1l[2])
                s_p, t_p, c1, c2 = _closest_points_segments(p0t, p1t, q0t, q1t)
                dx = c1[0] - c2[0]
                dy = c1[1] - c2[1]
                dz = c1[2] - c2[2]
                dist = math.sqrt(dx * dx + dy * dy + dz * dz)
                if dist >= th:
                    continue
                if dist > 1e-12:
                    inv_d = 1.0 / dist
                    nx, ny, nz = dx * inv_d, dy * inv_d, dz * inv_d
                else:
                    cr = _cross3(_sub3(p1t, p0t), _sub3(q1t, q0t))
                    cl = math.sqrt(_dot3(cr, cr))
                    if cl > 1e-12:
                        nx, ny, nz = cr[0] / cl, cr[1] / cl, cr[2] / cl
                    else:
                        nx, ny, nz = 0.0, 1.0, 0.0
                ms0 = 1.0 - s_p
                mt0 = 1.0 - t_p
                denom = w0 * ms0 * ms0 + w1 * s_p * s_p + w2 * mt0 * mt0 + w3 * t_p * t_p
                if denom <= 1e-18:
                    continue
                pen = th - dist
                s_corr = pen / denom
                if w0 > 0.0:
                    p0l[0] += w0 * ms0 * s_corr * nx
                    p0l[1] += w0 * ms0 * s_corr * ny
                    p0l[2] += w0 * ms0 * s_corr * nz
                if w1 > 0.0:
                    p1l[0] += w1 * s_p * s_corr * nx
                    p1l[1] += w1 * s_p * s_corr * ny
                    p1l[2] += w1 * s_p * s_corr * nz
                if w2 > 0.0:
                    q0l[0] -= w2 * mt0 * s_corr * nx
                    q0l[1] -= w2 * mt0 * s_corr * ny
                    q0l[2] -= w2 * mt0 * s_corr * nz
                if w3 > 0.0:
                    q1l[0] -= w3 * t_p * s_corr * nx
                    q1l[1] -= w3 * t_p * s_corr * ny
                    q1l[2] -= w3 * t_p * s_corr * nz

                v0, v1, v2, v3 = vel[i0], vel[i1], vel[j0], vel[j1]
                vrx = (ms0 * v0[0] + s_p * v1[0]) - (mt0 * v2[0] + t_p * v3[0])
                vry = (ms0 * v0[1] + s_p * v1[1]) - (mt0 * v2[1] + t_p * v3[1])
                vrz = (ms0 * v0[2] + s_p * v1[2]) - (mt0 * v2[2] + t_p * v3[2])
                vn = vrx * nx + vry * ny + vrz * nz
                if vn < 0.0:
                    vtx = vrx - vn * nx
                    vty = vry - vn * ny
                    vtz = vrz - vn * nz
                    vt_len = math.sqrt(vtx * vtx + vty * vty + vtz * vtz)
                    jn = (-vn) / denom
                    dvx, dvy, dvz = jn * nx, jn * ny, jn * nz
                    if vt_len > 1e-12 and mu > 0.0:
                        jt_max = mu * jn
                        jt_req = vt_len / denom
                        jt = jt_max if jt_max < jt_req else jt_req
                        inv_vt = 1.0 / vt_len
                        dvx -= jt * vtx * inv_vt
                        dvy -= jt * vty * inv_vt
                        dvz -= jt * vtz * inv_vt
                    if w0 > 0.0:
                        v0[0] += w0 * ms0 * dvx
                        v0[1] += w0 * ms0 * dvy
                        v0[2] += w0 * ms0 * dvz
                        prev[i0][0] = p0l[0] - v0[0] * h
                        prev[i0][1] = p0l[1] - v0[1] * h
                        prev[i0][2] = p0l[2] - v0[2] * h
                    if w1 > 0.0:
                        v1[0] += w1 * s_p * dvx
                        v1[1] += w1 * s_p * dvy
                        v1[2] += w1 * s_p * dvz
                        prev[i1][0] = p1l[0] - v1[0] * h
                        prev[i1][1] = p1l[1] - v1[1] * h
                        prev[i1][2] = p1l[2] - v1[2] * h
                    if w2 > 0.0:
                        v2[0] -= w2 * mt0 * dvx
                        v2[1] -= w2 * mt0 * dvy
                        v2[2] -= w2 * mt0 * dvz
                        prev[j0][0] = q0l[0] - v2[0] * h
                        prev[j0][1] = q0l[1] - v2[1] * h
                        prev[j0][2] = q0l[2] - v2[2] * h
                    if w3 > 0.0:
                        v3[0] -= w3 * t_p * dvx
                        v3[1] -= w3 * t_p * dvy
                        v3[2] -= w3 * t_p * dvz
                        prev[j1][0] = q1l[0] - v3[0] * h
                        prev[j1][1] = q1l[1] - v3[1] * h
                        prev[j1][2] = q1l[2] - v3[2] * h
                contacts += 1

        self.self_contact_count = contacts

    def step(self, dt: float, substeps: int = 6, iterations: int = 3) -> None:
        if dt <= 0.0:
            return
        substeps = max(1, int(substeps))
        iterations = max(1, int(iterations))
        h = float(dt) / substeps
        alpha_s = 1.0 / (self.stiffness * h * h)
        alpha_b = 1.0 / (self.bend_stiffness * h * h)
        damp = max(0.0, 1.0 - self.damping * h)
        gx, gy, gz = self.gravity
        n = len(self.pos)
        max_contacts = 0
        max_self_contacts = 0

        for _ in range(substeps):
            self.contact_count = 0
            self.self_contact_count = 0
            for i in range(n):
                if self.inv_m[i] == 0.0:
                    continue
                p, v = self.pos[i], self.vel[i]
                self.prev[i][0], self.prev[i][1], self.prev[i][2] = p[0], p[1], p[2]
                v[0] = (v[0] + gx * h) * damp
                v[1] = (v[1] + gy * h) * damp
                v[2] = (v[2] + gz * h) * damp
                p[0] += v[0] * h
                p[1] += v[1] * h
                p[2] += v[2] * h

            lamb_s = [0.0] * len(self.edges)
            lamb_b = [0.0] * len(self.bend_edges)
            for _it in range(iterations):
                for batch in self.edge_colors:
                    for e_idx in batch:
                        u, v, rest = self.edges[e_idx]
                        wu, wv = self.inv_m[u], self.inv_m[v]
                        wsum = wu + wv
                        if wsum == 0.0:
                            continue
                        pu, pv = self.pos[u], self.pos[v]
                        dx, dy, dz = pv[0] - pu[0], pv[1] - pu[1], pv[2] - pu[2]
                        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
                        if ln < 1e-12:
                            continue
                        c = ln - rest
                        dl = -(c + alpha_s * lamb_s[e_idx]) / (wsum + alpha_s)
                        lamb_s[e_idx] += dl
                        inv_ln = dl / ln
                        sx, sy, sz = dx * inv_ln, dy * inv_ln, dz * inv_ln
                        pu[0] -= wu * sx
                        pu[1] -= wu * sy
                        pu[2] -= wu * sz
                        pv[0] += wv * sx
                        pv[1] += wv * sy
                        pv[2] += wv * sz

                for batch in self.bend_colors:
                    for b_idx in batch:
                        u, v, rest = self.bend_edges[b_idx]
                        wu, wv = self.inv_m[u], self.inv_m[v]
                        wsum = wu + wv
                        if wsum == 0.0:
                            continue
                        pu, pv = self.pos[u], self.pos[v]
                        dx, dy, dz = pv[0] - pu[0], pv[1] - pu[1], pv[2] - pu[2]
                        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
                        if ln < 1e-12:
                            continue
                        c = ln - rest
                        dl = -(c + alpha_b * lamb_b[b_idx]) / (wsum + alpha_b)
                        lamb_b[b_idx] += dl
                        inv_ln = dl / ln
                        sx, sy, sz = dx * inv_ln, dy * inv_ln, dz * inv_ln
                        pu[0] -= wu * sx
                        pu[1] -= wu * sy
                        pu[2] -= wu * sz
                        pv[0] += wv * sx
                        pv[1] += wv * sy
                        pv[2] += wv * sz

            for i in range(n):
                if self.inv_m[i] == 0.0:
                    continue
                self.vel[i][0] = (self.pos[i][0] - self.prev[i][0]) / h
                self.vel[i][1] = (self.pos[i][1] - self.prev[i][1]) / h
                self.vel[i][2] = (self.pos[i][2] - self.prev[i][2]) / h

            self._resolve_collisions_3d(h)
            if self.self_collision:
                self._resolve_self_collisions(h)
                self.contact_count += self.self_contact_count
                if self.self_contact_count > max_self_contacts:
                    max_self_contacts = self.self_contact_count
            if self.contact_count > max_contacts:
                max_contacts = self.contact_count

        self.contact_count = max_contacts
        self.self_contact_count = max_self_contacts
        self.t += float(dt)
        self._update_edge_strains()

    def export_obj(self, path: str, *, title: str = "ClothMesh3D"):
        """Export the current 3D cloth surface as a Wavefront `.obj` file."""
        from simulation.solvers._mesh_io import export_obj_mesh

        return export_obj_mesh(self.positions3(), self.triangles, path, title=title)

    def export_usda(
        self,
        path: str,
        *,
        frames: Sequence[tuple[int, Sequence[Vec3], Sequence[float]]] | None = None,
        name: str = "ClothMesh3D",
        fps: int = 30,
    ):
        """Export 3D cloth geometry and stress primvars to pure-ASCII OpenUSD (`.usda`)."""
        from simulation.solvers._mesh_io import export_mesh_dynamics_usda

        if frames is not None:
            pts_f = [(int(fi), list(pos)) for fi, pos, _ in frames]
            sc_f = [(int(fi), [float(s) for s in sc]) for fi, _, sc in frames]
        else:
            pts_f = [(0, self.positions3())]
            sc_f = [(0, self.vertex_stress())]
        return export_mesh_dynamics_usda(
            path,
            {name: {"points": pts_f, "triangles": self.triangles, "scalar_name": "stress", "scalars": sc_f}},
            fps=fps,
        )


class TetMesh3D(_Mesh3DBase):
    """3D tetrahedral elastic soft body with XPBD edge + signed-volume preservation."""

    def __init__(
        self,
        vertices: Sequence[Vec3],
        tets: Sequence[tuple[int, int, int, int]],
        *,
        mass_per_vertex: float = 0.5,
        pinned: Sequence[int] = (),
        stiffness: float = 5500.0,
        volume_stiffness: float = 28000.0,
        damping: float = 0.08,
        gravity: Vec3 = (0.0, -9.81, 0.0),
        restitution: float = 0.58,
        friction: float = 0.35,
        floor_y: float | None = 0.0,
        contact_radius: float = 0.02,
    ) -> None:
        super().__init__(
            vertices,
            mass_per_vertex=mass_per_vertex,
            pinned=pinned,
            stiffness=stiffness,
            damping=damping,
            gravity=gravity,
            restitution=restitution,
            friction=friction,
            floor_y=floor_y,
            contact_radius=contact_radius,
        )
        self.volume_stiffness = max(1e-6, float(volume_stiffness))
        self.tets: list[tuple[int, int, int, int]] = []
        self.rest_volumes: list[float] = []
        for a, b, c, d in tets:
            v = self._signed_volume(a, b, c, d)
            if v < 0.0:
                c, d = d, c
                v = -v
            self.tets.append((int(a), int(b), int(c), int(d)))
            self.rest_volumes.append(v)
        self.rest_total_volume = sum(self.rest_volumes)

        edge_set: set[tuple[int, int]] = set()
        face_counts: dict[tuple[int, int, int], list[tuple[int, int, int, int]]] = {}
        for a, b, c, d in self.tets:
            for u, v in ((a, b), (a, c), (a, d), (b, c), (b, d), (c, d)):
                edge_set.add((u, v) if u < v else (v, u))
            # Positive-oriented tet faces pointing outward when (a,b,c,d) has V > 0
            for f0, f1, f2, opp in (
                (a, c, b, d),
                (a, b, d, c),
                (a, d, c, b),
                (b, c, d, a),
            ):
                key = tuple(sorted((f0, f1, f2)))
                face_counts.setdefault(key, []).append((f0, f1, f2, opp))

        self.surface_triangles: list[tuple[int, int, int]] = []
        for entries in face_counts.values():
            if len(entries) == 1:
                f0, f1, f2, opp = entries[0]
                p0, p1, p2, po = self.pos[f0], self.pos[f1], self.pos[f2], self.pos[opp]
                n = _cross3(
                    (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]),
                    (p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]),
                )
                to_opp = (po[0] - p0[0], po[1] - p0[1], po[2] - p0[2])
                if _dot3(n, to_opp) > 0.0:
                    self.surface_triangles.append((f0, f2, f1))
                else:
                    self.surface_triangles.append((f0, f1, f2))

        self.edges = []
        for u, v in sorted(edge_set):
            dx = self.pos[v][0] - self.pos[u][0]
            dy = self.pos[v][1] - self.pos[u][1]
            dz = self.pos[v][2] - self.pos[u][2]
            self.edges.append((u, v, math.sqrt(dx * dx + dy * dy + dz * dz)))
        self.edge_colors = _greedy_edge_colors(len(self.edges), [(u, v) for u, v, _ in self.edges])
        self.tet_colors = _greedy_edge_colors(len(self.tets), self.tets)
        self._edge_strain = [0.0] * len(self.edges)

    @classmethod
    def box(
        cls,
        nx: int = 2,
        ny: int = 2,
        nz: int = 2,
        size: Vec3 = (1.1, 1.1, 1.1),
        center: Vec3 = (0.0, 2.5, 0.0),
        **kwargs,
    ) -> TetMesh3D:
        """Build a watertight tetrahedralized box using parity-alternating 5-tet decomposition."""
        nx, ny, nz = max(1, int(nx)), max(1, int(ny)), max(1, int(nz))
        sx, sy, sz = float(size[0]), float(size[1]), float(size[2])
        x0 = center[0] - 0.5 * sx
        y0 = center[1] - 0.5 * sy
        z0 = center[2] - 0.5 * sz
        verts: list[Vec3] = []
        for k in range(nz + 1):
            z = z0 + (k / nz) * sz
            for j in range(ny + 1):
                y = y0 + (j / ny) * sy
                for i in range(nx + 1):
                    x = x0 + (i / nx) * sx
                    verts.append((x, y, z))

        def vid(i: int, j: int, k: int) -> int:
            return (k * (ny + 1) + j) * (nx + 1) + i

        tets: list[tuple[int, int, int, int]] = []
        for k in range(nz):
            for j in range(ny):
                for i in range(nx):
                    v000 = vid(i, j, k)
                    v100 = vid(i + 1, j, k)
                    v010 = vid(i, j + 1, k)
                    v110 = vid(i + 1, j + 1, k)
                    v001 = vid(i, j, k + 1)
                    v101 = vid(i + 1, j, k + 1)
                    v011 = vid(i, j + 1, k + 1)
                    v111 = vid(i + 1, j + 1, k + 1)
                    if (i + j + k) % 2 == 0:
                        tets.extend(
                            [
                                (v000, v100, v010, v001),
                                (v110, v100, v010, v111),
                                (v101, v100, v001, v111),
                                (v011, v010, v001, v111),
                                (v100, v010, v001, v111),
                            ]
                        )
                    else:
                        tets.extend(
                            [
                                (v100, v110, v000, v101),
                                (v010, v110, v000, v011),
                                (v001, v000, v101, v011),
                                (v111, v110, v101, v011),
                                (v110, v000, v101, v011),
                            ]
                        )
        return cls(verts, tets, **kwargs)

    def _signed_volume(self, a: int, b: int, c: int, d: int) -> float:
        p0, p1, p2, p3 = self.pos[a], self.pos[b], self.pos[c], self.pos[d]
        e1 = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
        e2 = (p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2])
        e3 = (p3[0] - p0[0], p3[1] - p0[1], p3[2] - p0[2])
        return _dot3(e1, _cross3(e2, e3)) / 6.0

    def total_volume(self) -> float:
        return sum(self._signed_volume(a, b, c, d) for a, b, c, d in self.tets)

    def volume_drift(self) -> float:
        if self.rest_total_volume <= 1e-18:
            return 0.0
        return abs(self.total_volume() - self.rest_total_volume) / self.rest_total_volume

    def smooth_normals(self) -> list[Vec3]:
        return compute_smooth_normals(self.positions3(), self.surface_triangles)

    def step(self, dt: float, substeps: int = 8, iterations: int = 3) -> None:
        if dt <= 0.0:
            return
        substeps = max(1, int(substeps))
        iterations = max(1, int(iterations))
        h = float(dt) / substeps
        alpha_e = 1.0 / (self.stiffness * h * h)
        alpha_v = 1.0 / (self.volume_stiffness * h * h)
        damp = max(0.0, 1.0 - self.damping * h)
        gx, gy, gz = self.gravity
        n = len(self.pos)
        max_contacts = 0

        for _ in range(substeps):
            self.contact_count = 0
            for i in range(n):
                if self.inv_m[i] == 0.0:
                    continue
                p, v = self.pos[i], self.vel[i]
                self.prev[i][0], self.prev[i][1], self.prev[i][2] = p[0], p[1], p[2]
                v[0] = (v[0] + gx * h) * damp
                v[1] = (v[1] + gy * h) * damp
                v[2] = (v[2] + gz * h) * damp
                p[0] += v[0] * h
                p[1] += v[1] * h
                p[2] += v[2] * h

            lamb_e = [0.0] * len(self.edges)
            lamb_v = [0.0] * len(self.tets)
            for _it in range(iterations):
                for batch in self.edge_colors:
                    for e_idx in batch:
                        u, v, rest = self.edges[e_idx]
                        wu, wv = self.inv_m[u], self.inv_m[v]
                        wsum = wu + wv
                        if wsum == 0.0:
                            continue
                        pu, pv = self.pos[u], self.pos[v]
                        dx, dy, dz = pv[0] - pu[0], pv[1] - pu[1], pv[2] - pu[2]
                        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
                        if ln < 1e-12:
                            continue
                        c = ln - rest
                        dl = -(c + alpha_e * lamb_e[e_idx]) / (wsum + alpha_e)
                        lamb_e[e_idx] += dl
                        inv_ln = dl / ln
                        sx, sy, sz = dx * inv_ln, dy * inv_ln, dz * inv_ln
                        pu[0] -= wu * sx
                        pu[1] -= wu * sy
                        pu[2] -= wu * sz
                        pv[0] += wv * sx
                        pv[1] += wv * sy
                        pv[2] += wv * sz

                for batch in self.tet_colors:
                    for t_idx in batch:
                        a, b, c_i, d = self.tets[t_idx]
                        w0, w1, w2, w3 = self.inv_m[a], self.inv_m[b], self.inv_m[c_i], self.inv_m[d]
                        if w0 + w1 + w2 + w3 == 0.0:
                            continue
                        p0, p1, p2, p3 = self.pos[a], self.pos[b], self.pos[c_i], self.pos[d]
                        e1 = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
                        e2 = (p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2])
                        e3 = (p3[0] - p0[0], p3[1] - p0[1], p3[2] - p0[2])
                        c23 = _cross3(e2, e3)
                        c31 = _cross3(e3, e1)
                        c12 = _cross3(e1, e2)
                        vol6 = _dot3(e1, c23)
                        c_val = vol6 / 6.0 - self.rest_volumes[t_idx]
                        inv6 = 1.0 / 6.0
                        g1 = (c23[0] * inv6, c23[1] * inv6, c23[2] * inv6)
                        g2 = (c31[0] * inv6, c31[1] * inv6, c31[2] * inv6)
                        g3 = (c12[0] * inv6, c12[1] * inv6, c12[2] * inv6)
                        g0 = (-(g1[0] + g2[0] + g3[0]), -(g1[1] + g2[1] + g3[1]), -(g1[2] + g2[2] + g3[2]))
                        denom = (
                            w0 * _dot3(g0, g0)
                            + w1 * _dot3(g1, g1)
                            + w2 * _dot3(g2, g2)
                            + w3 * _dot3(g3, g3)
                            + alpha_v
                        )
                        if denom < 1e-18:
                            continue
                        dl = -(c_val + alpha_v * lamb_v[t_idx]) / denom
                        lamb_v[t_idx] += dl
                        p0[0] += w0 * dl * g0[0]
                        p0[1] += w0 * dl * g0[1]
                        p0[2] += w0 * dl * g0[2]
                        p1[0] += w1 * dl * g1[0]
                        p1[1] += w1 * dl * g1[1]
                        p1[2] += w1 * dl * g1[2]
                        p2[0] += w2 * dl * g2[0]
                        p2[1] += w2 * dl * g2[1]
                        p2[2] += w2 * dl * g2[2]
                        p3[0] += w3 * dl * g3[0]
                        p3[1] += w3 * dl * g3[1]
                        p3[2] += w3 * dl * g3[2]

            for i in range(n):
                if self.inv_m[i] == 0.0:
                    continue
                self.vel[i][0] = (self.pos[i][0] - self.prev[i][0]) / h
                self.vel[i][1] = (self.pos[i][1] - self.prev[i][1]) / h
                self.vel[i][2] = (self.pos[i][2] - self.prev[i][2]) / h

            self._resolve_collisions_3d(h)
            if self.contact_count > max_contacts:
                max_contacts = self.contact_count

        self.contact_count = max_contacts
        self.t += float(dt)
        self._update_edge_strains()

    def export_obj(
        self, path: str, *, title: str = "TetMesh3D", compact_surface: bool = True
    ):
        """Export the current 3D tetrahedral boundary surface as a Wavefront `.obj` file.

        When `compact_surface` is True (default), emit only the vertices referenced by
        `surface_triangles` with remapped 1-based indices so downstream importers report
        zero pruned/unused vertices.
        """
        from simulation.solvers._mesh_io import export_obj_mesh

        if not compact_surface:
            return export_obj_mesh(self.positions3(), self.surface_triangles, path, title=title)

        used_map: dict[int, int] = {}
        compact_verts: list[Vec3] = []
        compact_tris: list[tuple[int, int, int]] = []
        for a, b, c in self.surface_triangles:
            remapped = []
            for idx in (a, b, c):
                ni = used_map.get(idx)
                if ni is None:
                    ni = len(compact_verts)
                    used_map[idx] = ni
                    p = self.pos[idx]
                    compact_verts.append((p[0], p[1], p[2]))
                remapped.append(ni)
            compact_tris.append((remapped[0], remapped[1], remapped[2]))
        return export_obj_mesh(compact_verts, compact_tris, path, title=title)

    def export_usda(
        self,
        path: str,
        *,
        frames: Sequence[tuple[int, Sequence[Vec3], Sequence[float]]] | None = None,
        name: str = "TetMesh3D",
        fps: int = 30,
    ):
        """Export 3D tetrahedral boundary geometry and stress primvars to OpenUSD (`.usda`)."""
        from simulation.solvers._mesh_io import export_mesh_dynamics_usda

        if frames is not None:
            pts_f = [(int(fi), list(pos)) for fi, pos, _ in frames]
            sc_f = [(int(fi), [float(s) for s in sc]) for fi, _, sc in frames]
        else:
            pts_f = [(0, self.positions3())]
            sc_f = [(0, self.vertex_stress())]
        return export_mesh_dynamics_usda(
            path,
            {
                name: {
                    "points": pts_f,
                    "triangles": self.surface_triangles,
                    "scalar_name": "stress",
                    "scalars": sc_f,
                }
            },
            fps=fps,
        )


def _det4(m: Sequence[Sequence[float]]) -> float:
    """Determinant of a 4x4 matrix by cofactor expansion."""
    a00, a01, a02, a03 = m[0]
    a10, a11, a12, a13 = m[1]
    a20, a21, a22, a23 = m[2]
    a30, a31, a32, a33 = m[3]
    s0 = a00 * a11 - a10 * a01
    s1 = a00 * a12 - a10 * a02
    s2 = a00 * a13 - a10 * a03
    s3 = a01 * a12 - a11 * a02
    s4 = a01 * a13 - a11 * a03
    s5 = a02 * a13 - a12 * a03
    c5 = a22 * a33 - a32 * a23
    c4 = a21 * a33 - a31 * a23
    c3 = a21 * a32 - a31 * a22
    c2 = a20 * a33 - a30 * a23
    c1 = a20 * a32 - a30 * a22
    c0 = a20 * a31 - a30 * a21
    return s0 * c5 - s1 * c4 + s2 * c3 + s3 * c2 - s4 * c1 + s5 * c0


def _hodge_cross4(a: Sequence[float], b: Sequence[float], c: Sequence[float]) -> Vec4:
    """Generalized 4D cross product `(d)` satisfying `dot(d, v) = det([v, a, b, c])`."""
    d0 = a[1] * (b[2] * c[3] - b[3] * c[2]) - a[2] * (b[1] * c[3] - b[3] * c[1]) + a[3] * (b[1] * c[2] - b[2] * c[1])
    d1 = -(a[0] * (b[2] * c[3] - b[3] * c[2]) - a[2] * (b[0] * c[3] - b[3] * c[0]) + a[3] * (b[0] * c[2] - b[2] * c[0]))
    d2 = a[0] * (b[1] * c[3] - b[3] * c[1]) - a[1] * (b[0] * c[3] - b[3] * c[0]) + a[3] * (b[0] * c[1] - b[1] * c[0])
    d3 = -(a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0]))
    return (d0, d1, d2, d3)


class Mesh4D:
    """4D Euclidean `(x, y, z, w)` elastic & rotating hypercube (tesseract) or 4-simplex solver."""

    def __init__(
        self,
        vertices: Sequence[Vec4],
        edges: Sequence[tuple[int, int]],
        triangles: Sequence[tuple[int, int, int]] = (),
        simplices: Sequence[tuple[int, int, int, int, int]] = (),
        *,
        mass_per_vertex: float = 0.5,
        stiffness: float = 4800.0,
        volume_stiffness: float = 16000.0,
        damping: float = 0.04,
        gravity: Vec4 = (0.0, -3.5, 0.0, 0.0),
        omega_xw: float = 0.85,
        omega_yz: float = 0.55,
        restitution: float = 0.82,
        friction: float = 0.12,
        hyperbox: tuple[Vec4, Vec4] | None = ((-2.6, -2.0, -2.6, -2.2), (2.6, 2.8, 2.6, 2.2)),
        hypersphere: tuple[Vec4, float] | None = None,
        structural_edge_count: int | None = None,
    ) -> None:
        self.pos: list[list[float]] = [list(v) for v in vertices]
        self.prev: list[list[float]] = [list(v) for v in vertices]
        self.vel: list[list[float]] = [[0.0, 0.0, 0.0, 0.0] for _ in vertices]
        n = len(self.pos)
        inv_m = 1.0 / max(1e-9, float(mass_per_vertex))
        self.inv_m: list[float] = [inv_m] * n
        self.mass: list[float] = [float(mass_per_vertex)] * n

        self.edges: list[tuple[int, int, float]] = []
        seen: set[tuple[int, int]] = set()
        for u, v in edges:
            key = (int(u), int(v)) if u < v else (int(v), int(u))
            if key in seen or key[0] == key[1]:
                continue
            seen.add(key)
            pu, pv = self.pos[key[0]], self.pos[key[1]]
            ln = math.sqrt(sum((pv[a] - pu[a]) ** 2 for a in range(4)))
            self.edges.append((key[0], key[1], ln))
        self.structural_edge_count = (
            len(self.edges) if structural_edge_count is None else int(structural_edge_count)
        )
        self.triangles: list[tuple[int, int, int]] = [(int(i), int(j), int(k)) for i, j, k in triangles]
        self.edge_colors = _greedy_edge_colors(len(self.edges), [(u, v) for u, v, _ in self.edges])

        self.simplices: list[tuple[int, int, int, int, int]] = []
        self.rest_volumes: list[float] = []
        for s in simplices:
            a, b, c, d, e = (int(x) for x in s)
            vol = self._signed_volume_4d(a, b, c, d, e)
            if vol < 0.0:
                d, e = e, d
                vol = -vol
            self.simplices.append((a, b, c, d, e))
            self.rest_volumes.append(vol)
        self.rest_total_volume = sum(self.rest_volumes)

        self.stiffness = max(1e-6, float(stiffness))
        self.volume_stiffness = max(1e-6, float(volume_stiffness))
        self.damping = _clamp(float(damping), 0.0, 0.99)
        self.gravity: Vec4 = (float(gravity[0]), float(gravity[1]), float(gravity[2]), float(gravity[3]))
        self.omega_xw = float(omega_xw)
        self.omega_yz = float(omega_yz)
        self.restitution = _clamp(float(restitution), 0.0, 1.0)
        self.friction = max(0.0, float(friction))
        self.hyperbox = hyperbox
        self.hypersphere = hypersphere
        self.contact_count = 0
        self.t = 0.0
        self._edge_strain: list[float] = [0.0] * len(self.edges)

    @classmethod
    def tesseract(
        cls,
        half_extent: float = 0.95,
        center: Vec4 = (0.0, 0.6, 0.0, 0.0),
        initial_vel: Vec4 = (1.15, 1.4, -0.75, 0.9),
        **kwargs,
    ) -> Mesh4D:
        """Build an elastic 4D hypercube (16 vertices, 32 structural edges + bracing diagonals, 48 face tris)."""
        h = float(half_extent)
        cx, cy, cz, cw = (float(x) for x in center)
        verts: list[Vec4] = []
        for idx in range(16):
            x = cx + (h if (idx & 1) else -h)
            y = cy + (h if (idx & 2) else -h)
            z = cz + (h if (idx & 4) else -h)
            w = cw + (h if (idx & 8) else -h)
            verts.append((x, y, z, w))

        structural: list[tuple[int, int]] = []
        bracing: list[tuple[int, int]] = []
        for i in range(16):
            for j in range(i + 1, 16):
                hamming = bin(i ^ j).count("1")
                if hamming == 1:
                    structural.append((i, j))
                elif hamming in (2, 4):
                    bracing.append((i, j))

        # 24 square faces -> 48 triangles
        tris: list[tuple[int, int, int]] = []
        for a in range(4):
            for b in range(a + 1, 4):
                other = [k for k in range(4) if k != a and k != b]
                for s0 in (0, 1):
                    for s1 in (0, 1):
                        base = (s0 << other[0]) | (s1 << other[1])
                        v00 = base
                        v10 = base | (1 << a)
                        v01 = base | (1 << b)
                        v11 = base | (1 << a) | (1 << b)
                        tris.append((v00, v10, v11))
                        tris.append((v00, v11, v01))

        # 16 corner-anchored 4-simplices spanning the hypercube for volume preservation
        simplices: list[tuple[int, int, int, int, int]] = []
        for origin in (0, 15):
            n0 = origin ^ 1
            n1 = origin ^ 2
            n2 = origin ^ 4
            n3 = origin ^ 8
            simplices.append((origin, n0, n1, n2, n3))

        mesh = cls(
            verts,
            structural + bracing,
            triangles=tris,
            simplices=simplices,
            structural_edge_count=len(structural),
            **kwargs,
        )
        for v in mesh.vel:
            v[0], v[1], v[2], v[3] = (float(x) for x in initial_vel)
        return mesh

    @classmethod
    def pentachoron(
        cls,
        size: float = 1.25,
        center: Vec4 = (0.0, 0.5, 0.0, 0.0),
        **kwargs,
    ) -> Mesh4D:
        """Build a regular 5-vertex 4-simplex (pentachoron) with exact 4-volume constraint."""
        s = float(size)
        r5 = 1.0 / math.sqrt(5.0)
        base: list[Vec4] = [
            (1.0, 1.0, 1.0, -r5),
            (1.0, -1.0, -1.0, -r5),
            (-1.0, 1.0, -1.0, -r5),
            (-1.0, -1.0, 1.0, -r5),
            (0.0, 0.0, 0.0, 4.0 * r5),
        ]
        scale = s / math.sqrt(8.0)
        verts = [
            (center[0] + v[0] * scale, center[1] + v[1] * scale, center[2] + v[2] * scale, center[3] + v[3] * scale)
            for v in base
        ]
        edges = [(i, j) for i in range(5) for j in range(i + 1, 5)]
        tris = [(i, j, k) for i in range(5) for j in range(i + 1, 5) for k in range(j + 1, 5)]
        return cls(verts, edges, triangles=tris, simplices=[(0, 1, 2, 3, 4)], **kwargs)

    def _signed_volume_4d(self, a: int, b: int, c: int, d: int, e: int) -> float:
        p0 = self.pos[a]
        rows = [[self.pos[idx][k] - p0[k] for k in range(4)] for idx in (b, c, d, e)]
        return _det4(rows) / 24.0

    def total_volume(self) -> float:
        return sum(self._signed_volume_4d(*s) for s in self.simplices)

    def volume_drift(self) -> float:
        if self.rest_total_volume <= 1e-18:
            return 0.0
        return abs(self.total_volume() - self.rest_total_volume) / self.rest_total_volume

    def center(self) -> Vec4:
        n = len(self.pos)
        if n == 0:
            return (0.0, 0.0, 0.0, 0.0)
        return (
            sum(p[0] for p in self.pos) / n,
            sum(p[1] for p in self.pos) / n,
            sum(p[2] for p in self.pos) / n,
            sum(p[3] for p in self.pos) / n,
        )

    def apply_so4_rotation(self, angle_xw: float, angle_yz: float) -> None:
        """Apply exact double-plane SO(4) rotation in the XW and YZ planes around the centroid."""
        cx, cy, cz, cw = self.center()
        cxw, sxw = math.cos(angle_xw), math.sin(angle_xw)
        cyz, syz = math.cos(angle_yz), math.sin(angle_yz)
        for p, v in zip(self.pos, self.vel):
            dx, dy, dz, dw = p[0] - cx, p[1] - cy, p[2] - cz, p[3] - cw
            nx = cxw * dx - sxw * dw
            nw = sxw * dx + cxw * dw
            ny = cyz * dy - syz * dz
            nz = syz * dy + cyz * dz
            p[0], p[1], p[2], p[3] = cx + nx, cy + ny, cz + nz, cw + nw
            # Rotate velocity vector synchronously so angular motion stays isometric
            vx, vy, vz, vw = v
            nvx = cxw * vx - sxw * vw
            nvw = sxw * vx + cxw * vw
            nvy = cyz * vy - syz * vz
            nvz = syz * vy + cyz * vz
            v[0], v[1], v[2], v[3] = nvx, nvy, nvz, nvw

    def _apply_contact_4d(self, idx: int, nrm: Vec4, depth: float, h: float) -> None:
        if depth <= 0.0:
            return
        p, v = self.pos[idx], self.vel[idx]
        for a in range(4):
            p[a] += nrm[a] * depth
        vn = sum(v[a] * nrm[a] for a in range(4))
        if vn < 0.0:
            vt = [v[a] - vn * nrm[a] for a in range(4)]
            vt_len = math.sqrt(sum(x * x for x in vt))
            new_vn = -self.restitution * vn
            jn = (1.0 + self.restitution) * (-vn)
            max_ft = self.friction * jn
            scale = 0.0 if (vt_len <= max_ft or vt_len < 1e-12) else (vt_len - max_ft) / vt_len
            for a in range(4):
                v[a] = new_vn * nrm[a] + vt[a] * scale
                self.prev[idx][a] = p[a] - v[a] * h
        self.contact_count += 1

    def step(self, dt: float, substeps: int = 6, iterations: int = 3) -> None:
        if dt <= 0.0:
            return
        substeps = max(1, int(substeps))
        iterations = max(1, int(iterations))
        h = float(dt) / substeps
        alpha_e = 1.0 / (self.stiffness * h * h)
        alpha_v = 1.0 / (self.volume_stiffness * h * h)
        damp = max(0.0, 1.0 - self.damping * h)
        n = len(self.pos)
        max_contacts = 0

        for _ in range(substeps):
            self.contact_count = 0
            # Apply smooth SO(4) double-plane spin before elastic step
            if abs(self.omega_xw) > 0.0 or abs(self.omega_yz) > 0.0:
                self.apply_so4_rotation(self.omega_xw * h, self.omega_yz * h)

            for i in range(n):
                p, v = self.pos[i], self.vel[i]
                for a in range(4):
                    self.prev[i][a] = p[a]
                    v[a] = (v[a] + self.gravity[a] * h) * damp
                    p[a] += v[a] * h

            lamb_e = [0.0] * len(self.edges)
            lamb_v = [0.0] * len(self.simplices)
            for _it in range(iterations):
                for batch in self.edge_colors:
                    for e_idx in batch:
                        u, v, rest = self.edges[e_idx]
                        wu, wv = self.inv_m[u], self.inv_m[v]
                        pu, pv = self.pos[u], self.pos[v]
                        d0 = pv[0] - pu[0]
                        d1 = pv[1] - pu[1]
                        d2 = pv[2] - pu[2]
                        d3 = pv[3] - pu[3]
                        ln = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2 + d3 * d3)
                        if ln < 1e-12:
                            continue
                        c = ln - rest
                        dl = -(c + alpha_e * lamb_e[e_idx]) / (wu + wv + alpha_e)
                        lamb_e[e_idx] += dl
                        inv_ln = dl / ln
                        pu[0] -= wu * d0 * inv_ln
                        pu[1] -= wu * d1 * inv_ln
                        pu[2] -= wu * d2 * inv_ln
                        pu[3] -= wu * d3 * inv_ln
                        pv[0] += wv * d0 * inv_ln
                        pv[1] += wv * d1 * inv_ln
                        pv[2] += wv * d2 * inv_ln
                        pv[3] += wv * d3 * inv_ln

                for s_idx, (a, b, c_i, d, e) in enumerate(self.simplices):
                    p0 = self.pos[a]
                    e1 = [self.pos[b][k] - p0[k] for k in range(4)]
                    e2 = [self.pos[c_i][k] - p0[k] for k in range(4)]
                    e3 = [self.pos[d][k] - p0[k] for k in range(4)]
                    e4 = [self.pos[e][k] - p0[k] for k in range(4)]
                    inv24 = 1.0 / 24.0
                    h1 = _hodge_cross4(e2, e3, e4)
                    g1 = [x * inv24 for x in h1]
                    vol = (e1[0] * h1[0] + e1[1] * h1[1] + e1[2] * h1[2] + e1[3] * h1[3]) * inv24
                    c_val = vol - self.rest_volumes[s_idx]
                    h2 = _hodge_cross4(e3, e4, e1)
                    g2 = [-x * inv24 for x in h2]
                    h3 = _hodge_cross4(e4, e1, e2)
                    g3 = [x * inv24 for x in h3]
                    h4 = _hodge_cross4(e1, e2, e3)
                    g4 = [-x * inv24 for x in h4]
                    g0 = [-(g1[k] + g2[k] + g3[k] + g4[k]) for k in range(4)]
                    denom = alpha_v
                    for idx_v, gv in ((a, g0), (b, g1), (c_i, g2), (d, g3), (e, g4)):
                        denom += self.inv_m[idx_v] * sum(x * x for x in gv)
                    if denom < 1e-18:
                        continue
                    dl = -(c_val + alpha_v * lamb_v[s_idx]) / denom
                    lamb_v[s_idx] += dl
                    for idx_v, gv in ((a, g0), (b, g1), (c_i, g2), (d, g3), (e, g4)):
                        w = self.inv_m[idx_v]
                        pv = self.pos[idx_v]
                        for k in range(4):
                            pv[k] += w * dl * gv[k]

            for i in range(n):
                for a in range(4):
                    self.vel[i][a] = (self.pos[i][a] - self.prev[i][a]) / h

            # 4D hyperbox and hypersphere collisions
            for i in range(n):
                p = self.pos[i]
                if self.hyperbox is not None:
                    bmin, bmax = self.hyperbox
                    for axis in range(4):
                        if p[axis] < bmin[axis]:
                            nrm = [0.0, 0.0, 0.0, 0.0]
                            nrm[axis] = 1.0
                            self._apply_contact_4d(i, tuple(nrm), bmin[axis] - p[axis], h)  # type: ignore[arg-type]
                        elif p[axis] > bmax[axis]:
                            nrm = [0.0, 0.0, 0.0, 0.0]
                            nrm[axis] = -1.0
                            self._apply_contact_4d(i, tuple(nrm), p[axis] - bmax[axis], h)  # type: ignore[arg-type]
                if self.hypersphere is not None:
                    center_s, rad = self.hypersphere
                    dv = [p[a] - center_s[a] for a in range(4)]
                    d = math.sqrt(sum(x * x for x in dv))
                    if d > rad:
                        nrm4 = tuple(-x / d for x in dv) if d > 1e-12 else (0.0, -1.0, 0.0, 0.0)
                        self._apply_contact_4d(i, nrm4, d - rad, h)  # type: ignore[arg-type]

            if self.contact_count > max_contacts:
                max_contacts = self.contact_count

        self.contact_count = max_contacts
        self.t += float(dt)
        for idx, (u, v, rest) in enumerate(self.edges):
            pu, pv = self.pos[u], self.pos[v]
            ln = math.sqrt(sum((pv[a] - pu[a]) ** 2 for a in range(4)))
            self._edge_strain[idx] = abs(ln - rest) / max(1e-9, rest)

    def max_stress(self) -> float:
        return max((self.stiffness * s for s in self._edge_strain), default=0.0)

    def energy(self) -> float:
        ke = 0.0
        pe_g = 0.0
        for i in range(len(self.pos)):
            m = self.mass[i]
            ke += 0.5 * m * sum(x * x for x in self.vel[i])
            pe_g += -m * sum(self.gravity[a] * self.pos[i][a] for a in range(4))
        pe_e = 0.0
        for u, v, rest in self.edges:
            pu, pv = self.pos[u], self.pos[v]
            d = math.sqrt(sum((pv[a] - pu[a]) ** 2 for a in range(4))) - rest
            pe_e += 0.5 * self.stiffness * d * d
        return ke + pe_g + pe_e

    def project_stereographic(
        self, eye_w: float = 3.6, scale: float = 1.0
    ) -> tuple[list[Vec3], list[float], list[tuple[int, int]], list[tuple[int, int, int]]]:
        """Stereographically project the 4D mesh from `(0, 0, 0, eye_w)` into 3D geometry + `w` scalar field."""
        verts3: list[Vec3] = []
        w_vals: list[float] = []
        for p in self.pos:
            denom = max(0.35, float(eye_w) - p[3])
            fac = float(scale) * (float(eye_w) / denom)
            verts3.append((p[0] * fac, p[1] * fac, p[2] * fac))
            w_vals.append(p[3])
        structural_edges = [(u, v) for u, v, _ in self.edges[: self.structural_edge_count]]
        return verts3, w_vals, structural_edges, list(self.triangles)

    def project_hyperplane(
        self, w_slice: float = 0.0
    ) -> tuple[list[Vec3], list[tuple[int, int, int]]]:
        """Orthogonal hyperplane cross-section of 4D triangles intersecting `w = w_slice`."""
        pts: list[Vec3] = []
        tris: list[tuple[int, int, int]] = []
        seen_edge: dict[tuple[int, int], int] = {}

        def interp(u: int, v: int) -> int:
            key = (u, v) if u < v else (v, u)
            if key in seen_edge:
                return seen_edge[key]
            pu, pv = self.pos[u], self.pos[v]
            wu, wv = pu[3] - w_slice, pv[3] - w_slice
            t = 0.5 if abs(wv - wu) < 1e-12 else _clamp(-wu / (wv - wu), 0.0, 1.0)
            idx = len(pts)
            pts.append(
                (
                    pu[0] + t * (pv[0] - pu[0]),
                    pu[1] + t * (pv[1] - pu[1]),
                    pu[2] + t * (pv[2] - pu[2]),
                )
            )
            seen_edge[key] = idx
            return idx

        for i, j, k in self.triangles:
            ws = [self.pos[i][3] - w_slice, self.pos[j][3] - w_slice, self.pos[k][3] - w_slice]
            ids = [i, j, k]
            hits: list[int] = []
            for a, b in ((0, 1), (1, 2), (2, 0)):
                if (ws[a] <= 0.0 <= ws[b]) or (ws[b] <= 0.0 <= ws[a]):
                    if abs(ws[a] - ws[b]) > 1e-12:
                        hits.append(interp(ids[a], ids[b]))
            if len(hits) >= 2 and len(pts) >= 3:
                # Connect slice segment to centroid for thin ribbon-visible section
                c_idx = len(pts)
                p0, p1 = pts[hits[0]], pts[hits[1]]
                pts.append(((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5 + 0.02, (p0[2] + p1[2]) * 0.5))
                tris.append((hits[0], hits[1], c_idx))
        return pts, tris

    def export_obj(self, path: str, *, eye_w: float = 3.6, scale: float = 1.0, title: str = "Mesh4D"):
        """Export the stereographically projected 4D mesh surface as a Wavefront `.obj` file."""
        from simulation.solvers._mesh_io import export_obj_mesh

        verts3, _w_vals, _edges, tris = self.project_stereographic(eye_w=eye_w, scale=scale)
        return export_obj_mesh(verts3, tris, path, title=title)

    def export_usda(
        self,
        path: str,
        *,
        frames: Sequence[tuple[int, Sequence[Vec3], Sequence[float]]] | None = None,
        name: str = "Mesh4D_Projected",
        eye_w: float = 3.6,
        scale: float = 1.0,
        fps: int = 30,
    ):
        """Export stereographically projected 4D mesh and `w_coord` primvar to OpenUSD (`.usda`)."""
        from simulation.solvers._mesh_io import export_mesh_dynamics_usda

        if frames is not None:
            pts_f = [(int(fi), list(pos)) for fi, pos, _ in frames]
            sc_f = [(int(fi), [float(w) for w in ws]) for fi, _, ws in frames]
        else:
            verts3, w_vals, _edges, _tris = self.project_stereographic(eye_w=eye_w, scale=scale)
            pts_f = [(0, verts3)]
            sc_f = [(0, w_vals)]
        return export_mesh_dynamics_usda(
            path,
            {name: {"points": pts_f, "triangles": self.triangles, "scalar_name": "w_coord", "scalars": sc_f}},
            fps=fps,
        )
