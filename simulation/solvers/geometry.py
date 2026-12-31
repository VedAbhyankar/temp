"""Pure-Python Constructive Solid Geometry (CSG), Signed Distance Fields (SDF), and STL voxelization.

Enables arbitrary curved and industrial engineering geometries (NACA airfoils, angled acoustic
baffles, circular/cylindrical obstacles, CSG unions/subtractions, and ASCII or binary STL meshes)
directly on uniform FDTD/MAC grids with zero third-party dependencies (`A0.49`).
"""

from __future__ import annotations

import math
from pathlib import Path
import struct
from typing import Sequence

TIER = (10, "")


class SDF:
    """Base Signed Distance Field: negative inside solid, positive outside, zero on the boundary."""

    def distance(self, x: float, y: float, z: float = 0.0) -> float:
        raise NotImplementedError

    def contains(self, x: float, y: float, z: float = 0.0) -> bool:
        return self.distance(x, y, z) <= 0.0

    def __or__(self, other: "SDF") -> "UnionSDF":
        return UnionSDF(self, other)

    def __and__(self, other: "SDF") -> "IntersectSDF":
        return IntersectSDF(self, other)

    def __sub__(self, other: "SDF") -> "SubtractSDF":
        return SubtractSDF(self, other)


class BoxSDF(SDF):
    """Axis-aligned 2D/3D solid box."""

    def __init__(self, x0: float, y0: float, x1: float, y1: float, z0: float = -1e9, z1: float = 1e9):
        self.cx = 0.5 * (x0 + x1)
        self.cy = 0.5 * (y0 + y1)
        self.cz = 0.5 * (z0 + z1)
        self.hx = 0.5 * abs(x1 - x0)
        self.hy = 0.5 * abs(y1 - y0)
        self.hz = 0.5 * abs(z1 - z0)

    def distance(self, x: float, y: float, z: float = 0.0) -> float:
        qx = abs(x - self.cx) - self.hx
        qy = abs(y - self.cy) - self.hy
        qz = abs(z - self.cz) - self.hz
        out = math.sqrt(max(qx, 0.0) ** 2 + max(qy, 0.0) ** 2 + max(qz, 0.0) ** 2)
        inside = min(max(qx, qy, qz), 0.0)
        return out + inside


class CircleSDF(SDF):
    """2D circular obstacle (infinite cylinder along z)."""

    def __init__(self, cx: float, cy: float, radius: float):
        self.cx, self.cy, self.radius = float(cx), float(cy), max(1e-12, float(radius))

    def distance(self, x: float, y: float, z: float = 0.0) -> float:
        return math.hypot(x - self.cx, y - self.cy) - self.radius


class SphereSDF(SDF):
    """3D solid sphere."""

    def __init__(self, cx: float, cy: float, cz: float, radius: float):
        self.cx, self.cy, self.cz, self.radius = float(cx), float(cy), float(cz), max(1e-12, float(radius))

    def distance(self, x: float, y: float, z: float = 0.0) -> float:
        return math.sqrt((x - self.cx) ** 2 + (y - self.cy) ** 2 + (z - self.cz) ** 2) - self.radius


class BaffleSDF(SDF):
    """Oriented capsule/slab acoustic baffle or flow deflector connecting `(x0, y0)` to `(x1, y1)`."""

    def __init__(self, x0: float, y0: float, x1: float, y1: float, thickness: float = 0.04):
        self.x0, self.y0 = float(x0), float(y0)
        self.x1, self.y1 = float(x1), float(y1)
        self.half_t = 0.5 * max(1e-9, float(thickness))

    def distance(self, x: float, y: float, z: float = 0.0) -> float:
        vx, vy = self.x1 - self.x0, self.y1 - self.y0
        wx, wy = x - self.x0, y - self.y0
        vv = vx * vx + vy * vy
        t = 0.0 if vv < 1e-18 else max(0.0, min(1.0, (wx * vx + wy * vy) / vv))
        px, py = self.x0 + t * vx, self.y0 + t * vy
        return math.hypot(x - px, y - py) - self.half_t


