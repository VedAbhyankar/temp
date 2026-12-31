"""Unified blind-contact multi-physics world solver in pure Python stdlib.

Places heterogeneous physical entities — self-colliding cloth, deformable tetrahedral
solids, parametric CAD / sculpted solids, discrete mass-spring lattices, and continuum
acoustic wave fields — into one shared 3D coordinate space with zero hardcoded obstacle
lists on any entity.

Every step:
  1. Advances each entity's internal mechanics independently.
  2. Rebuilds the global `WorldSpatialIndex` BVH across all live entity triangles and
     SDF bounds.
  3. Runs blind broad-phase AABB overlap + narrow-phase closest-point vertex-triangle
     and signed-distance intersection discovery across all distinct entity pairs.
  4. Resolves two-way momentum/impulse exchange (`inv_mass`-weighted XPBD projection,
     restitution, and Coulomb friction) and logs every discovered `ContactEvent`.
  5. Runs the two-way `DiscreteContinuumCoupler` using a smooth Gaussian/Peskin kernel:
     depositing contact impulses and discrete lattice/surface velocities into continuum
     acoustic wave fields, applying pressure-gradient back-reaction forces to discrete
     vertices, and measuring live discrete-vs-continuum `L2` dispersion discrepancy.

Strictly pure Python 3.11+ stdlib (`A0.49` single-threaded, zero `numpy`/`scipy`).
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any, Callable, Sequence

from simulation.solvers.acoustics import AcousticWave2D, AcousticWave3D
from simulation.solvers.mesh_dynamics import (
    AABBTree,
    ClothMesh3D,
    TetMesh3D,
    _closest_point_triangle_bary,
    _cross3,
    _dot3,
    _sub3,
)

TIER = (10, "")

Vec3 = tuple[float, float, float]
Tri = tuple[int, int, int]
AABB = tuple[Vec3, Vec3]

_KIND_PRIORITY: dict[str, int] = {
    "cloth": 0,
    "lattice": 1,
    "tet": 2,
    "cad": 3,
    "acoustic": 4,
}


def _clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _len3(v: Vec3) -> float:
    return math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])


def _unit3(v: Vec3, fallback: Vec3 = (0.0, 1.0, 0.0)) -> Vec3:
    ln = _len3(v)
    if ln <= 1e-18:
        return fallback
    inv = 1.0 / ln
    return (v[0] * inv, v[1] * inv, v[2] * inv)


def _aabb_of_points(points: Sequence[Vec3]) -> AABB | None:
    if not points:
        return None
    mnx = mny = mnz = float("inf")
    mxx = mxy = mxz = float("-inf")
    for x, y, z in points:
        if x < mnx:
            mnx = x
        if y < mny:
            mny = y
        if z < mnz:
            mnz = z
        if x > mxx:
            mxx = x
        if y > mxy:
            mxy = y
        if z > mxz:
            mxz = z
    return ((mnx, mny, mnz), (mxx, mxy, mxz))


def _aabb_overlap(a: AABB, b: AABB, pad: float = 0.0) -> bool:
    return not (
        a[1][0] + pad < b[0][0]
        or a[0][0] - pad > b[1][0]
        or a[1][1] + pad < b[0][1]
        or a[0][1] - pad > b[1][1]
        or a[1][2] + pad < b[0][2]
        or a[0][2] - pad > b[1][2]
    )


def _orient_pair(a: WorldEntity, b: WorldEntity) -> tuple[WorldEntity, WorldEntity]:
    """Order entities deterministically by physical kind and mobility."""
    if a.static != b.static:
        return (b, a) if a.static else (a, b)
    pa = _KIND_PRIORITY.get(a.kind, 9)
    pb = _KIND_PRIORITY.get(b.kind, 9)
    if pa != pb:
        return (a, b) if pa < pb else (b, a)
    return (a, b) if a.name <= b.name else (b, a)


@dataclass(frozen=True)
class ContactEvent:
    """Record of one dynamically discovered physical contact."""

    t: float
    src_entity: str
    dst_entity: str
    point: Vec3
    normal: Vec3
    impulse_Ns: float
    penetration_m: float = 0.0


class WorldEntity:
    """Base wrapper for any entity occupying the shared 3D `UnifiedWorld` space.

    Entities never store hardcoded lists of obstacle targets.
    """

    def __init__(
        self,
        name: str,
        *,
        kind: str,
        static: bool = False,
        contact_radius: float = 0.03,
        restitution: float = 0.12,
        friction: float = 0.45,
        closed_surface: bool = False,
    ) -> None:
        self.name = str(name)
        self.kind = str(kind)
        self.static = bool(static)
        self.contact_radius = max(0.0, float(contact_radius))
        self.restitution = _clamp(float(restitution), 0.0, 1.0)
        self.friction = max(0.0, float(friction))
        self.closed_surface = bool(closed_surface)

    def live_positions(self) -> list[Vec3]:
        return []

    def live_triangles(self) -> list[Tri]:
        return []

    def live_aabb(self) -> AABB | None:
        return _aabb_of_points(self.live_positions())

    def get_pos(self, idx: int) -> Vec3:
        raise NotImplementedError

    def get_vel(self, idx: int) -> Vec3:
        return (0.0, 0.0, 0.0)

    def get_inv_mass(self, idx: int) -> float:
        return 0.0

    def shift_pos(self, idx: int, dx: float, dy: float, dz: float) -> None:
        return None

    def add_vel(self, idx: int, dvx: float, dvy: float, dvz: float, h: float) -> None:
        return None

    def sdf_eval(self, point: Vec3) -> float | None:
        return None

    def sdf_gradient(self, point: Vec3, eps: float = 1e-3) -> Vec3 | None:
        d0 = self.sdf_eval(point)
        if d0 is None:
            return None
        px, py, pz = point
        dx = (self.sdf_eval((px + eps, py, pz)) or d0) - (self.sdf_eval((px - eps, py, pz)) or d0)
        dy = (self.sdf_eval((px, py + eps, pz)) or d0) - (self.sdf_eval((px, py - eps, pz)) or d0)
        dz = (self.sdf_eval((px, py, pz + eps)) or d0) - (self.sdf_eval((px, py, pz - eps)) or d0)
        return _unit3((dx, dy, dz), (0.0, 1.0, 0.0))

    def advance_internal(self, dt: float, *, substeps: int = 4, iterations: int = 3) -> None:
        return None

    def vertex_count(self) -> int:
        return 0


class ClothEntity(WorldEntity):
    """Self-colliding 3D XPBD cloth entity in the shared world space."""

    def __init__(
        self,
        name: str,
        mesh: ClothMesh3D,
        *,
        self_collision: bool = True,
        contact_radius: float | None = None,
        restitution: float | None = None,
        friction: float | None = None,
    ) -> None:
        mesh.self_collision = bool(self_collision)
        super().__init__(
            name,
            kind="cloth",
            static=False,
            contact_radius=mesh.contact_radius if contact_radius is None else contact_radius,
            restitution=mesh.restitution if restitution is None else restitution,
            friction=mesh.friction if friction is None else friction,
            closed_surface=False,
        )
        self.mesh = mesh

    def vertex_count(self) -> int:
        return len(self.mesh.pos)

    def live_positions(self) -> list[Vec3]:
        return self.mesh.positions3()

    def live_triangles(self) -> list[Tri]:
        return list(self.mesh.triangles)

    def get_pos(self, idx: int) -> Vec3:
        p = self.mesh.pos[idx]
        return (p[0], p[1], p[2])

    def get_vel(self, idx: int) -> Vec3:
        v = self.mesh.vel[idx]
        return (v[0], v[1], v[2])

    def get_inv_mass(self, idx: int) -> float:
        return self.mesh.inv_m[idx]

    def shift_pos(self, idx: int, dx: float, dy: float, dz: float) -> None:
        if self.mesh.inv_m[idx] == 0.0:
            return
        p = self.mesh.pos[idx]
        p[0] += dx
        p[1] += dy
        p[2] += dz

    def add_vel(self, idx: int, dvx: float, dvy: float, dvz: float, h: float) -> None:
        if self.mesh.inv_m[idx] == 0.0:
            return
        v = self.mesh.vel[idx]
        p = self.mesh.pos[idx]
        v[0] += dvx
        v[1] += dvy
        v[2] += dvz
        self.mesh.prev[idx][0] = p[0] - v[0] * h
        self.mesh.prev[idx][1] = p[1] - v[1] * h
        self.mesh.prev[idx][2] = p[2] - v[2] * h

    def advance_internal(self, dt: float, *, substeps: int = 4, iterations: int = 3) -> None:
        self.mesh.step(dt, substeps=substeps, iterations=iterations)

    def mean_y(self) -> float:
        if not self.mesh.pos:
            return 0.0
        return sum(p[1] for p in self.mesh.pos) / len(self.mesh.pos)

    def min_y(self) -> float:
        if not self.mesh.pos:
            return 0.0
        return min(p[1] for p in self.mesh.pos)


class TetEntity(WorldEntity):
    """Movable deformable 3D tetrahedral solid entity in the shared world space."""

    def __init__(
        self,
        name: str,
        mesh: TetMesh3D,
        *,
        contact_radius: float | None = None,
        restitution: float | None = None,
        friction: float | None = None,
    ) -> None:
        super().__init__(
            name,
            kind="tet",
            static=False,
            contact_radius=mesh.contact_radius if contact_radius is None else contact_radius,
            restitution=mesh.restitution if restitution is None else restitution,
            friction=mesh.friction if friction is None else friction,
            closed_surface=True,
        )
        self.mesh = mesh
        self.rest_positions: list[Vec3] = mesh.positions3()
        self._surface_vert_ids: list[int] = sorted(
            {i for tri in mesh.surface_triangles for i in tri}
        )

    def vertex_count(self) -> int:
        return len(self.mesh.pos)

    def live_positions(self) -> list[Vec3]:
        return self.mesh.positions3()

    def live_triangles(self) -> list[Tri]:
        return list(self.mesh.surface_triangles)

    def get_pos(self, idx: int) -> Vec3:
        p = self.mesh.pos[idx]
        return (p[0], p[1], p[2])

    def get_vel(self, idx: int) -> Vec3:
        v = self.mesh.vel[idx]
        return (v[0], v[1], v[2])

    def get_inv_mass(self, idx: int) -> float:
        return self.mesh.inv_m[idx]

    def shift_pos(self, idx: int, dx: float, dy: float, dz: float) -> None:
        if self.mesh.inv_m[idx] == 0.0:
            return
        p = self.mesh.pos[idx]
        p[0] += dx
        p[1] += dy
        p[2] += dz

    def add_vel(self, idx: int, dvx: float, dvy: float, dvz: float, h: float) -> None:
        if self.mesh.inv_m[idx] == 0.0:
            return
        v = self.mesh.vel[idx]
        p = self.mesh.pos[idx]
        v[0] += dvx
        v[1] += dvy
        v[2] += dvz
        self.mesh.prev[idx][0] = p[0] - v[0] * h
        self.mesh.prev[idx][1] = p[1] - v[1] * h
        self.mesh.prev[idx][2] = p[2] - v[2] * h

    def advance_internal(self, dt: float, *, substeps: int = 4, iterations: int = 3) -> None:
        self.mesh.step(dt, substeps=substeps, iterations=iterations)

    def surface_vertex_ids(self) -> list[int]:
        return list(self._surface_vert_ids)

    def max_deflection_m(self) -> float:
        """Maximum Euclidean vertex displacement from initial rest pose."""
        peak = 0.0
        for cur, rest in zip(self.mesh.pos, self.rest_positions):
            dx = cur[0] - rest[0]
            dy = cur[1] - rest[1]
            dz = cur[2] - rest[2]
            d = math.sqrt(dx * dx + dy * dy + dz * dz)
            if d > peak:
                peak = d
        return peak

    def mean_deflection_m(self) -> float:
        if not self.rest_positions:
            return 0.0
        total = 0.0
        for cur, rest in zip(self.mesh.pos, self.rest_positions):
            dx = cur[0] - rest[0]
            dy = cur[1] - rest[1]
            dz = cur[2] - rest[2]
            total += math.sqrt(dx * dx + dy * dy + dz * dz)
        return total / len(self.rest_positions)


class CADSolidEntity(WorldEntity):
    """Static or rigid movable solid wrapped from CAD, sculpted mesh, triangles, or SDF."""

    def __init__(
        self,
        name: str,
        *,
        cad_doc: Any | None = None,
        sculptor: Any | None = None,
        vertices: Sequence[Vec3] | None = None,
        triangles: Sequence[Tri] | None = None,
        sdf: Callable[[float, float, float], float] | None = None,
        sdf_bounds: AABB | None = None,
        surface_resolution: int | tuple[int, int, int] = 12,
        translation: Vec3 = (0.0, 0.0, 0.0),
        static: bool = True,
        mass: float = 10.0,
        velocity: Vec3 = (0.0, 0.0, 0.0),
        gravity: Vec3 = (0.0, -9.81, 0.0),
        floor_y: float | None = None,
        contact_radius: float = 0.015,
        restitution: float = 0.12,
        friction: float = 0.55,
        closed_surface: bool = True,
    ) -> None:
        super().__init__(
            name,
            kind="cad",
            static=static,
            contact_radius=contact_radius,
            restitution=restitution,
            friction=friction,
            closed_surface=closed_surface,
        )
        self._cad_doc = cad_doc
        self._sculptor = sculptor
        self._bound_sdf = None
        self._sdf_fn = sdf
        self._sdf_bounds = sdf_bounds
        self.translation: list[float] = [float(translation[0]), float(translation[1]), float(translation[2])]
        self.mass = max(1e-6, float(mass))
        self.velocity: list[float] = [float(velocity[0]), float(velocity[1]), float(velocity[2])]
        self.gravity: Vec3 = (float(gravity[0]), float(gravity[1]), float(gravity[2]))
        self.floor_y = floor_y

        local_verts: list[Vec3] = []
        local_tris: list[Tri] = []
        if vertices is not None and triangles is not None:
            local_verts = [(float(v[0]), float(v[1]), float(v[2])) for v in vertices]
            local_tris = [(int(a), int(b), int(c)) for a, b, c in triangles]
        elif cad_doc is not None:
            self._bound_sdf = cad_doc.evaluate_sdf()
            if self._sdf_fn is None:
                self._sdf_fn = lambda x, y, z, _s=self._bound_sdf: float(_s.distance(x, y, z))
            if self._sdf_bounds is None and hasattr(cad_doc, "bounds"):
                bmin, bmax = cad_doc.bounds()
                self._sdf_bounds = (
                    (float(bmin[0]), float(bmin[1]), float(bmin[2])),
                    (float(bmax[0]), float(bmax[1]), float(bmax[2])),
                )
            verts_raw, tris_raw = cad_doc.extract_surface(surface_resolution)
            local_verts = [(float(v[0]), float(v[1]), float(v[2])) for v in verts_raw]
            local_tris = [(int(a), int(b), int(c)) for a, b, c in tris_raw]
        elif sculptor is not None:
            local_verts = [(float(v[0]), float(v[1]), float(v[2])) for v in sculptor.positions3()]
            local_tris = [(int(a), int(b), int(c)) for a, b, c in sculptor.triangles]

        self._local_verts: list[Vec3] = local_verts
        self._triangles: list[Tri] = local_tris

    @classmethod
    def from_cad(
        cls,
        name: str,
        cad_doc: Any,
        *,
        surface_resolution: int | tuple[int, int, int] = 10,
        **kwargs: Any,
    ) -> CADSolidEntity:
        return cls(name, cad_doc=cad_doc, surface_resolution=surface_resolution, **kwargs)

    @classmethod
    def from_sculptor(cls, name: str, sculptor: Any, **kwargs: Any) -> CADSolidEntity:
        return cls(name, sculptor=sculptor, **kwargs)

    @classmethod
    def from_sdf(
        cls,
        name: str,
        sdf: Callable[[float, float, float], float],
        bounds: AABB,
        *,
        vertices: Sequence[Vec3] = (),
        triangles: Sequence[Tri] = (),
        **kwargs: Any,
    ) -> CADSolidEntity:
        return cls(
            name,
            vertices=vertices,
            triangles=triangles,
            sdf=sdf,
            sdf_bounds=bounds,
            **kwargs,
        )

    def vertex_count(self) -> int:
        return len(self._local_verts)

    def live_positions(self) -> list[Vec3]:
        tx, ty, tz = self.translation
        if self._sculptor is not None and not self._local_verts:
            src = self._sculptor.positions3()
        else:
            src = self._local_verts
        return [(v[0] + tx, v[1] + ty, v[2] + tz) for v in src]

    def live_triangles(self) -> list[Tri]:
        if self._sculptor is not None and not self._triangles:
            return list(self._sculptor.triangles)
        return list(self._triangles)

    def live_aabb(self) -> AABB | None:
        tx, ty, tz = self.translation
        if self._sdf_bounds is not None:
            bmin, bmax = self._sdf_bounds
            return (
                (bmin[0] + tx, bmin[1] + ty, bmin[2] + tz),
                (bmax[0] + tx, bmax[1] + ty, bmax[2] + tz),
            )
        return _aabb_of_points(self.live_positions())

    def get_pos(self, idx: int) -> Vec3:
        v = self._local_verts[idx]
        return (v[0] + self.translation[0], v[1] + self.translation[1], v[2] + self.translation[2])

    def get_vel(self, idx: int) -> Vec3:
        if self.static:
            return (0.0, 0.0, 0.0)
        return (self.velocity[0], self.velocity[1], self.velocity[2])

    def get_inv_mass(self, idx: int) -> float:
        return 0.0 if self.static else (1.0 / self.mass)

    def shift_pos(self, idx: int, dx: float, dy: float, dz: float) -> None:
        if self.static:
            return
        self.translation[0] += dx
        self.translation[1] += dy
        self.translation[2] += dz

    def add_vel(self, idx: int, dvx: float, dvy: float, dvz: float, h: float) -> None:
        if self.static:
            return
        self.velocity[0] += dvx
        self.velocity[1] += dvy
        self.velocity[2] += dvz

    def sdf_eval(self, point: Vec3) -> float | None:
        if self._sdf_fn is None:
            return None
        return float(
            self._sdf_fn(
                point[0] - self.translation[0],
                point[1] - self.translation[1],
                point[2] - self.translation[2],
            )
        )

    def advance_internal(self, dt: float, *, substeps: int = 4, iterations: int = 3) -> None:
        if self.static or dt <= 0.0:
            return
        gx, gy, gz = self.gravity
        self.velocity[0] += gx * dt
        self.velocity[1] += gy * dt
        self.velocity[2] += gz * dt
        self.translation[0] += self.velocity[0] * dt
        self.translation[1] += self.velocity[1] * dt
        self.translation[2] += self.velocity[2] * dt
        if self.floor_y is not None:
            box = self.live_aabb()
            if box is not None and box[0][1] < self.floor_y:
                self.translation[1] += self.floor_y - box[0][1]
                if self.velocity[1] < 0.0:
                    self.velocity[1] = -self.restitution * self.velocity[1]


class DiscreteLatticeEntity(WorldEntity):
    """1D or 3D microscopic mass-spring lattice evolving via Velocity-Verlet."""

    def __init__(
        self,
        name: str,
        *,
        nx: int = 16,
        ny: int = 1,
        nz: int = 1,
        spacing: float = 0.2,
        origin: Vec3 = (0.0, 1.0, 0.0),
        axis: Vec3 = (1.0, 0.0, 0.0),
        polarization: Vec3 = (0.0, 1.0, 0.0),
        site_mass: float = 0.05,
        spring_k: float = 120.0,
        damping: float = 0.05,
        initial_mode: int = 2,
        initial_amplitude: float = 0.04,
        periodic: bool = False,
        pin_ends: bool = True,
        contact_radius: float = 0.03,
    ) -> None:
        super().__init__(
            name,
            kind="lattice",
            static=False,
            contact_radius=contact_radius,
            restitution=0.1,
            friction=0.3,
            closed_surface=False,
        )
        self.nx = max(3, int(nx))
        self.ny = max(1, int(ny))
        self.nz = max(1, int(nz))
        self.spacing = max(1e-6, float(spacing))
        self.origin: Vec3 = (float(origin[0]), float(origin[1]), float(origin[2]))
        self.axis: Vec3 = _unit3(axis, (1.0, 0.0, 0.0))
        self.polarization: Vec3 = _unit3(polarization, (0.0, 1.0, 0.0))
        self.site_mass = max(1e-6, float(site_mass))
        self.spring_k = max(1e-6, float(spring_k))
        self.damping = max(0.0, float(damping))
        self.periodic = bool(periodic)
        self.c_wave = self.spacing * math.sqrt(self.spring_k / self.site_mass)

        self.rest_pos: list[Vec3] = []
        self.pos: list[list[float]] = []
        self.vel: list[list[float]] = []
        self.inv_m: list[float] = []
        self.links: list[tuple[int, int]] = []
        self.u_scalar: list[float] = []
        self.v_scalar: list[float] = []

        def vid(i: int, j: int, k: int) -> int:
            return (k * self.ny + j) * self.nx + i

        px, py, pz = self.polarization
        ax, ay, az = self.axis
        length_x = (self.nx - 1) * self.spacing
        k_mode = math.pi * max(1, int(initial_mode)) / max(self.spacing, length_x)
        # Theoretical Brillouin dispersion error for the fundamental excited mode.
        w_cont = self.c_wave * k_mode
        w_lat = 2.0 * math.sqrt(self.spring_k / self.site_mass) * abs(math.sin(0.5 * k_mode * self.spacing))
        self.brillouin_dispersion_error = abs(w_cont - w_lat) / max(1e-12, w_cont)

        is_1d = self.ny == 1 and self.nz == 1
        for k in range(self.nz):
            for j in range(self.ny):
                for i in range(self.nx):
                    if is_1d:
                        rx = self.origin[0] + i * self.spacing * ax
                        ry = self.origin[1] + i * self.spacing * ay
                        rz = self.origin[2] + i * self.spacing * az
                    else:
                        rx = self.origin[0] + i * self.spacing
                        ry = self.origin[1] + j * self.spacing
                        rz = self.origin[2] + k * self.spacing
                    self.rest_pos.append((rx, ry, rz))
                    u0 = initial_amplitude * math.sin(k_mode * i * self.spacing)
                    pinned = pin_ends and not periodic and (
                        (i == 0 or i == self.nx - 1)
                        and (is_1d or j == 0 or j == self.ny - 1 or k == 0 or k == self.nz - 1)
                    )
                    if pinned:
                        u0 = 0.0
                    self.pos.append([rx + u0 * px, ry + u0 * py, rz + u0 * pz])
                    self.vel.append([0.0, 0.0, 0.0])
                    self.inv_m.append(0.0 if pinned else (1.0 / self.site_mass))
                    self.u_scalar.append(u0)
                    self.v_scalar.append(0.0)

        for k in range(self.nz):
            for j in range(self.ny):
                for i in range(self.nx):
                    a = vid(i, j, k)
                    if i + 1 < self.nx:
                        self.links.append((a, vid(i + 1, j, k)))
                    elif periodic:
                        self.links.append((a, vid(0, j, k)))
                    if j + 1 < self.ny:
                        self.links.append((a, vid(i, j + 1, k)))
                    elif periodic and self.ny > 1:
                        self.links.append((a, vid(i, 0, k)))
                    if k + 1 < self.nz:
                        self.links.append((a, vid(i, j, k + 1)))
                    elif periodic and self.nz > 1:
                        self.links.append((a, vid(i, j, 0)))

    def vertex_count(self) -> int:
        return len(self.pos)

    def live_positions(self) -> list[Vec3]:
        return [(p[0], p[1], p[2]) for p in self.pos]

    def get_pos(self, idx: int) -> Vec3:
        p = self.pos[idx]
        return (p[0], p[1], p[2])

    def get_vel(self, idx: int) -> Vec3:
        v = self.vel[idx]
        return (v[0], v[1], v[2])

    def get_inv_mass(self, idx: int) -> float:
        return self.inv_m[idx]

    def shift_pos(self, idx: int, dx: float, dy: float, dz: float) -> None:
        if self.inv_m[idx] == 0.0:
            return
        self.pos[idx][0] += dx
        self.pos[idx][1] += dy
        self.pos[idx][2] += dz

    def add_vel(self, idx: int, dvx: float, dvy: float, dvz: float, h: float) -> None:
        if self.inv_m[idx] == 0.0:
            return
        self.vel[idx][0] += dvx
        self.vel[idx][1] += dvy
        self.vel[idx][2] += dvz

    def _compute_accels(self) -> list[list[float]]:
        n = len(self.pos)
        acc = [[0.0, 0.0, 0.0] for _ in range(n)]
        ks = self.spring_k
        damp = self.damping
        for a, b in self.links:
            ua0 = self.pos[a][0] - self.rest_pos[a][0]
            ua1 = self.pos[a][1] - self.rest_pos[a][1]
            ua2 = self.pos[a][2] - self.rest_pos[a][2]
            ub0 = self.pos[b][0] - self.rest_pos[b][0]
            ub1 = self.pos[b][1] - self.rest_pos[b][1]
            ub2 = self.pos[b][2] - self.rest_pos[b][2]
            fx = ks * (ub0 - ua0)
            fy = ks * (ub1 - ua1)
            fz = ks * (ub2 - ua2)
            wa, wb = self.inv_m[a], self.inv_m[b]
            if wa > 0.0:
                acc[a][0] += wa * fx
                acc[a][1] += wa * fy
                acc[a][2] += wa * fz
            if wb > 0.0:
                acc[b][0] -= wb * fx
                acc[b][1] -= wb * fy
                acc[b][2] -= wb * fz
        if damp > 0.0:
            for i in range(n):
                if self.inv_m[i] > 0.0:
                    acc[i][0] -= damp * self.vel[i][0]
                    acc[i][1] -= damp * self.vel[i][1]
                    acc[i][2] -= damp * self.vel[i][2]
        return acc

    def advance_internal(self, dt: float, *, substeps: int = 4, iterations: int = 3) -> None:
        if dt <= 0.0:
            return
        n_sub = max(1, int(substeps))
        omega_max = 2.0 * math.sqrt(self.spring_k / self.site_mass)
        if omega_max * (dt / n_sub) > 0.5:
            n_sub = max(n_sub, int(math.ceil(omega_max * dt / 0.4)))
        h = dt / n_sub
        px, py, pz = self.polarization
        for _ in range(n_sub):
            a0 = self._compute_accels()
            for i in range(len(self.pos)):
                if self.inv_m[i] == 0.0:
                    continue
                self.vel[i][0] += 0.5 * h * a0[i][0]
                self.vel[i][1] += 0.5 * h * a0[i][1]
                self.vel[i][2] += 0.5 * h * a0[i][2]
                self.pos[i][0] += h * self.vel[i][0]
                self.pos[i][1] += h * self.vel[i][1]
                self.pos[i][2] += h * self.vel[i][2]
            a1 = self._compute_accels()
            for i in range(len(self.pos)):
                if self.inv_m[i] == 0.0:
                    continue
                self.vel[i][0] += 0.5 * h * a1[i][0]
                self.vel[i][1] += 0.5 * h * a1[i][1]
                self.vel[i][2] += 0.5 * h * a1[i][2]
        for i in range(len(self.pos)):
            dx = self.pos[i][0] - self.rest_pos[i][0]
            dy = self.pos[i][1] - self.rest_pos[i][1]
            dz = self.pos[i][2] - self.rest_pos[i][2]
            self.u_scalar[i] = dx * px + dy * py + dz * pz
            self.v_scalar[i] = self.vel[i][0] * px + self.vel[i][1] * py + self.vel[i][2] * pz

    def energy(self) -> float:
        ke = 0.0
        for i in range(len(self.pos)):
            if self.inv_m[i] > 0.0:
                vx, vy, vz = self.vel[i]
                ke += 0.5 * self.site_mass * (vx * vx + vy * vy + vz * vz)
        pe = 0.0
        for a, b in self.links:
            du0 = (self.pos[b][0] - self.rest_pos[b][0]) - (self.pos[a][0] - self.rest_pos[a][0])
            du1 = (self.pos[b][1] - self.rest_pos[b][1]) - (self.pos[a][1] - self.rest_pos[a][1])
            du2 = (self.pos[b][2] - self.rest_pos[b][2]) - (self.pos[a][2] - self.rest_pos[a][2])
            pe += 0.5 * self.spring_k * (du0 * du0 + du1 * du1 + du2 * du2)
        return ke + pe


class ContinuumAcousticEntity(WorldEntity):
    """Wraps `AcousticWave2D` or `AcousticWave3D` in the shared 3D world space."""

    def __init__(
        self,
        name: str,
        solver: AcousticWave2D | AcousticWave3D,
        *,
        origin: Vec3 = (0.0, 0.0, 0.0),
        plane: str = "xy",
        mic_pos: Vec3 | None = None,
        mic_name: str = "mic",
        cfl_safety: float = 0.45,
    ) -> None:
        super().__init__(
            name,
            kind="acoustic",
            static=True,
            contact_radius=0.0,
            restitution=0.0,
            friction=0.0,
            closed_surface=False,
        )
        self.solver = solver
        self.origin: Vec3 = (float(origin[0]), float(origin[1]), float(origin[2]))
        self.plane = str(plane).lower()
        self.is_3d = isinstance(solver, AcousticWave3D)
        self.cfl_safety = _clamp(float(cfl_safety), 0.1, 0.9)
        self.peak_pressure_Pa: float = 0.0
        self.primary_mic: str | None = None
        if mic_pos is not None:
            self.add_probe(mic_name, mic_pos)
            self.primary_mic = mic_name

    def _world_to_2d(self, point: Vec3) -> tuple[float, float]:
        rx = point[0] - self.origin[0]
        ry = point[1] - self.origin[1]
        rz = point[2] - self.origin[2]
        if self.plane == "xz":
            return rx, rz
        if self.plane == "yz":
            return ry, rz
        return rx, ry

    def _2d_to_world(self, gx: float, gy: float) -> Vec3:
        if self.plane == "xz":
            return (self.origin[0] + gx, self.origin[1], self.origin[2] + gy)
        if self.plane == "yz":
            return (self.origin[0], self.origin[1] + gx, self.origin[2] + gy)
        return (self.origin[0] + gx, self.origin[1] + gy, self.origin[2])

    def _world_to_3d(self, point: Vec3) -> Vec3:
        return (
            point[0] - self.origin[0],
            point[1] - self.origin[1],
            point[2] - self.origin[2],
        )

    def live_aabb(self) -> AABB:
        ox, oy, oz = self.origin
        if self.is_3d:
            s = self.solver
            assert isinstance(s, AcousticWave3D)
            return ((ox, oy, oz), (ox + s.lx, oy + s.ly, oz + s.lz))
        s2 = self.solver
        assert isinstance(s2, AcousticWave2D)
        if self.plane == "xz":
            return ((ox, oy - 1.0, oz), (ox + s2.lx, oy + 1.0, oz + s2.ly))
        if self.plane == "yz":
            return ((ox - 1.0, oy, oz), (ox + 1.0, oy + s2.lx, oz + s2.ly))
        return ((ox, oy, oz - 1.0), (ox + s2.lx, oy + s2.ly, oz + 1.0))

    def sound_speed_ref(self) -> float:
        if self.is_3d:
            assert isinstance(self.solver, AcousticWave3D)
            return self.solver.c0
        assert isinstance(self.solver, AcousticWave2D)
        return self.solver.c_max

    def density_ref(self) -> float:
        if self.is_3d:
            assert isinstance(self.solver, AcousticWave3D)
            return self.solver.rho0
        assert isinstance(self.solver, AcousticWave2D)
        return float(self.solver.rho[0])

    def add_probe(self, name: str, world_pos: Vec3) -> None:
        if self.is_3d:
            assert isinstance(self.solver, AcousticWave3D)
            lx, ly, lz = self._world_to_3d(world_pos)
            self.solver.add_probe(name, lx, ly, lz)
        else:
            assert isinstance(self.solver, AcousticWave2D)
            gx, gy = self._world_to_2d(world_pos)
            self.solver.add_probe(name, gx, gy)
        if self.primary_mic is None:
            self.primary_mic = name

    def probe_history(self, name: str | None = None) -> tuple[list[float], list[float]]:
        key = name or self.primary_mic
        if key is None:
            return ([], [])
        return self.solver.probe_history(key)

    def sample_pressure_world(self, point: Vec3) -> float:
        if self.is_3d:
            assert isinstance(self.solver, AcousticWave3D)
            lx, ly, lz = self._world_to_3d(point)
            i = max(0, min(self.solver.nx - 1, int(round(lx / self.solver.dx))))
            j = max(0, min(self.solver.ny - 1, int(round(ly / self.solver.dy))))
            k = max(0, min(self.solver.nz - 1, int(round(lz / self.solver.dz))))
            return float(self.solver.p[self.solver._idx(i, j, k)])
        assert isinstance(self.solver, AcousticWave2D)
        gx, gy = self._world_to_2d(point)
        return float(self.solver.sample_pressure(gx, gy))

    def sample_velocity_world(self, point: Vec3) -> Vec3:
        if self.is_3d:
            assert isinstance(self.solver, AcousticWave3D)
            lx, ly, lz = self._world_to_3d(point)
            i = max(0, min(self.solver.nx - 1, int(round(lx / self.solver.dx))))
            j = max(0, min(self.solver.ny - 1, int(round(ly / self.solver.dy))))
            k = max(0, min(self.solver.nz - 1, int(round(lz / self.solver.dz))))
            idx = self.solver._idx(i, j, k)
            return (float(self.solver.vx[idx]), float(self.solver.vy[idx]), float(self.solver.vz[idx]))
        assert isinstance(self.solver, AcousticWave2D)
        gx, gy = self._world_to_2d(point)
        ix = max(0, min(self.solver.nx - 1, int(round(gx / self.solver.dx))))
        iy = max(0, min(self.solver.ny - 1, int(round(gy / self.solver.dy))))
        idx = iy * self.solver.nx + ix
        vx = float(self.solver.vx[idx])
        vy = float(self.solver.vy[idx])
        if self.plane == "xz":
            return (vx, 0.0, vy)
        if self.plane == "yz":
            return (0.0, vx, vy)
        return (vx, vy, 0.0)

    def sample_pressure_gradient_world(self, point: Vec3) -> Vec3:
        if self.is_3d:
            assert isinstance(self.solver, AcousticWave3D)
            s = self.solver
            lx, ly, lz = self._world_to_3d(point)
            i = max(1, min(s.nx - 2, int(round(lx / s.dx))))
            j = max(1, min(s.ny - 2, int(round(ly / s.dy))))
            k = max(1, min(s.nz - 2, int(round(lz / s.dz))))
            gx = (s.p[s._idx(i + 1, j, k)] - s.p[s._idx(i - 1, j, k)]) / (2.0 * s.dx)
            gy = (s.p[s._idx(i, j + 1, k)] - s.p[s._idx(i, j - 1, k)]) / (2.0 * s.dy)
            gz = (s.p[s._idx(i, j, k + 1)] - s.p[s._idx(i, j, k - 1)]) / (2.0 * s.dz)
            return (float(gx), float(gy), float(gz))
        assert isinstance(self.solver, AcousticWave2D)
        s2 = self.solver
        px, py = self._world_to_2d(point)
        ix = max(1, min(s2.nx - 2, int(round(px / s2.dx))))
        iy = max(1, min(s2.ny - 2, int(round(py / s2.dy))))
        dp1 = (s2.p[iy * s2.nx + (ix + 1)] - s2.p[iy * s2.nx + (ix - 1)]) / (2.0 * s2.dx)
        dp2 = (s2.p[(iy + 1) * s2.nx + ix] - s2.p[(iy - 1) * s2.nx + ix]) / (2.0 * s2.dy)
        if self.plane == "xz":
            return (float(dp1), 0.0, float(dp2))
        if self.plane == "yz":
            return (0.0, float(dp1), float(dp2))
        return (float(dp1), float(dp2), 0.0)

    def inject_gaussian(self, world_pos: Vec3, delta_p: float, sigma: float) -> None:
        """Deposit a smooth discrete-Peskin Gaussian pressure pulse centered at `world_pos`."""
        if abs(delta_p) <= 1e-18:
            return
        sig = max(1e-4, float(sigma))
        inv2 = 1.0 / (2.0 * sig * sig)
        reach = 3.0 * sig
        if self.is_3d:
            assert isinstance(self.solver, AcousticWave3D)
            s = self.solver
            lx, ly, lz = self._world_to_3d(world_pos)
            i0 = max(0, int(math.floor((lx - reach) / s.dx)))
            i1 = min(s.nx - 1, int(math.ceil((lx + reach) / s.dx)))
            j0 = max(0, int(math.floor((ly - reach) / s.dy)))
            j1 = min(s.ny - 1, int(math.ceil((ly + reach) / s.dy)))
            k0 = max(0, int(math.floor((lz - reach) / s.dz)))
            k1 = min(s.nz - 1, int(math.ceil((lz + reach) / s.dz)))
            weights: list[tuple[int, float]] = []
            wsum = 0.0
            for k in range(k0, k1 + 1):
                dz = k * s.dz - lz
                for j in range(j0, j1 + 1):
                    dy = j * s.dy - ly
                    for i in range(i0, i1 + 1):
                        dx = i * s.dx - lx
                        idx = s._idx(i, j, k)
                        if s.solid_mask[idx]:
                            continue
                        w = math.exp(-(dx * dx + dy * dy + dz * dz) * inv2)
                        if w > 1e-6:
                            weights.append((idx, w))
                            wsum += w
            if wsum > 0.0:
                scale = delta_p / wsum
                for idx, w in weights:
                    s.p[idx] += w * scale
            return
        assert isinstance(self.solver, AcousticWave2D)
        s2 = self.solver
        gx, gy = self._world_to_2d(world_pos)
        i0 = max(0, int(math.floor((gx - reach) / s2.dx)))
        i1 = min(s2.nx - 1, int(math.ceil((gx + reach) / s2.dx)))
        j0 = max(0, int(math.floor((gy - reach) / s2.dy)))
        j1 = min(s2.ny - 1, int(math.ceil((gy + reach) / s2.dy)))
        weights2: list[tuple[int, float]] = []
        wsum2 = 0.0
        for j in range(j0, j1 + 1):
            dy = j * s2.dy - gy
            row = j * s2.nx
            for i in range(i0, i1 + 1):
                dx = i * s2.dx - gx
                idx = row + i
                if s2.solid_mask[idx]:
                    continue
                w = math.exp(-(dx * dx + dy * dy) * inv2)
                if w > 1e-6:
                    weights2.append((idx, w))
                    wsum2 += w
        if wsum2 > 0.0:
            scale = delta_p / wsum2
            for idx, w in weights2:
                s2.p[idx] += w * scale

    def advance_acoustic(self, dt: float) -> None:
        """Advance the continuum FDTD wave solver with automatic CFL-safe substepping."""
        if dt <= 0.0:
            return
        if self.is_3d:
            assert isinstance(self.solver, AcousticWave3D)
            s = self.solver
            inv_h = math.sqrt(1.0 / (s.dx * s.dx) + 1.0 / (s.dy * s.dy) + 1.0 / (s.dz * s.dz))
            dt_max = self.cfl_safety / max(1e-9, s.c0 * inv_h)
            n_sub = max(1, int(math.ceil(dt / dt_max)))
            s.step(dt / n_sub, steps=n_sub)
        else:
            assert isinstance(self.solver, AcousticWave2D)
            s2 = self.solver
            inv_h = math.hypot(1.0 / s2.dx, 1.0 / s2.dy)
            dt_max = self.cfl_safety / max(1e-9, s2.c_max * inv_h)
            n_sub = max(1, int(math.ceil(dt / dt_max)))
            s2.step(dt / n_sub, steps=n_sub)

        cur_peak = max((abs(v) for v in self.solver.p), default=0.0)
        if cur_peak > self.peak_pressure_Pa:
            self.peak_pressure_Pa = cur_peak


class WorldSpatialIndex:
    """Global BVH (`AABBTree`) indexing all registered entities' live triangles and AABBs."""

    def __init__(self, leaf_size: int = 4) -> None:
        self._leaf_size = max(1, int(leaf_size))
        self.bvh: AABBTree | None = None
        self.tri_entity: list[str] = []
        self.tri_local_idx: list[int] = []
        self.tri_verts: list[Tri] = []
        self.entity_aabbs: dict[str, AABB] = {}

    @property
    def triangle_count(self) -> int:
        return len(self.tri_entity)

    def rebuild(self, entities: Sequence[WorldEntity]) -> None:
        all_tris: list[tuple[Vec3, Vec3, Vec3]] = []
        tri_entity: list[str] = []
        tri_local: list[int] = []
        tri_verts: list[Tri] = []
        entity_aabbs: dict[str, AABB] = {}

        for ent in entities:
            box = ent.live_aabb()
            if box is not None:
                entity_aabbs[ent.name] = box
            if ent.kind == "acoustic":
                continue
            pts = ent.live_positions()
            tris = ent.live_triangles()
            if not pts or not tris:
                continue
            for local_idx, (a, b, c) in enumerate(tris):
                all_tris.append((pts[a], pts[b], pts[c]))
                tri_entity.append(ent.name)
                tri_local.append(local_idx)
                tri_verts.append((a, b, c))

        self.tri_entity = tri_entity
        self.tri_local_idx = tri_local
        self.tri_verts = tri_verts
        self.entity_aabbs = entity_aabbs
        self.bvh = AABBTree(all_tris, leaf_size=self._leaf_size) if all_tris else None

    def entity_aabb(self, name: str) -> AABB | None:
        return self.entity_aabbs.get(name)

    def query_sphere(self, center: Vec3, radius: float) -> list[tuple[str, int, Tri]]:
        if self.bvh is None:
            return []
        hits = self.bvh.query_sphere(center, radius)
        return [(self.tri_entity[i], self.tri_local_idx[i], self.tri_verts[i]) for i in hits]

    def query_aabb(self, bmin: Vec3, bmax: Vec3) -> list[tuple[str, int, Tri]]:
        if self.bvh is None:
            return []
        hits = self.bvh.query_aabb(bmin, bmax)
        return [(self.tri_entity[i], self.tri_local_idx[i], self.tri_verts[i]) for i in hits]

    def overlapping_entity_pairs(self, padding: float = 0.0) -> list[tuple[str, str]]:
        names = sorted(self.entity_aabbs.keys())
        pairs: list[tuple[str, str]] = []
        for i in range(len(names)):
            na = names[i]
            ba = self.entity_aabbs[na]
            for j in range(i + 1, len(names)):
                nb = names[j]
                if _aabb_overlap(ba, self.entity_aabbs[nb], padding):
                    pairs.append((na, nb))
        return pairs


