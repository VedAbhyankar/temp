"""Pure-Python Monte Carlo Path Tracer and standalone ISO C99 + OpenMP emitter.

Strictly respects layer boundaries: zero imports from `mathematics` or `physics`.
Zero third-party numeric or imaging dependencies: pure Python 3.11+ stdlib including PNG output.

Supports:
  - Materials: Lambertian diffuse, GGX microfacet specular/conductor, dielectric glass, emissive
  - Sky dome vertical gradient
  - BVH ray-triangle acceleration (slab test + Moller-Trumbore intersection)
  - Cosine-weighted hemisphere sampling, GGX half-vector importance sampling, exact Fresnel/Snell
  - Next-event estimation (direct area-light sampling with BVH shadow rays)
  - Russian roulette path termination
  - ACES filmic tone mapping (Narkowicz fit) + sRGB encoding
  - Pure-Python PNG writer (`write_png`)
  - Standalone ISO C99 (+ optional OpenMP) emitter (`emit_path_tracer_c99`, `render_path_traced_c99`)
"""

from __future__ import annotations

from dataclasses import dataclass
import math
import os
from pathlib import Path
import random
import struct
import subprocess
import tempfile
import time
from typing import Any, Sequence
import zlib

Vec3 = tuple[float, float, float]


def _clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _dot3(a: Vec3, b: Vec3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _add3(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _sub3(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _mul3(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] * b[0], a[1] * b[1], a[2] * b[2])


def _scale3(a: Vec3, s: float) -> Vec3:
    return (a[0] * s, a[1] * s, a[2] * s)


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


def _onb(n: Vec3) -> tuple[Vec3, Vec3]:
    """Orthonormal tangent basis (u, v) around unit normal n."""
    ref: Vec3 = (0.0, 1.0, 0.0) if abs(n[1]) < 0.999 else (1.0, 0.0, 0.0)
    u = _unit3(_cross3(ref, n), (1.0, 0.0, 0.0))
    v = _cross3(n, u)
    return u, v


def _aces_tonemap(x: float) -> float:
    """ACES filmic curve (Narkowicz 2015 fit)."""
    v = max(0.0, x)
    return _clamp((v * (2.51 * v + 0.03)) / (v * (2.43 * v + 0.59) + 0.14), 0.0, 1.0)


def _linear_to_srgb_byte(c: float) -> int:
    m = _aces_tonemap(c)
    s = 12.92 * m if m <= 0.0031308 else 1.055 * (m ** (1.0 / 2.4)) - 0.055
    return int(_clamp(s, 0.0, 1.0) * 255.0 + 0.5)


def write_png(path: str | Path, width: int, height: int, rgb_bytes: bytes) -> Path:
    """Write an 8-bit RGB image to PNG format using pure Python stdlib (`struct` + `zlib`)."""
    expected = width * height * 3
    if len(rgb_bytes) != expected:
        raise ValueError(f"expected {expected} RGB bytes, got {len(rgb_bytes)}")
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    stride = width * 3
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        start = y * stride
        raw.extend(rgb_bytes[start : start + stride])

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(raw), level=6)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    target.write_bytes(png)
    return target


@dataclass(frozen=True)
class Material:
    """Surface material specification for the Monte Carlo path tracer."""

    kind: str = "lambertian"  # "lambertian" | "ggx" | "glass" | "emissive"
    albedo: Vec3 = (0.75, 0.72, 0.68)
    emission: Vec3 = (0.0, 0.0, 0.0)
    roughness: float = 0.25
    metallic: float = 0.0
    ior: float = 1.5


@dataclass(frozen=True)
class _Triangle:
    v0: Vec3
    v1: Vec3
    v2: Vec3
    n0: Vec3
    n1: Vec3
    n2: Vec3
    face_normal: Vec3
    area: float
    mat_id: int


@dataclass
class _BVHNode:
    bmin: Vec3
    bmax: Vec3
    left: int = -1
    right: int = -1
    start: int = 0
    count: int = 0


def _schlick_fresnel(cos_t: float, f0: Vec3) -> Vec3:
    m = (1.0 - _clamp(cos_t, 0.0, 1.0)) ** 5
    return (
        f0[0] + (1.0 - f0[0]) * m,
        f0[1] + (1.0 - f0[1]) * m,
        f0[2] + (1.0 - f0[2]) * m,
    )


def _dielectric_fresnel(cos_i: float, eta_i: float, eta_t: float) -> float:
    ci = _clamp(cos_i, -1.0, 1.0)
    if ci < 0.0:
        ci = -ci
    sin_t = (eta_i / eta_t) * math.sqrt(max(0.0, 1.0 - ci * ci))
    if sin_t >= 1.0:
        return 1.0
    ct = math.sqrt(max(0.0, 1.0 - sin_t * sin_t))
    rs = (eta_i * ci - eta_t * ct) / (eta_i * ci + eta_t * ct)
    rp = (eta_t * ci - eta_i * ct) / (eta_t * ci + eta_i * ct)
    return 0.5 * (rs * rs + rp * rp)


def _ggx_d(ndoth: float, alpha: float) -> float:
    a2 = alpha * alpha
    denom = ndoth * ndoth * (a2 - 1.0) + 1.0
    return a2 / max(1e-18, math.pi * denom * denom)


def _ggx_g1(ndotv: float, alpha: float) -> float:
    a2 = alpha * alpha
    return (2.0 * ndotv) / max(1e-18, ndotv + math.sqrt(a2 + (1.0 - a2) * ndotv * ndotv))


def _ray_aabb(origin: Vec3, inv_dir: Vec3, bmin: Vec3, bmax: Vec3, t_max: float) -> bool:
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


class PathTracerScene:
    """Scene container with BVH ray tracing and Monte Carlo path integration."""

    def __init__(
        self,
        *,
        sky_enabled: bool = True,
        sky_zenith: Vec3 = (0.14, 0.28, 0.62),
        sky_horizon: Vec3 = (0.72, 0.80, 0.92),
        sky_ground: Vec3 = (0.09, 0.09, 0.11),
        exposure: float = 1.0,
    ) -> None:
        self.materials: list[Material] = []
        self.triangles: list[_Triangle] = []
        self.light_indices: list[int] = []
        self.sky_enabled = bool(sky_enabled)
        self.sky_zenith: Vec3 = sky_zenith
        self.sky_horizon: Vec3 = sky_horizon
        self.sky_ground: Vec3 = sky_ground
        self.exposure: float = float(exposure)

        self.cam_eye: Vec3 = (0.0, 2.0, 5.2)
        self.cam_target: Vec3 = (0.0, 0.8, 0.0)
        self.cam_up: Vec3 = (0.0, 1.0, 0.0)
        self.cam_fov_deg: float = 42.0

        self._bvh_nodes: list[_BVHNode] = []
        self._bvh_order: list[int] = []
        self._bvh_dirty: bool = True

    def set_camera(
        self,
        eye: Vec3,
        target: Vec3,
        up: Vec3 = (0.0, 1.0, 0.0),
        fov_deg: float = 42.0,
    ) -> None:
        self.cam_eye = (float(eye[0]), float(eye[1]), float(eye[2]))
        self.cam_target = (float(target[0]), float(target[1]), float(target[2]))
        self.cam_up = (float(up[0]), float(up[1]), float(up[2]))
        self.cam_fov_deg = float(fov_deg)

    def add_material(self, mat: Material) -> int:
        idx = len(self.materials)
        self.materials.append(mat)
        return idx

    def add_triangle(
        self,
        v0: Vec3,
        v1: Vec3,
        v2: Vec3,
        mat_id: int,
        *,
        n0: Vec3 | None = None,
        n1: Vec3 | None = None,
        n2: Vec3 | None = None,
    ) -> int:
        p0 = (float(v0[0]), float(v0[1]), float(v0[2]))
        p1 = (float(v1[0]), float(v1[1]), float(v1[2]))
        p2 = (float(v2[0]), float(v2[1]), float(v2[2]))
        cr = _cross3(_sub3(p1, p0), _sub3(p2, p0))
        cr_len = math.sqrt(_dot3(cr, cr))
        area = 0.5 * cr_len
        fn = (cr[0] / cr_len, cr[1] / cr_len, cr[2] / cr_len) if cr_len > 1e-18 else (0.0, 1.0, 0.0)
        idx = len(self.triangles)
        self.triangles.append(
            _Triangle(
                v0=p0,
                v1=p1,
                v2=p2,
                n0=_unit3(n0, fn) if n0 is not None else fn,
                n1=_unit3(n1, fn) if n1 is not None else fn,
                n2=_unit3(n2, fn) if n2 is not None else fn,
                face_normal=fn,
                area=area,
                mat_id=int(mat_id),
            )
        )
        mat = self.materials[mat_id]
        if mat.kind == "emissive" and area > 1e-12:
            self.light_indices.append(idx)
        self._bvh_dirty = True
        return idx

    def add_mesh(
        self,
        vertices: Sequence[Vec3],
        triangles: Sequence[tuple[int, int, int]],
        mat_id: int,
        *,
        smooth_normals: bool = True,
        crease_angle_deg: float = 35.0,
    ) -> None:
        v_list = [(float(p[0]), float(p[1]), float(p[2])) for p in vertices]
        tri_list = [(int(a), int(b), int(c)) for a, b, c in triangles]
        if not smooth_normals or not v_list or not tri_list or float(crease_angle_deg) <= 0.0:
            for a, b, c in tri_list:
                self.add_triangle(v_list[a], v_list[b], v_list[c], mat_id)
            return

        angle_deg = min(180.0, float(crease_angle_deg))
        if angle_deg >= 180.0:
            acc = [[0.0, 0.0, 0.0] for _ in v_list]
            for a, b, c in tri_list:
                cr = _cross3(_sub3(v_list[b], v_list[a]), _sub3(v_list[c], v_list[a]))
                for idx in (a, b, c):
                    acc[idx][0] += cr[0]
                    acc[idx][1] += cr[1]
                    acc[idx][2] += cr[2]
            norms = [_unit3((n[0], n[1], n[2]), (0.0, 1.0, 0.0)) for n in acc]
            for a, b, c in tri_list:
                self.add_triangle(
                    v_list[a], v_list[b], v_list[c], mat_id, n0=norms[a], n1=norms[b], n2=norms[c]
                )
            return

        # Crease-angle normal splitting: only average incident faces within crease_angle_deg.
        cos_thresh = math.cos(math.radians(angle_deg)) - 1e-12
        face_raw: list[Vec3] = []
        face_unit: list[Vec3] = []
        incident: list[list[int]] = [[] for _ in v_list]
        for ti, (a, b, c) in enumerate(tri_list):
            cr = _cross3(_sub3(v_list[b], v_list[a]), _sub3(v_list[c], v_list[a]))
            ln = math.sqrt(_dot3(cr, cr))
            fu = (cr[0] / ln, cr[1] / ln, cr[2] / ln) if ln > 1e-18 else (0.0, 1.0, 0.0)
            face_raw.append(cr)
            face_unit.append(fu)
            incident[a].append(ti)
            incident[b].append(ti)
            incident[c].append(ti)

        def _corner_normal(vi: int, ti: int) -> Vec3:
            fn = face_unit[ti]
            ax = ay = az = 0.0
            for sj in incident[vi]:
                if _dot3(fn, face_unit[sj]) >= cos_thresh:
                    sr = face_raw[sj]
                    ax += sr[0]
                    ay += sr[1]
                    az += sr[2]
            return _unit3((ax, ay, az), fn)

        for ti, (a, b, c) in enumerate(tri_list):
            self.add_triangle(
                v_list[a],
                v_list[b],
                v_list[c],
                mat_id,
                n0=_corner_normal(a, ti),
                n1=_corner_normal(b, ti),
                n2=_corner_normal(c, ti),
            )

    def add_quad(self, p0: Vec3, p1: Vec3, p2: Vec3, p3: Vec3, mat_id: int) -> None:
        self.add_triangle(p0, p1, p2, mat_id)
        self.add_triangle(p0, p2, p3, mat_id)

    def add_area_light(
        self,
        center: Vec3,
        width: float,
        height: float,
        emission: Vec3,
        *,
        facing: Vec3 = (0.0, -1.0, 0.0),
    ) -> int:
        n = _unit3(facing, (0.0, -1.0, 0.0))
        u, v = _onb(n)
        hw = 0.5 * float(width)
        hh = 0.5 * float(height)
        p0 = _add3(center, _add3(_scale3(u, -hw), _scale3(v, -hh)))
        p1 = _add3(center, _add3(_scale3(u, hw), _scale3(v, -hh)))
        p2 = _add3(center, _add3(_scale3(u, hw), _scale3(v, hh)))
        p3 = _add3(center, _add3(_scale3(u, -hw), _scale3(v, hh)))
        mid = self.add_material(Material(kind="emissive", albedo=(1.0, 1.0, 1.0), emission=emission))
        self.add_quad(p0, p1, p2, p3, mid)
        return mid

    def add_sphere(
        self,
        center: Vec3,
        radius: float,
        mat_id: int,
        *,
        stacks: int = 12,
        slices: int = 20,
    ) -> None:
        verts: list[Vec3] = []
        norms: list[Vec3] = []
        cx, cy, cz = center
        r = float(radius)
        for i in range(stacks + 1):
            theta = math.pi * i / stacks
            st, ct = math.sin(theta), math.cos(theta)
            for j in range(slices):
                phi = 2.0 * math.pi * j / slices
                nx, ny, nz = st * math.cos(phi), ct, st * math.sin(phi)
                norms.append((nx, ny, nz))
                verts.append((cx + r * nx, cy + r * ny, cz + r * nz))
        for i in range(stacks):
            for j in range(slices):
                jn = (j + 1) % slices
                a = i * slices + j
                b = (i + 1) * slices + j
                c = (i + 1) * slices + jn
                d = i * slices + jn
                if i > 0:
                    self.add_triangle(
                        verts[a], verts[b], verts[d], mat_id, n0=norms[a], n1=norms[b], n2=norms[d]
                    )
                if i < stacks - 1:
                    self.add_triangle(
                        verts[b], verts[c], verts[d], mat_id, n0=norms[b], n1=norms[c], n2=norms[d]
                    )

    def build_bvh(self) -> None:
        """Build a flat array BVH over all triangles."""
        n = len(self.triangles)
        self._bvh_nodes = []
        self._bvh_order = list(range(n))
        if n == 0:
            self._bvh_dirty = False
            return

        aabbs: list[tuple[Vec3, Vec3, Vec3]] = []
        for t in self.triangles:
            mn = (
                min(t.v0[0], t.v1[0], t.v2[0]),
                min(t.v0[1], t.v1[1], t.v2[1]),
                min(t.v0[2], t.v1[2], t.v2[2]),
            )
            mx = (
                max(t.v0[0], t.v1[0], t.v2[0]),
                max(t.v0[1], t.v1[1], t.v2[1]),
                max(t.v0[2], t.v1[2], t.v2[2]),
            )
            ctr = ((mn[0] + mx[0]) * 0.5, (mn[1] + mx[1]) * 0.5, (mn[2] + mx[2]) * 0.5)
            aabbs.append((mn, mx, ctr))

        self._bvh_nodes.append(_BVHNode((0.0, 0.0, 0.0), (0.0, 0.0, 0.0)))
        stack = [(0, 0, n)]
        while stack:
            ni, s, e = stack.pop()
            mnx = min(aabbs[self._bvh_order[k]][0][0] for k in range(s, e))
            mny = min(aabbs[self._bvh_order[k]][0][1] for k in range(s, e))
            mnz = min(aabbs[self._bvh_order[k]][0][2] for k in range(s, e))
            mxx = max(aabbs[self._bvh_order[k]][1][0] for k in range(s, e))
            mxy = max(aabbs[self._bvh_order[k]][1][1] for k in range(s, e))
            mxz = max(aabbs[self._bvh_order[k]][1][2] for k in range(s, e))
            nd = self._bvh_nodes[ni]
            nd.bmin = (mnx, mny, mnz)
            nd.bmax = (mxx, mxy, mxz)
            cnt = e - s
            if cnt <= 4:
                nd.start = s
                nd.count = cnt
                continue
            ex, ey, ez = mxx - mnx, mxy - mny, mxz - mnz
            axis = 0 if (ex >= ey and ex >= ez) else (1 if ey >= ez else 2)
            sub = self._bvh_order[s:e]
            sub.sort(key=lambda idx: aabbs[idx][2][axis])
            self._bvh_order[s:e] = sub
            mid = s + cnt // 2
            li = len(self._bvh_nodes)
            self._bvh_nodes.append(_BVHNode((0.0, 0.0, 0.0), (0.0, 0.0, 0.0)))
            ri = len(self._bvh_nodes)
            self._bvh_nodes.append(_BVHNode((0.0, 0.0, 0.0), (0.0, 0.0, 0.0)))
            nd.left = li
            nd.right = ri
            stack.append((ri, mid, e))
            stack.append((li, s, mid))
        self._bvh_dirty = False

    def _intersect(
        self, origin: Vec3, direction: Vec3, t_max: float = 1e30
    ) -> tuple[float, int, float, float] | None:
        if self._bvh_dirty:
            self.build_bvh()
        if not self._bvh_nodes:
            return None
        inv_d: Vec3 = (
            1.0 / direction[0] if abs(direction[0]) > 1e-18 else 1e300,
            1.0 / direction[1] if abs(direction[1]) > 1e-18 else 1e300,
            1.0 / direction[2] if abs(direction[2]) > 1e-18 else 1e300,
        )
        best_t = t_max
        best_idx = -1
        best_u = 0.0
        best_v = 0.0
        stack = [0]
        nodes = self._bvh_nodes
        order = self._bvh_order
        tris = self.triangles
        while stack:
            nd = nodes[stack.pop()]
            if not _ray_aabb(origin, inv_d, nd.bmin, nd.bmax, best_t):
                continue
            if nd.count > 0:
                for k in range(nd.start, nd.start + nd.count):
                    ti = order[k]
                    tri = tris[ti]
                    e1 = _sub3(tri.v1, tri.v0)
                    e2 = _sub3(tri.v2, tri.v0)
                    pvec = _cross3(direction, e2)
                    det = _dot3(e1, pvec)
                    if abs(det) < 1e-12:
                        continue
                    inv_det = 1.0 / det
                    tvec = _sub3(origin, tri.v0)
                    u = _dot3(tvec, pvec) * inv_det
                    if u < 0.0 or u > 1.0:
                        continue
                    qvec = _cross3(tvec, e1)
                    v = _dot3(direction, qvec) * inv_det
                    if v < 0.0 or u + v > 1.0:
                        continue
                    t = _dot3(e2, qvec) * inv_det
                    if 1e-4 < t < best_t:
                        best_t = t
                        best_idx = ti
                        best_u = u
                        best_v = v
            else:
                if nd.left >= 0:
                    stack.append(nd.left)
                if nd.right >= 0:
                    stack.append(nd.right)
        if best_idx < 0:
            return None
        return best_t, best_idx, best_u, best_v

    def _sky(self, d: Vec3) -> Vec3:
        if not self.sky_enabled:
            return (0.0, 0.0, 0.0)
        y = d[1]
        if y >= 0.0:
            t = y ** 0.55
            return (
                self.sky_horizon[0] * (1.0 - t) + self.sky_zenith[0] * t,
                self.sky_horizon[1] * (1.0 - t) + self.sky_zenith[1] * t,
                self.sky_horizon[2] * (1.0 - t) + self.sky_zenith[2] * t,
            )
        t = _clamp(-y, 0.0, 1.0) ** 0.6
        return (
            self.sky_horizon[0] * (1.0 - t) + self.sky_ground[0] * t,
            self.sky_horizon[1] * (1.0 - t) + self.sky_ground[1] * t,
            self.sky_horizon[2] * (1.0 - t) + self.sky_ground[2] * t,
        )

    def _sample_cosine_hemi(self, n: Vec3, rng: random.Random) -> Vec3:
        u1 = rng.random()
        u2 = rng.random()
        r = math.sqrt(u1)
        phi = 2.0 * math.pi * u2
        lx = r * math.cos(phi)
        ly = r * math.sin(phi)
        lz = math.sqrt(max(0.0, 1.0 - u1))
        tu, tv = _onb(n)
        return _unit3(
            (
                tu[0] * lx + tv[0] * ly + n[0] * lz,
                tu[1] * lx + tv[1] * ly + n[1] * lz,
                tu[2] * lx + tv[2] * ly + n[2] * lz,
            ),
            n,
        )

    def _trace(self, origin: Vec3, direction: Vec3, max_depth: int, rng: random.Random) -> Vec3:
        radiance: Vec3 = (0.0, 0.0, 0.0)
        throughput: Vec3 = (1.0, 1.0, 1.0)
        ro = origin
        rd = direction
        specular_bounce = True

        for depth in range(max_depth):
            hit = self._intersect(ro, rd)
            if hit is None:
                radiance = _add3(radiance, _mul3(throughput, self._sky(rd)))
                break
            t_hit, ti, bu, bv = hit
            tri = self.triangles[ti]
            bw = 1.0 - bu - bv
            mat = self.materials[tri.mat_id]
            pos = _add3(ro, _scale3(rd, t_hit))
            sn = _unit3(
                (
                    tri.n0[0] * bw + tri.n1[0] * bu + tri.n2[0] * bv,
                    tri.n0[1] * bw + tri.n1[1] * bu + tri.n2[1] * bv,
                    tri.n0[2] * bw + tri.n1[2] * bu + tri.n2[2] * bv,
                ),
                tri.face_normal,
            )
            front_face = _dot3(rd, sn) < 0.0
            n = sn if front_face else _scale3(sn, -1.0)

            if mat.kind == "emissive":
                if specular_bounce:
                    radiance = _add3(radiance, _mul3(throughput, mat.emission))
                break

            if mat.kind == "glass":
                eta = (1.0 / mat.ior) if front_face else mat.ior
                cos_i = min(1.0, max(-1.0, -_dot3(rd, n)))
                f_val = _dielectric_fresnel(cos_i, 1.0 if front_face else mat.ior, mat.ior if front_face else 1.0)
                if rng.random() < f_val:
                    # Reflect
                    rd = _unit3(_sub3(rd, _scale3(n, 2.0 * _dot3(rd, n))), n)
                    ro = _add3(pos, _scale3(n, 1e-3))
                else:
                    sin_t2 = eta * eta * (1.0 - cos_i * cos_i)
                    if sin_t2 > 1.0:
                        rd = _unit3(_sub3(rd, _scale3(n, 2.0 * _dot3(rd, n))), n)
                        ro = _add3(pos, _scale3(n, 1e-3))
                    else:
                        cos_t = math.sqrt(max(0.0, 1.0 - sin_t2))
                        rd = _unit3(
                            _add3(
                                _scale3(rd, eta),
                                _scale3(n, eta * cos_i - cos_t),
                            ),
                            rd,
                        )
                        ro = _add3(pos, _scale3(n, -1e-3))
                throughput = _mul3(throughput, mat.albedo)
                specular_bounce = True
            elif mat.kind == "ggx":
                alpha = max(0.02, mat.roughness * mat.roughness)
                v_dir = _scale3(rd, -1.0)
                ndotv = max(1e-4, _dot3(n, v_dir))
                # Next-event estimation for dielectric-diffuse component
                if mat.metallic < 1.0 and self.light_indices:
                    radiance = _add3(
                        radiance,
                        _mul3(
                            throughput,
                            _scale3(self._sample_nee(pos, n, mat.albedo, rng), 1.0 - mat.metallic),
                        ),
                    )
                f0 = (
                    0.04 * (1.0 - mat.metallic) + mat.albedo[0] * mat.metallic,
                    0.04 * (1.0 - mat.metallic) + mat.albedo[1] * mat.metallic,
                    0.04 * (1.0 - mat.metallic) + mat.albedo[2] * mat.metallic,
                )
                spec_prob = _clamp(0.25 + 0.7 * mat.metallic, 0.25, 0.98)
                if rng.random() < spec_prob:
                    u1, u2 = rng.random(), rng.random()
                    phi = 2.0 * math.pi * u1
                    cos_t = math.sqrt((1.0 - u2) / max(1e-12, 1.0 + (alpha * alpha - 1.0) * u2))
                    sin_t = math.sqrt(max(0.0, 1.0 - cos_t * cos_t))
                    tu, tv = _onb(n)
                    h_vec = _unit3(
                        (
                            tu[0] * sin_t * math.cos(phi) + tv[0] * sin_t * math.sin(phi) + n[0] * cos_t,
                            tu[1] * sin_t * math.cos(phi) + tv[1] * sin_t * math.sin(phi) + n[1] * cos_t,
                            tu[2] * sin_t * math.cos(phi) + tv[2] * sin_t * math.sin(phi) + n[2] * cos_t,
                        ),
                        n,
                    )
                    l_dir = _unit3(_sub3(_scale3(h_vec, 2.0 * _dot3(v_dir, h_vec)), v_dir), n)
                    ndotl = _dot3(n, l_dir)
                    if ndotl <= 0.0:
                        break
                    ndoth = max(1e-4, _dot3(n, h_vec))
                    vdoth = max(1e-4, _dot3(v_dir, h_vec))
                    f_col = _schlick_fresnel(vdoth, f0)
                    g_val = _ggx_g1(ndotv, alpha) * _ggx_g1(ndotl, alpha)
                    weight = (g_val * vdoth) / max(1e-6, ndotv * ndoth * spec_prob)
                    throughput = _mul3(throughput, _scale3(f_col, _clamp(weight, 0.0, 8.0)))
                    ro = _add3(pos, _scale3(n, 1e-3))
                    rd = l_dir
                    specular_bounce = True
                else:
                    throughput = _mul3(throughput, _scale3(mat.albedo, (1.0 - mat.metallic) / max(1e-4, 1.0 - spec_prob)))
                    ro = _add3(pos, _scale3(n, 1e-3))
                    rd = self._sample_cosine_hemi(n, rng)
                    specular_bounce = False
            else:
                # Lambertian with Next-Event Estimation + cosine hemisphere bounce
                if self.light_indices:
                    radiance = _add3(radiance, _mul3(throughput, self._sample_nee(pos, n, mat.albedo, rng)))
                throughput = _mul3(throughput, mat.albedo)
                ro = _add3(pos, _scale3(n, 1e-3))
                rd = self._sample_cosine_hemi(n, rng)
                specular_bounce = False

            # Russian roulette after 2 bounces
            if depth >= 2:
                survive = _clamp(max(throughput[0], throughput[1], throughput[2]), 0.05, 0.95)
                if rng.random() > survive:
                    break
                throughput = _scale3(throughput, 1.0 / survive)

        return radiance

    def _sample_nee(self, pos: Vec3, n: Vec3, albedo: Vec3, rng: random.Random) -> Vec3:
        """Direct lighting sample from one uniformly chosen emissive triangle."""
        nl = len(self.light_indices)
        if nl == 0:
            return (0.0, 0.0, 0.0)
        ti = self.light_indices[int(rng.random() * nl) % nl]
        tri = self.triangles[ti]
        r1 = math.sqrt(rng.random())
        r2 = rng.random()
        b0 = 1.0 - r1
        b1 = r1 * (1.0 - r2)
        b2 = r1 * r2
        lp: Vec3 = (
            tri.v0[0] * b0 + tri.v1[0] * b1 + tri.v2[0] * b2,
            tri.v0[1] * b0 + tri.v1[1] * b1 + tri.v2[1] * b2,
            tri.v0[2] * b0 + tri.v1[2] * b1 + tri.v2[2] * b2,
        )
        to_l = _sub3(lp, pos)
        dist2 = _dot3(to_l, to_l)
        if dist2 < 1e-8:
            return (0.0, 0.0, 0.0)
        dist = math.sqrt(dist2)
        ld = _scale3(to_l, 1.0 / dist)
        cos_x = _dot3(n, ld)
        if cos_x <= 0.0:
            return (0.0, 0.0, 0.0)
        cos_l = abs(_dot3(tri.face_normal, ld))
        if cos_l <= 0.0:
            return (0.0, 0.0, 0.0)
        shadow = self._intersect(_add3(pos, _scale3(n, 1e-3)), ld, t_max=dist - 2e-3)
        if shadow is not None and shadow[1] != ti:
            return (0.0, 0.0, 0.0)
        em = self.materials[tri.mat_id].emission
        scale = (nl * tri.area * cos_x * cos_l) / (math.pi * dist2)
        return (
            albedo[0] * em[0] * scale,
            albedo[1] * em[1] * scale,
            albedo[2] * em[2] * scale,
        )

    def render_python(
        self,
        width: int = 160,
        height: int = 120,
        *,
        samples_per_pixel: int = 4,
        max_depth: int = 5,
        seed: int = 42,
    ) -> tuple[int, int, bytes]:
        """Render the scene in pure Python and return `(width, height, rgb_bytes)`."""
        if self._bvh_dirty:
            self.build_bvh()
        rng = random.Random(int(seed))
        fwd = _unit3(_sub3(self.cam_target, self.cam_eye), (0.0, 0.0, -1.0))
        right = _unit3(_cross3(fwd, self.cam_up), (1.0, 0.0, 0.0))
        up = _unit3(_cross3(right, fwd), (0.0, 1.0, 0.0))
        half_h = math.tan(math.radians(self.cam_fov_deg) * 0.5)
        half_w = half_h * (float(width) / max(1.0, float(height)))
        spp = max(1, int(samples_per_pixel))
        inv_spp = self.exposure / spp
        out = bytearray(width * height * 3)

        for y in range(height):
            for x in range(width):
                ar = ag = ab = 0.0
                for _ in range(spp):
                    u = (2.0 * ((x + rng.random()) / width) - 1.0) * half_w
                    v = (1.0 - 2.0 * ((y + rng.random()) / height)) * half_h
                    rd = _unit3(
                        (
                            fwd[0] + right[0] * u + up[0] * v,
                            fwd[1] + right[1] * u + up[1] * v,
                            fwd[2] + right[2] * u + up[2] * v,
                        ),
                        fwd,
                    )
                    cr, cg, cb = self._trace(self.cam_eye, rd, max_depth, rng)
                    if math.isfinite(cr) and math.isfinite(cg) and math.isfinite(cb):
                        ar += cr
                        ag += cg
                        ab += cb
                off = (y * width + x) * 3
                out[off] = _linear_to_srgb_byte(ar * inv_spp)
                out[off + 1] = _linear_to_srgb_byte(ag * inv_spp)
                out[off + 2] = _linear_to_srgb_byte(ab * inv_spp)
        return width, height, bytes(out)

    def render_python_png(
        self,
        out_path: str | Path,
        width: int = 160,
        height: int = 120,
        *,
        samples_per_pixel: int = 4,
        max_depth: int = 5,
        seed: int = 42,
    ) -> Path:
        w, h, rgb = self.render_python(
            width, height, samples_per_pixel=samples_per_pixel, max_depth=max_depth, seed=seed
        )
        return write_png(out_path, w, h, rgb)


def _c_f64_arr(name: str, vals: Sequence[float]) -> str:
    if not vals:
        return f"static const double {name}[1] = {{0.0}};\n"
    rows = []
    for k in range(0, len(vals), 8):
        rows.append("  " + ", ".join(f"{float(v):.17g}" for v in vals[k : k + 8]))
    return f"static const double {name}[{len(vals)}] = {{\n" + ",\n".join(rows) + "\n};\n"


def _c_i32_arr(name: str, vals: Sequence[int]) -> str:
    if not vals:
        return f"static const int {name}[1] = {{0}};\n"
    rows = []
    for k in range(0, len(vals), 16):
        rows.append("  " + ", ".join(str(int(v)) for v in vals[k : k + 16]))
    return f"static const int {name}[{len(vals)}] = {{\n" + ",\n".join(rows) + "\n};\n"


def emit_path_tracer_c99(
    scene: PathTracerScene,
    width: int,
    height: int,
    *,
    samples_per_pixel: int = 16,
    max_depth: int = 6,
    openmp: bool = True,
    seed: int = 42,
) -> str:
    """Emit standalone zero-dependency ISO C99 (+ optional OpenMP) path tracer source."""
    if scene._bvh_dirty:
        scene.build_bvh()
    nt = len(scene.triangles)
    nm = max(1, len(scene.materials))
    nn = max(1, len(scene._bvh_nodes))
    nl = len(scene.light_indices)

    kind_map = {"lambertian": 0, "ggx": 1, "glass": 2, "emissive": 3}
    m_kind = [kind_map.get(m.kind, 0) for m in scene.materials] or [0]
    m_alb = [c for m in scene.materials for c in m.albedo] or [0.7, 0.7, 0.7]
    m_emi = [c for m in scene.materials for c in m.emission] or [0.0, 0.0, 0.0]
    m_rough = [m.roughness for m in scene.materials] or [0.3]
    m_metal = [m.metallic for m in scene.materials] or [0.0]
    m_ior = [m.ior for m in scene.materials] or [1.5]

    t_v0 = [c for t in scene.triangles for c in t.v0]
    t_v1 = [c for t in scene.triangles for c in t.v1]
    t_v2 = [c for t in scene.triangles for c in t.v2]
    t_n0 = [c for t in scene.triangles for c in t.n0]
    t_n1 = [c for t in scene.triangles for c in t.n1]
    t_n2 = [c for t in scene.triangles for c in t.n2]
    t_fn = [c for t in scene.triangles for c in t.face_normal]
    t_area = [t.area for t in scene.triangles]
    t_mat = [t.mat_id for t in scene.triangles]

    n_bmin = [c for nd in scene._bvh_nodes for c in nd.bmin]
    n_bmax = [c for nd in scene._bvh_nodes for c in nd.bmax]
    n_meta = [
        x for nd in scene._bvh_nodes for x in (nd.left, nd.right, nd.start, nd.count)
    ]

    fwd = _unit3(_sub3(scene.cam_target, scene.cam_eye), (0.0, 0.0, -1.0))
    right = _unit3(_cross3(fwd, scene.cam_up), (1.0, 0.0, 0.0))
    up = _unit3(_cross3(right, fwd), (0.0, 1.0, 0.0))
    half_h = math.tan(math.radians(scene.cam_fov_deg) * 0.5)
    half_w = half_h * (float(width) / max(1.0, float(height)))
    omp = "#ifdef _OPENMP\n#pragma omp parallel for schedule(dynamic, 4)\n#endif\n" if openmp else ""

    return f"""/* Standalone ISO C99 Monte Carlo Path Tracer ({nt} tris, {nm} mats, {nl} lights) */
#define _POSIX_C_SOURCE 199309L
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#ifdef _OPENMP
#include <omp.h>
#endif

#define IMG_W {int(width)}
#define IMG_H {int(height)}
#define SPP {max(1, int(samples_per_pixel))}
#define MAX_DEPTH {max(1, int(max_depth))}
#define NT {nt}
#define NL {nl}
#define SKY_ON {1 if scene.sky_enabled else 0}
#define PI_D 3.14159265358979323846
#define BASE_SEED {int(seed) & 0xFFFFFFFF}u

static const double EXPOSURE = {float(scene.exposure):.17g};
static const double HALF_W = {half_w:.17g};
static const double HALF_H = {half_h:.17g};
static const double CAM_EYE[3] = {{{scene.cam_eye[0]:.17g}, {scene.cam_eye[1]:.17g}, {scene.cam_eye[2]:.17g}}};
static const double CAM_FWD[3] = {{{fwd[0]:.17g}, {fwd[1]:.17g}, {fwd[2]:.17g}}};
static const double CAM_RIGHT[3] = {{{right[0]:.17g}, {right[1]:.17g}, {right[2]:.17g}}};
static const double CAM_UP[3] = {{{up[0]:.17g}, {up[1]:.17g}, {up[2]:.17g}}};
static const double SKY_Z[3] = {{{scene.sky_zenith[0]:.17g}, {scene.sky_zenith[1]:.17g}, {scene.sky_zenith[2]:.17g}}};
static const double SKY_H[3] = {{{scene.sky_horizon[0]:.17g}, {scene.sky_horizon[1]:.17g}, {scene.sky_horizon[2]:.17g}}};
static const double SKY_G[3] = {{{scene.sky_ground[0]:.17g}, {scene.sky_ground[1]:.17g}, {scene.sky_ground[2]:.17g}}};

{_c_i32_arr("MAT_KIND", m_kind)}
{_c_f64_arr("MAT_ALB", m_alb)}
{_c_f64_arr("MAT_EMI", m_emi)}
{_c_f64_arr("MAT_ROUGH", m_rough)}
{_c_f64_arr("MAT_METAL", m_metal)}
{_c_f64_arr("MAT_IOR", m_ior)}
{_c_f64_arr("TRI_V0", t_v0)}
{_c_f64_arr("TRI_V1", t_v1)}
{_c_f64_arr("TRI_V2", t_v2)}
{_c_f64_arr("TRI_N0", t_n0)}
{_c_f64_arr("TRI_N1", t_n1)}
{_c_f64_arr("TRI_N2", t_n2)}
{_c_f64_arr("TRI_FN", t_fn)}
{_c_f64_arr("TRI_AREA", t_area)}
{_c_i32_arr("TRI_MAT", t_mat)}
{_c_i32_arr("LIGHTS", scene.light_indices)}
{_c_f64_arr("BVH_MIN", n_bmin)}
{_c_f64_arr("BVH_MAX", n_bmax)}
{_c_i32_arr("BVH_META", n_meta)}
{_c_i32_arr("BVH_ORD", scene._bvh_order)}

typedef struct {{ double x, y, z; }} V3;

static V3 v3(double x, double y, double z) {{ V3 r = {{x, y, z}}; return r; }}
static V3 vadd(V3 a, V3 b) {{ return v3(a.x + b.x, a.y + b.y, a.z + b.z); }}
static V3 vsub(V3 a, V3 b) {{ return v3(a.x - b.x, a.y - b.y, a.z - b.z); }}
static V3 vmul(V3 a, V3 b) {{ return v3(a.x * b.x, a.y * b.y, a.z * b.z); }}
static V3 vscale(V3 a, double s) {{ return v3(a.x * s, a.y * s, a.z * s); }}
static double vdot(V3 a, V3 b) {{ return a.x * b.x + a.y * b.y + a.z * b.z; }}
static V3 vcross(V3 a, V3 b) {{
  return v3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x);
}}
static V3 vunit(V3 a, V3 fb) {{
  double ln = sqrt(vdot(a, a));
  return ln > 1e-18 ? vscale(a, 1.0 / ln) : fb;
}}
static double clampd(double x, double lo, double hi) {{
  return x < lo ? lo : (x > hi ? hi : x);
}}
static void make_onb(V3 n, V3 *u, V3 *v) {{
  V3 ref = fabs(n.y) < 0.999 ? v3(0.0, 1.0, 0.0) : v3(1.0, 0.0, 0.0);
  *u = vunit(vcross(ref, n), v3(1.0, 0.0, 0.0));
  *v = vcross(n, *u);
}}

static double rng_u01(uint64_t *st) {{
  uint64_t x = *st;
  x ^= x >> 12;
  x ^= x << 25;
  x ^= x >> 27;
  *st = x;
  return (double)((x * 2685821657736338717ULL) >> 11) * (1.0 / 9007199254740992.0);
}}

static int hit_aabb(V3 ro, V3 invd, const double *mn, const double *mx, double tmax) {{
  double t0 = 0.0, t1 = tmax;
  double o[3] = {{ro.x, ro.y, ro.z}};
  double iv[3] = {{invd.x, invd.y, invd.z}};
  for (int a = 0; a < 3; ++a) {{
    double d0 = (mn[a] - o[a]) * iv[a];
    double d1 = (mx[a] - o[a]) * iv[a];
    if (iv[a] < 0.0) {{ double tmp = d0; d0 = d1; d1 = tmp; }}
    if (d0 > t0) t0 = d0;
    if (d1 < t1) t1 = d1;
    if (t1 < t0) return 0;
  }}
  return 1;
}}

static int intersect_bvh(V3 ro, V3 rd, double tmax, double *t_out, int *tri_out, double *u_out, double *v_out) {{
  if (NT <= 0) return 0;
  V3 invd = v3(
    fabs(rd.x) > 1e-18 ? 1.0 / rd.x : 1e300,
    fabs(rd.y) > 1e-18 ? 1.0 / rd.y : 1e300,
    fabs(rd.z) > 1e-18 ? 1.0 / rd.z : 1e300
  );
  double best_t = tmax;
  int best_i = -1;
  double best_u = 0.0, best_v = 0.0;
  int stack[128];
  int sp = 0;
  stack[sp++] = 0;
  while (sp > 0) {{
    int ni = stack[--sp];
    if (!hit_aabb(ro, invd, &BVH_MIN[3 * ni], &BVH_MAX[3 * ni], best_t)) continue;
    int left = BVH_META[4 * ni];
    int right = BVH_META[4 * ni + 1];
    int start = BVH_META[4 * ni + 2];
    int count = BVH_META[4 * ni + 3];
    if (count > 0) {{
      for (int k = 0; k < count; ++k) {{
        int ti = BVH_ORD[start + k];
        int o = 3 * ti;
        V3 p0 = v3(TRI_V0[o], TRI_V0[o + 1], TRI_V0[o + 2]);
        V3 p1 = v3(TRI_V1[o], TRI_V1[o + 1], TRI_V1[o + 2]);
        V3 p2 = v3(TRI_V2[o], TRI_V2[o + 1], TRI_V2[o + 2]);
        V3 e1 = vsub(p1, p0), e2 = vsub(p2, p0);
        V3 pv = vcross(rd, e2);
        double det = vdot(e1, pv);
        if (fabs(det) < 1e-12) continue;
        double inv_det = 1.0 / det;
        V3 tv = vsub(ro, p0);
        double u = vdot(tv, pv) * inv_det;
        if (u < 0.0 || u > 1.0) continue;
        V3 qv = vcross(tv, e1);
        double v = vdot(rd, qv) * inv_det;
        if (v < 0.0 || u + v > 1.0) continue;
        double t = vdot(e2, qv) * inv_det;
        if (t > 1e-4 && t < best_t) {{
          best_t = t; best_i = ti; best_u = u; best_v = v;
        }}
      }}
    }} else {{
      if (left >= 0 && sp < 126) stack[sp++] = left;
      if (right >= 0 && sp < 126) stack[sp++] = right;
    }}
  }}
  if (best_i < 0) return 0;
  *t_out = best_t; *tri_out = best_i; *u_out = best_u; *v_out = best_v;
  return 1;
}}

static V3 eval_sky(V3 d) {{
  if (!SKY_ON) return v3(0.0, 0.0, 0.0);
  if (d.y >= 0.0) {{
    double t = pow(d.y, 0.55);
    return v3(SKY_H[0] * (1.0 - t) + SKY_Z[0] * t,
              SKY_H[1] * (1.0 - t) + SKY_Z[1] * t,
              SKY_H[2] * (1.0 - t) + SKY_Z[2] * t);
  }}
  double t = pow(clampd(-d.y, 0.0, 1.0), 0.6);
  return v3(SKY_H[0] * (1.0 - t) + SKY_G[0] * t,
            SKY_H[1] * (1.0 - t) + SKY_G[1] * t,
            SKY_H[2] * (1.0 - t) + SKY_G[2] * t);
}}

static V3 sample_cos_hemi(V3 n, uint64_t *rng) {{
  double u1 = rng_u01(rng), u2 = rng_u01(rng);
  double r = sqrt(u1), phi = 2.0 * PI_D * u2;
  double lx = r * cos(phi), ly = r * sin(phi), lz = sqrt(fmax(0.0, 1.0 - u1));
  V3 tu, tv;
  make_onb(n, &tu, &tv);
  return vunit(vadd(vadd(vscale(tu, lx), vscale(tv, ly)), vscale(n, lz)), n);
}}

static double dielectric_fresnel(double cos_i, double eta_i, double eta_t) {{
  double ci = clampd(fabs(cos_i), 0.0, 1.0);
  double sin_t = (eta_i / eta_t) * sqrt(fmax(0.0, 1.0 - ci * ci));
  if (sin_t >= 1.0) return 1.0;
  double ct = sqrt(fmax(0.0, 1.0 - sin_t * sin_t));
  double rs = (eta_i * ci - eta_t * ct) / (eta_i * ci + eta_t * ct);
  double rp = (eta_t * ci - eta_i * ct) / (eta_t * ci + eta_i * ct);
  return 0.5 * (rs * rs + rp * rp);
}}

static double ggx_g1(double ndotv, double alpha) {{
  double a2 = alpha * alpha;
  return (2.0 * ndotv) / fmax(1e-18, ndotv + sqrt(a2 + (1.0 - a2) * ndotv * ndotv));
}}

static V3 sample_nee(V3 pos, V3 n, V3 alb, uint64_t *rng) {{
  if (NL <= 0) return v3(0.0, 0.0, 0.0);
  int li = (int)(rng_u01(rng) * (double)NL) % NL;
  int ti = LIGHTS[li];
  int o = 3 * ti;
  double r1 = sqrt(rng_u01(rng)), r2 = rng_u01(rng);
  double b0 = 1.0 - r1, b1 = r1 * (1.0 - r2), b2 = r1 * r2;
  V3 lp = v3(
    TRI_V0[o] * b0 + TRI_V1[o] * b1 + TRI_V2[o] * b2,
    TRI_V0[o + 1] * b0 + TRI_V1[o + 1] * b1 + TRI_V2[o + 1] * b2,
    TRI_V0[o + 2] * b0 + TRI_V1[o + 2] * b1 + TRI_V2[o + 2] * b2
  );
  V3 to_l = vsub(lp, pos);
  double d2 = vdot(to_l, to_l);
  if (d2 < 1e-8) return v3(0.0, 0.0, 0.0);
  double d = sqrt(d2);
  V3 ld = vscale(to_l, 1.0 / d);
  double cos_x = vdot(n, ld);
  if (cos_x <= 0.0) return v3(0.0, 0.0, 0.0);
  V3 fn = v3(TRI_FN[o], TRI_FN[o + 1], TRI_FN[o + 2]);
  double cos_l = fabs(vdot(fn, ld));
  if (cos_l <= 0.0) return v3(0.0, 0.0, 0.0);
  double st, su, sv; int sti;
  if (intersect_bvh(vadd(pos, vscale(n, 1e-3)), ld, d - 2e-3, &st, &sti, &su, &sv) && sti != ti) {{
    return v3(0.0, 0.0, 0.0);
  }}
  int mid = TRI_MAT[ti];
  double sc = ((double)NL * TRI_AREA[ti] * cos_x * cos_l) / (PI_D * d2);
  return v3(alb.x * MAT_EMI[3 * mid] * sc,
            alb.y * MAT_EMI[3 * mid + 1] * sc,
            alb.z * MAT_EMI[3 * mid + 2] * sc);
}}

static V3 trace_path(V3 ro, V3 rd, uint64_t *rng) {{
  V3 rad = v3(0.0, 0.0, 0.0);
  V3 thr = v3(1.0, 1.0, 1.0);
  int spec_bounce = 1;
  for (int depth = 0; depth < MAX_DEPTH; ++depth) {{
    double t_hit, bu, bv; int ti;
    if (!intersect_bvh(ro, rd, 1e30, &t_hit, &ti, &bu, &bv)) {{
      rad = vadd(rad, vmul(thr, eval_sky(rd)));
      break;
    }}
    int o = 3 * ti;
    int mid = TRI_MAT[ti];
    int kind = MAT_KIND[mid];
    double bw = 1.0 - bu - bv;
    V3 pos = vadd(ro, vscale(rd, t_hit));
    V3 fn = v3(TRI_FN[o], TRI_FN[o + 1], TRI_FN[o + 2]);
    V3 sn = vunit(v3(
      TRI_N0[o] * bw + TRI_N1[o] * bu + TRI_N2[o] * bv,
      TRI_N0[o + 1] * bw + TRI_N1[o + 1] * bu + TRI_N2[o + 1] * bv,
      TRI_N0[o + 2] * bw + TRI_N1[o + 2] * bu + TRI_N2[o + 2] * bv
    ), fn);
    int front = vdot(rd, sn) < 0.0;
    V3 n = front ? sn : vscale(sn, -1.0);
    V3 alb = v3(MAT_ALB[3 * mid], MAT_ALB[3 * mid + 1], MAT_ALB[3 * mid + 2]);

    if (kind == 3) {{
      if (spec_bounce) {{
        V3 em = v3(MAT_EMI[3 * mid], MAT_EMI[3 * mid + 1], MAT_EMI[3 * mid + 2]);
        rad = vadd(rad, vmul(thr, em));
      }}
      break;
    }}
    if (kind == 2) {{
      double ior = MAT_IOR[mid];
      double eta = front ? (1.0 / ior) : ior;
      double cos_i = clampd(-vdot(rd, n), -1.0, 1.0);
      double fval = dielectric_fresnel(cos_i, front ? 1.0 : ior, front ? ior : 1.0);
      if (rng_u01(rng) < fval) {{
        rd = vunit(vsub(rd, vscale(n, 2.0 * vdot(rd, n))), n);
        ro = vadd(pos, vscale(n, 1e-3));
      }} else {{
        double sin_t2 = eta * eta * (1.0 - cos_i * cos_i);
        if (sin_t2 > 1.0) {{
          rd = vunit(vsub(rd, vscale(n, 2.0 * vdot(rd, n))), n);
          ro = vadd(pos, vscale(n, 1e-3));
        }} else {{
          double cos_t = sqrt(fmax(0.0, 1.0 - sin_t2));
          rd = vunit(vadd(vscale(rd, eta), vscale(n, eta * cos_i - cos_t)), rd);
          ro = vadd(pos, vscale(n, -1e-3));
        }}
      }}
      thr = vmul(thr, alb);
      spec_bounce = 1;
    }} else if (kind == 1) {{
      double rough = MAT_ROUGH[mid];
      double metal = MAT_METAL[mid];
      double alpha = fmax(0.02, rough * rough);
      V3 vdir = vscale(rd, -1.0);
      double ndotv = fmax(1e-4, vdot(n, vdir));
      if (metal < 1.0 && NL > 0) {{
        rad = vadd(rad, vmul(thr, vscale(sample_nee(pos, n, alb, rng), 1.0 - metal)));
      }}
      V3 f0 = v3(0.04 * (1.0 - metal) + alb.x * metal,
                 0.04 * (1.0 - metal) + alb.y * metal,
                 0.04 * (1.0 - metal) + alb.z * metal);
      double sp_p = clampd(0.25 + 0.7 * metal, 0.25, 0.98);
      if (rng_u01(rng) < sp_p) {{
        double u1 = rng_u01(rng), u2 = rng_u01(rng);
        double phi = 2.0 * PI_D * u1;
        double ct = sqrt((1.0 - u2) / fmax(1e-12, 1.0 + (alpha * alpha - 1.0) * u2));
        double st = sqrt(fmax(0.0, 1.0 - ct * ct));
        V3 tu, tv; make_onb(n, &tu, &tv);
        V3 hv = vunit(vadd(vadd(vscale(tu, st * cos(phi)), vscale(tv, st * sin(phi))), vscale(n, ct)), n);
        V3 ld = vunit(vsub(vscale(hv, 2.0 * vdot(vdir, hv)), vdir), n);
        double ndotl = vdot(n, ld);
        if (ndotl <= 0.0) break;
        double ndoth = fmax(1e-4, vdot(n, hv));
        double vdoth = fmax(1e-4, vdot(vdir, hv));
        double mf = pow(1.0 - clampd(vdoth, 0.0, 1.0), 5.0);
        V3 fcol = v3(f0.x + (1.0 - f0.x) * mf, f0.y + (1.0 - f0.y) * mf, f0.z + (1.0 - f0.z) * mf);
        double gval = ggx_g1(ndotv, alpha) * ggx_g1(ndotl, alpha);
        double w = clampd((gval * vdoth) / fmax(1e-6, ndotv * ndoth * sp_p), 0.0, 8.0);
        thr = vmul(thr, vscale(fcol, w));
        ro = vadd(pos, vscale(n, 1e-3));
        rd = ld;
        spec_bounce = 1;
      }} else {{
        thr = vmul(thr, vscale(alb, (1.0 - metal) / fmax(1e-4, 1.0 - sp_p)));
        ro = vadd(pos, vscale(n, 1e-3));
        rd = sample_cos_hemi(n, rng);
        spec_bounce = 0;
      }}
    }} else {{
      if (NL > 0) rad = vadd(rad, vmul(thr, sample_nee(pos, n, alb, rng)));
      thr = vmul(thr, alb);
      ro = vadd(pos, vscale(n, 1e-3));
      rd = sample_cos_hemi(n, rng);
      spec_bounce = 0;
    }}
    if (depth >= 2) {{
      double mx = thr.x > thr.y ? thr.x : thr.y;
      if (thr.z > mx) mx = thr.z;
      double surv = clampd(mx, 0.05, 0.95);
      if (rng_u01(rng) > surv) break;
      thr = vscale(thr, 1.0 / surv);
    }}
  }}
  return rad;
}}

static unsigned char to_srgb(double x) {{
  double v = x < 0.0 ? 0.0 : x;
  double m = clampd((v * (2.51 * v + 0.03)) / (v * (2.43 * v + 0.59) + 0.14), 0.0, 1.0);
  double s = m <= 0.0031308 ? 12.92 * m : 1.055 * pow(m, 1.0 / 2.4) - 0.055;
  int b = (int)(clampd(s, 0.0, 1.0) * 255.0 + 0.5);
  return (unsigned char)(b < 0 ? 0 : (b > 255 ? 255 : b));
}}

int main(int argc, char **argv) {{
  const char *out_path = NULL;
  for (int a = 1; a < argc; ++a) {{
    if (strcmp(argv[a], "--out") == 0 && a + 1 < argc) out_path = argv[++a];
  }}
  unsigned char *rgb = (unsigned char *)malloc((size_t)(IMG_W * IMG_H * 3));
  if (!rgb) return 1;
  V3 eye = v3(CAM_EYE[0], CAM_EYE[1], CAM_EYE[2]);
  V3 fwd = v3(CAM_FWD[0], CAM_FWD[1], CAM_FWD[2]);
  V3 right = v3(CAM_RIGHT[0], CAM_RIGHT[1], CAM_RIGHT[2]);
  V3 up = v3(CAM_UP[0], CAM_UP[1], CAM_UP[2]);
  double inv_spp = EXPOSURE / (double)SPP;

  struct timespec t0, t1;
  clock_gettime(CLOCK_MONOTONIC, &t0);

  {omp}for (int y = 0; y < IMG_H; ++y) {{
    for (int x = 0; x < IMG_W; ++x) {{
      uint64_t rng = ((uint64_t)(y * IMG_W + x + 1) * 747796405ULL) ^ ((uint64_t)BASE_SEED * 2891336453ULL) ^ 1442695041ULL;
      double ar = 0.0, ag = 0.0, ab = 0.0;
      for (int s = 0; s < SPP; ++s) {{
        double u = (2.0 * (((double)x + rng_u01(&rng)) / (double)IMG_W) - 1.0) * HALF_W;
        double v = (1.0 - 2.0 * (((double)y + rng_u01(&rng)) / (double)IMG_H)) * HALF_H;
        V3 rd = vunit(vadd(vadd(fwd, vscale(right, u)), vscale(up, v)), fwd);
        V3 c = trace_path(eye, rd, &rng);
        if (isfinite(c.x) && isfinite(c.y) && isfinite(c.z)) {{
          ar += c.x; ag += c.y; ab += c.z;
        }}
      }}
      size_t off = (size_t)((y * IMG_W + x) * 3);
      rgb[off] = to_srgb(ar * inv_spp);
      rgb[off + 1] = to_srgb(ag * inv_spp);
      rgb[off + 2] = to_srgb(ab * inv_spp);
    }}
  }}

  clock_gettime(CLOCK_MONOTONIC, &t1);
  double render_s = (t1.tv_sec - t0.tv_sec) + (t1.tv_nsec - t0.tv_nsec) * 1e-9;

  if (out_path) {{
    FILE *f = fopen(out_path, "wb");
    if (!f) {{ free(rgb); return 2; }}
    fwrite(rgb, 1, (size_t)(IMG_W * IMG_H * 3), f);
    fclose(f);
  }}
  printf("PATHTRACE_C99 w=%d h=%d spp=%d tris=%d render_s=%.9f\\n", IMG_W, IMG_H, SPP, NT, render_s);
  free(rgb);
  return 0;
}}
"""


def _detect_omp_flags(compiler: str = "clang") -> list[str] | None:
    for prefix in ("/opt/homebrew/opt/libomp", "/usr/local/opt/libomp"):
        inc = Path(prefix) / "include" / "omp.h"
        lib = Path(prefix) / "lib"
        if inc.is_file() and lib.is_dir():
            return ["-Xpreprocessor", "-fopenmp", f"-I{inc.parent}", f"-L{lib}", "-lomp"]
    with tempfile.TemporaryDirectory(prefix="pe_pt_omp_") as td:
        src = Path(td) / "t.c"
        exe = Path(td) / "t"
        src.write_text("#include <omp.h>\nint main(void){return omp_get_max_threads()<1;}\n", encoding="utf-8")
        proc = subprocess.run([compiler, "-fopenmp", str(src), "-o", str(exe)], capture_output=True)
        if proc.returncode == 0:
            return ["-fopenmp"]
    return None


def render_path_traced_c99(
    scene: PathTracerScene,
    out_path: str | Path,
    *,
    width: int = 480,
    height: int = 320,
    samples_per_pixel: int = 24,
    max_depth: int = 6,
    openmp: bool = True,
    seed: int = 42,
    compiler: str = "clang",
    omp_threads: int | None = None,
) -> dict[str, Any]:
    """Compile and run the standalone C99/OpenMP path tracer and save a PNG via pure stdlib."""
    code = emit_path_tracer_c99(
        scene,
        width,
        height,
        samples_per_pixel=samples_per_pixel,
        max_depth=max_depth,
        openmp=openmp,
        seed=seed,
    )
    with tempfile.TemporaryDirectory(prefix="pe_pt_c99_") as td:
        src = Path(td) / "pt.c"
        exe = Path(td) / "pt"
        raw_out = Path(td) / "frame.rgb"
        src.write_text(code, encoding="utf-8")
        cmd = [compiler, "-O3", "-std=c99", "-Wall", "-Wextra"]
        used_omp = False
        if openmp:
            omp_flags = _detect_omp_flags(compiler)
            if omp_flags is not None:
                cmd.extend(omp_flags)
                used_omp = True
        cmd.extend([str(src), "-lm", "-o", str(exe)])
        comp = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if comp.returncode != 0:
            raise RuntimeError(f"path tracer C99 compile failed: {comp.stderr}")
        if comp.stderr.strip():
            raise RuntimeError(f"path tracer C99 emitted warnings: {comp.stderr}")
        env = dict(os.environ)
        if used_omp and omp_threads is not None:
            env["OMP_NUM_THREADS"] = str(int(omp_threads))
        t0 = time.perf_counter()
        run = subprocess.run([str(exe), "--out", str(raw_out)], capture_output=True, text=True, env=env, check=False)
        wall_s = time.perf_counter() - t0
        if run.returncode != 0:
            raise RuntimeError(f"path tracer C99 run failed: {run.stderr}")
        rgb = raw_out.read_bytes()
        png_path = write_png(out_path, width, height, rgb)
        stdout_txt = run.stdout.strip()
        render_s = wall_s
        for tok in stdout_txt.split():
            if tok.startswith("render_s="):
                try:
                    render_s = float(tok.split("=", 1)[1])
                except ValueError:
                    pass
        mean_luma = (
            sum(rgb[i] * 0.2126 + rgb[i + 1] * 0.7152 + rgb[i + 2] * 0.0722 for i in range(0, len(rgb), 3))
            / max(1, width * height)
        )
        return {
            "png_path": str(png_path),
            "width": width,
            "height": height,
            "spp": samples_per_pixel,
            "render_s": render_s,
            "wall_s": wall_s,
            "openmp_used": used_omp,
            "mean_luma": mean_luma,
            "stdout": stdout_txt,
            "warnings": comp.stderr.strip(),
        }