class AirfoilSDF(SDF):
    """Symmetric NACA 00xx 2D airfoil with leading edge at `(x0, y0)`, chord, thickness ratio, and angle of attack."""

    def __init__(self, x0: float, y0: float, chord: float, thickness: float = 0.12, angle_deg: float = 0.0):
        self.x0, self.y0 = float(x0), float(y0)
        self.chord = max(1e-9, float(chord))
        self.thickness = max(0.01, float(thickness))
        rad = math.radians(float(angle_deg))
        self.cos_a, self.sin_a = math.cos(rad), math.sin(rad)

    def _half_thick(self, u: float) -> float:
        t = self.thickness
        return 5.0 * t * self.chord * (
            0.2969 * math.sqrt(max(0.0, u))
            - 0.1260 * u
            - 0.3516 * u * u
            + 0.2843 * u * u * u
            - 0.1015 * u * u * u * u
        )

    def distance(self, x: float, y: float, z: float = 0.0) -> float:
        dx, dy = x - self.x0, y - self.y0
        lx = dx * self.cos_a + dy * self.sin_a
        ly = -dx * self.sin_a + dy * self.cos_a
        u = lx / self.chord
        if 0.0 <= u <= 1.0:
            ht = self._half_thick(u)
            return abs(ly) - ht
        cx = 0.0 if u < 0.0 else self.chord
        return math.hypot(lx - cx, ly)


class ParabolicDishSDF(SDF):
    """2D curved parabolic reflector dish with vertex at `(vx, vy)`, focal length `f`, half-aperture `ap`,
    wall thickness `thickness`, opening along `+x` rotated by `angle_deg`."""

    def __init__(
        self,
        vx: float,
        vy: float,
        focal_length: float,
        aperture: float,
        thickness: float = 0.035,
        angle_deg: float = 0.0,
    ):
        self.vx, self.vy = float(vx), float(vy)
        self.f = max(1e-6, float(focal_length))
        self.half_ap = 0.5 * max(1e-6, float(aperture))
        self.half_t = 0.5 * max(1e-6, float(thickness))
        rad = math.radians(float(angle_deg))
        self.cos_a, self.sin_a = math.cos(rad), math.sin(rad)

    def distance(self, x: float, y: float, z: float = 0.0) -> float:
        _ = z
        dx, dy = x - self.vx, y - self.vy
        lx = dx * self.cos_a + dy * self.sin_a
        ly = -dx * self.sin_a + dy * self.cos_a
        # Closest point on parabola x = y^2 / (4 f) for y in [-half_ap, half_ap]
        yc = max(-self.half_ap, min(self.half_ap, ly))
        xc = (yc * yc) / (4.0 * self.f)
        # Refine 2 Newton steps for true Euclidean distance along the curve
        inv4f = 1.0 / (4.0 * self.f)
        for _ in range(3):
            px = yc * yc * inv4f
            dpx = 2.0 * yc * inv4f
            g = (px - lx) * dpx + (yc - ly)
            dg = dpx * dpx + (px - lx) * (2.0 * inv4f) + 1.0
            if abs(dg) > 1e-12:
                yc = max(-self.half_ap, min(self.half_ap, yc - g / dg))
        xc = yc * yc * inv4f
        return math.hypot(lx - xc, ly - yc) - self.half_t


class UnionSDF(SDF):
    """Boolean CSG union of one or more SDF shapes."""

    def __init__(self, *shapes: SDF):
        if not shapes:
            raise ValueError("UnionSDF requires at least one shape")
        self.shapes = shapes

    def distance(self, x: float, y: float, z: float = 0.0) -> float:
        return min(s.distance(x, y, z) for s in self.shapes)