class DiscreteContinuumCoupler:
    """Two-way Peskin/Gaussian spatial coupler between discrete entities and acoustic fields."""

    def __init__(
        self,
        *,
        kernel_sigma: float = 0.35,
        impulse_to_pressure: float = 320.0,
        velocity_to_pressure: float = 120.0,
        pressure_to_force: float = 1.5e-4,
    ) -> None:
        self.kernel_sigma = max(1e-4, float(kernel_sigma))
        self.impulse_to_pressure = float(impulse_to_pressure)
        self.velocity_to_pressure = float(velocity_to_pressure)
        self.pressure_to_force = float(pressure_to_force)
        self.last_l2_discrepancy: float = 0.0
        self.l2_history: list[tuple[float, float]] = []

    def couple(
        self,
        entities: Sequence[WorldEntity],
        step_events: Sequence[ContactEvent],
        dt: float,
        world_time: float,
    ) -> float:
        acoustics = [e for e in entities if isinstance(e, ContinuumAcousticEntity)]
        if not acoustics:
            return 0.0
        lattices = [e for e in entities if isinstance(e, DiscreteLatticeEntity)]
        tets = [e for e in entities if isinstance(e, TetEntity)]
        cloths = [e for e in entities if isinstance(e, ClothEntity)]

        # 1. Forward coupling: dynamically discovered contact impulses -> continuum pressure
        for ac in acoustics:
            for ev in step_events:
                if ev.impulse_Ns > 0.0:
                    ac.inject_gaussian(
                        ev.point,
                        self.impulse_to_pressure * ev.impulse_Ns,
                        self.kernel_sigma,
                    )
            # Discrete lattice velocity -> continuum pressure flux
            for lat in lattices:
                px, py, pz = lat.polarization
                stride = max(1, len(lat.pos) // 24)
                for i in range(0, len(lat.pos), stride):
                    v = lat.vel[i]
                    vn = v[0] * px + v[1] * py + v[2] * pz
                    if abs(vn) > 1e-9:
                        ac.inject_gaussian(
                            (lat.pos[i][0], lat.pos[i][1], lat.pos[i][2]),
                            self.velocity_to_pressure * vn * dt,
                            self.kernel_sigma,
                        )
            # Deformable tet surface velocity -> continuum radiation
            for tet in tets:
                sids = tet.surface_vertex_ids()
                stride = max(1, len(sids) // 16)
                for idx in sids[::stride]:
                    v = tet.mesh.vel[idx]
                    speed_y = v[1]
                    if abs(speed_y) > 1e-4:
                        p = tet.mesh.pos[idx]
                        ac.inject_gaussian(
                            (p[0], p[1], p[2]),
                            self.velocity_to_pressure * (-speed_y) * dt * 0.25,
                            self.kernel_sigma,
                        )

            # 2. Advance continuum FDTD field with automatic CFL substepping
            ac.advance_acoustic(dt)

            # 3. Backward coupling: continuum pressure gradient -> discrete vertices
            for lat in lattices:
                for i in range(len(lat.pos)):
                    if lat.inv_m[i] == 0.0:
                        continue
                    gp = ac.sample_pressure_gradient_world(
                        (lat.pos[i][0], lat.pos[i][1], lat.pos[i][2])
                    )
                    scale = -self.pressure_to_force * dt * lat.inv_m[i]
                    lat.add_vel(i, gp[0] * scale, gp[1] * scale, gp[2] * scale, dt)
            for tet in tets:
                for idx in tet.surface_vertex_ids():
                    w = tet.mesh.inv_m[idx]
                    if w == 0.0:
                        continue
                    p = tet.mesh.pos[idx]
                    gp = ac.sample_pressure_gradient_world((p[0], p[1], p[2]))
                    scale = -self.pressure_to_force * dt * w
                    tet.add_vel(idx, gp[0] * scale, gp[1] * scale, gp[2] * scale, dt)
            for cl in cloths:
                stride = max(1, len(cl.mesh.pos) // 64)
                for idx in range(0, len(cl.mesh.pos), stride):
                    w = cl.mesh.inv_m[idx]
                    if w == 0.0:
                        continue
                    p = cl.mesh.pos[idx]
                    gp = ac.sample_pressure_gradient_world((p[0], p[1], p[2]))
                    scale = -self.pressure_to_force * dt * w * 0.2
                    cl.add_vel(idx, gp[0] * scale, gp[1] * scale, gp[2] * scale, dt)

        # 4. Measure live discrete-vs-continuum L2 discrepancy across shared sites
        sq_sum = 0.0
        count = 0
        ac0 = acoustics[0]
        impedance = max(1e-6, ac0.density_ref() * ac0.sound_speed_ref())
        for lat in lattices:
            px, py, pz = lat.polarization
            for i in range(len(lat.pos)):
                p_val = ac0.sample_pressure_world((lat.pos[i][0], lat.pos[i][1], lat.pos[i][2]))
                v_cont = p_val / impedance
                v = lat.vel[i]
                v_disc = v[0] * px + v[1] * py + v[2] * pz
                diff = v_disc - v_cont
                sq_sum += diff * diff
                count += 1
        if count == 0:
            for tet in tets:
                for idx in tet.surface_vertex_ids():
                    pos = tet.mesh.pos[idx]
                    v_ac = ac0.sample_velocity_world((pos[0], pos[1], pos[2]))
                    v_t = tet.mesh.vel[idx]
                    dx = v_t[0] - v_ac[0]
                    dy = v_t[1] - v_ac[1]
                    dz = v_t[2] - v_ac[2]
                    sq_sum += dx * dx + dy * dy + dz * dz
                    count += 1
        l2 = math.sqrt(sq_sum / count) if count > 0 else 0.0
        if not math.isfinite(l2):
            l2 = 0.0
        self.last_l2_discrepancy = l2
        self.l2_history.append((world_time, l2))
        return l2


class UnifiedWorld:
    """Shared 3D multi-physics world with blind global BVH contact discovery."""

    def __init__(
        self,
        *,
        coupler: DiscreteContinuumCoupler | None = None,
        record_all_events: bool = True,
    ) -> None:
        self.entities: dict[str, WorldEntity] = {}
        self.spatial_index = WorldSpatialIndex()
        self.coupler = coupler if coupler is not None else DiscreteContinuumCoupler()
        self.record_all_events = bool(record_all_events)
        self.t: float = 0.0
        self.steps: int = 0
        self.contact_events: list[ContactEvent] = []
        self.last_step_events: list[ContactEvent] = []
        self.discovered_contacts_by_target: dict[str, int] = {}
        self.first_contact_target: str | None = None
        self.first_contact_time_s: float | None = None
        self.first_contact_point: Vec3 | None = None
        self.peak_tet_deflection_m: float = 0.0
        self.peak_acoustic_pressure_Pa: float = 0.0
        self.discrete_continuum_l2: float = 0.0
        self.total_contact_impulse_Ns: float = 0.0

    def add_entity(self, entity: WorldEntity) -> WorldEntity:
        self.entities[entity.name] = entity
        return entity

    def get_entity(self, name: str) -> WorldEntity:
        return self.entities[name]

    def _record_contact(
        self,
        step_events: list[ContactEvent],
        src_name: str,
        dst_name: str,
        point: Vec3,
        normal: Vec3,
        impulse: float,
        pen: float,
    ) -> None:
        ev = ContactEvent(
            t=self.t,
            src_entity=src_name,
            dst_entity=dst_name,
            point=point,
            normal=normal,
            impulse_Ns=impulse,
            penetration_m=pen,
        )
        step_events.append(ev)
        if self.record_all_events:
            self.contact_events.append(ev)
        self.discovered_contacts_by_target[dst_name] = (
            self.discovered_contacts_by_target.get(dst_name, 0) + 1
        )
        self.total_contact_impulse_Ns += impulse
        if self.first_contact_target is None:
            self.first_contact_target = dst_name
            self.first_contact_time_s = self.t
            self.first_contact_point = point

    def _resolve_vertex_triangle(
        self,
        src: WorldEntity,
        vi: int,
        dst: WorldEntity,
        tri: Tri,
        dst_pts: Sequence[Vec3],
        h: float,
        step_events: list[ContactEvent],
        *,
        record_as: tuple[str, str],
        push_sign: float = 1.0,
    ) -> None:
        a, b, c = tri
        pa, pb, pc = dst_pts[a], dst_pts[b], dst_pts[c]
        p = src.get_pos(vi)
        cp, u, vb, wb = _closest_point_triangle_bary(p, pa, pb, pc)
        dx = p[0] - cp[0]
        dy = p[1] - cp[1]
        dz = p[2] - cp[2]
        dist = math.sqrt(dx * dx + dy * dy + dz * dz)
        r_eff = src.contact_radius + dst.contact_radius
        if dist >= r_eff:
            return
        fn = _cross3(_sub3(pb, pa), _sub3(pc, pa))
        fn_unit = _unit3(fn, (0.0, 1.0, 0.0))
        if dist > 1e-12:
            nx, ny, nz = dx / dist, dy / dist, dz / dist
            if dst.closed_surface and (nx * fn_unit[0] + ny * fn_unit[1] + nz * fn_unit[2]) < 0.0:
                nx, ny, nz = fn_unit
        else:
            nx, ny, nz = fn_unit
        pen = r_eff - dist
        wp = src.get_inv_mass(vi)
        wa = dst.get_inv_mass(a)
        wb_m = dst.get_inv_mass(b)
        wc = dst.get_inv_mass(c)
        denom = wp + wa * u * u + wb_m * vb * vb + wc * wb * wb
        if denom <= 1e-18:
            return

        # Position projection weighted by inverse mass and barycentric coordinates
        s_corr = pen / denom
        if wp > 0.0:
            src.shift_pos(vi, wp * s_corr * nx, wp * s_corr * ny, wp * s_corr * nz)
        if wa > 0.0:
            dst.shift_pos(a, -wa * u * s_corr * nx, -wa * u * s_corr * ny, -wa * u * s_corr * nz)
        if wb_m > 0.0:
            dst.shift_pos(b, -wb_m * vb * s_corr * nx, -wb_m * vb * s_corr * ny, -wb_m * vb * s_corr * nz)
        if wc > 0.0:
            dst.shift_pos(c, -wc * wb * s_corr * nx, -wc * wb * s_corr * ny, -wc * wb * s_corr * nz)

        # Two-way normal restitution + Coulomb friction impulse exchange
        vs = src.get_vel(vi)
        va, vbt, vc = dst.get_vel(a), dst.get_vel(b), dst.get_vel(c)
        vrx = vs[0] - (u * va[0] + vb * vbt[0] + wb * vc[0])
        vry = vs[1] - (u * va[1] + vb * vbt[1] + wb * vc[1])
        vrz = vs[2] - (u * va[2] + vb * vbt[2] + wb * vc[2])
        vn = vrx * nx + vry * ny + vrz * nz
        jn = 0.0
        if vn < 0.0:
            e = min(src.restitution, dst.restitution)
            mu = 0.5 * (src.friction + dst.friction)
            jn = (-(1.0 + e) * vn) / denom
            dvx, dvy, dvz = jn * nx, jn * ny, jn * nz
            vtx = vrx - vn * nx
            vty = vry - vn * ny
            vtz = vrz - vn * nz
            vt_len = math.sqrt(vtx * vtx + vty * vty + vtz * vtz)
            if vt_len > 1e-12 and mu > 0.0:
                jt_max = mu * jn
                jt_req = vt_len / denom
                jt = jt_max if jt_max < jt_req else jt_req
                inv_vt = 1.0 / vt_len
                dvx -= jt * vtx * inv_vt
                dvy -= jt * vty * inv_vt
                dvz -= jt * vtz * inv_vt
            if wp > 0.0:
                src.add_vel(vi, wp * dvx, wp * dvy, wp * dvz, h)
            if wa > 0.0:
                dst.add_vel(a, -wa * u * dvx, -wa * u * dvy, -wa * u * dvz, h)
            if wb_m > 0.0:
                dst.add_vel(b, -wb_m * vb * dvx, -wb_m * vb * dvy, -wb_m * vb * dvz, h)
            if wc > 0.0:
                dst.add_vel(c, -wc * wb * dvx, -wc * wb * dvy, -wc * wb * dvz, h)

        ev_n = (nx * push_sign, ny * push_sign, nz * push_sign)
        self._record_contact(step_events, record_as[0], record_as[1], cp, ev_n, jn, pen)

    def _resolve_vertex_sdf(
        self,
        src: WorldEntity,
        vi: int,
        dst: WorldEntity,
        h: float,
        step_events: list[ContactEvent],
    ) -> None:
        p = src.get_pos(vi)
        d = dst.sdf_eval(p)
        if d is None:
            return
        r_eff = src.contact_radius + dst.contact_radius
        if d >= r_eff:
            return
        n = dst.sdf_gradient(p)
        if n is None:
            return
        nx, ny, nz = n
        pen = r_eff - d
        wp = src.get_inv_mass(vi)
        wd = dst.get_inv_mass(0)
        denom = wp + wd
        if denom <= 1e-18:
            return
        s_corr = pen / denom
        if wp > 0.0:
            src.shift_pos(vi, wp * s_corr * nx, wp * s_corr * ny, wp * s_corr * nz)
        if wd > 0.0:
            dst.shift_pos(0, -wd * s_corr * nx, -wd * s_corr * ny, -wd * s_corr * nz)
        vs = src.get_vel(vi)
        vd = dst.get_vel(0)
        vrx, vry, vrz = vs[0] - vd[0], vs[1] - vd[1], vs[2] - vd[2]
        vn = vrx * nx + vry * ny + vrz * nz
        jn = 0.0
        if vn < 0.0:
            e = min(src.restitution, dst.restitution)
            mu = 0.5 * (src.friction + dst.friction)
            jn = (-(1.0 + e) * vn) / denom
            dvx, dvy, dvz = jn * nx, jn * ny, jn * nz
            vtx = vrx - vn * nx
            vty = vry - vn * ny
            vtz = vrz - vn * nz
            vt_len = math.sqrt(vtx * vtx + vty * vty + vtz * vtz)
            if vt_len > 1e-12 and mu > 0.0:
                jt_max = mu * jn
                jt_req = vt_len / denom
                jt = jt_max if jt_max < jt_req else jt_req
                inv_vt = 1.0 / vt_len
                dvx -= jt * vtx * inv_vt
                dvy -= jt * vty * inv_vt
                dvz -= jt * vtz * inv_vt
            if wp > 0.0:
                src.add_vel(vi, wp * dvx, wp * dvy, wp * dvz, h)
            if wd > 0.0:
                dst.add_vel(0, -wd * dvx, -wd * dvy, -wd * dvz, h)
        cp = (p[0] - d * nx, p[1] - d * ny, p[2] - d * nz)
        self._record_contact(step_events, src.name, dst.name, cp, n, jn, pen)

    def _discover_and_resolve_contacts(self, h: float) -> list[ContactEvent]:
        step_events: list[ContactEvent] = []
        active_list = [e for e in self.entities.values() if e.kind != "acoustic"]
        self.spatial_index.rebuild(active_list)
        if not active_list:
            return step_events

        max_rad = max((e.contact_radius for e in active_list), default=0.05)
        overlap_pairs = self.spatial_index.overlapping_entity_pairs(padding=2.0 * max_rad + 1e-3)
        if not overlap_pairs:
            return step_events

        pos_cache: dict[str, list[Vec3]] = {e.name: e.live_positions() for e in active_list}
        tri_cache: dict[str, list[Tri]] = {e.name: e.live_triangles() for e in active_list}

        for na, nb in overlap_pairs:
            ea, eb = _orient_pair(self.entities[na], self.entities[nb])
            if ea.static and eb.static:
                continue
            r_sum = ea.contact_radius + eb.contact_radius
            box_b = self.spatial_index.entity_aabb(eb.name)
            box_a = self.spatial_index.entity_aabb(ea.name)
            if box_a is None or box_b is None:
                continue

            # 1. SDF blind discovery when eb exposes an analytical/CAD SDF
            eb_has_sdf = isinstance(eb, CADSolidEntity) and eb._sdf_fn is not None
            if eb_has_sdf:
                pts_a = pos_cache[ea.name]
                for vi, p in enumerate(pts_a):
                    if ea.get_inv_mass(vi) == 0.0:
                        continue
                    if not (
                        box_b[0][0] - r_sum <= p[0] <= box_b[1][0] + r_sum
                        and box_b[0][1] - r_sum <= p[1] <= box_b[1][1] + r_sum
                        and box_b[0][2] - r_sum <= p[2] <= box_b[1][2] + r_sum
                    ):
                        continue
                    self._resolve_vertex_sdf(ea, vi, eb, h, step_events)
            # 2. Global BVH vertex-triangle discovery (ea vertices -> eb triangles)
            elif tri_cache[eb.name]:
                pts_a = pos_cache[ea.name]
                pts_b = pos_cache[eb.name]
                for vi, p in enumerate(pts_a):
                    if ea.get_inv_mass(vi) == 0.0:
                        continue
                    if not (
                        box_b[0][0] - r_sum <= p[0] <= box_b[1][0] + r_sum
                        and box_b[0][1] - r_sum <= p[1] <= box_b[1][1] + r_sum
                        and box_b[0][2] - r_sum <= p[2] <= box_b[1][2] + r_sum
                    ):
                        continue
                    hits = self.spatial_index.query_sphere(p, r_sum)
                    for hit_ent, _local_ti, tri in hits:
                        if hit_ent != eb.name:
                            continue
                        self._resolve_vertex_triangle(
                            ea,
                            vi,
                            eb,
                            tri,
                            pts_b,
                            h,
                            step_events,
                            record_as=(ea.name, eb.name),
                            push_sign=1.0,
                        )
                        pts_b[tri[0]] = eb.get_pos(tri[0])
                        pts_b[tri[1]] = eb.get_pos(tri[1])
                        pts_b[tri[2]] = eb.get_pos(tri[2])

            # 3. Symmetric pass when both bodies are movable and ea exposes triangles
            if not eb.static and tri_cache[ea.name]:
                pts_b = pos_cache[eb.name]
                pts_a = pos_cache[ea.name]
                for vj, pb_pt in enumerate(pts_b):
                    if eb.get_inv_mass(vj) == 0.0:
                        continue
                    if not (
                        box_a[0][0] - r_sum <= pb_pt[0] <= box_a[1][0] + r_sum
                        and box_a[0][1] - r_sum <= pb_pt[1] <= box_a[1][1] + r_sum
                        and box_a[0][2] - r_sum <= pb_pt[2] <= box_a[1][2] + r_sum
                    ):
                        continue
                    hits = self.spatial_index.query_sphere(pb_pt, r_sum)
                    for hit_ent, _local_ti, tri in hits:
                        if hit_ent != ea.name:
                            continue
                        self._resolve_vertex_triangle(
                            eb,
                            vj,
                            ea,
                            tri,
                            pts_a,
                            h,
                            step_events,
                            record_as=(ea.name, eb.name),
                            push_sign=-1.0,
                        )
                        pts_a[tri[0]] = ea.get_pos(tri[0])
                        pts_a[tri[1]] = ea.get_pos(tri[1])
                        pts_a[tri[2]] = ea.get_pos(tri[2])

        return step_events

    def step(self, dt: float, *, substeps: int = 2, iterations: int = 3) -> list[ContactEvent]:
        """Advance the entire multi-physics world by `dt` seconds."""
        if dt <= 0.0:
            return []
        n_sub = max(1, int(substeps))
        h = float(dt) / n_sub
        all_step_events: list[ContactEvent] = []

        for _ in range(n_sub):
            self.t += h
            # 1. Advance internal mechanics (zero external obstacle lists)
            for ent in self.entities.values():
                if ent.kind == "acoustic":
                    continue
                ent.advance_internal(h, substeps=2, iterations=iterations)

            # 2. Rebuild global BVH and run blind broad+narrow-phase contact exchange
            evs = self._discover_and_resolve_contacts(h)
            all_step_events.extend(evs)

            # 3. Two-way discrete <-> continuum coupling
            l2 = self.coupler.couple(list(self.entities.values()), evs, h, self.t)
            self.discrete_continuum_l2 = l2

        # 4. Update emergent world summary metrics from live state
        for ent in self.entities.values():
            if isinstance(ent, TetEntity):
                d = ent.max_deflection_m()
                if d > self.peak_tet_deflection_m:
                    self.peak_tet_deflection_m = d
            elif isinstance(ent, ContinuumAcousticEntity):
                if ent.peak_pressure_Pa > self.peak_acoustic_pressure_Pa:
                    self.peak_acoustic_pressure_Pa = ent.peak_pressure_Pa

        self.last_step_events = all_step_events
        self.steps += 1
        return all_step_events

    def summary(self) -> dict[str, Any]:
        return {
            "t": self.t,
            "steps": self.steps,
            "entity_count": len(self.entities),
            "bvh_triangles": self.spatial_index.triangle_count,
            "first_contact_target": self.first_contact_target,
            "first_contact_time_s": self.first_contact_time_s,
            "first_contact_point": self.first_contact_point,
            "discovered_contacts_by_target": dict(self.discovered_contacts_by_target),
            "total_contact_impulse_Ns": self.total_contact_impulse_Ns,
            "peak_tet_deflection_m": self.peak_tet_deflection_m,
            "peak_acoustic_pressure_Pa": self.peak_acoustic_pressure_Pa,
            "discrete_continuum_l2": self.discrete_continuum_l2,
        }


__all__ = [
    "AABB",
    "CADSolidEntity",
    "ClothEntity",
    "ContactEvent",
    "ContinuumAcousticEntity",
    "DiscreteContinuumCoupler",
    "DiscreteLatticeEntity",
    "TIER",
    "TetEntity",
    "Tri",
    "UnifiedWorld",
    "Vec3",
    "WorldEntity",
    "WorldSpatialIndex",
]