class IntersectSDF(SDF):
    """Boolean CSG intersection of one or more SDF shapes."""

    def __init__(self, *shapes: SDF):
        if not shapes:
            raise ValueError("IntersectSDF requires at least one shape")
        self.shapes = shapes

    def distance(self, x: float, y: float, z: float = 0.0) -> float:
        return max(s.distance(x, y, z) for s in self.shapes)


class SubtractSDF(SDF):
    """Boolean CSG subtraction (`base \\ cut`)."""

    def __init__(self, base: SDF, cut: SDF):
        self.base = base
        self.cut = cut

    def distance(self, x: float, y: float, z: float = 0.0) -> float:
        return max(self.base.distance(x, y, z), -self.cut.distance(x, y, z))


def voxelize_sdf_2d(sdf: SDF, nx: int, ny: int, lx: float, ly: float, z_slice: float = 0.0) -> list[int]:
    """Sample a 2D solid mask (`1` inside solid, `0` outside) on an `nx x ny` uniform grid."""
    dx = lx / max(1, nx)
    dy = ly / max(1, ny)
    out = [0] * (nx * ny)
    for j in range(ny):
        y = (j + 0.5) * dy
        row = j * nx
        for i in range(nx):
            x = (i + 0.5) * dx
            if sdf.contains(x, y, z_slice):
                out[row + i] = 1
    return out


def sdf_normals_2d(sdf: SDF, nx: int, ny: int, lx: float, ly: float, z_slice: float = 0.0) -> list[tuple[float, float]]:
    """Compute unit outward surface normals `(nx, ny)` across an `nx x ny` grid via central differences."""
    dx = lx / max(1, nx)
    dy = ly / max(1, ny)
    eps = 0.25 * min(dx, dy)
    out: list[tuple[float, float]] = []
    for j in range(ny):
        y = (j + 0.5) * dy
        for i in range(nx):
            x = (i + 0.5) * dx
            gx = sdf.distance(x + eps, y, z_slice) - sdf.distance(x - eps, y, z_slice)
            gy = sdf.distance(x, y + eps, z_slice) - sdf.distance(x, y - eps, z_slice)
            mag = math.hypot(gx, gy)
            out.append((gx / mag, gy / mag) if mag > 1e-12 else (0.0, 0.0))
    return out


def load_stl_triangles(source: str | Path | bytes) -> list[tuple[tuple[float, float, float], tuple[float, float, float], tuple[float, float, float]]]:
    """Load triangles from an ASCII or binary STL file or raw bytes (pure stdlib `struct`)."""
    raw = source if isinstance(source, (bytes, bytearray)) else Path(source).read_bytes()
    if len(raw) >= 84:
        n_tris = struct.unpack_from("<I", raw, 80)[0]
        if 84 + 50 * n_tris == len(raw):
            tris = []
            off = 84
            for _ in range(n_tris):
                vals = struct.unpack_from("<12fH", raw, off)
                off += 50
                tris.append(((vals[3], vals[4], vals[5]), (vals[6], vals[7], vals[8]), (vals[9], vals[10], vals[11])))
            return tris
    # Fallback: ASCII STL
    text = raw.decode("utf-8", errors="ignore")
    tris = []
    verts: list[tuple[float, float, float]] = []
    for line in text.splitlines():
        parts = line.strip().split()
        if len(parts) == 4 and parts[0].lower() == "vertex":
            verts.append((float(parts[1]), float(parts[2]), float(parts[3])))
            if len(verts) == 3:
                tris.append((verts[0], verts[1], verts[2]))
                verts = []
    return tris


def _point_in_tri_2d(px: float, py: float, a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> bool:
    d1 = (px - b[0]) * (a[1] - b[1]) - (a[0] - b[0]) * (py - b[1])
    d2 = (px - c[0]) * (b[1] - c[1]) - (b[0] - c[0]) * (py - c[1])
    d3 = (px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])
    has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
    has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
    return not (has_neg and has_pos)


def voxelize_stl_2d(
    tris: Sequence[tuple[tuple[float, float, float], tuple[float, float, float], tuple[float, float, float]]],
    nx: int,
    ny: int,
    lx: float,
    ly: float,
    z_slice: float | None = None,
) -> list[int]:
    """Rasterize STL triangle footprints (or a closed-solid X-ray cross-section at `z_slice`) onto an `nx x ny` mask."""
    dx = lx / max(1, nx)
    dy = ly / max(1, ny)
    out = [0] * (nx * ny)
    z_eps = 0.0
    if z_slice is not None and tris:
        z_lo = min(min(a[2], b[2], c[2]) for a, b, c in tris)
        z_hi = max(max(a[2], b[2], c[2]) for a, b, c in tris)
        z_eps = 1e-5 * max(1.0, z_hi - z_lo)
    # Collect triangle-plane intersection segments for even-odd interior fill when slicing at z.
    row_hits: list[list[float]] = [[] for _ in range(ny)] if z_slice is not None else []
    for a, b, c in tris:
        if z_slice is not None:
            zmin, zmax = min(a[2], b[2], c[2]), max(a[2], b[2], c[2])
            if not (zmin - z_eps <= z_slice <= zmax + z_eps):
                continue
            # Intersect non-coplanar triangles with the plane z = z_slice to capture solid walls.
            if zmax - zmin > z_eps:
                pts_z: list[tuple[float, float]] = []
                for p, q in ((a, b), (b, c), (c, a)):
                    zp, zq = p[2] - z_slice, q[2] - z_slice
                    if (zp < 0.0 and zq >= 0.0) or (zq < 0.0 and zp >= 0.0):
                        denom = zq - zp
                        if abs(denom) > 1e-15:
                            t = -zp / denom
                            pts_z.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
                if len(pts_z) >= 2:
                    (x0, y0), (x1, y1) = pts_z[0], pts_z[1]
                    if abs(y1 - y0) > 1e-15:
                        ylo, yhi = (y0, y1) if y0 < y1 else (y1, y0)
                        j0_s = max(0, int(math.floor(ylo / dy)))
                        j1_s = min(ny - 1, int(math.ceil(yhi / dy)))
                        for j in range(j0_s, j1_s + 1):
                            yj = (j + 0.5) * dy
                            if (y0 <= yj < y1) or (y1 <= yj < y0):
                                s = (yj - y0) / (y1 - y0)
                                row_hits[j].append(x0 + s * (x1 - x0))
                # Only footprint-rasterize triangles close to horizontal caps.
                continue
        i0 = max(0, int(min(a[0], b[0], c[0]) / dx))
        i1 = min(nx - 1, int(max(a[0], b[0], c[0]) / dx))
        j0 = max(0, int(min(a[1], b[1], c[1]) / dy))
        j1 = min(ny - 1, int(max(a[1], b[1], c[1]) / dy))
        a2, b2, c2 = (a[0], a[1]), (b[0], b[1]), (c[0], c[1])
        for j in range(j0, j1 + 1):
            y = (j + 0.5) * dy
            row = j * nx
            for i in range(i0, i1 + 1):
                if out[row + i]:
                    continue
                if _point_in_tri_2d((i + 0.5) * dx, y, a2, b2, c2):
                    out[row + i] = 1
    if z_slice is not None and not any(out):
        for j, xs in enumerate(row_hits):
            if len(xs) < 2:
                continue
            xs.sort()
            # Deduplicate nearly identical edge vertices shared by adjacent wall triangles.
            uniq: list[float] = []
            for x in xs:
                if not uniq or abs(x - uniq[-1]) > 1e-7 * max(1.0, lx):
                    uniq.append(x)
            row = j * nx
            for k in range(0, len(uniq) - 1, 2):
                xa, xb = uniq[k], uniq[k + 1]
                for i in range(nx):
                    xc = (i + 0.5) * dx
                    if xa <= xc <= xb:
                        out[row + i] = 1
    return out


def voxelize_sdf_3d(
    sdf: SDF,
    nx: int,
    ny: int,
    nz: int,
    lx: float,
    ly: float,
    lz: float,
) -> list[int]:
    """Rasterize an `SDF` onto an `nx x ny x nz` 3D grid (1 = inside solid, 0 = outside)."""
    dx = lx / max(1, nx - 1)
    dy = ly / max(1, ny - 1)
    dz = lz / max(1, nz - 1)
    mask = [0] * (nx * ny * nz)
    for k in range(nz):
        z = k * dz
        k_off = k * ny * nx
        for j in range(ny):
            y = j * dy
            row = k_off + j * nx
            for i in range(nx):
                if sdf.contains(i * dx, y, z):
                    mask[row + i] = 1
    return mask


def parse_sdf_spec(spec: str) -> SDF:
    """Parse a declarative SDF string into an `SDF` object (union across `;` or `|`).

    Supported forms:
      - `circle cx cy r`
      - `box x0 y0 x1 y1`
      - `airfoil cx cy chord [thickness] [angle_deg]`
      - `baffle x0 y0 x1 y1 [thickness]`
    """
    raw = str(spec).strip().strip('"').strip("'")
    if not raw:
        raise ValueError("empty obstacle_sdf specification")
    parts = [p.strip() for p in raw.replace("|", ";").split(";") if p.strip()]
    shapes: list[SDF] = []
    for part in parts:
        tokens = part.replace(",", " ").split()
        if not tokens:
            continue
        kind = tokens[0].lower()
        nums = [float(t) for t in tokens[1:]]
        if kind == "circle":
            if len(nums) != 3:
                raise ValueError(f"circle SDF expects 3 numbers (cx cy r), got {len(nums)}")
            shapes.append(CircleSDF(nums[0], nums[1], nums[2]))
        elif kind == "box":
            if len(nums) != 4:
                raise ValueError(f"box SDF expects 4 numbers (x0 y0 x1 y1), got {len(nums)}")
            shapes.append(BoxSDF(nums[0], nums[1], nums[2], nums[3]))
        elif kind == "airfoil":
            if len(nums) not in (3, 4, 5):
                raise ValueError(f"airfoil SDF expects 3 to 5 numbers (cx cy chord [thickness] [angle]), got {len(nums)}")
            thickness = nums[3] if len(nums) >= 4 else 0.12
            angle = nums[4] if len(nums) >= 5 else 0.0
            shapes.append(AirfoilSDF(nums[0], nums[1], nums[2], thickness, angle))
        elif kind == "baffle":
            if len(nums) not in (4, 5):
                raise ValueError(f"baffle SDF expects 4 or 5 numbers (x0 y0 x1 y1 [thickness]), got {len(nums)}")
            thickness = nums[4] if len(nums) >= 5 else 0.04
            shapes.append(BaffleSDF(nums[0], nums[1], nums[2], nums[3], thickness))
        elif kind == "parabola":
            if len(nums) not in (4, 5, 6):
                raise ValueError(
                    f"parabola SDF expects 4 to 6 numbers (vx vy focal aperture [thickness] [angle_deg]), got {len(nums)}"
                )
            thickness = nums[4] if len(nums) >= 5 else 0.035
            angle = nums[5] if len(nums) >= 6 else 0.0
            shapes.append(ParabolicDishSDF(nums[0], nums[1], nums[2], nums[3], thickness, angle))
        elif kind == "sphere":
            if len(nums) != 4:
                raise ValueError(f"sphere SDF expects 4 numbers (cx cy cz r), got {len(nums)}")
            shapes.append(SphereSDF(nums[0], nums[1], nums[2], nums[3]))
        else:
            raise ValueError(
                f"unknown obstacle_sdf shape {kind!r}; expected circle, box, airfoil, baffle, parabola, or sphere"
            )
    if not shapes:
        raise ValueError("empty obstacle_sdf specification")
    acc = shapes[0]
    for nxt in shapes[1:]:
        acc = UnionSDF(acc, nxt)
    return acc
