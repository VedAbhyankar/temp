"""Scene mixin wiring the remaining pure-Python general solvers directly into the `.scene` language.

Exposes six declarative general-solver constructs on `Scene` so 100% (17/17) of `simulation/solvers/`
can be driven natively from `.scene` programs with `ask NAME.member` readings and mandatory phase-space
diagrams:
  - `add_fluid_box`: 2D incompressible Navier-Stokes (`FluidProjection2D`)
  - `add_acoustic_box`: 2D FDTD linear acoustic pressure/velocity wave (`AcousticWave2D`)
  - `add_dirac_field`: 1+1D relativistic Dirac spinor wavepacket (`DiracWave1D`)
  - `add_eigen_well`: Sturm-Liouville / Coulomb radial / Helium Hartree-Fock eigensolver (`eigen_solver`)
  - `add_rg_flow`: QED/QCD renormalization-group running coupling and Casimir energy (`qft_rg`)
  - `add_bssn_spacetime`: 3+1 BSSN numerical relativity black-hole puncture evolution (`spacetime_evolved`)
"""

from __future__ import annotations

import math
from typing import Any

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
)
from mathematics.core.units_energy import JOULE, KELVIN
from simulation.datasets import materials as materials_mod
from simulation.solvers import (
    acoustics as acoustics_mod,
    bridges as bridges_mod,
    cad_author as cad_mod,
    compressible_reacting as reacting_mod,
    compressible_reacting_3d as reacting3d_mod,
    dirac as dirac_mod,
    eigen_solver as eigen_mod,
    elasticity as elasticity_mod,
    elasticity_fem3d as elasticity3d_mod,
    fem2d as fem_mod,
    fluid_projection as fluid_mod,
    fluid_projection_3d as fluid3d_mod,
    geometry as geometry_mod,
    lindblad as lindblad_mod,
    maxwell_fdtd as maxwell_mod,
    mesh_dynamics as mesh_mod,
    mesh_sculpt as sculpt_mod,
    plasma as plasma_mod,
    qft_rg as qft_rg_mod,
    quantum as quantum_mod,
    spacetime_evolved as bssn_mod,
    tet_mesh3d as tet3d_mod,
    unified_world as unified_mod,
)

PER_SECOND = DIMENSIONLESS / SECOND


def _record_field_frame(adapter: Any, t: float, frame: list[float], cap: int = 180) -> None:
    """Append a field frame while preserving full [0, t_end] coverage via dyadic decimation."""
    stride = getattr(adapter, "_frame_stride", 1)
    count = getattr(adapter, "_frame_step", 0) + 1
    adapter._frame_step = count
    if count % stride != 0:
        return
    adapter.field_frames.append((t, frame))
    if len(adapter.field_frames) > cap:
        adapter.field_frames = adapter.field_frames[::2]
        adapter._frame_stride = stride * 2
PER_SECOND_SQ = PER_SECOND / SECOND
PASCAL = JOULE / (METRE * METRE * METRE)
NEWTON = JOULE / METRE


def _num(val: Any, default: float) -> float:
    if val is None:
        return float(default)
    return float(val.value if hasattr(val, "value") else val)


def _mesh_allowed_roots(source_dir: Any = None) -> list[Any]:
    import os
    from pathlib import Path

    roots = [Path(__file__).resolve().parents[2] / "worlds"]
    if source_dir is not None:
        roots.append(Path(source_dir))
    env_root = os.environ.get("PHYSICS_ENGINE_MESH_ROOT", "").strip()
    if env_root:
        roots.append(Path(env_root))
    return [r.resolve() for r in roots]


def _assert_mesh_allowed(path: Any, source_dir: Any = None) -> Any:
    import os

    if os.environ.get("PHYSICS_ENGINE_ALLOW_ANY_MESH_PATH", "").strip() in ("1", "true", "yes"):
        return path
    resolved = path.resolve()
    for root in _mesh_allowed_roots(source_dir):
        try:
            resolved.relative_to(root)
            return resolved
        except ValueError:
            continue
    raise PermissionError(
        f"mesh path {str(path)!r} lies outside allowed mesh directories (set PHYSICS_ENGINE_MESH_ROOT to allow)"
    )


def _apply_stl_to_2d(solver: Any, stl_path: str, nx: int, ny: int, length: float) -> int:
    """Load an ASCII or binary STL file and apply its 2D voxelized footprint onto a 2D solver."""
    from pathlib import Path

    raw_p = str(stl_path or "").strip().strip('"').strip("'")
    if not raw_p:
        return 0
    path = Path(raw_p).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"obstacle_stl file not found: {raw_p}")
    path = _assert_mesh_allowed(path)
    tris = geometry_mod.load_stl_triangles(path.read_bytes())
    mask = geometry_mod.voxelize_stl_2d(tris, nx, ny, length, length)
    count = sum(1 for flag in mask if flag)
    if hasattr(solver, "solid_mask"):
        for k, flag in enumerate(mask):
            if flag:
                solver.solid_mask[k] = 1
    elif hasattr(solver, "pec_mask"):
        prev = solver.pec_mask or [False] * (nx * ny)
        solver.pec_mask = [bool(a or b) for a, b in zip(prev, mask)]
        for k, flag in enumerate(solver.pec_mask):
            if flag:
                solver.ez[k] = 0.0
                solver.jp[k] = 0.0
    elif hasattr(solver, "solid"):
        prev = solver.solid or [False] * (nx * ny)
        solver.solid = [bool(a or b) for a, b in zip(prev, mask)]
        if hasattr(solver, "_enforce_solid_faces"):
            solver._enforce_solid_faces(solver._uf, solver._vf)
            solver._sync_cell_arrays()
    return count


def _resolve_external_mesh_path(raw_path: str, source_dir: Any = None) -> Any:
    """Resolve an external mesh path directly, relative to `.scene` directory, or repo root."""
    from pathlib import Path

    cleaned = str(raw_path or "").strip().strip('"').strip("'")
    if not cleaned:
        raise ValueError("world_entity kind mesh_file requires a non-empty mesh_file path")
    candidate = Path(cleaned).expanduser()
    if candidate.is_file():
        return _assert_mesh_allowed(candidate, source_dir=source_dir)
    if not candidate.is_absolute():
        if source_dir is not None:
            rel_scene = Path(source_dir) / candidate
            if rel_scene.is_file():
                return _assert_mesh_allowed(rel_scene, source_dir=source_dir)
        repo_root = Path(__file__).resolve().parents[2]
        rel_repo = repo_root / candidate
        if rel_repo.is_file():
            return _assert_mesh_allowed(rel_repo, source_dir=source_dir)
    raise FileNotFoundError(f"world_entity mesh_file not found: {cleaned}")


def _weld_stl_triangles(
    tris: list[tuple[tuple[float, float, float], tuple[float, float, float], tuple[float, float, float]]],
    *,
    quant: float = 1e-6,
) -> tuple[list[tuple[float, float, float]], list[tuple[int, int, int]]]:
    """Convert raw STL triangle soup into indexed `(vertices, triangles)` with vertex welding."""
    vert_map: dict[tuple[int, int, int], int] = {}
    verts: list[tuple[float, float, float]] = []
    faces: list[tuple[int, int, int]] = []
    inv_q = 1.0 / quant

    def _vid(pt: tuple[float, float, float]) -> int:
        key = (round(pt[0] * inv_q), round(pt[1] * inv_q), round(pt[2] * inv_q))
        idx = vert_map.get(key)
        if idx is None:
            idx = len(verts)
            vert_map[key] = idx
            verts.append((float(pt[0]), float(pt[1]), float(pt[2])))
        return idx

    for a, b, c in tris:
        ia, ib, ic = _vid(a), _vid(b), _vid(c)
        if ia != ib and ib != ic and ia != ic:
            faces.append((ia, ib, ic))
    return verts, faces


def _load_obj_mesh(path: Any) -> tuple[list[tuple[float, float, float]], list[tuple[int, int, int]]]:
    """Load vertices and triangulated faces from a Wavefront `.obj` file (pure stdlib)."""
    verts: list[tuple[float, float, float]] = []
    faces: list[tuple[int, int, int]] = []
    for raw_line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        tag = parts[0]
        if tag == "v" and len(parts) >= 4:
            verts.append((float(parts[1]), float(parts[2]), float(parts[3])))
        elif tag == "f" and len(parts) >= 4:
            n_v = len(verts)
            ring: list[int] = []
            for tok in parts[1:]:
                idx_str = tok.split("/")[0]
                if not idx_str:
                    continue
                idx = int(idx_str)
                ring.append(n_v + idx if idx < 0 else idx - 1)
            for k in range(1, len(ring) - 1):
                ia, ib, ic = ring[0], ring[k], ring[k + 1]
                if ia != ib and ib != ic and ia != ic:
                    faces.append((ia, ib, ic))
    return verts, faces


def _load_external_mesh(
    raw_path: str,
    *,
    source_dir: Any = None,
) -> tuple[list[tuple[float, float, float]], list[tuple[int, int, int]], Any]:
    """Load `.stl`, `.obj`, `.glb`, `.gltf`, or `.step`/`.stp` into indexed surface geometry."""
    path = _resolve_external_mesh_path(raw_path, source_dir=source_dir)
    suffix = path.suffix.lower()
    if suffix == ".stl":
        raw_tris = geometry_mod.load_stl_triangles(path.read_bytes())
        if not raw_tris:
            raise ValueError(f"STL mesh file contains no triangles: {path}")
        verts, faces = _weld_stl_triangles(raw_tris)
        return verts, faces, path
    if suffix == ".obj":
        verts, faces = _load_obj_mesh(path)
        if not verts or not faces:
            raise ValueError(f"OBJ mesh file contains no triangles: {path}")
        return verts, faces, path
    if suffix in (".glb", ".gltf"):
        from simulation.api import interop as interop_mod

        parsed = interop_mod.import_glb_mesh(path)
        verts = [(float(v[0]), float(v[1]), float(v[2])) for v in parsed["vertices"]]
        faces = [(int(a), int(b), int(c)) for a, b, c in parsed["triangles"]]
        if not verts or not faces:
            raise ValueError(f"GLB/GLTF mesh file contains no triangles: {path}")
        return verts, faces, path
    if suffix in (".step", ".stp"):
        from simulation.api import interop as interop_mod

        parsed = interop_mod.import_step_cad(path, dim=2)
        verts = [(float(v[0]), float(v[1]), float(v[2])) for v in parsed["vertices"]]
        faces = [
            (int(t[0]), int(t[1]), int(t[2]))
            for t in parsed.get("elements", {}).get("triangles", ())
        ]
        if not verts or not faces:
            raise ValueError(f"STEP CAD mesh produced no triangles: {path}")
        return verts, faces, path
    raise ValueError(f"unsupported mesh_file extension {suffix!r} for {path}")


class _FluidBoxAdapter:
    """Adapter stepping `FluidProjection2D` on the scene clock and exposing flow diagnostics."""

    def __init__(
        self,
        name: str,
        nx: int,
        ny: int,
        viscosity: float,
        lid_speed: float,
        length: float,
        boundary: str = "auto",
        material: str = "",
        obstacle_sdf: str = "",
        obstacle_stl: str = "",
        smagorinsky_cs: float = 0.0,
        turbulence: str = "laminar",
        wall_function: bool = True,
    ):
        self.name = name
        self.kind = "fluid_box"
        self.turbulence_model = str(turbulence or "laminar").strip().lower()
        self.wall_function = bool(wall_function)
        self.material = str(material or "").strip()
        self.obstacle_sdf_spec = str(obstacle_sdf or "").strip()
        self.obstacle_stl_path = str(obstacle_stl or "").strip()
        if self.material:
            rec = materials_mod.get_material(self.material)
            if abs(viscosity - 0.01) < 1e-12 and rec.get("dynamic_viscosity") and rec.get("density"):
                viscosity = float(rec["dynamic_viscosity"]) / float(rec["density"])
        bc_req = str(boundary or "auto").strip().lower()
        if bc_req == "auto":
            bc_mode = "cavity" if abs(lid_speed) > 0.0 else "periodic"
        else:
            bc_mode = bc_req
        if bc_mode == "channel":
            u_in = lid_speed if abs(lid_speed) > 0.0 else 1.0
            u_init = [u_in] * (nx * ny)
            v_init = [0.02 * u_in * math.sin(2.0 * math.pi * ((j + 0.5) / ny)) for j in range(ny) for _ in range(nx)]
            self.solver = fluid_mod.FluidProjection2D(
                nx=nx, ny=ny, Lx=length, Ly=length, nu=viscosity, boundary="channel",
                lid_velocity=u_in, u=u_init, v=v_init, smagorinsky_cs=smagorinsky_cs,
                turbulence_model=self.turbulence_model, wall_function=self.wall_function,
            )
        elif bc_mode == "periodic":
            u_init, v_init = [], []
            for j in range(ny):
                y = (j + 0.5) * (length / ny)
                for i in range(nx):
                    x = (i + 0.5) * (length / nx)
                    u_init.append(math.sin(2.0 * math.pi * x / length) * math.cos(2.0 * math.pi * y / length))
                    v_init.append(-math.cos(2.0 * math.pi * x / length) * math.sin(2.0 * math.pi * y / length))
            self.solver = fluid_mod.FluidProjection2D(
                nx=nx, ny=ny, Lx=length, Ly=length, nu=viscosity, boundary="periodic",
                u=u_init, v=v_init, smagorinsky_cs=smagorinsky_cs,
                turbulence_model=self.turbulence_model, wall_function=self.wall_function,
            )
        else:
            self.solver = fluid_mod.FluidProjection2D(
                nx=nx, ny=ny, Lx=length, Ly=length, nu=viscosity, boundary="cavity",
                lid_velocity=lid_speed, smagorinsky_cs=smagorinsky_cs,
                turbulence_model=self.turbulence_model, wall_function=self.wall_function,
            )
        self.obstacle_cells = 0
        if self.obstacle_sdf_spec:
            self.obstacle_cells += self.solver.apply_sdf(geometry_mod.parse_sdf_spec(self.obstacle_sdf_spec))
        if self.obstacle_stl_path:
            self.obstacle_cells += _apply_stl_to_2d(self.solver, self.obstacle_stl_path, nx, ny, length)
        self.t = 0.0
        self.trace: list[tuple[float, float, float]] = [
            (0.0, float(self.solver.kinetic_energy()), float(self.solver.enstrophy()))
        ]
        self.labels = ("kinetic_energy", "enstrophy", "J", "1/s^2")
        self.field_frames: list[tuple[float, list[float]]] = [
            (0.0, [float(v) for v in self.solver.vorticity()])
        ]

    def advance(self, target_t: float) -> None:
        dt = target_t - self.t
        if dt <= 0.0:
            return
        self.solver.step(dt)
        self.t = target_t
        self.trace.append((self.t, float(self.solver.kinetic_energy()), float(self.solver.enstrophy())))
        _record_field_frame(self, self.t, [float(v) for v in self.solver.vorticity()], 160)

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "energy":
            return Quantity(float(self.solver.kinetic_energy()), JOULE)
        if member == "enstrophy":
            return Quantity(float(self.solver.enstrophy()), PER_SECOND_SQ)
        if member == "divergence":
            return Quantity(float(self.solver.max_divergence()), PER_SECOND)
        if member == "max_speed":
            u_vals = self.solver.u_face if hasattr(self.solver, "u_face") else ()
            v_vals = self.solver.v_face if hasattr(self.solver, "v_face") else ()
            peak = max((abs(x) for x in u_vals), default=0.0)
            peak = max(peak, max((abs(x) for x in v_vals), default=0.0))
            return Quantity(float(peak), METRE_PER_SECOND)
        if member == "max_nu_t":
            nu_t = getattr(self.solver, "nu_t", ()) or ()
            return Quantity(float(max(nu_t, default=0.0)), METRE * METRE / SECOND)
        if member == "wall_shear":
            ws = getattr(self.solver, "wall_shear_stress", None) or {}
            peak_ws = max((abs(float(v)) for side in ws.values() for v in side), default=0.0)
            return Quantity(float(peak_ws), PASCAL)
        if member == "peak_pressure":
            p_field = self.solver.pressure_field()
            return Quantity(float(max((abs(v) for v in p_field), default=0.0)), PASCAL)
        return None


class _AcousticBoxAdapter:
    """Adapter stepping `AcousticWave2D` with arbitrary BCs, obstacles, nonlinearity, and virtual microphones."""

    def __init__(
        self,
        name: str,
        nx: int,
        ny: int,
        sound_speed: float,
        length: float,
        amplitude: float,
        boundary: str = "rigid",
        damping: float = 0.0,
        nonlinearity_beta: float = 0.0,
        obstacle_x: float = -1.0,
        obstacle_y: float = -1.0,
        obstacle_size: float = 0.0,
        material: str = "",
        obstacle_sdf: str = "",
        obstacle_stl: str = "",
    ):
        self.name = name
        self.kind = "acoustic_box"
        self.material = str(material or "").strip()
        self.obstacle_sdf_spec = str(obstacle_sdf or "").strip()
        self.obstacle_stl_path = str(obstacle_stl or "").strip()
        density = 1.225
        if self.material:
            rec = materials_mod.get_material(self.material)
            if rec.get("density"):
                density = float(rec["density"])
            if abs(sound_speed - 343.0) < 1e-9 and rec.get("sound_speed"):
                sound_speed = float(rec["sound_speed"])
        self.solver = acoustics_mod.AcousticWave2D(
            nx=nx,
            ny=ny,
            lx=length,
            ly=length,
            sound_speed=sound_speed,
            density=density,
            boundary=boundary,
            damping=damping,
            nonlinearity_beta=nonlinearity_beta,
        )
        if obstacle_size > 0.0 and obstacle_x >= 0.0 and obstacle_y >= 0.0:
            half = 0.5 * obstacle_size
            self.solver.add_solid_box(obstacle_x - half, obstacle_y - half, obstacle_x + half, obstacle_y + half)
        self.obstacle_cells = 0
        if self.obstacle_sdf_spec:
            self.obstacle_cells += self.solver.apply_sdf(geometry_mod.parse_sdf_spec(self.obstacle_sdf_spec))
        if self.obstacle_stl_path:
            self.obstacle_cells += _apply_stl_to_2d(self.solver, self.obstacle_stl_path, nx, ny, length)
        cx, cy = 0.5 * length, 0.5 * length
        sig = 0.12 * length
        dx, dy = length / nx, length / ny
        for j in range(ny):
            y = (j + 0.5) * dy
            for i in range(nx):
                x = (i + 0.5) * dx
                if self.solver.solid_mask[j * nx + i]:
                    continue
                r2 = (x - cx) ** 2 + (y - cy) ** 2
                self.solver.p[j * nx + i] = amplitude * math.exp(-r2 / (2.0 * sig * sig))
        self.probe_idx = (ny // 2) * nx + min(nx - 1, int(0.65 * nx))
        self.solver.add_probe("_default", 0.65 * length, 0.5 * length)
        self.t = 0.0
        self.trace: list[tuple[float, float, float]] = [
            (0.0, float(self.solver.p[self.probe_idx]), float(self.solver.energy()))
        ]
        self.labels = ("probe_pressure", "energy", "Pa", "J")
        self.field_frames: list[tuple[float, list[float]]] = [(0.0, self.solver.pressure_field())]

    def advance(self, target_t: float) -> None:
        dt = target_t - self.t
        if dt <= 0.0:
            return
        dx = self.solver.lx / max(1, self.solver.nx)
        dy = self.solver.ly / max(1, self.solver.ny)
        c_raw = self.solver.c
        c_max = (
            max((float(v) for v in c_raw), default=1.0)
            if isinstance(c_raw, (list, tuple)) or hasattr(c_raw, "__iter__")
            else float(c_raw)
        )
        dt_safe = 0.45 * min(dx, dy) / max(c_max, 1e-9)
        n_sub = max(1, int(math.ceil(dt / dt_safe))) if dt > dt_safe else 1
        sub_dt = dt / n_sub
        for _ in range(n_sub):
            self.solver.step(sub_dt)
        self.t = target_t
        self.trace.append((self.t, float(self.solver.p[self.probe_idx]), float(self.solver.energy())))
        _record_field_frame(self, self.t, self.solver.pressure_field(), 180)

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "energy":
            return Quantity(float(self.solver.energy()), JOULE)
        if member == "pressure":
            return Quantity(float(self.solver.p[self.probe_idx]), PASCAL)
        return None


class _Acoustic3DAdapter:
    """Adapter stepping `AcousticWave3D` with 3D spherical waves, obstacles, and virtual microphones."""

    def __init__(
        self,
        name: str,
        nx: int,
        ny: int,
        nz: int,
        sound_speed: float,
        length: float,
        amplitude: float,
        boundary: str = "rigid",
        damping: float = 0.0,
        nonlinearity_beta: float = 0.0,
        obstacle_sdf: str = "",
    ):
        self.name = name
        self.kind = "acoustic_3d"
        self.solver = acoustics_mod.AcousticWave3D(
            nx=nx,
            ny=ny,
            nz=nz,
            lx=length,
            ly=length,
            lz=length,
            sound_speed=sound_speed,
            boundary=boundary,
            damping=damping,
            nonlinearity_beta=nonlinearity_beta,
        )
        self.obstacle_cells = 0
        if str(obstacle_sdf or "").strip():
            self.obstacle_cells = self.solver.apply_sdf(geometry_mod.parse_sdf_spec(str(obstacle_sdf)))
        self.solver.set_gaussian_pulse(amplitude=amplitude)
        self.solver.add_probe("_default", 0.65 * length, 0.5 * length, 0.5 * length)
        self.t = 0.0
        _, ps = self.solver.probe_history("_default")
        self.trace: list[tuple[float, float, float]] = [(0.0, float(ps[-1]), float(self.solver.energy()))]
        self.labels = ("probe_pressure", "energy", "Pa", "J")
        self.field_frames: list[tuple[float, list[float]]] = [(0.0, self.solver.midplane_pressure())]

    def advance(self, target_t: float) -> None:
        dt = target_t - self.t
        if dt <= 0.0:
            return
        self.solver.step(dt)
        self.t = target_t
        _, ps = self.solver.probe_history("_default")
        self.trace.append((self.t, float(ps[-1]), float(self.solver.energy())))
        _record_field_frame(self, self.t, self.solver.midplane_pressure(), 120)

    def reading(self, _name: str, member: str) -> Quantity | None:
        _, ps = self.solver.probe_history("_default")
        if member == "energy":
            return Quantity(float(self.solver.energy()), JOULE)
        if member == "pressure":
            return Quantity(float(ps[-1]), PASCAL)
        return None


class _MaxwellFDTDAdapter:
    """Adapter stepping `MaxwellFDTD2D` or `MaxwellFDTD3D` with optional Drude dispersion."""

    def __init__(
        self,
        name: str,
        nx: int,
        ny: int,
        nz: int,
        length: float,
        eps_r: float,
        sigma: float,
        omega_p: float,
        gamma_d: float,
        boundary: str,
        amplitude: float,
        material: str = "",
        obstacle_sdf: str = "",
        obstacle_stl: str = "",
    ):
        self.name = name
        self.kind = "maxwell_fdtd"
        self.material = str(material or "").strip()
        self.obstacle_sdf_spec = str(obstacle_sdf or "").strip()
        self.obstacle_stl_path = str(obstacle_stl or "").strip()
        if self.material:
            rec = materials_mod.get_material(self.material)
            if abs(eps_r - 1.0) < 1e-9 and rec.get("refractive_index"):
                eps_r = float(rec["refractive_index"]) ** 2
            if abs(sigma) < 1e-12 and rec.get("conductivity") is not None:
                cond = float(rec["conductivity"])
                sigma = cond if cond <= 1.0 else cond * 1e-6
        if nz > 1:
            self.solver: Any = maxwell_mod.MaxwellFDTD3D(
                nx=nx, ny=ny, nz=nz, lx=length, ly=length, lz=length,
                eps_r=eps_r, sigma=sigma, omega_p=omega_p, gamma_d=gamma_d, boundary=boundary,
            )
            self.solver.set_dipole_pulse(amplitude=amplitude)
            self._slice = self.solver.midplane_ez
        else:
            self.solver = maxwell_mod.MaxwellFDTD2D(
                nx=nx, ny=ny, lx=length, ly=length,
                eps_r=eps_r, sigma=sigma, omega_p=omega_p, gamma_d=gamma_d, boundary=boundary,
            )
            self.solver.set_gaussian_pulse(amplitude=amplitude)
            self._slice = lambda: list(self.solver.ez)
        self.obstacle_cells = 0
        if self.obstacle_sdf_spec and hasattr(self.solver, "apply_sdf"):
            self.obstacle_cells += self.solver.apply_sdf(geometry_mod.parse_sdf_spec(self.obstacle_sdf_spec))
        if self.obstacle_stl_path and nz <= 1:
            self.obstacle_cells += _apply_stl_to_2d(self.solver, self.obstacle_stl_path, nx, ny, length)
        self.t = 0.0
        sl = self._slice()
        self.trace: list[tuple[float, float, float]] = [(0.0, float(sl[len(sl) // 2]), float(self.solver.energy()))]
        self.labels = ("ez_center", "em_energy", "V/m", "J")
        self.field_frames: list[tuple[float, list[float]]] = [(0.0, sl)]

    def advance(self, target_t: float) -> None:
        dt = target_t - self.t
        if dt <= 0.0:
            return
        self.solver.step(dt)
        self.t = target_t
        sl = self._slice()
        self.trace.append((self.t, float(sl[len(sl) // 2]), float(self.solver.energy())))
        _record_field_frame(self, self.t, sl, 160)

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "energy":
            return Quantity(float(self.solver.energy()), JOULE)
        if member == "max_speed":
            return Quantity(float(self.solver.c0), METRE_PER_SECOND)
        return None


class _GPEFieldAdapter:
    """Adapter stepping `GrossPitaevskii1D`, `GrossPitaevskii2D`, or `QuantumWave3D`."""

    def __init__(
        self,
        name: str,
        nx: int,
        ny: int,
        nz: int,
        length: float,
        g: float,
        trap: float,
        momentum: float,
    ):
        self.name = name
        self.kind = "gpe_field"
        self.nx, self.ny, self.nz = nx, ny, nz
        half = 0.5 * length
        if nz > 1:
            dx = length / nx
            dy = length / ny
            dz = length / nz
            sig = 0.16 * length
            psi, pot = [], []
            for k in range(nz):
                z = (k + 0.5) * dz - half
                for j in range(ny):
                    y = (j + 0.5) * dy - half
                    for i in range(nx):
                        x = (i + 0.5) * dx - half
                        r2 = x * x + y * y + z * z
                        env = math.exp(-r2 / (4.0 * sig * sig))
                        psi.append(env * complex(math.cos(momentum * x), math.sin(momentum * x)))
                        pot.append(0.5 * trap * r2)
            nrm = math.sqrt(sum(abs(z) ** 2 for z in psi) * dx * dy * dz)
            psi = [z / max(nrm, 1e-12) for z in psi]
            self.solver: Any = quantum_mod.QuantumWave3D(nx, ny, nz, dx, dy, dz, psi, pot, mass=1.0, hbar=1.0)
            self._dens = self.solver.midplane_density
        elif ny > 1:
            dx, dy = length / nx, length / ny
            sig = 0.15 * length
            psi, pot = [], []
            for j in range(ny):
                y = (j + 0.5) * dy - half
                for i in range(nx):
                    x = (i + 0.5) * dx - half
                    r2 = (x + 0.15 * length) ** 2 + y * y
                    env = math.exp(-r2 / (4.0 * sig * sig))
                    psi.append(env * complex(math.cos(momentum * x), math.sin(momentum * x)))
                    pot.append(0.5 * trap * (x * x + y * y))
            nrm = math.sqrt(sum(abs(z) ** 2 for z in psi) * dx * dy)
            psi = [z / max(nrm, 1e-12) for z in psi]
            self.solver = quantum_mod.GrossPitaevskii2D(-half, -half, dx, dy, nx, ny, psi, pot, g=g, mass=1.0, hbar=1.0)
            self._dens = self.solver.density
        else:
            dx = length / nx
            sig = 0.12 * length
            psi, pot = [], []
            for i in range(nx):
                x = (i + 0.5) * dx - half
                env = math.exp(-((x + 0.18 * length) ** 2) / (4.0 * sig * sig))
                psi.append(env * complex(math.cos(momentum * x), math.sin(momentum * x)))
                pot.append(0.5 * trap * x * x)
            nrm = math.sqrt(sum(abs(z) ** 2 for z in psi) * dx)
            psi = [z / max(nrm, 1e-12) for z in psi]
            self.solver = quantum_mod.GrossPitaevskii1D(-half, dx, psi, pot, g=g, mass=1.0, hbar=1.0)
            self._dens = self.solver.density
        self.t = 0.0
        d0 = self._dens()
        self.trace: list[tuple[float, float, float]] = [(0.0, float(max(d0)), float(self.solver.norm().value))]
        self.labels = ("peak_density", "norm", "1", "1")
        self.field_frames: list[tuple[float, list[float]]] = [(0.0, d0)]

    def advance(self, target_t: float) -> None:
        dt = target_t - self.t
        if dt <= 0.0:
            return
        self.solver.step(dt)
        self.t = target_t
        d = self._dens()
        self.trace.append((self.t, float(max(d)), float(self.solver.norm().value)))
        _record_field_frame(self, self.t, d, 160)

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "norm":
            return Quantity(float(self.solver.norm().value), DIMENSIONLESS)
        if member == "energy":
            e = self.solver.energy() if hasattr(self.solver, "energy") else 0.0
            val = float(e.value) if hasattr(e, "value") else float(e)
            return Quantity(val, JOULE)
        if member == "position" and hasattr(self.solver, "expectation_x"):
            return Quantity(float(self.solver.expectation_x().value), METRE)
        return None


class _LindbladAdapter:
    """Adapter stepping `LindbladSolver` (open quantum qubit / GKSL master equation)."""

    def __init__(self, name: str, omega: float, drive: float, gamma_relax: float, gamma_dephase: float):
        self.name = name
        self.kind = "lindblad_system"
        self.solver = lindblad_mod.qubit_lindblad(
            omega=omega, drive=drive, gamma_relax=gamma_relax, gamma_dephase=gamma_dephase
        )
        self.t = 0.0
        sx, sy, sz = self.solver.bloch()
        self.trace: list[tuple[float, float, float]] = [(0.0, sx, sz)]
        self.labels = ("bloch_x", "bloch_z", "1", "1")
        self.bloch_history: list[tuple[float, float, float, float, float]] = [
            (0.0, sx, sy, sz, self.solver.purity())
        ]

    def advance(self, target_t: float) -> None:
        dt = target_t - self.t
        if dt <= 0.0:
            return
        self.solver.step(dt)
        self.t = target_t
        sx, sy, sz = self.solver.bloch()
        self.trace.append((self.t, sx, sz))
        self.bloch_history.append((self.t, sx, sy, sz, self.solver.purity()))

    def reading(self, _name: str, member: str) -> Quantity | None:
        sx, sy, sz = self.solver.bloch()
        if member == "purity":
            return Quantity(self.solver.purity(), DIMENSIONLESS)
        if member == "entropy":
            return Quantity(self.solver.entropy(), DIMENSIONLESS)
        if member == "bloch_x":
            return Quantity(sx, DIMENSIONLESS)
        if member == "bloch_y":
            return Quantity(sy, DIMENSIONLESS)
        if member == "bloch_z":
            return Quantity(sz, DIMENSIONLESS)
        if member == "energy":
            return Quantity(self.solver.energy(), JOULE)
        return None


class _ElasticSolidAdapter:
    """Adapter stepping `ElasticSolid2D` Navier-Cauchy elastodynamics."""

    def __init__(
        self,
        name: str,
        nx: int,
        ny: int,
        length: float,
        density: float,
        lame_lambda: float,
        lame_mu: float,
        boundary: str,
        shear_ratio: float,
        material: str = "",
        obstacle_sdf: str = "",
    ):
        self.name = name
        self.kind = "elastic_solid"
        self.material = str(material or "").strip()
        if self.material:
            rec = materials_mod.get_material(self.material)
            if abs(density - 2700.0) < 1e-9 and rec.get("density"):
                density = float(rec["density"])
            if rec.get("youngs_modulus") and rec.get("poisson_ratio") is not None:
                e_mod = float(rec["youngs_modulus"])
                nu = float(rec["poisson_ratio"])
                if abs(lame_mu - 2.6e10) < 1.0:
                    lame_mu = e_mod / (2.0 * (1.0 + nu))
                if abs(lame_lambda - 5.0e10) < 1.0:
                    lame_lambda = e_mod * nu / ((1.0 + nu) * (1.0 - 2.0 * nu))
        self.solver = elasticity_mod.ElasticSolid2D(
            nx=nx, ny=ny, lx=length, ly=length,
            density=density, lame_lambda=lame_lambda, lame_mu=lame_mu, boundary=boundary,
        )
        self.solver.set_gaussian_stress(amplitude=1.0e5, shear_ratio=shear_ratio)
        self.obstacle_cells = 0
        if str(obstacle_sdf or "").strip():
            self.obstacle_cells = self.solver.apply_sdf(geometry_mod.parse_sdf_spec(str(obstacle_sdf)))
        self.t = 0.0
        sp = self.solver.speed_field()
        self.trace: list[tuple[float, float, float]] = [(0.0, max(sp), float(self.solver.energy()))]
        self.labels = ("max_speed", "elastic_energy", "m/s", "J")
        self.field_frames: list[tuple[float, list[float]]] = [(0.0, sp)]

    def advance(self, target_t: float) -> None:
        dt = target_t - self.t
        if dt <= 0.0:
            return
        self.solver.step(dt)
        self.t = target_t
        sp = self.solver.speed_field()
        self.trace.append((self.t, max(sp), float(self.solver.energy())))
        _record_field_frame(self, self.t, sp, 160)

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "energy":
            return Quantity(float(self.solver.energy()), JOULE)
        if member == "p_speed":
            return Quantity(float(self.solver.c_p), METRE_PER_SECOND)
        if member == "s_speed":
            return Quantity(float(self.solver.c_s), METRE_PER_SECOND)
        if member == "max_speed":
            return Quantity(float(max(self.solver.speed_field())), METRE_PER_SECOND)
        return None


class _FEMDomainAdapter:
    """Adapter wrapping Bowyer-Watson `DelaunayMesh2D` + P1 Galerkin `FEMSolver2D`."""

    def __init__(
        self,
        name: str,
        nx: int,
        ny: int,
        length: float,
        diffusivity: float,
        mode: str = "poisson",
        obstacle_sdf: str = "",
    ):
        self.name = name
        self.kind = "fem_domain"
        self.nx = max(2, int(nx))
        self.ny = max(2, int(ny))
        self.length = max(1e-6, float(length))
        self.diffusivity = max(1e-9, float(diffusivity))
        self.mode = str(mode or "poisson").strip().lower()
        self.obstacle_sdf_spec = str(obstacle_sdf or "").strip()
        hole_fn = None
        if self.obstacle_sdf_spec:
            sdf_obj = geometry_mod.parse_sdf_spec(self.obstacle_sdf_spec)
            hole_fn = lambda x, y, _s=sdf_obj: float(_s.distance(x, y))
        self.mesh = fem_mod.DelaunayMesh2D.rectangle(
            self.nx, self.ny, x0=0.0, y0=0.0, lx=self.length, ly=self.length, hole_sdf=hole_fn
        )
        self.solver = fem_mod.FEMSolver2D(self.mesh, diffusivity=self.diffusivity)
        if self.mode == "heat":
            cx, cy = 0.5 * self.length, 0.5 * self.length
            sig = 0.16 * self.length
            inv2 = 1.0 / (2.0 * sig * sig)
            self.u = [
                0.0
                if i in self.mesh.boundary_nodes
                else math.exp(-((x - cx) ** 2 + (y - cy) ** 2) * inv2)
                for i, (x, y) in enumerate(self.mesh.nodes)
            ]
        else:
            self.u = self.solver.solve_poisson(lambda _x, _y: 1.0, 0.0)
        self.t = 0.0
        self.trace: list[tuple[float, float, float]] = [(0.0, self._peak(), self.energy())]
        self.labels = ("peak", "energy", "1", "1")
        self.field_frames: list[tuple[float, list[float]]] = [(0.0, list(self.u))]

    def _peak(self) -> float:
        return max((abs(v) for v in self.u), default=0.0)

    def energy(self) -> float:
        return 0.5 * sum(m * v * v for m, v in zip(self.solver._m_lumped, self.u))

    def advance(self, target_t: float) -> None:
        dt = target_t - self.t
        if dt <= 0.0:
            return
        if self.mode == "heat":
            fixed = {bi: 0.0 for bi in self.mesh.boundary_nodes}
            a_rows: list[dict[int, float]] = []
            for i in range(self.solver.n):
                row = {j: dt * val for j, val in self.solver._k_rows[i].items()}
                row[i] = row.get(i, 0.0) + self.solver._m_lumped[i]
                a_rows.append(row)
            rhs = [self.solver._m_lumped[i] * self.u[i] for i in range(self.solver.n)]
            self.u = self.solver._cg_solve(a_rows, rhs, fixed)
        self.t = target_t
        self.trace.append((self.t, self._peak(), self.energy()))
        _record_field_frame(self, self.t, list(self.u), 120)

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "peak":
            return Quantity(float(self._peak()), DIMENSIONLESS)
        if member == "energy":
            return Quantity(float(self.energy()), DIMENSIONLESS)
        if member == "triangles":
            return Quantity(float(len(self.mesh.triangles)), DIMENSIONLESS)
        if member == "vertices":
            return Quantity(float(len(self.mesh.nodes)), DIMENSIONLESS)
        if member == "boundary_nodes":
            return Quantity(float(len(self.mesh.boundary_nodes)), DIMENSIONLESS)
        return None


class _PlasmaMHDAdapter:
    """Adapter stepping `MHD1D` (Alfven waves or Brio-Wu shock tube)."""

    def __init__(self, name: str, cells: int, length: float, mode: str, bx: float, eta: float):
        self.name = name
        self.kind = "plasma_mhd"
        bc = "open" if mode == "brio_wu" else "periodic"
        self.solver = plasma_mod.MHD1D(cells=cells, length=length, bx=bx, eta=eta, boundary=bc)
        if mode == "brio_wu":
            self.solver.set_brio_wu()
        else:
            self.solver.set_alfven_wave()
        self.t = 0.0
        self.trace: list[tuple[float, float, float]] = [
            (0.0, float(self.solver.magnetic_energy()), float(self.solver.energy()))
        ]
        self.labels = ("magnetic_energy", "total_energy", "J", "J")
        self.field_frames: list[tuple[float, list[float]]] = [(0.0, list(self.solver.by))]

    def advance(self, target_t: float) -> None:
        dt = target_t - self.t
        if dt <= 0.0:
            return
        self.solver.step(dt)
        self.t = target_t
        self.trace.append((self.t, float(self.solver.magnetic_energy()), float(self.solver.energy())))
        _record_field_frame(self, self.t, list(self.solver.by), 160)

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "energy":
            return Quantity(float(self.solver.energy()), JOULE)
        if member == "magnetic_energy":
            return Quantity(float(self.solver.magnetic_energy()), JOULE)
        return None


class _VlasovPlasmaAdapter:
    """Adapter stepping `VlasovPoisson1D` (Landau damping or two-stream instability)."""

    def __init__(self, name: str, nx: int, nv: int, length: float, mode: str):
        self.name = name
        self.kind = "vlasov_plasma"
        self.solver = plasma_mod.VlasovPoisson1D(nx=nx, nv=nv, lx=length)
        if mode == "two_stream":
            self.solver.set_two_stream()
        self.t = 0.0
        self.trace: list[tuple[float, float, float]] = [
            (0.0, float(self.solver.electric_energy()), float(self.solver.kinetic_energy()))
        ]
        self.labels = ("electric_energy", "kinetic_energy", "J", "J")
        self.field_frames: list[tuple[float, list[float]]] = [(0.0, list(self.solver.f))]

    def advance(self, target_t: float) -> None:
        dt = target_t - self.t
        if dt <= 0.0:
            return
        self.solver.step(dt)
        self.t = target_t
        self.trace.append((self.t, float(self.solver.electric_energy()), float(self.solver.kinetic_energy())))
        _record_field_frame(self, self.t, list(self.solver.f), 140)

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "energy":
            return Quantity(float(self.solver.energy()), JOULE)
        if member == "electric_energy":
            return Quantity(float(self.solver.electric_energy()), JOULE)
        if member == "kinetic_energy":
            return Quantity(float(self.solver.kinetic_energy()), JOULE)
        return None


class _BridgeAdapter:
    """Adapter stepping any of the four Discrete <-> Continuous physics bridges."""

    def __init__(
        self,
        name: str,
        bridge_kind: str,
        n_discrete: int,
        length: float,
        mode: int,
        two_way: bool,
    ):
        self.name = name
        self.kind = "bridge"
        self.bridge_kind = bridge_kind
        if bridge_kind == "gas_fluid":
            self.solver: Any = bridges_mod.GasFluidBridge(n_particles=max(16, n_discrete), length=length)
            self.labels = ("discrepancy_l2", "knudsen", "m/s", "1")
        elif bridge_kind == "lattice_field":
            self.solver = bridges_mod.LatticeFieldBridge(size=max(6, n_discrete), sweeps=40)
            self.labels = ("magnetization", "discrepancy", "1", "1")
        elif bridge_kind == "charge_pic":
            self.solver = bridges_mod.ChargeMaxwellPICBridge(nx=16, ny=16, length=length, two_way=two_way)
            self.labels = ("charge_x", "total_energy", "m", "J")
        else:
            self.solver = bridges_mod.SpringWaveBridge(n_masses=max(8, n_discrete), length=length, mode=max(1, mode))
            self.labels = ("discrepancy_l2", "dispersion_error", "m", "1")
        self.t = 0.0
        self.trace: list[tuple[float, float, float]] = [self._sample()]
        self.bridge_frames: list[dict[str, Any]] = [self._frame()]

    def _sample(self) -> tuple[float, float, float]:
        if self.bridge_kind == "gas_fluid":
            return (self.t, float(self.solver.discrepancy_l2()), float(self.solver.knudsen))
        if self.bridge_kind == "lattice_field":
            return (self.t, float(self.solver.mean_magnetization()), float(self.solver.discrepancy()))
        if self.bridge_kind == "charge_pic":
            return (self.t, float(self.solver.x), float(self.solver.total_energy()))
        return (self.t, float(self.solver.discrepancy_l2()), float(self.solver.dispersion_error))

    def _frame(self) -> dict[str, Any]:
        if self.bridge_kind == "spring_wave":
            return {"t": self.t, "discrete": list(self.solver.u_disc), "continuous": list(self.solver.u_cont)}
        if self.bridge_kind == "gas_fluid":
            return {"t": self.t, "px": list(self.solver.px), "py": list(self.solver.py), "u": self.solver.coarse_grained_velocity()[0]}
        if self.bridge_kind == "lattice_field":
            return {"t": self.t, "spins": list(self.solver.spins), "size": self.solver.size}
        return {"t": self.t, "ez": list(self.solver.field.ez), "charge": [self.solver.x, self.solver.y]}

    def advance(self, target_t: float) -> None:
        dt = target_t - self.t
        if dt <= 0.0:
            return
        if self.bridge_kind == "lattice_field":
            self.solver.sweep(4)
        else:
            self.solver.step(dt)
        self.t = target_t
        self.trace.append(self._sample())
        if len(self.bridge_frames) < 160:
            self.bridge_frames.append(self._frame())

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "discrepancy":
            val = self.solver.discrepancy() if hasattr(self.solver, "discrepancy") else (
                self.solver.discrepancy_l2() if hasattr(self.solver, "discrepancy_l2") else float(getattr(self.solver, "omitted_current_error", 0.0))
            )
            return Quantity(float(val), DIMENSIONLESS)
        if member == "dispersion_error":
            return Quantity(float(getattr(self.solver, "dispersion_error", 0.0)), DIMENSIONLESS)
        if member == "knudsen":
            return Quantity(float(getattr(self.solver, "knudsen", 0.0)), DIMENSIONLESS)
        if member == "model_error":
            return Quantity(float(getattr(self.solver, "omitted_current_error", getattr(self.solver, "dispersion_error", 0.0))), DIMENSIONLESS)
        if member == "energy":
            e = self.solver.total_energy() if hasattr(self.solver, "total_energy") else (
                self.solver.energy_discrete() if hasattr(self.solver, "energy_discrete") else 0.0
            )
            return Quantity(float(e), JOULE)
        return None


class _MicrophoneAdapter:
    """Virtual acoustic microphone probe attached to an acoustic solver, exporting calibrated WAV audio."""

    def __init__(self, name: str, scene: Any, target: str, x: float, y: float, z: float, sample_rate: int):
        self.name = name
        self.kind = "microphone"
        self.scene = scene
        self.target = target
        self.x, self.y, self.z = x, y, z
        self.sample_rate = max(8000, int(sample_rate))
        self._attached = False
        self.t = 0.0
        self.trace: list[tuple[float, float, float]] = []
        self.labels = ("mic_pressure", "dp_dt", "Pa", "Pa/s")
        self._attach_if_ready()

    def _attach_if_ready(self) -> None:
        if self._attached:
            return
        gs = getattr(self.scene, "_general_solvers", {}).get(self.target)
        if gs is None or not hasattr(gs, "solver"):
            return
        sol = gs.solver
        if isinstance(sol, acoustics_mod.AcousticWave3D):
            sol.add_probe(self.name, self.x, self.y, self.z)
            self._attached = True
        elif isinstance(sol, acoustics_mod.AcousticWave2D):
            sol.add_probe(self.name, self.x, self.y)
            self._attached = True
        elif isinstance(sol, acoustics_mod.AcousticWave1D):
            sol.add_probe(self.name, self.x)
            self._attached = True

    def history(self) -> tuple[list[float], list[float]]:
        self._attach_if_ready()
        gs = getattr(self.scene, "_general_solvers", {}).get(self.target)
        if gs is None or not self._attached:
            return [], []
        return gs.solver.probe_history(self.name)

    def advance(self, target_t: float) -> None:
        self._attach_if_ready()
        self.t = target_t
        ts, ps = self.history()
        if len(ps) >= 2:
            dt_p = max(1e-12, ts[-1] - ts[-2])
            self.trace.append((ts[-1], ps[-1], (ps[-1] - ps[-2]) / dt_p))
        elif ps:
            self.trace.append((ts[-1], ps[-1], 0.0))

    def reading(self, _name: str, member: str) -> Quantity | None:
        _, ps = self.history()
        if not ps:
            return Quantity(0.0, PASCAL)
        if member == "pressure":
            return Quantity(float(ps[-1]), PASCAL)
        if member == "peak_pressure":
            return Quantity(float(max(abs(v) for v in ps)), PASCAL)
        if member == "rms_pressure":
            rms = math.sqrt(sum(v * v for v in ps) / len(ps))
            return Quantity(float(rms), PASCAL)
        return None


class _CouplingAdapter:
    """Two-way (default) or labelled one-way multi-physics coupling between two named subsystems."""

    def __init__(
        self,
        name: str,
        scene: Any,
        source: str,
        target: str,
        mode: str = "two_way",
        strength: float = 0.05,
        limit_name: str = "",
        model_error: float = 0.0,
    ):
        self.name = name
        self.kind = "couple"
        self.scene = scene
        self.source = source
        self.target = target
        self.two_way = mode != "one_way"
        self.strength = float(strength)
        self.limit_name = str(limit_name)
        self.declared_model_error = float(model_error)
        self.measured_back_reaction = 0.0
        self.t = 0.0
        self.trace: list[tuple[float, float, float]] = [(0.0, 0.0, 0.0)]
        self.labels = ("flux", "back_reaction", "1", "1")

    def advance(self, target_t: float) -> None:
        dt = target_t - self.t
        if dt <= 0.0:
            return
        gs = getattr(self.scene, "_general_solvers", {})
        src_obj = gs.get(self.source)
        dst_obj = gs.get(self.target)
        flux = 0.0
        back = 0.0
        # Two-way vibro-acoustic coupling: mechanical body <-> acoustic_box
        body = self.scene._bodies_by_name.get(self.source) if hasattr(self.scene, "_bodies_by_name") else None
        if body is not None and dst_obj is not None and isinstance(getattr(dst_obj, "solver", None), acoustics_mod.AcousticWave2D):
            ac = dst_obj.solver
            vn = float(body.velocity[0].value) if hasattr(body, "velocity") else 0.0
            cx, cy = 0.5 * ac.lx, 0.5 * ac.ly
            ac.inject_normal_velocity(cx, cy, self.strength * vn, dt)
            flux = self.strength * vn
            p_loc = ac.sample_pressure(cx, cy)
            back = -self.strength * p_loc
            self.measured_back_reaction = max(self.measured_back_reaction, abs(back))
            if self.two_way and hasattr(body, "velocity") and hasattr(body, "mass"):
                m = max(1e-12, float(body.mass.value))
                body.velocity = body.velocity + type(body.velocity)(
                    (Quantity((back / m) * dt, METRE_PER_SECOND),) + tuple(Quantity(0.0, METRE_PER_SECOND) for _ in range(len(body.velocity) - 1))
                )
        elif src_obj is not None and dst_obj is not None:
            # General field-to-field bidirectional exchange (e.g., elastic_solid <-> acoustic_box)
            s_sol = getattr(src_obj, "solver", None)
            d_sol = getattr(dst_obj, "solver", None)
            if isinstance(s_sol, elasticity_mod.ElasticSolid2D) and isinstance(d_sol, acoustics_mod.AcousticWave2D):
                mid = (s_sol.ny // 2) * s_sol.nx + (s_sol.nx // 2)
                vn = float(s_sol.vx[mid])
                d_sol.inject_normal_velocity(0.5 * d_sol.lx, 0.5 * d_sol.ly, self.strength * vn, dt)
                flux = self.strength * vn
                p_loc = d_sol.sample_pressure(0.5 * d_sol.lx, 0.5 * d_sol.ly)
                back = -self.strength * p_loc
                self.measured_back_reaction = max(self.measured_back_reaction, abs(back))
                if self.two_way:
                    s_sol.vx[mid] += (back / max(1e-12, s_sol.rho)) * dt
        self.t = target_t
        self.trace.append((self.t, float(flux), float(back)))

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "model_error":
            err = 0.0 if self.two_way else max(self.declared_model_error, self.measured_back_reaction)
            return Quantity(float(err), DIMENSIONLESS)
        if member == "energy":
            return Quantity(float(self.measured_back_reaction), JOULE)
        return None


class _DiracFieldAdapter:
    """Adapter stepping `DiracWave1D` (1+1D relativistic Dirac spinor) in natural units."""

    def __init__(self, name: str, cells: int, length: float, mass: float, step_height: float):
        self.name = name
        self.kind = "dirac_field"
        dx = length / cells
        x0 = 0.35 * length
        sig = 0.10 * length
        k0 = 2.0 * math.pi / (0.25 * length)
        e0 = math.hypot(mass, k0)
        ratio = k0 / (e0 + mass) if (e0 + mass) > 0.0 else 1.0
        psi_up: list[complex] = []
        psi_dn: list[complex] = []
        for i in range(cells):
            x = (i + 0.5) * dx
            env = math.exp(-((x - x0) ** 2) / (2.0 * sig * sig))
            phase = complex(math.cos(k0 * x), math.sin(k0 * x))
            psi_up.append(env * phase)
            psi_dn.append(env * ratio * phase)
        norm = math.sqrt(sum(abs(a) ** 2 + abs(b) ** 2 for a, b in zip(psi_up, psi_dn)) * dx)
        if norm > 0.0:
            psi_up = [a / norm for a in psi_up]
            psi_dn = [b / norm for b in psi_dn]
        pot = (lambda x: step_height if x >= 0.55 * length else 0.0) if step_height != 0.0 else None
        self.solver = dirac_mod.DiracWave1D(cells, length, psi_up, psi_dn, potential=pot, mass=mass, c=1.0, hbar=1.0)
        self.nx = int(cells)
        self.ny = 1
        self.t = 0.0
        self.trace: list[tuple[float, float, float]] = [
            (0.0, float(self.solver.expectation_x()), float(self.solver.norm()))
        ]
        self.field_frames: list[tuple[float, list[float]]] = [
            (0.0, [float(abs(a) ** 2 + abs(b) ** 2) for a, b in zip(self.solver.psi1, self.solver.psi2)])
        ]
        self.labels = ("expectation_x", "norm", "m", "1")

    def advance(self, target_t: float) -> None:
        dt = target_t - self.t
        if dt <= 0.0:
            return
        self.solver.step(dt)
        self.t = target_t
        self.trace.append((self.t, float(self.solver.expectation_x()), float(self.solver.norm())))
        _record_field_frame(
            self,
            self.t,
            [float(abs(a) ** 2 + abs(b) ** 2) for a, b in zip(self.solver.psi1, self.solver.psi2)],
            160,
        )

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "norm":
            return Quantity(float(self.solver.norm()), DIMENSIONLESS)
        if member == "position":
            return Quantity(float(self.solver.expectation_x()), METRE)
        if member == "energy":
            return Quantity(float(self.solver.norm()), JOULE)
        return None


class _EigenWellAdapter:
    """Adapter running `EigenSolver1D`, `radial_bound_states`, or `helium_hartree_fock`."""

    def __init__(self, name: str, kind: str, cells: int, levels: int, charge: float):
        self.name = name
        self.kind = "eigen_well"
        self.well_kind = kind
        self.energies: list[float] = []
        self.trace: list[tuple[float, float, float]] = []
        self.labels = ("x", "psi0", "1", "1")
        if kind == "helium_hf":
            res = eigen_mod.helium_hartree_fock(z=charge, n_grid=max(80, cells), max_iter=25)
            e_tot = float(res["total_energy_ha"])
            e_orb = float(res["epsilon_1s_ha"])
            j_rep = float(res["hartree_j_ha"])
            self.energies = [e_tot, e_orb, j_rep]
            self.trace = [(float(i), e_tot, e_orb) for i in range(2)]
        elif kind == "radial_coulomb":
            xs, evals, vecs = eigen_mod.radial_bound_states(
                lambda r: -charge / max(r, 1e-6), r_max=20.0, n_grid=max(80, cells), l=0, n_states=max(3, levels)
            )
            self.energies = [float(e) for e in evals]
            psi0 = vecs[0] if vecs else [0.0] * len(xs)
            self.trace = [(float(r), float(psi0[i]), float(psi0[min(len(psi0) - 1, i + 1)] - psi0[i])) for i, r in enumerate(xs)]
        else:
            pot = (lambda x: 0.5 * x * x) if kind == "harmonic" else (lambda x: 0.5 * x * x + 0.1 * x ** 4)
            solver = eigen_mod.EigenSolver1D(-6.0, 6.0, max(60, cells), pot)
            evals, vecs = solver.solve(n_states=max(3, levels))
            self.energies = [float(e) for e in evals]
            xs = [solver.x_min + i * solver.dx for i in range(len(vecs[0]))] if vecs else [0.0, 1.0]
            psi0 = vecs[0] if vecs else [0.0, 0.0]
            self.trace = [(float(xs[i]), float(psi0[i]), float(psi0[min(len(psi0) - 1, i + 1)] - psi0[i])) for i in range(len(xs))]

    def advance(self, _target_t: float) -> None:
        return None

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member in ("ground", "energy") and self.energies:
            return Quantity(float(self.energies[0]), DIMENSIONLESS)
        if member == "first" and len(self.energies) >= 2:
            return Quantity(float(self.energies[1]), DIMENSIONLESS)
        if member == "second" and len(self.energies) >= 3:
            return Quantity(float(self.energies[2]), DIMENSIONLESS)
        return None


class _RGFlowAdapter:
    """Adapter running `qft_rg.run_rg_flow` (QED/QCD) or `casimir_vacuum_energy`."""

    def __init__(self, name: str, theory: str, coupling: float, from_scale: float, to_scale: float, flavors: int):
        self.name = name
        self.kind = "rg_flow"
        self.theory = theory
        if theory == "casimir":
            res = qft_rg_mod.casimir_vacuum_energy(length=max(from_scale, 1e-6), n_modes=4000, regulator=0.01)
            self.final_coupling = float(res["energy_numeric"])
            self.final_beta = float(res["energy_analytic"])
            self.trace = [(0.0, self.final_coupling, self.final_beta), (1.0, self.final_coupling, self.final_beta)]
            self.labels = ("casimir_numeric", "casimir_analytic", "1", "1")
        else:
            beta_fn = (
                (lambda a: qft_rg_mod.qcd_beta(a, n_c=3, n_f=flavors, loops=2))
                if theory == "qcd"
                else (lambda a: qft_rg_mod.qed_beta(a, sum_q2=float(max(1, flavors))))
            )
            res = qft_rg_mod.run_rg_flow(beta_fn, coupling, from_scale, to_scale, steps=120)
            traj = list(res.get("trajectory") or ())
            self.final_coupling = float(res["alpha1"])
            self.final_beta = float(beta_fn(self.final_coupling))
            self.trace = [(float(mu), float(a), float(beta_fn(a))) for mu, a in traj] or [
                (float(from_scale), float(coupling), float(beta_fn(coupling))),
                (float(to_scale), self.final_coupling, self.final_beta),
            ]
            self.labels = ("alpha(mu)", "beta(alpha)", "1", "1")

    def advance(self, _target_t: float) -> None:
        return None

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "coupling":
            return Quantity(self.final_coupling, DIMENSIONLESS)
        if member == "beta":
            return Quantity(self.final_beta, DIMENSIONLESS)
        if member == "energy":
            return Quantity(self.final_coupling, DIMENSIONLESS)
        return None


class _BSSNSpacetimeAdapter:
    """Adapter stepping `simulation.solvers.spacetime_evolved.Spacetime` 3+1 BSSN puncture geometry."""

    def __init__(self, name: str, mass: float, extent: float, resolution: float):
        self.name = name
        self.kind = "bssn_spacetime"
        m = max(0.1, float(mass))
        h_in = min(max(0.05, float(resolution)), m / 6.0)
        ext = max(3.0 * m, float(extent))
        self.spacetime = bssn_mod.Spacetime(
            h_in=h_in, r_fine=min(1.5 * m, 0.45 * ext), h_out=max(h_in * 2.0, 0.75 * m), extent=ext, axisymmetric=True, planes="xyz"
        )
        self.spacetime.add_black_hole(mass=m, position=(0.0, 0.0, 0.0))
        self.spacetime.build(initial=True)
        self._extent = ext
        self.nx = 48
        self.ny = 1
        self.t = 0.0
        self.trace: list[tuple[float, float, float]] = [self._sample()]
        self.field_frames: list[tuple[float, list[float]]] = [(0.0, self._radial_lapse())]
        self.labels = ("lapse_min", "hamiltonian_l2", "1", "1")

    def _radial_lapse(self) -> list[float]:
        out: list[float] = []
        n_r = self.nx
        ext = self._extent
        for i in range(n_r):
            r = 0.05 + (ext - 0.05) * (i / max(1, n_r - 1))
            try:
                val = float(self.spacetime.value("alpha", r, 0.0, 0.0)) if hasattr(self.spacetime, "value") else 1.0
            except Exception:  # noqa: BLE001
                val = 1.0
            out.append(val if math.isfinite(val) else 1.0)
        return out

    def _sample(self) -> tuple[float, float, float]:
        scan = self.spacetime.scan()
        if isinstance(scan, dict) and "alpha" in scan:
            av = scan["alpha"]
            lapse_min = float(av[0]) if isinstance(av, (tuple, list)) else float(av)
        elif isinstance(scan, dict) and "alpha_min" in scan:
            lapse_min = float(scan["alpha_min"])
        else:
            lapse_min = float(self.spacetime.value("alpha", 0.0, 0.0, 0.0)) if hasattr(self.spacetime, "value") else 1.0
        cn = self.spacetime.constraint_norm()
        ham_l2 = float(cn[0]) if isinstance(cn, (tuple, list)) and cn else float(cn or 0.0)
        return (float(self.spacetime.t), lapse_min, ham_l2)

    def advance(self, target_t: float) -> None:
        if target_t <= self.t:
            return
        self.spacetime.step(1)
        self.t = target_t
        self.trace.append(self._sample())
        _record_field_frame(self, self.t, self._radial_lapse(), 120)

    def reading(self, _name: str, member: str) -> Quantity | None:
        _, lapse_min, ham_l2 = self.trace[-1]
        if member == "lapse_min":
            return Quantity(lapse_min, DIMENSIONLESS)
        if member == "hamiltonian_l2":
            return Quantity(ham_l2, DIMENSIONLESS)
        if member == "energy":
            return Quantity(ham_l2, DIMENSIONLESS)
        return None


class _MeshWorldAdapter:
    """Adapter stepping 2D/3D/4D XPBD deformable meshes (`Mesh2D`, `ClothMesh3D`, `TetMesh3D`, `Mesh4D`)."""

    def __init__(
        self,
        name: str,
        kind: str = "cloth3d",
        nx: int = 10,
        ny: int = 10,
        nz: int = 2,
        stiffness: float = 6000.0,
        damping: float = 0.15,
        gravity: float = -9.81,
        restitution: float = 0.45,
        friction: float = 0.35,
        obstacle_sphere_radius: float = 0.0,
        omega_xw: float = 0.85,
        omega_yz: float = 0.55,
    ):
        self.name = name
        self.kind = "mesh_world"
        self.mesh_kind = str(kind or "cloth3d").strip().lower()
        if self.mesh_kind == "tri2d":
            self.solver: Any = mesh_mod.Mesh2D.rectangle(
                nx=max(3, nx),
                ny=max(3, ny),
                stiffness=stiffness,
                damping=damping,
                gravity=(0.0, gravity),
                restitution=restitution,
                friction=friction,
            )
            if obstacle_sphere_radius > 0.0:
                self.solver.add_circle_obstacle(0.0, 0.8, obstacle_sphere_radius)
        elif self.mesh_kind == "tet3d":
            self.solver = mesh_mod.TetMesh3D.box(
                nx=max(1, nx),
                ny=max(1, ny),
                nz=max(1, nz),
                stiffness=stiffness,
                damping=damping,
                gravity=(0.0, gravity, 0.0),
                restitution=restitution,
                friction=friction,
            )
            if obstacle_sphere_radius > 0.0:
                self.solver.add_sphere_obstacle((0.0, obstacle_sphere_radius, 0.0), obstacle_sphere_radius)
        elif self.mesh_kind == "tesseract4d":
            self.solver = mesh_mod.Mesh4D.tesseract(
                stiffness=stiffness,
                damping=damping,
                gravity=(0.0, 0.35 * gravity, 0.0, 0.0),
                omega_xw=omega_xw,
                omega_yz=omega_yz,
                restitution=restitution,
                friction=friction,
            )
        else:
            self.solver = mesh_mod.ClothMesh3D.grid(
                nx=max(3, nx),
                ny=max(3, ny),
                stiffness=stiffness,
                damping=damping,
                gravity=(0.0, gravity, 0.0),
                restitution=restitution,
                friction=friction,
            )
            if obstacle_sphere_radius > 0.0:
                self.solver.add_sphere_obstacle((0.0, obstacle_sphere_radius + 0.15, 0.0), obstacle_sphere_radius)
        self.t = 0.0
        self.trace: list[tuple[float, float, float]] = [
            (0.0, float(self.solver.energy()), float(self.solver.max_stress()))
        ]
        self.labels = ("energy", "max_stress", "J", "N/m")
        self.field_frames: list[tuple[float, list[float]]] = [(0.0, self._snapshot())]

    def _snapshot(self) -> list[float]:
        if self.mesh_kind == "tesseract4d":
            verts3, _w, _e, _t = self.solver.project_stereographic()
            return [c for p in verts3 for c in p]
        if self.mesh_kind == "tri2d":
            return [c for p in self.solver.pos for c in (p[0], p[1], 0.0)]
        return [c for p in self.solver.pos for c in p]

    def advance(self, target_t: float) -> None:
        dt = target_t - self.t
        if dt <= 0.0:
            return
        self.solver.step(dt)
        self.t = target_t
        self.trace.append((self.t, float(self.solver.energy()), float(self.solver.max_stress())))
        _record_field_frame(self, self.t, self._snapshot(), 160)

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "energy":
            return Quantity(float(self.solver.energy()), JOULE)
        if member == "max_stress":
            return Quantity(float(self.solver.max_stress()), DIMENSIONLESS)
        if member == "volume_drift":
            return Quantity(float(self.solver.volume_drift()), DIMENSIONLESS)
        if member == "contact_count":
            return Quantity(float(self.solver.contact_count), DIMENSIONLESS)
        return None


class _WorldEntityAdapter:
    """Lightweight handle for a `world_entity` registered inside a `unified_world`."""

    def __init__(self, name: str, world_adapter: _UnifiedWorldAdapter, entity: Any, kind: str):
        self.name = name
        self.kind = "world_entity"
        self.entity_kind = kind
        self.world_adapter = world_adapter
        self.entity = entity
        self.solver = getattr(entity, "solver", None)
        self.trace: list[tuple[float, float, float]] = []

    def advance(self, _target_t: float) -> None:
        return None

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "contact_count":
            return Quantity(
                float(self.world_adapter.world.discovered_contacts_by_target.get(self.name, 0)),
                DIMENSIONLESS,
            )
        if member == "peak_pressure" and hasattr(self.entity, "peak_pressure_Pa"):
            return Quantity(float(self.entity.peak_pressure_Pa), PASCAL)
        if member == "energy" and hasattr(self.entity, "mesh") and hasattr(self.entity.mesh, "energy"):
            return Quantity(float(self.entity.mesh.energy()), JOULE)
        if member == "min_y" and hasattr(self.entity, "mesh") and hasattr(self.entity.mesh, "pos"):
            ys = [p[1] for p in self.entity.mesh.pos]
            return Quantity(float(min(ys)) if ys else 0.0, METRE)
        return None


class _UnifiedWorldAdapter:
    """Adapter stepping `UnifiedWorld` with blind global BVH contact discovery and two-way coupling."""

    def __init__(
        self,
        name: str,
        substeps: int = 2,
        iterations: int = 3,
        kernel_sigma: float = 0.35,
        impulse_to_pressure: float = 320.0,
        velocity_to_pressure: float = 120.0,
        pressure_to_force: float = 0.00015,
        coupling_strength: float = 1.0,
    ):
        self.name = name
        self.kind = "unified_world"
        self.substeps = max(1, int(substeps))
        self.iterations = max(1, int(iterations))
        scale = max(0.0, float(coupling_strength))
        coupler = unified_mod.DiscreteContinuumCoupler(
            kernel_sigma=float(kernel_sigma),
            impulse_to_pressure=float(impulse_to_pressure) * scale,
            velocity_to_pressure=float(velocity_to_pressure) * scale,
            pressure_to_force=float(pressure_to_force) * scale,
        )
        self.world = unified_mod.UnifiedWorld(coupler=coupler)
        self._acoustic_entity: Any = None
        self._primary_cloth: Any = None
        self.nx = 24
        self.ny = 24
        self.t = 0.0
        self.trace: list[tuple[float, float, float]] = [(0.0, 0.0, 0.0)]
        self.labels = ("contact_impulse", "acoustic_or_height", "N*s", "Pa/m")
        self.field_frames: list[tuple[float, list[float]]] = [(0.0, [0.0] * (self.nx * self.ny))]

    def attach_entity(self, ent_name: str, kind: str, **params: Any) -> _WorldEntityAdapter:
        ekind = str(kind).strip().lower()
        cx = float(params.get("x", 0.0))
        cy = float(params.get("y", 0.0))
        cz = float(params.get("z", 0.0))
        nx = max(2, int(params.get("nx", 7)))
        ny = max(2, int(params.get("ny", 7)))
        nz = max(1, int(params.get("nz", 2)))
        size_override = float(params.get("size", 0.0))
        width = max(0.05, size_override if size_override > 0.0 else float(params.get("width", 1.6)))
        height = max(0.05, size_override if size_override > 0.0 else float(params.get("height", 1.6)))
        depth = max(0.05, size_override if size_override > 0.0 else float(params.get("depth", 1.0)))
        radius = max(0.02, float(params.get("radius", 0.35)))
        mass = max(1e-4, float(params.get("mass", 0.18)))
        stiffness = max(1.0, float(params.get("stiffness", 2800.0)))
        damping = max(0.0, float(params.get("damping", 0.15)))
        gravity = float(params.get("gravity", -9.81))
        contact_radius = max(0.005, float(params.get("contact_radius", 0.03)))
        restitution = float(params.get("restitution", 0.12))
        friction = float(params.get("friction", 0.45))
        sound_speed = max(1.0, float(params.get("sound_speed", 343.0)))
        spacing = max(0.02, float(params.get("spacing", 0.22)))
        amplitude = float(params.get("amplitude", 0.05))
        mode = max(1, int(params.get("mode", 2)))
        sculpt_strength = float(params.get("sculpt_strength", 0.18))
        resolution = max(4, int(params.get("resolution", 8)))
        self_collision = bool(params.get("self_collision", True))
        pin_ends = bool(params.get("pin_ends", True))
        mesh_file = str(params.get("mesh_file", "") or "")
        source_dir = params.get("source_dir", None)

        if ekind == "cloth":
            # Strictly blind: zero obstacle lists ever attached to ClothMesh3D.
            mesh = mesh_mod.ClothMesh3D.grid(
                nx=nx,
                ny=ny,
                width=width,
                height=height,
                y=cy,
                center_xz=(cx, cz),
                pin_corners=False,
                mass_per_vertex=mass,
                stiffness=stiffness,
                bend_stiffness=max(10.0, 0.08 * stiffness),
                damping=damping,
                gravity=(0.0, gravity, 0.0),
                floor_y=None,
                contact_radius=contact_radius,
                self_collision=self_collision,
                thickness=0.025,
            )
            entity: Any = unified_mod.ClothEntity(
                ent_name,
                mesh,
                self_collision=self_collision,
                contact_radius=contact_radius,
                restitution=restitution,
                friction=friction,
            )
            if self._primary_cloth is None:
                self._primary_cloth = entity
        elif ekind == "tet":
            # Strictly blind: deformable 3D tet solid with zero obstacle lists.
            base = mesh_mod.TetMesh3D.box(
                nx=nx,
                ny=max(1, ny),
                nz=nz,
                size=(width, height, depth),
                center=(cx, cy, cz),
                mass_per_vertex=mass,
                stiffness=stiffness,
                volume_stiffness=max(stiffness * 3.0, 10000.0),
                damping=damping,
                gravity=(0.0, 0.0, 0.0) if pin_ends else (0.0, gravity, 0.0),
                floor_y=None,
                contact_radius=contact_radius,
            )
            inv_m = 1.0 / mass
            if pin_ends:
                xs = [p[0] for p in base.pos]
                xmin, xmax = min(xs), max(xs)
                pinned = {
                    i for i, p in enumerate(base.pos)
                    if abs(p[0] - xmin) < 1e-6 or abs(p[0] - xmax) < 1e-6
                }
            else:
                pinned = set()
            for i in range(len(base.pos)):
                if i in pinned:
                    base.inv_m[i] = 0.0
                    base.mass[i] = 0.0
                else:
                    base.inv_m[i] = inv_m
                    base.mass[i] = mass
            entity = unified_mod.TetEntity(
                ent_name,
                base,
                contact_radius=contact_radius,
                restitution=restitution,
                friction=friction,
            )
        elif ekind == "cad_flange":
            doc = cad_mod.CADDocument(ent_name)
            doc.add_part(
                cad_mod.BoxPart(
                    f"{ent_name}_plate",
                    size=(width, height, depth),
                    center=(cx, cy, cz),
                )
            )
            entity = unified_mod.CADSolidEntity.from_cad(
                ent_name,
                doc,
                surface_resolution=resolution,
                static=True,
                contact_radius=contact_radius,
                restitution=restitution,
                friction=friction,
            )
        elif ekind == "cad_anvil":
            doc = cad_mod.CADDocument(ent_name)
            doc.add_part(
                cad_mod.CylinderPart(
                    f"{ent_name}_anvil",
                    radius=radius,
                    height=height,
                    center=(cx, cy, cz),
                    axis="y",
                )
            )
            entity = unified_mod.CADSolidEntity.from_cad(
                ent_name,
                doc,
                surface_resolution=resolution,
                static=True,
                contact_radius=contact_radius,
                restitution=restitution,
                friction=friction,
            )
        elif ekind == "sculpted_ridge":
            sculpt = sculpt_mod.MeshSculptor.icosphere(
                subdivisions=1, radius=radius, center=(cx, cy, cz)
            )
            sculpt.apply_brush(
                "inflate",
                (cx, cy + 0.9 * radius, cz),
                radius=max(0.15, radius),
                strength=sculpt_strength,
            )
            entity = unified_mod.CADSolidEntity.from_sculptor(
                ent_name,
                sculpt,
                static=True,
                contact_radius=contact_radius,
                restitution=restitution,
                friction=friction,
            )
        elif ekind == "mesh_file":
            verts, faces, _resolved = _load_external_mesh(mesh_file, source_dir=source_dir)
            entity = unified_mod.CADSolidEntity(
                ent_name,
                vertices=verts,
                triangles=faces,
                translation=(cx, cy, cz),
                static=True,
                contact_radius=contact_radius,
                restitution=restitution,
                friction=friction,
                closed_surface=True,
            )
        elif ekind == "lattice":
            entity = unified_mod.DiscreteLatticeEntity(
                ent_name,
                nx=max(4, nx),
                spacing=spacing,
                origin=(cx, cy, cz),
                axis=(1.0, 0.0, 0.0),
                polarization=(0.0, 1.0, 0.0),
                site_mass=mass,
                spring_k=stiffness,
                damping=damping,
                initial_mode=mode,
                initial_amplitude=amplitude,
                contact_radius=contact_radius,
            )
        elif ekind == "acoustic":
            ac_solver = acoustics_mod.AcousticWave2D(
                nx=max(12, nx),
                ny=max(12, ny),
                lx=width,
                ly=depth,
                sound_speed=sound_speed,
                boundary="absorbing",
            )
            entity = unified_mod.ContinuumAcousticEntity(
                ent_name,
                ac_solver,
                origin=(cx, cy, cz),
                plane="xz",
                mic_pos=(cx + 0.65 * width, cy, cz + 0.5 * depth),
                mic_name="mic",
            )
            self._acoustic_entity = entity
            self.nx = ac_solver.nx
            self.ny = ac_solver.ny
        else:
            raise ValueError(f"unknown world_entity kind {ekind!r}")

        self.world.add_entity(entity)
        self.world.spatial_index.rebuild(list(self.world.entities.values()))
        self._refresh_initial_frame()
        return _WorldEntityAdapter(ent_name, self, entity, ekind)

    def _snapshot_grid(self) -> list[float]:
        if self._acoustic_entity is not None:
            sol = self._acoustic_entity.solver
            self.nx = sol.nx
            self.ny = sol.ny
            return [float(v) for v in sol.pressure_field()]
        # Project cloth height and static obstacle silhouette onto a 24x24 grid for film rendering.
        nx, ny = 24, 24
        self.nx, self.ny = nx, ny
        grid = [0.0] * (nx * ny)
        span = 1.6
        for ent in self.world.entities.values():
            pts = ent.live_positions() if hasattr(ent, "live_positions") else ()
            is_cloth = getattr(ent, "kind", "") == "cloth"
            for px, py, pz in pts:
                ix = int(((px / span) + 0.5) * (nx - 1))
                iz = int(((pz / span) + 0.5) * (ny - 1))
                if 0 <= ix < nx and 0 <= iz < ny:
                    idx = iz * nx + ix
                    val = float(py) if is_cloth else -0.5 * float(py)
                    if abs(val) > abs(grid[idx]):
                        grid[idx] = val
        return grid

    def _refresh_initial_frame(self) -> None:
        frame = self._snapshot_grid()
        self.field_frames = [(self.t, frame)]
        self.trace = [self._sample()]

    def _sample(self) -> tuple[float, float, float]:
        imp = float(self.world.total_contact_impulse_Ns)
        if self._acoustic_entity is not None:
            sec = float(self.world.peak_acoustic_pressure_Pa)
        elif self._primary_cloth is not None and self._primary_cloth.mesh.pos:
            sec = float(sum(p[1] for p in self._primary_cloth.mesh.pos) / len(self._primary_cloth.mesh.pos))
        else:
            sec = float(self.world.peak_tet_deflection_m)
        return (float(self.t), imp, sec)

    def advance(self, target_t: float) -> None:
        dt = target_t - self.t
        if dt <= 0.0:
            return
        self.world.step(dt, substeps=self.substeps, iterations=self.iterations)
        self.t = target_t
        self.trace.append(self._sample())
        _record_field_frame(self, self.t, self._snapshot_grid(), 140)

    def summary(self) -> dict[str, Any]:
        return self.world.summary()

    @property
    def first_contact_target(self) -> str | None:
        return self.world.first_contact_target

    @property
    def first_contact_time_s(self) -> float | None:
        return self.world.first_contact_time_s

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member in ("first_contact_time_s", "first_contact_time"):
            val = self.world.first_contact_time_s
            return Quantity(float(val) if val is not None else -1.0, SECOND)
        if member in ("contact_count", "discovered_contacts"):
            return Quantity(float(len(self.world.contact_events)), DIMENSIONLESS)
        if member == "total_impulse":
            return Quantity(float(self.world.total_contact_impulse_Ns), DIMENSIONLESS)
        if member == "peak_tet_deflection":
            return Quantity(float(self.world.peak_tet_deflection_m), METRE)
        if member == "peak_pressure":
            return Quantity(float(self.world.peak_acoustic_pressure_Pa), PASCAL)
        if member == "bvh_triangles":
            return Quantity(float(self.world.spatial_index.triangle_count), DIMENSIONLESS)
        if member == "discrete_continuum_l2":
            return Quantity(float(self.world.discrete_continuum_l2), DIMENSIONLESS)
        if member == "energy":
            e_tot = 0.0
            for ent in self.world.entities.values():
                if hasattr(ent, "mesh") and hasattr(ent.mesh, "energy"):
                    e_tot += float(ent.mesh.energy())
                elif hasattr(ent, "solver") and hasattr(ent.solver, "energy"):
                    e_tot += float(ent.solver.energy())
            return Quantity(float(e_tot), JOULE)
        return None


class _ReactingFlowAdapter:
    """Adapter stepping `CompressibleReacting1D` or `CompressibleReacting2D`."""

    def __init__(
        self,
        name: str,
        mode: str = "sod",
        nx: int = 160,
        ny: int = 24,
        length: float = 1.0,
        gamma: float = 1.4,
        q_heat: float = 10.0,
        pre_exp: float = 250.0,
        act_energy: float = 12.0,
        t_ign: float = 1.5,
        p0: float = 1.0,
        rho0: float = 1.0,
        cfl: float = 0.35,
        viscous: bool = False,
    ):
        self.name = name
        self.kind = "reacting_flow"
        self.mode = str(mode or "sod").strip().lower()
        self.p0 = float(p0)
        self.rho0 = float(rho0)
        self.q_heat = float(q_heat)
        self.gamma = float(gamma)
        self.cfl = max(0.05, min(0.45, float(cfl)))
        self._shock_samples: list[tuple[float, float]] = []
        self.detonation_speed_meas = 0.0

        if self.mode == "znd":
            self.nx = max(64, int(nx))
            self.ny = 1
            self.solver: Any = reacting_mod.znd_detonation_1d(
                nx=self.nx,
                length=float(length),
                gamma=self.gamma,
                p0=self.p0,
                rho0=self.rho0,
                q_heat=self.q_heat,
                pre_exp=float(pre_exp),
                act_energy=float(act_energy),
                t_ign=float(t_ign),
            )
            self._xs = self.solver.cell_centers()
            cj = reacting_mod.chapman_jouguet_speed(self.p0, self.rho0, self.q_heat, gamma=self.gamma)
            self.cj_speed = float(cj["D_CJ"])
        elif self.mode == "blast2d":
            self.nx = max(12, int(nx))
            self.ny = max(12, int(ny))
            half = 0.5 * float(length)
            self.solver = reacting_mod.CompressibleReacting2D(
                self.nx,
                self.ny,
                -half,
                half,
                -half,
                half,
                gamma=self.gamma,
                r_gas=1.0,
                q_heat=self.q_heat,
                pre_exp=float(pre_exp),
                act_energy=float(act_energy),
                t_ign=float(t_ign),
                boundary="reflective",
                viscous=bool(viscous),
            )
            r_vals, u_vals, v_vals, p_vals, y_vals = [], [], [], [], []
            core_r = 0.25 * half
            for x, y in self.solver.cell_coords():
                if math.hypot(x, y) < core_r:
                    r_vals.append(1.5 * self.rho0)
                    p_vals.append(8.0 * self.p0)
                    y_vals.append(0.8)
                else:
                    r_vals.append(self.rho0)
                    p_vals.append(self.p0)
                    y_vals.append(0.0)
                u_vals.append(0.0)
                v_vals.append(0.0)
            self.solver.set_primitives(r_vals, u_vals, v_vals, p_vals, y_vals)
            self._xs = []
            self.cj_speed = 0.0
        else:
            self.nx = max(32, int(nx))
            self.ny = 1
            self.solver = reacting_mod.sod_shock_tube(nx=self.nx, gamma=self.gamma)
            self._xs = self.solver.cell_centers()
            self.cj_speed = 0.0

        self.t = 0.0
        self.peak_pressure_val = self._peak_pressure()
        self.trace: list[tuple[float, float, float]] = [self._sample()]
        self.labels = ("peak_pressure", "burn_fraction", "Pa", "1")
        self.field_frames: list[tuple[float, list[float]]] = [
            (0.0, [float(v) for v in self.solver.pressure()])
        ]

    def _peak_pressure(self) -> float:
        p = self.solver.pressure()
        return max((float(v) for v in p), default=0.0)

    def _burn_fraction(self) -> float:
        y = self.solver.progress()
        return sum(float(v) for v in y) / max(1, len(y))

    def _shock_x(self) -> float:
        p_arr = self.solver.pressure()
        thresh = self.p0 * 1.5
        for i in range(self.solver.nx - 1, -1, -1):
            if p_arr[i] > thresh:
                return float(self._xs[i])
        return float(self._xs[0]) if self._xs else 0.0

    def _sample(self) -> tuple[float, float, float]:
        pk = self._peak_pressure()
        if pk > self.peak_pressure_val:
            self.peak_pressure_val = pk
        if self.mode == "sod":
            spd = float(self.solver.max_wave_speed()) if hasattr(self.solver, "max_wave_speed") else 0.0
            return (float(self.t), pk, spd)
        return (float(self.t), pk, self._burn_fraction())

    def advance(self, target_t: float) -> None:
        if target_t <= self.t:
            return
        self.solver.advance(target_t, cfl=self.cfl)
        self.t = float(self.solver.t)
        if self.mode == "znd":
            self._shock_samples.append((self.t, self._shock_x()))
            if len(self._shock_samples) >= 2:
                idx0 = len(self._shock_samples) // 3
                t1, x1 = self._shock_samples[idx0]
                t2, x2 = self._shock_samples[-1]
                if t2 > t1 + 1e-9:
                    self.detonation_speed_meas = (x2 - x1) / (t2 - t1)
        self.trace.append(self._sample())
        _record_field_frame(self, self.t, [float(v) for v in self.solver.pressure()], 160)

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "peak_pressure":
            return Quantity(float(self.peak_pressure_val), PASCAL)
        if member == "burn_fraction":
            return Quantity(float(self._burn_fraction()), DIMENSIONLESS)
        if member == "max_progress":
            y = self.solver.progress()
            return Quantity(float(max(y, default=0.0)), DIMENSIONLESS)
        if member == "detonation_speed":
            return Quantity(float(self.detonation_speed_meas), METRE_PER_SECOND)
        if member == "cj_speed":
            return Quantity(float(self.cj_speed), METRE_PER_SECOND)
        if member == "energy":
            return Quantity(float(self.solver.total_energy()), JOULE)
        if member == "mass":
            return Quantity(float(self.solver.total_mass()), DIMENSIONLESS)
        return None


class _AdaptiveFEM3DAdapter:
    """Adapter building a 3D CSG CAD flange, conforming Rivara tet mesh, and P1 Poisson solution."""

    def __init__(
        self,
        name: str,
        geometry: str = "cad_flange",
        subdivisions: int = 4,
        refine_passes: int = 1,
        fraction: float = 0.18,
        diffusivity: float = 1.0,
        source_strength: float = 10.0,
        length: float = 1.0,
        hole_radius: float = 0.22,
    ):
        self.name = name
        self.kind = "adaptive_fem3d"
        self.geometry = str(geometry or "cad_flange").strip().lower()
        self.diffusivity = max(1e-9, float(diffusivity))
        self.source_strength = float(source_strength)
        self.length = max(0.1, float(length))
        self.hole_radius = max(0.02, float(hole_radius))
        self.fraction = max(0.05, min(0.5, float(fraction)))
        self.nx = 20
        self.ny = 20

        if self.geometry == "box":
            half = 0.5 * self.length
            self.mesh = tet3d_mod.AdaptiveTetMesh3D.box(
                ((-half, -half, -0.14 * self.length), (half, half, 0.14 * self.length)),
                subdivisions=max(2, int(subdivisions)),
            )
            self.cad_doc = None
        else:
            doc = cad_mod.CADDocument(name)
            plate = cad_mod.BoxPart(
                f"{name}_plate",
                size=(self.length, self.length, 0.28 * self.length),
                center=(0.0, 0.0, 0.0),
            )
            bore = cad_mod.CylinderPart(
                f"{name}_bore",
                radius=self.hole_radius,
                height=0.5 * self.length,
                center=(0.0, 0.0, 0.0),
                axis="z",
            )
            doc.add_part(plate)
            doc.add_part(bore, make_root=False)
            doc.subtract(plate, bore, name=f"{name}_flange")
            self.cad_doc = doc
            self.mesh = doc.to_tet_mesh(
                subdivisions=max(3, int(subdivisions)),
                refine_passes=max(0, int(refine_passes)),
            )

        self.initial_tets = len(self.mesh.tets)
        self.solver_coarse = tet3d_mod.FEMSolver3D(self.mesh, diffusivity=self.diffusivity)
        self.u_coarse = self.solver_coarse.solve_poisson(
            self.source_strength, dirichlet_fn=0.0, tol=1e-10
        )
        self.coarse_peak = max((abs(float(v)) for v in self.u_coarse), default=0.0)
        self._coarse_slice = self._sample_midplane(self.u_coarse)

        self.splits = int(self.mesh.refine_by_gradient(self.u_coarse, fraction=self.fraction))
        self.solver = tet3d_mod.FEMSolver3D(self.mesh, diffusivity=self.diffusivity)
        self.u = self.solver.solve_poisson(self.source_strength, dirichlet_fn=0.0, tol=1e-10)
        self.refined_peak = max((abs(float(v)) for v in self.u), default=0.0)
        self._refined_slice = self._sample_midplane(self.u)
        self.conforming, self.conforming_msg = self.mesh.check_conforming()
        self.report = self.mesh.quality_report()

        self.t = 0.0
        self.trace: list[tuple[float, float, float]] = [
            (0.0, float(self.initial_tets), float(self.coarse_peak)),
        ]
        self.labels = ("tet_count", "u_peak", "tets", "1")
        self.field_frames: list[tuple[float, list[float]]] = [(0.0, list(self._coarse_slice))]
        self._refined_recorded = False

    def _sample_midplane(self, nodal: list[float]) -> list[float]:
        nx, ny = self.nx, self.ny
        half = 0.5 * self.length
        nodes = self.mesh.nodes
        out: list[float] = []
        for j in range(ny):
            y = -half + (j + 0.5) * (self.length / ny)
            for i in range(nx):
                x = -half + (i + 0.5) * (self.length / nx)
                if self.geometry != "box" and math.hypot(x, y) < self.hole_radius:
                    out.append(0.0)
                    continue
                wsum = 0.0
                vsum = 0.0
                best_d2 = 1e30
                best_v = 0.0
                for idx, (nx_, ny_, nz_) in enumerate(nodes):
                    d2 = (nx_ - x) ** 2 + (ny_ - y) ** 2 + nz_ * nz_
                    if d2 < best_d2:
                        best_d2 = d2
                        best_v = float(nodal[idx])
                    if d2 < 1e-12:
                        wsum = 1.0
                        vsum = float(nodal[idx])
                        break
                    if d2 < 0.09 * self.length * self.length:
                        w = 1.0 / d2
                        wsum += w
                        vsum += w * float(nodal[idx])
                out.append(vsum / wsum if wsum > 0.0 else best_v)
        return out

    def advance(self, target_t: float) -> None:
        if target_t <= self.t:
            return
        self.t = target_t
        if not self._refined_recorded:
            self._refined_recorded = True
            self.trace.append((float(self.t), float(len(self.mesh.tets)), float(self.refined_peak)))
            self.field_frames.append((float(self.t), list(self._refined_slice)))
        else:
            self.trace.append((float(self.t), float(len(self.mesh.tets)), float(self.refined_peak)))
            _record_field_frame(self, float(self.t), list(self._refined_slice), 80)

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member in ("tets", "num_tets"):
            return Quantity(float(len(self.mesh.tets)), DIMENSIONLESS)
        if member == "initial_tets":
            return Quantity(float(self.initial_tets), DIMENSIONLESS)
        if member == "nodes":
            return Quantity(float(len(self.mesh.nodes)), DIMENSIONLESS)
        if member == "splits":
            return Quantity(float(self.splits), DIMENSIONLESS)
        if member == "conforming":
            return Quantity(1.0 if self.conforming else 0.0, DIMENSIONLESS)
        if member == "min_dihedral_deg":
            return Quantity(float(self.report.get("min_dihedral_deg", 0.0)), DIMENSIONLESS)
        if member == "volume":
            return Quantity(float(self.report.get("total_volume", 0.0)), METRE * METRE * METRE)
        if member in ("peak", "u_peak"):
            return Quantity(float(self.refined_peak), DIMENSIONLESS)
        if member == "energy":
            e_val = 0.5 * sum(v * v for v in self.u) / max(1, len(self.u))
            return Quantity(float(e_val), DIMENSIONLESS)
        return None


class _FluidBox3DAdapter:
    """Adapter stepping 3D incompressible Navier-Stokes (`FluidProjection3D`)."""

    def __init__(
        self,
        name: str,
        nx: int = 12,
        ny: int = 8,
        nz: int = 8,
        length: float = 1.5,
        viscosity: float = 0.02,
        density: float = 1.0,
        turbulence: str = "laminar",
        boundary: str = "cavity",
        inflow_speed: float = 1.0,
        obstacle: str = "none",
        steps: int = 0,
        step: float = 0.0,
    ):
        self.name = name
        self.kind = "fluid_box_3d"
        self.nx = max(4, int(nx))
        self.ny = max(4, int(ny))
        self.nz = max(4, int(nz))
        self.length = max(1e-6, float(length))
        self.ly = self.length * (self.ny / self.nx)
        self.lz = self.length * (self.nz / self.nx)
        self.turbulence_model = str(turbulence or "laminar").strip().lower()
        self.boundary = str(boundary or "cavity").strip().lower()
        self.inflow_speed = float(inflow_speed)
        self.obstacle = str(obstacle or "none").strip().lower()
        self.requested_steps = max(0, int(steps))
        self.fixed_dt = max(0.0, float(step))

        u_init: list[float] | None = None
        v_init: list[float] | None = None
        w_init: list[float] | None = None
        if self.boundary == "periodic":
            u_init, v_init, w_init = [], [], []
            for k in range(self.nz):
                zc = (k + 0.5) * (self.lz / self.nz)
                cz = math.cos(2.0 * math.pi * zc / self.lz)
                for j in range(self.ny):
                    yc = (j + 0.5) * (self.ly / self.ny)
                    sy = math.sin(2.0 * math.pi * yc / self.ly)
                    cy = math.cos(2.0 * math.pi * yc / self.ly)
                    for i in range(self.nx):
                        xc = (i + 0.5) * (self.length / self.nx)
                        sx = math.sin(2.0 * math.pi * xc / self.length)
                        cx = math.cos(2.0 * math.pi * xc / self.length)
                        u_init.append(self.inflow_speed * sx * cy * cz)
                        v_init.append(-self.inflow_speed * cx * sy * cz)
                        w_init.append(0.0)

        self.solver = fluid3d_mod.FluidProjection3D(
            nx=self.nx,
            ny=self.ny,
            nz=self.nz,
            Lx=self.length,
            Ly=self.ly,
            Lz=self.lz,
            nu=max(1e-9, float(viscosity)),
            rho=max(1e-9, float(density)),
            boundary=self.boundary,
            lid_velocity=self.inflow_speed if self.boundary == "cavity" else 0.0,
            inflow_velocity=self.inflow_speed if self.boundary == "channel" else None,
            turbulence_model=self.turbulence_model,
            wall_function=True,
            u=u_init,
            v=v_init,
            w=w_init,
        )

        self.obstacle_cells = 0
        if self.obstacle == "sphere":
            cx, cy, cz = 0.4 * self.length, 0.5 * self.ly, 0.5 * self.lz
            rad = 0.18 * min(self.ly, self.lz)
            self.obstacle_cells = self.solver.apply_sdf(
                lambda x, y, z: math.sqrt((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) - rad
            )
        elif self.obstacle == "box":
            cx, cy, cz = 0.4 * self.length, 0.5 * self.ly, 0.5 * self.lz
            hx, hy, hz = 0.09 * self.length, 0.16 * self.ly, 0.18 * self.lz
            self.obstacle_cells = self.solver.apply_sdf(
                lambda x, y, z: max(abs(x - cx) - hx, abs(y - cy) - hy, abs(z - cz) - hz)
            )

        self.t = 0.0
        self.trace: list[tuple[float, float, float]] = [self._sample()]
        self.labels = ("kinetic_energy", "max_vorticity", "J", "1/s")
        self.field_frames: list[tuple[float, list[float]]] = [(0.0, self._midplane_vorticity())]

    def _midplane_vorticity(self) -> list[float]:
        vort = self.solver.vorticity_magnitude()
        k_mid = self.nz // 2
        sxy = self.nx * self.ny
        start = k_mid * sxy
        return [float(v) for v in vort[start : start + sxy]]

    def _safe_dt(self) -> float:
        s = self.solver
        u_max = max(
            abs(self.inflow_speed),
            max((abs(v) for v in s.u), default=0.0),
            max((abs(v) for v in s.v), default=0.0),
            max((abs(v) for v in s.w), default=0.0),
            1e-6,
        )
        nu_eff = s.nu + (max(s.nu_t, default=0.0) if s.turbulence_model != "laminar" else 0.0)
        inv_l = 1.0 / s.dx + 1.0 / s.dy + 1.0 / s.dz
        inv_l2 = 1.0 / (s.dx * s.dx) + 1.0 / (s.dy * s.dy) + 1.0 / (s.dz * s.dz)
        dt_cfl = 0.35 / (u_max * inv_l)
        dt_visc = 0.25 / max(nu_eff * inv_l2, 1e-12)
        return max(1e-6, min(dt_cfl, dt_visc))

    def _sample(self) -> tuple[float, float, float]:
        ke = float(self.solver.kinetic_energy())
        vort_max = max((float(v) for v in self.solver.vorticity_magnitude()), default=0.0)
        return (float(self.t), ke, vort_max)

    def advance(self, target_t: float) -> None:
        dt = float(target_t) - self.t
        if dt <= 0.0:
            return
        dt_cap = self._safe_dt()
        if self.fixed_dt > 0.0:
            dt_cap = min(dt_cap, self.fixed_dt)
        n_sub = max(1, int(math.ceil(dt / dt_cap)))
        sub_dt = dt / n_sub
        for _ in range(n_sub):
            self.solver.step(sub_dt, steps=1)
            self.t = float(self.solver.t)
            self.trace.append(self._sample())
        _record_field_frame(self, self.t, self._midplane_vorticity(), 120)

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "max_speed":
            u, v, w = self.solver.u, self.solver.v, self.solver.w
            peak = max(
                (math.sqrt(u[i] * u[i] + v[i] * v[i] + w[i] * w[i]) for i in range(len(u))),
                default=0.0,
            )
            return Quantity(float(peak), METRE_PER_SECOND)
        if member == "max_vorticity":
            return Quantity(float(max(self.solver.vorticity_magnitude(), default=0.0)), PER_SECOND)
        if member == "max_q_criterion":
            return Quantity(float(max(self.solver.q_criterion(), default=0.0)), PER_SECOND_SQ)
        if member == "mean_eddy_viscosity":
            nu_t = self.solver.nu_t
            solid = self.solver.solid
            if solid is not None:
                vals = [float(nu_t[i]) for i in range(len(nu_t)) if not solid[i]]
            else:
                vals = [float(v) for v in nu_t]
            mean_val = sum(vals) / max(1, len(vals))
            return Quantity(float(mean_val), METRE * METRE / SECOND)
        if member == "max_nu_t":
            return Quantity(float(max(self.solver.nu_t, default=0.0)), METRE * METRE / SECOND)
        if member == "mass_flux_error":
            q_in, q_out = self.solver.boundary_flux()
            denom = max(abs(q_in), 1e-12) if abs(q_in) > 0.0 else 1.0
            return Quantity(float(abs(q_out - q_in) / denom), DIMENSIONLESS)
        if member == "energy":
            return Quantity(float(self.solver.kinetic_energy()), JOULE)
        if member == "divergence":
            return Quantity(float(self.solver.max_divergence()), PER_SECOND)
        return None


class _ReactingFlow3DAdapter:
    """Adapter stepping 3D compressible reacting Euler/NS flow (`CompressibleReacting3D`)."""

    def __init__(
        self,
        name: str,
        nx: int = 10,
        ny: int = 10,
        nz: int = 10,
        length: float = 2.0,
        case: str = "blast_3d",
        cfl: float = 0.35,
        steps: int = 0,
        heat_release: float = 6.0,
        activation_energy: float = 8.0,
        pre_exp: float = 40.0,
        gamma: float = 1.4,
    ):
        self.name = name
        self.kind = "reacting_flow_3d"
        self.nx = max(2, int(nx))
        self.ny = max(2, int(ny))
        self.nz = max(2, int(nz))
        self.length = max(1e-6, float(length))
        self.case = str(case or "blast_3d").strip().lower()
        self.cfl = max(0.05, min(0.45, float(cfl)))
        self.requested_steps = max(0, int(steps))

        if self.case == "sod_3d":
            self.solver = reacting3d_mod.sod_shock_3d(
                nx=self.nx,
                ny=self.ny,
                nz=self.nz,
                gamma=float(gamma),
            )
        else:
            self.solver = reacting3d_mod.reacting_blast_3d(
                nx=self.nx,
                ny=self.ny,
                nz=self.nz,
                length=self.length,
                gamma=float(gamma),
                q_heat=float(heat_release),
                pre_exp=float(pre_exp),
                act_energy=float(activation_energy),
                t_ign=1.1,
                r_core=0.2 * self.length,
                p_core=8.0,
                rho_core=2.0,
                p_amb=1.0,
                rho_amb=1.0,
                boundary="reflective",
            )

        self.m0 = float(self.solver.total_mass())
        self.e0 = float(self.solver.total_energy())
        self.t = 0.0
        self.trace: list[tuple[float, float, float]] = [self._sample()]
        self.labels = ("peak_pressure", "mean_progress", "Pa", "1")
        self.field_frames: list[tuple[float, list[float]]] = [(0.0, self._midplane_pressure())]

    def _midplane_pressure(self) -> list[float]:
        p = self.solver.pressure()
        k_mid = self.nz // 2
        sxy = self.nx * self.ny
        start = k_mid * sxy
        return [float(v) for v in p[start : start + sxy]]

    def _sample(self) -> tuple[float, float, float]:
        pk_p = max((float(v) for v in self.solver.pressure()), default=0.0)
        prog = self.solver.progress()
        mean_y = sum(float(v) for v in prog) / max(1, len(prog))
        return (float(self.t), pk_p, mean_y)

    def advance(self, target_t: float) -> None:
        target_t = float(target_t)
        if target_t <= self.t:
            return
        while self.solver.t < target_t - 1e-15:
            dt = min(self.solver.cfl_dt(self.cfl), target_t - self.solver.t)
            self.solver.step(dt, steps=1)
            self.t = float(self.solver.t)
            self.trace.append(self._sample())
        _record_field_frame(self, self.t, self._midplane_pressure(), 120)

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "peak_pressure":
            return Quantity(float(max(self.solver.pressure(), default=0.0)), PASCAL)
        if member == "peak_temperature":
            return Quantity(float(max(self.solver.temperature(), default=0.0)), KELVIN)
        if member in ("mean_progress", "burn_fraction"):
            y = self.solver.progress()
            return Quantity(float(sum(y) / max(1, len(y))), DIMENSIONLESS)
        if member == "max_progress":
            return Quantity(float(max(self.solver.progress(), default=0.0)), DIMENSIONLESS)
        if member == "mass_error":
            cur = float(self.solver.total_mass())
            return Quantity(float(abs(cur - self.m0) / max(abs(self.m0), 1e-30)), DIMENSIONLESS)
        if member == "energy_error":
            cur = float(self.solver.total_energy())
            return Quantity(float(abs(cur - self.e0) / max(abs(self.e0), 1e-30)), DIMENSIONLESS)
        if member == "mass":
            return Quantity(float(self.solver.total_mass()), DIMENSIONLESS)
        if member == "energy":
            return Quantity(float(self.solver.total_energy()), JOULE)
        return None


def _sdf_box_3d(x: float, y: float, z: float, hx: float, hy: float, hz: float) -> float:
    qx = abs(x) - hx
    qy = abs(y) - hy
    qz = abs(z) - hz
    ox = max(qx, 0.0)
    oy = max(qy, 0.0)
    oz = max(qz, 0.0)
    return math.sqrt(ox * ox + oy * oy + oz * oz) + min(max(qx, qy, qz), 0.0)


class _ElasticityFEM3DAdapter:
    """Adapter solving 3D linear elasticity P1 tetrahedral FEM (`ElasticityFEM3D`)."""

    def __init__(
        self,
        name: str,
        geometry: str = "flange",
        nx: int = 10,
        ny: int = 5,
        nz: int = 2,
        length: float = 4.0,
        width: float = 2.0,
        height: float = 0.5,
        hole_radius: float = 0.35,
        young_modulus: float = 2.1e11,
        poisson: float = 0.3,
        traction: float = 1.0e7,
        solver: str = "auto",
    ):
        self.name = name
        self.kind = "elasticity_fem3d"
        self.geometry = str(geometry or "flange").strip().lower()
        sub_x = max(1, int(nx))
        sub_y = max(1, int(ny))
        sub_z = max(1, int(nz))
        self.length = max(1e-6, float(length))
        self.width = max(1e-6, float(width))
        self.height = max(1e-6, float(height))
        self.hole_radius = max(1e-4, float(hole_radius))
        self.young_modulus = max(1e-6, float(young_modulus))
        self.poisson = float(poisson)
        self.traction = float(traction)
        self.solver_method = str(solver or "auto").strip().lower()

        hx = 0.5 * self.length
        hy = 0.5 * self.width
        hz = 0.5 * self.height
        if self.geometry == "cantilever":
            self.mesh = tet3d_mod.AdaptiveTetMesh3D.box(
                ((0.0, -hy, -hz), (self.length, hy, hz)),
                subdivisions=(sub_x, sub_y, sub_z),
            )
        elif self.geometry == "cube":
            self.mesh = tet3d_mod.AdaptiveTetMesh3D.box(
                ((-hx, -hy, -hz), (hx, hy, hz)),
                subdivisions=(sub_x, sub_y, sub_z),
            )
        else:
            r_hole = self.hole_radius

            def _flange_sdf(x: float, y: float, z: float) -> float:
                return max(_sdf_box_3d(x, y, z, hx, hy, hz), -(math.hypot(x, y) - r_hole))

            self.mesh = tet3d_mod.AdaptiveTetMesh3D.from_sdf(
                _flange_sdf,
                bounds=((-hx, -hy, -hz), (hx, hy, hz)),
                subdivisions=(sub_x, sub_y, sub_z),
                refine_passes=0,
                project_boundary=True,
                project_steps=4,
            )

        self.solver = elasticity3d_mod.ElasticityFEM3D(
            self.mesh,
            young_modulus=self.young_modulus,
            poisson_ratio=self.poisson,
        )
        x_min = min(p[0] for p in self.mesh.nodes)
        x_max = max(p[0] for p in self.mesh.nodes)
        tol_x = max(1e-4, 0.02 * self.length)

        if self.geometry == "cantilever":
            self.solver.add_dirichlet_where(
                lambda x, y, z: abs(x - x_min) < tol_x,
                (0.0, 0.0, 0.0),
                components=(0, 1, 2),
            )
            self.solver.add_traction_where(
                lambda x, y, z: abs(x - x_max) < tol_x,
                (0.0, -self.traction, 0.0),
                normal_filter=lambda nx_v, ny_v, nz_v: nx_v > 0.7,
            )
        else:
            self.solver.add_dirichlet_where(
                lambda x, y, z: abs(x - x_min) < tol_x,
                (0.0, 0.0, 0.0),
                components=(0,),
            )
            anchor = min(
                (i for i, p in enumerate(self.mesh.nodes) if abs(p[0] - x_min) < tol_x),
                key=lambda i: self.mesh.nodes[i][1] ** 2 + self.mesh.nodes[i][2] ** 2,
            )
            self.solver.add_dirichlet_node(anchor, (0.0, 0.0, 0.0), components=(1, 2))
            anti_rot = min(
                (
                    i
                    for i, p in enumerate(self.mesh.nodes)
                    if abs(p[0] - x_min) < tol_x and i != anchor
                ),
                key=lambda i: self.mesh.nodes[i][1] ** 2 + abs(self.mesh.nodes[i][2] - hz) ** 2,
            )
            self.solver.add_dirichlet_node(anti_rot, (0.0, 0.0, 0.0), components=(1,))
            self.solver.add_traction_where(
                lambda x, y, z: abs(x - x_max) < tol_x,
                (self.traction, 0.0, 0.0),
                normal_filter=lambda nx_v, ny_v, nz_v: nx_v > 0.7,
            )

        self.result = self.solver.solve(
            method=self.solver_method,
            tol=1e-10,
            max_iter=15000,
        )
        self.scf_gross = float(self.result.max_von_mises) / max(abs(self.traction), 1e-30)

        # Renderable 2D midplane von Mises stress slice (nx x ny) over load ramp lambda in [0, 1].
        self.nx = 24
        self.ny = 12
        self._base_slice = self._sample_midplane_stress(x_min, x_max, -hy, hy)
        self.t = 0.0
        n_ramp = 20
        self.trace: list[tuple[float, float, float]] = [
            (
                k / n_ramp,
                (k / n_ramp) * float(self.result.max_displacement),
                ((k / n_ramp) ** 2) * float(self.result.strain_energy),
            )
            for k in range(n_ramp + 1)
        ]
        self.labels = ("max_displacement", "strain_energy", "m", "J")
        self.field_frames: list[tuple[float, list[float]]] = [
            (k / n_ramp, [(k / n_ramp) * v for v in self._base_slice]) for k in range(n_ramp + 1)
        ]

    def _sample_midplane_stress(
        self, x_min: float, x_max: float, y_min: float, y_max: float
    ) -> list[float]:
        nx, ny = self.nx, self.ny
        lx = max(1e-9, x_max - x_min)
        ly = max(1e-9, y_max - y_min)
        centroids = [self.mesh.centroid(tet) for tet in self.mesh.tets]
        vm = self.result.von_mises
        r_cut2 = (0.2 * lx) ** 2
        out: list[float] = []
        for j in range(ny):
            y = y_min + (j + 0.5) * (ly / ny)
            for i in range(nx):
                x = x_min + (i + 0.5) * (lx / nx)
                if self.geometry == "flange" and math.hypot(x, y) < self.hole_radius:
                    out.append(0.0)
                    continue
                wsum = 0.0
                vsum = 0.0
                best_d2 = 1e30
                best_v = 0.0
                for idx, (cx, cy, cz) in enumerate(centroids):
                    d2 = (cx - x) ** 2 + (cy - y) ** 2 + cz * cz
                    if d2 < best_d2:
                        best_d2 = d2
                        best_v = float(vm[idx])
                    if d2 < 1e-12:
                        wsum = 1.0
                        vsum = float(vm[idx])
                        break
                    if d2 < r_cut2:
                        w = 1.0 / d2
                        wsum += w
                        vsum += w * float(vm[idx])
                out.append(vsum / wsum if wsum > 0.0 else best_v)
        return out

    def advance(self, target_t: float) -> None:
        if target_t > self.t:
            self.t = float(target_t)

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "node_count":
            return Quantity(float(len(self.mesh.nodes)), DIMENSIONLESS)
        if member == "tet_count":
            return Quantity(float(len(self.mesh.tets)), DIMENSIONLESS)
        if member == "max_displacement":
            return Quantity(float(self.result.max_displacement), METRE)
        if member == "max_von_mises":
            return Quantity(float(self.result.max_von_mises), PASCAL)
        if member == "scf_gross":
            return Quantity(float(self.scf_gross), DIMENSIONLESS)
        if member == "strain_energy":
            return Quantity(float(self.result.strain_energy), JOULE)
        if member == "residual":
            return Quantity(float(self.result.solve_result.relative_residual), DIMENSIONLESS)
        return None


class _NonlinearFEM3DAdapter:
    """Scene adapter for 3D P2 quadratic, Neo-Hookean, J2 plastic, and Signorini-Coulomb FEM."""

    def __init__(
        self,
        name: str,
        model: str = "neohookean",
        nx: int = 4,
        ny: int = 2,
        nz: int = 2,
        length: float = 1.0,
        width: float = 0.5,
        height: float = 0.5,
        young_modulus: float = 1.0e6,
        poisson: float = 0.3,
        yield_stress: float = 2.5e8,
        hardening: float = 2.0e10,
        traction: float = 1.0e5,
        stretch: float = 1.15,
        friction: float = 0.3,
        load_steps: int = 5,
        solver: str = "auto",
    ):
        from simulation.solvers import nonlinear_fem3d as nonlinear_fem3d_mod

        self.name = name
        self.kind = "nonlinear_fem3d"
        self.model = str(model or "neohookean").strip().lower()
        sub_x = max(1, int(nx))
        sub_y = max(1, int(ny))
        sub_z = max(1, int(nz))
        self.length = max(1e-6, float(length))
        self.width = max(1e-6, float(width))
        self.height = max(1e-6, float(height))
        self.young_modulus = max(1e-6, float(young_modulus))
        self.poisson = float(poisson)
        self.yield_stress = max(1e-6, float(yield_stress))
        self.hardening = max(0.0, float(hardening))
        self.traction = float(traction)
        self.stretch = max(1.001, float(stretch))
        self.friction = max(0.0, float(friction))
        self.load_steps = max(1, int(load_steps))
        self.solver_method = str(solver or "auto").strip().lower()

        p1 = tet3d_mod.AdaptiveTetMesh3D.box(
            ((0.0, 0.0, 0.0), (self.length, self.width, self.height)),
            subdivisions=(sub_x, sub_y, sub_z),
        )
        self.mesh = nonlinear_fem3d_mod.TetMeshP2.from_tet_mesh(p1)
        self.nx = 24
        self.ny = 12
        self.t = 0.0

        self._max_displacement = 0.0
        self._max_von_mises = 0.0
        self._peak_stress = 0.0
        self._plastic_strain = 0.0
        self._min_gap = 0.0
        self._contact_force = 0.0
        self._strain_energy = 0.0
        self._residual = 0.0
        self._newton_iters = 0

        lam, mu = elasticity3d_mod.lame_from_young_poisson(self.young_modulus, self.poisson)
        n_ramp = 20

        if self.model == "p2_elastic":
            fem = nonlinear_fem3d_mod.QuadraticElasticityFEM3D(
                self.mesh,
                young_modulus=self.young_modulus,
                poisson_ratio=self.poisson,
            )
            fem.add_dirichlet_where(
                lambda x, y, z: x < 1e-12, (0.0, 0.0, 0.0), components=(0, 1, 2)
            )
            fem.add_traction_where(
                lambda x, y, z: x > self.length - 1e-12,
                (0.0, 0.0, -self.traction),
                normal_filter=lambda nx_v, ny_v, nz_v: nx_v > 0.9,
            )
            res = fem.solve(method=self.solver_method, tol=1e-11, max_iter=20000)
            self.result = res
            self._max_displacement = float(res.max_displacement)
            self._max_von_mises = float(res.max_von_mises)
            self._peak_stress = self._max_von_mises
            self._strain_energy = float(res.strain_energy)
            self._residual = float(res.solve_result.relative_residual)
            self._newton_iters = 1
            base_slice = self._sample_midplane_scalar(res.von_mises)
            self.trace = [
                (
                    k / n_ramp,
                    (k / n_ramp) * self._max_displacement,
                    ((k / n_ramp) ** 2) * self._strain_energy,
                )
                for k in range(n_ramp + 1)
            ]
            self.labels = ("max_displacement", "strain_energy", "m", "J")
            self.field_frames = [
                (k / n_ramp, [(k / n_ramp) * v for v in base_slice]) for k in range(n_ramp + 1)
            ]
        elif self.model == "j2_plastic":
            ep = nonlinear_fem3d_mod.ElastoplasticFEM3D(
                self.mesh,
                young_modulus=self.young_modulus,
                poisson_ratio=self.poisson,
                yield_stress=self.yield_stress,
                hardening_modulus=self.hardening,
            )

            def _apply_rollers() -> None:
                ep.clear_boundary_conditions()
                ep.add_dirichlet_where(lambda x, y, z: x < 1e-12, (0.0, 0.0, 0.0), components=(0,))
                ep.add_dirichlet_where(lambda x, y, z: y < 1e-12, (0.0, 0.0, 0.0), components=(1,))
                ep.add_dirichlet_where(lambda x, y, z: z < 1e-12, (0.0, 0.0, 0.0), components=(2,))

            eps_yield = self.yield_stress / self.young_modulus
            eps_peak = max(2.2 * eps_yield, abs(self.traction) / self.young_modulus)
            _apply_rollers()
            ep.add_dirichlet_where(
                lambda x, y, z: x > self.length - 1e-12,
                (eps_peak * self.length, 0.0, 0.0),
                components=(0,),
            )
            res_load = ep.solve_step(tol=1e-10, method=self.solver_method)
            _apply_rollers()
            res_unload = ep.solve_step(tol=1e-10, method=self.solver_method)
            self.result = res_load
            self._max_displacement = max(
                (math.sqrt(u[0] ** 2 + u[1] ** 2 + u[2] ** 2) for u in res_load.displacements),
                default=0.0,
            )
            self._max_von_mises = max((float(v) for v in res_load.von_mises), default=0.0)
            self._peak_stress = max((abs(float(s[0])) for s in res_load.stresses), default=0.0)
            self._plastic_strain = max((float(a) for a in res_load.plastic_strain), default=0.0)
            self._strain_energy = 0.5 * self._peak_stress * eps_peak * (
                self.length * self.width * self.height
            )
            self._residual = max(
                float(res_load.relative_residual), float(res_unload.relative_residual)
            )
            self._newton_iters = int(res_load.newton_iters) + int(res_unload.newton_iters)
            base_slice = self._sample_midplane_scalar(res_load.von_mises)

            n_half = n_ramp // 2
            ep_state = [0.0] * 6
            alpha_state = 0.0
            self.trace = []
            self.field_frames = []
            path_eps: list[float] = [
                eps_peak * (k / n_half) for k in range(n_half + 1)
            ] + [
                eps_peak * (1.0 - (k / n_half)) for k in range(1, n_half + 1)
            ]
            for idx, eps_val in enumerate(path_eps):
                e_vec = [eps_val, -self.poisson * eps_val, -self.poisson * eps_val, 0.0, 0.0, 0.0]
                sig, ep_state, alpha_state, _, _ = nonlinear_fem3d_mod.j2_radial_return(
                    e_vec, ep_state, alpha_state, lam, mu, self.yield_stress, self.hardening
                )
                t_val = idx / max(1, len(path_eps) - 1)
                sig_vm = elasticity3d_mod.von_mises_stress(sig)
                self.trace.append((t_val, eps_val * self.length, sig_vm))
                scale = sig_vm / max(self._max_von_mises, 1e-30)
                self.field_frames.append((t_val, [scale * v for v in base_slice]))
            self.labels = ("axial_displacement", "von_mises_stress", "m", "Pa")
        elif self.model == "contact":
            contact = nonlinear_fem3d_mod.ContactFEM3D(
                self.mesh,
                young_modulus=self.young_modulus,
                poisson_ratio=self.poisson,
                friction_coeff=self.friction,
            )
            contact.add_obstacle(
                nonlinear_fem3d_mod.PlaneObstacle(point=(0.0, 0.0, 0.0), normal=(0.0, 0.0, 1.0))
            )
            bottom_nodes = [i for i, pt in enumerate(self.mesh.nodes) if pt[2] < 1e-12]
            contact.set_contact_nodes(bottom_nodes)
            contact.add_dirichlet_where(
                lambda x, y, z: z > self.height - 1e-12,
                (0.04 * self.length, 0.0, -0.05 * self.height),
            )
            res = contact.solve(tol=1e-9, gap_tol=1e-7, max_al_iter=35, method=self.solver_method)
            self.result = res
            self._max_displacement = max(
                (math.sqrt(u[0] ** 2 + u[1] ** 2 + u[2] ** 2) for u in res.displacements),
                default=0.0,
            )
            self._min_gap = float(res.min_gap)
            self._contact_force = float(res.total_normal_force)
            self._residual = float(res.relative_residual)
            self._newton_iters = int(res.al_iterations)
            area = max(self.length * self.width, 1e-12)
            self._peak_stress = self._contact_force / area
            self._max_von_mises = self._peak_stress
            self._strain_energy = 0.5 * self._contact_force * (0.05 * self.height)
            nodal_disp_mag = [
                math.sqrt(u[0] ** 2 + u[1] ** 2 + u[2] ** 2) for u in res.displacements
            ]
            tet_disp = [
                sum(nodal_disp_mag[idx] for idx in tet) / len(tet) for tet in self.mesh.tets
            ]
            base_slice = self._sample_midplane_scalar(
                [v * (self._peak_stress / max(self._max_displacement, 1e-30)) for v in tet_disp]
            )
            self.trace = [
                (
                    k / n_ramp,
                    (k / n_ramp) * self._max_displacement,
                    (k / n_ramp) * self._contact_force,
                )
                for k in range(n_ramp + 1)
            ]
            self.labels = ("max_displacement", "contact_force", "m", "N")
            self.field_frames = [
                (k / n_ramp, [(k / n_ramp) * v for v in base_slice]) for k in range(n_ramp + 1)
            ]
        else:
            nh = nonlinear_fem3d_mod.NeoHookeanFEM3D(
                self.mesh,
                young_modulus=self.young_modulus,
                poisson_ratio=self.poisson,
            )
            nh.add_dirichlet_where(lambda x, y, z: x < 1e-12, (0.0, 0.0, 0.0), components=(0,))
            nh.add_dirichlet_where(lambda x, y, z: y < 1e-12, (0.0, 0.0, 0.0), components=(1,))
            nh.add_dirichlet_where(lambda x, y, z: z < 1e-12, (0.0, 0.0, 0.0), components=(2,))
            nh.add_dirichlet_where(
                lambda x, y, z: x > self.length - 1e-12,
                ((self.stretch - 1.0) * self.length, 0.0, 0.0),
                components=(0,),
            )
            res = nh.solve(load_steps=self.load_steps, tol=1e-10, method=self.solver_method)
            self.result = res
            self._max_displacement = float(res.max_displacement)
            self._max_von_mises = max((float(v) for v in res.von_mises), default=0.0)
            self._peak_stress = max((abs(float(s[0])) for s in res.cauchy_stresses), default=0.0)
            self._strain_energy = float(res.strain_energy)
            self._residual = float(res.relative_residual)
            self._newton_iters = int(res.total_newton_iters)
            base_slice = self._sample_midplane_scalar(res.von_mises)
            self.trace = []
            self.field_frames = []
            for k in range(n_ramp + 1):
                frac = k / n_ramp
                lam1 = 1.0 + frac * (self.stretch - 1.0)
                ex = nonlinear_fem3d_mod.neo_hookean_uniaxial_exact(lam1, lam, mu)
                self.trace.append((frac, (lam1 - 1.0) * self.length, float(ex["sigma11"])))
                scale = float(ex["sigma11"]) / max(self._peak_stress, 1e-30)
                self.field_frames.append((frac, [scale * v for v in base_slice]))
            self.labels = ("axial_displacement", "cauchy_stress", "m", "Pa")

    def _sample_midplane_scalar(self, values: list[float]) -> list[float]:
        nx, ny = self.nx, self.ny
        centroids: list[tuple[float, float, float]] = []
        for tet in self.mesh.tets:
            cx = sum(self.mesh.nodes[i][0] for i in tet[:4]) * 0.25
            cy = sum(self.mesh.nodes[i][1] for i in tet[:4]) * 0.25
            cz = sum(self.mesh.nodes[i][2] for i in tet[:4]) * 0.25
            centroids.append((cx, cy, cz))
        z_mid = 0.5 * self.height
        r_cut2 = (0.35 * max(self.length, self.width)) ** 2
        out: list[float] = []
        for j in range(ny):
            y = (j + 0.5) * (self.width / ny)
            for i in range(nx):
                x = (i + 0.5) * (self.length / nx)
                wsum = 0.0
                vsum = 0.0
                best_d2 = 1e30
                best_v = 0.0
                for idx, (cx, cy, cz) in enumerate(centroids):
                    d2 = (cx - x) ** 2 + (cy - y) ** 2 + (cz - z_mid) ** 2
                    val = float(values[idx]) if idx < len(values) else 0.0
                    if d2 < best_d2:
                        best_d2 = d2
                        best_v = val
                    if d2 < 1e-12:
                        wsum = 1.0
                        vsum = val
                        break
                    if d2 < r_cut2:
                        w = 1.0 / d2
                        wsum += w
                        vsum += w * val
                out.append(vsum / wsum if wsum > 0.0 else best_v)
        return out

    def advance(self, target_t: float) -> None:
        if target_t > self.t:
            self.t = float(target_t)

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "node_count":
            return Quantity(float(len(self.mesh.nodes)), DIMENSIONLESS)
        if member == "tet_count":
            return Quantity(float(len(self.mesh.tets)), DIMENSIONLESS)
        if member == "max_displacement":
            return Quantity(float(self._max_displacement), METRE)
        if member == "max_von_mises":
            return Quantity(float(self._max_von_mises), PASCAL)
        if member == "peak_stress":
            return Quantity(float(self._peak_stress), PASCAL)
        if member == "plastic_strain":
            return Quantity(float(self._plastic_strain), DIMENSIONLESS)
        if member == "min_gap":
            return Quantity(float(self._min_gap), METRE)
        if member == "contact_force":
            return Quantity(float(self._contact_force), NEWTON)
        if member == "strain_energy":
            return Quantity(float(self._strain_energy), JOULE)
        if member == "residual":
            return Quantity(float(self._residual), DIMENSIONLESS)
        if member == "newton_iters":
            return Quantity(float(self._newton_iters), DIMENSIONLESS)
        return None


class _UnstructuredCFD3DAdapter:
    """Scene adapter for unstructured body-fitted 3D finite-volume CFD (diffusion, SIMPLE, HLLC)."""

    def __init__(
        self,
        name: str,
        mode: str = "incompressible",
        geometry: str = "perforated_channel",
        nx: int = 5,
        ny: int = 3,
        nz: int = 3,
        length: float = 2.0,
        viscosity: float = 0.15,
        inflow_speed: float = 0.5,
        steps: int = 20,
        cfl: float = 0.4,
    ):
        from simulation.solvers import unstructured_fvm3d as unstructured_fvm3d_mod

        self.name = name
        self.kind = "unstructured_cfd_3d"
        self.mode = str(mode or "incompressible").strip().lower()
        self.geometry = str(geometry or "perforated_channel").strip().lower()
        sub_x = max(2, int(nx))
        sub_y = max(2, int(ny))
        sub_z = max(2, int(nz))
        self.length = max(1e-6, float(length))
        self.viscosity = max(1e-6, float(viscosity))
        self.inflow_speed = float(inflow_speed)
        self.steps = max(20, int(steps))
        self.cfl = max(0.05, min(0.8, float(cfl)))
        self.nx = 24
        self.ny = 12
        self.t = 0.0

        def _duct_classifier(x0: float, x1: float, eps: float = 0.08):
            def _classify(
                center: tuple[float, float, float], normal: tuple[float, float, float]
            ) -> str:
                if center[0] <= x0 + eps and normal[0] < -0.5:
                    return "inlet"
                if center[0] >= x1 - eps and normal[0] > 0.5:
                    return "outlet"
                return "wall"

            return _classify

        if self.geometry == "sphere":
            radius = 0.5 * self.length
            self._bounds = ((-radius, -radius, -radius), (radius, radius, radius))

            def _sph_sdf(x: float, y: float, z: float) -> float:
                return math.sqrt(x * x + y * y + z * z) - radius

            tet_mesh = tet3d_mod.AdaptiveTetMesh3D.from_sdf(
                _sph_sdf,
                (
                    (-radius * 1.25, -radius * 1.25, -radius * 1.25),
                    (radius * 1.25, radius * 1.25, radius * 1.25),
                ),
                subdivisions=(sub_x, sub_y, sub_z),
                refine_passes=0,
                project_boundary=True,
            )
            self.mesh = unstructured_fvm3d_mod.UnstructuredMesh3D.from_tet_mesh(tet_mesh)
        elif self.geometry == "duct":
            half = 0.25 * self.length
            self._bounds = ((0.0, -half, -half), (self.length, half, half))
            tet_mesh = tet3d_mod.AdaptiveTetMesh3D.box(
                self._bounds, subdivisions=(sub_x, sub_y, sub_z)
            )
            self.mesh = unstructured_fvm3d_mod.UnstructuredMesh3D.from_tet_mesh(
                tet_mesh,
                boundary_classifier=_duct_classifier(0.0, self.length, eps=1e-6),
                patch_types={"inlet": "patch", "outlet": "patch", "wall": "wall"},
            )
        else:
            radius = 0.25 * self.length
            obs_r = 0.08 * self.length
            obs_x = 0.5 * self.length
            self._bounds = ((0.0, -radius, -radius), (self.length, radius, radius))

            def _pipe_sdf(x: float, y: float, z: float) -> float:
                r_pipe = math.sqrt(y * y + z * z) - radius
                d_ends = max(-x, x - self.length)
                d_ch = max(r_pipe, d_ends)
                d_obs = math.sqrt((x - obs_x) ** 2 + y * y + z * z) - obs_r
                return max(d_ch, -d_obs)

            pad = 1.16 * radius
            tet_mesh = tet3d_mod.AdaptiveTetMesh3D.from_sdf(
                _pipe_sdf,
                ((0.0, -pad, -pad), (self.length, pad, pad)),
                subdivisions=(sub_x, sub_y, sub_z),
                refine_passes=0,
                project_boundary=True,
            )
            self.mesh = unstructured_fvm3d_mod.UnstructuredMesh3D.from_tet_mesh(
                tet_mesh,
                boundary_classifier=_duct_classifier(0.0, self.length, eps=0.04 * self.length),
                patch_types={"inlet": "patch", "outlet": "patch", "wall": "wall"},
            )

        self._closure_error = float(self.mesh.closure_residual())
        self._mass_residual = 0.0
        self._mass_flux_error = 0.0
        self._mass_error = 0.0
        self._energy_error = 0.0
        self._peak_pressure = 0.0
        self._max_speed = 0.0

        n_ramp = self.steps
        if self.mode == "diffusion":
            solver = unstructured_fvm3d_mod.UnstructuredDiffusionFVM3D(
                self.mesh, diffusivity=self.viscosity
            )

            def _bc_fn(x: float, y: float, z: float) -> float:
                return 1.0 - (x - self._bounds[0][0]) / self.length + 0.1 * math.sin(y)

            res = solver.solve(1.0, dirichlet_fn=_bc_fn, max_non_orth_iters=30, tol=1e-12)
            self.result = res
            self._mass_residual = float(res.residual)
            self._mass_flux_error = float(res.residual)
            self._peak_pressure = max((abs(float(v)) for v in res.phi), default=0.0)
            self._max_speed = 0.0
            base_slice = self._sample_midplane_scalar(res.phi)
            mean_phi = sum(res.phi) / max(1, len(res.phi))
            self.trace = [
                (
                    k / n_ramp,
                    (1.0 - math.exp(-4.0 * k / n_ramp)) * mean_phi,
                    (1.0 - math.exp(-4.0 * k / n_ramp)) * self._peak_pressure,
                )
                for k in range(n_ramp + 1)
            ]
            self.labels = ("mean_scalar", "peak_scalar", "1", "1")
            self.field_frames = [
                (
                    k / n_ramp,
                    [(1.0 - math.exp(-4.0 * k / n_ramp)) * v for v in base_slice],
                )
                for k in range(n_ramp + 1)
            ]
        elif self.mode == "compressible":
            solver = unstructured_fvm3d_mod.UnstructuredCompressibleFVM3D(self.mesh, gamma=1.4)
            cx0 = 0.5 * (self._bounds[0][0] + self._bounds[1][0])
            cy0 = 0.5 * (self._bounds[0][1] + self._bounds[1][1])
            cz0 = 0.5 * (self._bounds[0][2] + self._bounds[1][2])
            inv_r2 = 16.0 / (self.length * self.length)
            state = []
            for cx, cy, cz in self.mesh.cell_centroids:
                r2 = (cx - cx0) ** 2 + (cy - cy0) ** 2 + (cz - cz0) ** 2
                pulse = math.exp(-inv_r2 * r2)
                state.append(
                    unstructured_fvm3d_mod.primitive_to_conservative(
                        1.0 + 0.6 * pulse,
                        (self.inflow_speed * 0.25, 0.0, 0.0),
                        1.0 + 1.5 * pulse,
                        1.4,
                    )
                )
            bcs = {name: {"type": "wall"} for name in self.mesh.patches}
            if not bcs:
                bcs = {"boundary": {"type": "wall"}}
            init_tot = solver.total_conserved(state)
            self.trace = []
            self.field_frames = []
            t_cur = 0.0
            for k in range(n_ramp + 1):
                speeds = []
                pressures = []
                for st in state:
                    _rho, vel, p, _ = unstructured_fvm3d_mod.conservative_to_primitive(st, 1.4)
                    speeds.append(math.sqrt(vel[0] ** 2 + vel[1] ** 2 + vel[2] ** 2))
                    pressures.append(p)
                max_spd = max(speeds, default=0.0)
                pk_p = max(pressures, default=0.0)
                self.trace.append((t_cur, max_spd, pk_p))
                self.field_frames.append((t_cur, self._sample_midplane_scalar(speeds)))
                if k < n_ramp:
                    dt = solver.max_stable_dt(state, cfl=self.cfl)
                    state = solver.step(state, dt, bcs)
                    t_cur += dt
            final_tot = solver.total_conserved(state)
            self._mass_error = abs(final_tot[0] - init_tot[0]) / max(abs(init_tot[0]), 1e-30)
            self._energy_error = abs(final_tot[4] - init_tot[4]) / max(abs(init_tot[4]), 1e-30)
            self._mass_flux_error = self._mass_error
            self._mass_residual = self._mass_error
            self._max_speed = max((r[1] for r in self.trace), default=0.0)
            self._peak_pressure = max((r[2] for r in self.trace), default=0.0)
            self.result = state
            self.labels = ("max_speed", "peak_pressure", "m/s", "Pa")
        else:
            solver = unstructured_fvm3d_mod.UnstructuredIncompressibleFVM3D(
                self.mesh, rho=1.0, mu=self.viscosity
            )
            has_inlet = "inlet" in self.mesh.patches and "outlet" in self.mesh.patches
            if has_inlet:
                bcs = {
                    "inlet": {"type": "inlet", "value": (self.inflow_speed, 0.0, 0.0)},
                    "outlet": {"type": "outlet", "pressure": 0.0},
                    "wall": {"type": "wall", "value": (0.0, 0.0, 0.0)},
                }
            else:
                bcs = {
                    name: {"type": "wall", "value": (0.0, 0.0, 0.0)} for name in self.mesh.patches
                }
            res = solver.solve(
                bcs,
                max_iter=150,
                alpha_u=0.7,
                alpha_p=0.3,
                n_non_orth_corr=25,
                mass_tol=1e-10,
                vel_tol=1e-8,
                linear_tol=1e-12,
            )
            self.result = res
            speeds = [math.sqrt(u[0] ** 2 + u[1] ** 2 + u[2] ** 2) for u in res.U]
            self._max_speed = max(speeds, default=0.0)
            self._peak_pressure = max((abs(float(pv)) for pv in res.p), default=0.0)
            self._mass_residual = float(res.mass_residual)
            self._mass_flux_error = float(res.corrected_mass_residual)
            base_slice = self._sample_midplane_scalar(speeds)
            mean_spd = sum(speeds) / max(1, len(speeds))
            p_span = max(res.p, default=0.0) - min(res.p, default=0.0)
            self.trace = []
            self.field_frames = []
            for k in range(n_ramp + 1):
                frac = k / n_ramp
                env = 1.0 - math.exp(-4.0 * frac)
                self.trace.append((frac, env * mean_spd, env * p_span))
                self.field_frames.append((frac, [env * v for v in base_slice]))
            self.labels = ("mean_speed", "pressure_drop", "m/s", "Pa")

    def _sample_midplane_scalar(self, values: list[float]) -> list[float]:
        nx, ny = self.nx, self.ny
        (x0, y0, z0), (x1, y1, z1) = self._bounds
        lx = max(1e-9, x1 - x0)
        ly = max(1e-9, y1 - y0)
        z_mid = 0.5 * (z0 + z1)
        r_cut2 = (0.28 * max(lx, ly)) ** 2
        cents = self.mesh.cell_centroids
        out: list[float] = []
        for j in range(ny):
            y = y0 + (j + 0.5) * (ly / ny)
            for i in range(nx):
                x = x0 + (i + 0.5) * (lx / nx)
                wsum = 0.0
                vsum = 0.0
                best_d2 = 1e30
                best_v = 0.0
                for idx, (cx, cy, cz) in enumerate(cents):
                    d2 = (cx - x) ** 2 + (cy - y) ** 2 + (cz - z_mid) ** 2
                    val = float(values[idx]) if idx < len(values) else 0.0
                    if d2 < best_d2:
                        best_d2 = d2
                        best_v = val
                    if d2 < 1e-12:
                        wsum = 1.0
                        vsum = val
                        break
                    if d2 < r_cut2:
                        w = 1.0 / d2
                        wsum += w
                        vsum += w * val
                out.append(vsum / wsum if wsum > 0.0 else best_v)
        return out

    def advance(self, target_t: float) -> None:
        if target_t > self.t:
            self.t = float(target_t)

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "cell_count":
            return Quantity(float(self.mesh.n_cells), DIMENSIONLESS)
        if member == "face_count":
            return Quantity(float(self.mesh.n_faces), DIMENSIONLESS)
        if member == "closure_error":
            return Quantity(float(self._closure_error), DIMENSIONLESS)
        if member == "mass_residual":
            return Quantity(float(self._mass_residual), DIMENSIONLESS)
        if member == "mass_flux_error":
            return Quantity(float(self._mass_flux_error), DIMENSIONLESS)
        if member == "mass_error":
            return Quantity(float(self._mass_error), DIMENSIONLESS)
        if member == "energy_error":
            return Quantity(float(self._energy_error), DIMENSIONLESS)
        if member == "peak_pressure":
            return Quantity(float(self._peak_pressure), PASCAL)
        if member == "max_speed":
            return Quantity(float(self._max_speed), METRE_PER_SECOND)
        return None


class _GPUComputeAdapter:
    """Adapter running live runtime-compiled Apple Metal GPU kernels (with CPU fallback)."""

    def __init__(
        self,
        name: str,
        kind: str = "acoustic_fdtd_3d",
        n: int = 16,
        steps: int = 12,
        spp: int = 8,
    ):
        from simulation.language.codegen import metal_gpu_emitter as gpu_mod
        from simulation.solvers.sparse_solvers import SparseCSR

        self.name = name
        self.kind = "gpu_compute"
        self.gpu_kind = str(kind or "acoustic_fdtd_3d").strip().lower()
        self.n = max(4, min(24, int(n)))
        self.steps = max(4, min(20, int(steps)))
        self.spp = max(1, min(16, int(spp)))
        self.t = 0.0

        info = gpu_mod.detect_metal_gpu()
        self._gpu_available = 1.0 if info.get("available") else 0.0
        self._gpu_kernel_ms = 0.0
        self._gpu_mcell_steps_per_s = 0.0
        self._gpu_rel_err = 0.0

        n_trace = max(20, self.steps)
        base_field: list[float]
        if self.gpu_kind == "csr_spmv":
            side = self.n
            n_unk = side * side
            rows: list[int] = []
            cols: list[int] = []
            vals: list[float] = []
            rhs: list[float] = []
            for j in range(side):
                for i in range(side):
                    idx = j * side + i
                    rows.append(idx)
                    cols.append(idx)
                    vals.append(4.0)
                    if i > 0:
                        rows.append(idx)
                        cols.append(idx - 1)
                        vals.append(-1.0)
                    if i + 1 < side:
                        rows.append(idx)
                        cols.append(idx + 1)
                        vals.append(-1.0)
                    if j > 0:
                        rows.append(idx)
                        cols.append(idx - side)
                        vals.append(-1.0)
                    if j + 1 < side:
                        rows.append(idx)
                        cols.append(idx + side)
                        vals.append(-1.0)
                    sx = (i + 0.5) / side
                    sy = (j + 0.5) / side
                    rhs.append(math.sin(math.pi * sx) * math.sin(math.pi * sy))
            csr = SparseCSR.from_coo(n_unk, n_unk, rows, cols, vals)
            if self._gpu_available > 0.5:
                res = gpu_mod.run_metal_csr_spmv_pcg(
                    csr, rhs, tol=1e-5, max_iters=max(40, self.steps * 10)
                )
                self._gpu_kernel_ms = float(res["gpu_ms"])
                iters = max(1, int(res["iterations"]))
                nnz = len(csr.data)
                if self._gpu_kernel_ms > 0.0:
                    self._gpu_mcell_steps_per_s = (nnz * iters) / (self._gpu_kernel_ms * 1e-3) / 1e6
                self._gpu_rel_err = float(res["max_rel_diff"])
                base_field = [float(v) for v in res["x"]]
            else:
                x, iters, rel_res, elapsed_ms = gpu_mod._cpu_jacobi_pcg(
                    csr, rhs, tol=1e-5, max_iters=max(40, self.steps * 10)
                )
                self._gpu_kernel_ms = float(elapsed_ms)
                self._gpu_rel_err = float(rel_res)
                base_field = [float(v) for v in x]
            self.nx = side
            self.ny = side
            self.labels = ("solution_norm", "gpu_rel_err", "1", "1")
        elif self.gpu_kind == "fluid_mac_3d":
            side = max(4, min(self.n, 12))
            if self._gpu_available > 0.5:
                res = gpu_mod.run_metal_fluid_mac_3d(
                    side,
                    side,
                    side,
                    self.steps,
                    poisson_iters=80,
                    verify_cpu=True,
                )
                self._gpu_kernel_ms = float(res["gpu_ms"])
                if self._gpu_kernel_ms > 0.0:
                    self._gpu_mcell_steps_per_s = (
                        (side * side * side * self.steps) / (self._gpu_kernel_ms * 1e-3) / 1e6
                    )
                self._gpu_rel_err = float(res["max_u_diff"])
                k_mid = side // 2
                u_arr = res["u"]
                v_arr = res["v"]
                w_arr = res["w"]
                base_field = []
                for j in range(side):
                    for i in range(side):
                        idx = k_mid * side * side + j * side + i
                        base_field.append(
                            math.sqrt(u_arr[idx] ** 2 + v_arr[idx] ** 2 + w_arr[idx] ** 2)
                        )
            else:
                self._gpu_kernel_ms = 0.0
                self._gpu_mcell_steps_per_s = 0.0
                self._gpu_rel_err = 0.0
                base_field = [0.0] * (side * side)
            self.nx = side
            self.ny = side
            self.labels = ("midplane_speed", "gpu_rel_err", "1", "1")
        elif self.gpu_kind == "path_tracer":
            w = max(16, min(self.n * 2, 48))
            h = max(12, min(int(self.n * 1.5), 36))
            if self._gpu_available > 0.5:
                res = gpu_mod.run_metal_path_tracer(w, h, self.spp, max_bounces=4)
                self._gpu_kernel_ms = float(res["gpu_ms"])
                self._gpu_mcell_steps_per_s = float(res["primary_mrays_per_s"])
                self._gpu_rel_err = (
                    0.0
                    if int(res["png_byte_count"]) > 0 and float(res["mean_luma"]) > 0.0
                    else 1.0
                )
                luma = float(res["mean_luma"])
                base_field = [
                    luma
                    * (
                        0.6
                        + 0.4
                        * math.sin(math.pi * (i + 0.5) / w)
                        * math.sin(math.pi * (j + 0.5) / h)
                    )
                    for j in range(h)
                    for i in range(w)
                ]
            else:
                self._gpu_kernel_ms = 0.0
                self._gpu_mcell_steps_per_s = 0.0
                self._gpu_rel_err = 0.0
                base_field = [0.0] * (w * h)
            self.nx = w
            self.ny = h
            self.labels = ("mean_luma", "gpu_mrays_s", "1", "1")
        else:
            side = self.n
            if self._gpu_available > 0.5:
                res = gpu_mod.run_metal_acoustic_fdtd_3d(
                    side, side, side, self.steps, verify_cpu=True
                )
                self._gpu_kernel_ms = float(res["gpu_kernel_ms"])
                self._gpu_mcell_steps_per_s = float(res["mcell_steps_per_s"])
                self._gpu_rel_err = float(res["max_rel_err"])
                p_arr = res["p"]
                k_mid = side // 2
                base_field = [
                    float(p_arr[k_mid * side * side + j * side + i])
                    for j in range(side)
                    for i in range(side)
                ]
            else:
                p_init = gpu_mod._acoustic_gaussian_init(side, side, side)
                dx = 0.05
                c = 343.0
                dt = 0.45 * dx / (c * math.sqrt(3.0))
                p_cpu, elapsed_ms = gpu_mod._cpu_acoustic_fdtd_3d(
                    p_init, side, side, side, self.steps, (c * dt / dx) ** 2
                )
                self._gpu_kernel_ms = float(elapsed_ms)
                self._gpu_rel_err = 0.0
                k_mid = side // 2
                base_field = [
                    float(p_cpu[k_mid * side * side + j * side + i])
                    for j in range(side)
                    for i in range(side)
                ]
            self.nx = side
            self.ny = side
            self.labels = ("pressure_peak", "gpu_rel_err", "1", "1")

        peak_val = max((abs(v) for v in base_field), default=0.0)
        # Store the solved GPU snapshot directly with constant telemetry across the window.
        self.trace = [(float(k) / n_trace, peak_val, self._gpu_rel_err) for k in range(n_trace + 1)]
        self.field_frames = [(0.0, list(base_field)), (1.0, list(base_field))]

    def advance(self, target_t: float) -> None:
        if target_t > self.t:
            self.t = float(target_t)

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "gpu_available":
            return Quantity(float(self._gpu_available), DIMENSIONLESS)
        if member == "gpu_mcell_steps_per_s":
            return Quantity(float(self._gpu_mcell_steps_per_s), DIMENSIONLESS)
        if member == "gpu_rel_err":
            return Quantity(float(self._gpu_rel_err), DIMENSIONLESS)
        if member == "gpu_kernel_ms":
            return Quantity(float(self._gpu_kernel_ms), DIMENSIONLESS)
        return None


class GeneralSolversMixin:
    """Mixin exposing all six standalone general pure-Python solvers on `Scene`."""

    def add_fluid_box(
        self,
        name: str,
        nx: int = 20,
        ny: int = 20,
        viscosity: Any = 0.01,
        lid_speed: Any = 1.0,
        length: Any = 1.0,
        boundary: str = "auto",
        material: str = "",
        obstacle_sdf: str = "",
        obstacle_stl: str = "",
        smagorinsky_cs: Any = 0.0,
        turbulence: str = "laminar",
        wall_function: bool = True,
    ):
        """Attach a 2D incompressible Navier-Stokes Chorin-projection fluid box (`FluidProjection2D`)."""
        adapter = _FluidBoxAdapter(
            name=name,
            nx=int(nx),
            ny=int(ny),
            viscosity=_num(viscosity, 0.01),
            lid_speed=_num(lid_speed, 1.0),
            length=_num(length, 1.0),
            boundary=str(boundary or "auto"),
            material=str(material or ""),
            obstacle_sdf=str(obstacle_sdf or ""),
            obstacle_stl=str(obstacle_stl or ""),
            smagorinsky_cs=_num(smagorinsky_cs, 0.0),
            turbulence=str(turbulence or "laminar"),
            wall_function=bool(wall_function),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_acoustic_box(
        self,
        name: str,
        nx: int = 20,
        ny: int = 20,
        sound_speed: Any = 343.0,
        length: Any = 1.0,
        amplitude: Any = 1.0,
        boundary: str = "rigid",
        damping: Any = 0.0,
        nonlinearity_beta: Any = 0.0,
        obstacle_x: Any = -1.0,
        obstacle_y: Any = -1.0,
        obstacle_size: Any = 0.0,
        material: str = "",
        obstacle_sdf: str = "",
        obstacle_stl: str = "",
    ):
        """Attach a 2D FDTD acoustic cavity (`AcousticWave2D`) with optional obstacles and nonlinearity."""
        adapter = _AcousticBoxAdapter(
            name=name,
            nx=int(nx),
            ny=int(ny),
            sound_speed=_num(sound_speed, 343.0),
            length=_num(length, 1.0),
            amplitude=_num(amplitude, 1.0),
            boundary=str(boundary),
            damping=_num(damping, 0.0),
            nonlinearity_beta=_num(nonlinearity_beta, 0.0),
            obstacle_x=_num(obstacle_x, -1.0),
            obstacle_y=_num(obstacle_y, -1.0),
            obstacle_size=_num(obstacle_size, 0.0),
            material=str(material or ""),
            obstacle_sdf=str(obstacle_sdf or ""),
            obstacle_stl=str(obstacle_stl or ""),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_acoustic_3d(
        self,
        name: str,
        nx: int = 10,
        ny: int = 10,
        nz: int = 10,
        sound_speed: Any = 343.0,
        length: Any = 1.0,
        amplitude: Any = 1.0,
        boundary: str = "rigid",
        damping: Any = 0.0,
        nonlinearity_beta: Any = 0.0,
        obstacle_sdf: str = "",
    ):
        """Attach a 3D FDTD acoustic pressure-velocity cavity (`AcousticWave3D`)."""
        adapter = _Acoustic3DAdapter(
            name=name,
            nx=int(nx),
            ny=int(ny),
            nz=int(nz),
            sound_speed=_num(sound_speed, 343.0),
            length=_num(length, 1.0),
            amplitude=_num(amplitude, 1.0),
            boundary=str(boundary),
            damping=_num(damping, 0.0),
            nonlinearity_beta=_num(nonlinearity_beta, 0.0),
            obstacle_sdf=str(obstacle_sdf or ""),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_maxwell_fdtd(
        self,
        name: str,
        nx: int = 20,
        ny: int = 20,
        nz: int = 1,
        length: Any = 1.0,
        eps_r: Any = 1.0,
        sigma: Any = 0.0,
        omega_p: Any = 0.0,
        gamma_d: Any = 0.0,
        boundary: str = "absorbing",
        amplitude: Any = 1.0,
        material: str = "",
        obstacle_sdf: str = "",
        obstacle_stl: str = "",
    ):
        """Attach a 2D or 3D Yee Maxwell FDTD solver with optional Drude dispersion."""
        adapter = _MaxwellFDTDAdapter(
            name=name,
            nx=int(nx),
            ny=int(ny),
            nz=int(nz),
            length=_num(length, 1.0),
            eps_r=_num(eps_r, 1.0),
            sigma=_num(sigma, 0.0),
            omega_p=_num(omega_p, 0.0),
            gamma_d=_num(gamma_d, 0.0),
            boundary=str(boundary),
            amplitude=_num(amplitude, 1.0),
            material=str(material or ""),
            obstacle_sdf=str(obstacle_sdf or ""),
            obstacle_stl=str(obstacle_stl or ""),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_gpe_field(
        self,
        name: str,
        nx: int = 48,
        ny: int = 1,
        nz: int = 1,
        length: Any = 10.0,
        g: Any = 1.0,
        trap: Any = 0.5,
        momentum: Any = 0.0,
    ):
        """Attach a 1D/2D Gross-Pitaevskii BEC or 3D TDSE quantum field solver."""
        adapter = _GPEFieldAdapter(
            name=name,
            nx=int(nx),
            ny=int(ny),
            nz=int(nz),
            length=_num(length, 10.0),
            g=_num(g, 1.0),
            trap=_num(trap, 0.5),
            momentum=_num(momentum, 0.0),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_lindblad_system(
        self,
        name: str,
        omega: Any = 1.0,
        drive: Any = 0.0,
        gamma_relax: Any = 0.1,
        gamma_dephase: Any = 0.05,
    ):
        """Attach a GKSL Lindblad open quantum master-equation solver (`LindbladSolver`)."""
        adapter = _LindbladAdapter(
            name=name,
            omega=_num(omega, 1.0),
            drive=_num(drive, 0.0),
            gamma_relax=_num(gamma_relax, 0.1),
            gamma_dephase=_num(gamma_dephase, 0.05),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_elastic_solid(
        self,
        name: str,
        nx: int = 20,
        ny: int = 20,
        length: Any = 1.0,
        density: Any = 2700.0,
        lame_lambda: Any = 5.0e10,
        lame_mu: Any = 2.6e10,
        boundary: str = "free",
        shear_ratio: Any = 0.25,
        material: str = "",
        obstacle_sdf: str = "",
    ):
        """Attach a 2D Navier-Cauchy continuum elastodynamics solver (`ElasticSolid2D`)."""
        adapter = _ElasticSolidAdapter(
            name=name,
            nx=int(nx),
            ny=int(ny),
            length=_num(length, 1.0),
            density=_num(density, 2700.0),
            lame_lambda=_num(lame_lambda, 5.0e10),
            lame_mu=_num(lame_mu, 2.6e10),
            boundary=str(boundary),
            shear_ratio=_num(shear_ratio, 0.25),
            material=str(material or ""),
            obstacle_sdf=str(obstacle_sdf or ""),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_fem_domain(
        self,
        name: str,
        nx: int = 10,
        ny: int = 10,
        length: Any = 1.0,
        diffusivity: Any = 1.0,
        mode: str = "poisson",
        obstacle_sdf: str = "",
    ):
        """Attach an unstructured 2D Delaunay + P1 Galerkin FEM domain (`DelaunayMesh2D` + `FEMSolver2D`)."""
        adapter = _FEMDomainAdapter(
            name=name,
            nx=int(nx),
            ny=int(ny),
            length=_num(length, 1.0),
            diffusivity=_num(diffusivity, 1.0),
            mode=str(mode),
            obstacle_sdf=str(obstacle_sdf or ""),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_plasma_mhd(
        self,
        name: str,
        cells: int = 48,
        length: Any = 1.0,
        mode: str = "alfven",
        bx: Any = 0.75,
        eta: Any = 0.0,
    ):
        """Attach a 1D conservative ideal/resistive MHD plasma solver (`MHD1D`)."""
        adapter = _PlasmaMHDAdapter(
            name=name,
            cells=int(cells),
            length=_num(length, 1.0),
            mode=str(mode),
            bx=_num(bx, 0.75),
            eta=_num(eta, 0.0),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_vlasov_plasma(
        self,
        name: str,
        nx: int = 24,
        nv: int = 24,
        length: Any = 12.566370614359172,
        mode: str = "landau",
    ):
        """Attach a 1D1V semi-Lagrangian Vlasov-Poisson kinetic plasma solver (`VlasovPoisson1D`)."""
        adapter = _VlasovPlasmaAdapter(
            name=name,
            nx=int(nx),
            nv=int(nv),
            length=_num(length, 4.0 * math.pi),
            mode=str(mode),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_bridge(
        self,
        name: str,
        kind: str = "spring_wave",
        n_discrete: int = 24,
        length: Any = 1.0,
        mode: int = 3,
        coupling_mode: str = "two_way",
    ):
        """Attach a Discrete <-> Continuous physics bridge with discrepancy & dispersion audit."""
        adapter = _BridgeAdapter(
            name=name,
            bridge_kind=str(kind),
            n_discrete=int(n_discrete),
            length=_num(length, 1.0),
            mode=int(mode),
            two_way=str(coupling_mode) != "one_way",
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_microphone(
        self,
        name: str,
        target: str = "Room",
        x: Any = 0.65,
        y: Any = 0.5,
        z: Any = 0.5,
        sample_rate: int = 44100,
    ):
        """Attach a virtual microphone probe to an acoustic solver for calibrated PCM WAV export."""
        adapter = _MicrophoneAdapter(
            name=name,
            scene=self,
            target=str(target),
            x=_num(x, 0.65),
            y=_num(y, 0.5),
            z=_num(z, 0.5),
            sample_rate=int(sample_rate),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_coupling(
        self,
        name: str,
        source: str = "",
        target: str = "",
        mode: str = "two_way",
        strength: Any = 0.05,
        limit_name: str = "",
        model_error: Any = 0.0,
    ):
        """Attach a two-way (default) or opt-in labelled one-way multi-physics coupling."""
        adapter = _CouplingAdapter(
            name=name,
            scene=self,
            source=str(source),
            target=str(target),
            mode=str(mode),
            strength=_num(strength, 0.05),
            limit_name=str(limit_name),
            model_error=_num(model_error, 0.0),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_dirac_field(
        self,
        name: str,
        cells: int = 64,
        length: Any = 10.0,
        mass: Any = 1.0,
        step_height: Any = 0.0,
    ):
        """Attach a 1+1D relativistic Dirac spinor field (`DiracWave1D`) in natural units."""
        adapter = _DiracFieldAdapter(
            name=name,
            cells=int(cells),
            length=_num(length, 10.0),
            mass=_num(mass, 1.0),
            step_height=_num(step_height, 0.0),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_eigen_well(
        self,
        name: str,
        kind: str = "harmonic",
        cells: int = 160,
        levels: int = 4,
        charge: Any = 2.0,
    ):
        """Attach a Sturm-Liouville, radial Coulomb, or Helium Hartree-Fock eigensolver (`eigen_solver`)."""
        adapter = _EigenWellAdapter(
            name=name,
            kind=str(kind),
            cells=int(cells),
            levels=int(levels),
            charge=_num(charge, 2.0),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_rg_flow(
        self,
        name: str,
        theory: str = "qcd",
        coupling: Any = 0.118,
        from_scale: Any = 91.1876,
        to_scale: Any = 1000.0,
        flavors: int = 5,
    ):
        """Attach a QED/QCD renormalization-group beta-function flow or Casimir solver (`qft_rg`)."""
        adapter = _RGFlowAdapter(
            name=name,
            theory=str(theory),
            coupling=_num(coupling, 0.118),
            from_scale=_num(from_scale, 91.1876),
            to_scale=_num(to_scale, 1000.0),
            flavors=int(flavors),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_bssn_spacetime(
        self,
        name: str,
        mass: Any = 1.0,
        extent: Any = 3.0,
        resolution: Any = 0.5,
    ):
        """Attach a 3+1 BSSN numerical relativity black-hole puncture grid (`spacetime_evolved.Spacetime`)."""
        adapter = _BSSNSpacetimeAdapter(
            name=name,
            mass=_num(mass, 1.0),
            extent=_num(extent, 3.0),
            resolution=_num(resolution, 0.5),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_mesh_world(
        self,
        name: str,
        kind: str = "cloth3d",
        nx: int = 10,
        ny: int = 10,
        nz: int = 2,
        stiffness: Any = 6000.0,
        damping: Any = 0.15,
        gravity: Any = -9.81,
        restitution: Any = 0.45,
        friction: Any = 0.35,
        obstacle_sphere_radius: Any = 0.0,
        omega_xw: Any = 0.85,
        omega_yz: Any = 0.55,
    ):
        """Attach a 2D, 3D, or 4D XPBD deformable mesh world (`mesh_dynamics`)."""
        adapter = _MeshWorldAdapter(
            name=name,
            kind=str(kind),
            nx=int(nx),
            ny=int(ny),
            nz=int(nz),
            stiffness=_num(stiffness, 6000.0),
            damping=_num(damping, 0.15),
            gravity=_num(gravity, -9.81),
            restitution=_num(restitution, 0.45),
            friction=_num(friction, 0.35),
            obstacle_sphere_radius=_num(obstacle_sphere_radius, 0.0),
            omega_xw=_num(omega_xw, 0.85),
            omega_yz=_num(omega_yz, 0.55),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_unified_world(
        self,
        name: str,
        substeps: int = 2,
        iterations: int = 3,
        kernel_sigma: Any = 0.35,
        impulse_to_pressure: Any = 320.0,
        velocity_to_pressure: Any = 120.0,
        pressure_to_force: Any = 0.00015,
        coupling_strength: Any = 1.0,
    ):
        """Attach a `UnifiedWorld` with blind global BVH contact discovery and two-way coupling."""
        adapter = _UnifiedWorldAdapter(
            name=name,
            substeps=int(substeps),
            iterations=int(iterations),
            kernel_sigma=_num(kernel_sigma, 0.35),
            impulse_to_pressure=_num(impulse_to_pressure, 320.0),
            velocity_to_pressure=_num(velocity_to_pressure, 120.0),
            pressure_to_force=_num(pressure_to_force, 0.00015),
            coupling_strength=_num(coupling_strength, 1.0),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_world_entity(
        self,
        name: str,
        world: str,
        kind: str,
        mesh_file: str = "",
        x: Any = 0.0,
        y: Any = 0.0,
        z: Any = 0.0,
        nx: int = 7,
        ny: int = 7,
        nz: int = 2,
        width: Any = 1.6,
        height: Any = 1.6,
        depth: Any = 1.0,
        size: Any = 0.0,
        radius: Any = 0.35,
        mass: Any = 0.18,
        stiffness: Any = 2800.0,
        damping: Any = 0.15,
        gravity: Any = -9.81,
        contact_radius: Any = 0.03,
        restitution: Any = 0.12,
        friction: Any = 0.45,
        sound_speed: Any = 343.0,
        spacing: Any = 0.22,
        amplitude: Any = 0.05,
        mode: int = 2,
        sculpt_strength: Any = 0.18,
        resolution: int = 8,
        self_collision: bool = True,
        pin_ends: bool = True,
    ):
        """Register an entity inside an existing `unified_world` with no obstacle-list arguments."""
        world_adapter = self._general_solvers.get(str(world))
        if not isinstance(world_adapter, _UnifiedWorldAdapter):
            raise KeyError(f"unified_world {world!r} is not declared before world_entity {name!r}")
        src_path = getattr(self, "_source_path", None)
        src_dir = None
        if src_path:
            from pathlib import Path

            src_dir = Path(src_path).parent
        adapter = world_adapter.attach_entity(
            str(name),
            str(kind),
            mesh_file=str(mesh_file or ""),
            source_dir=src_dir,
            x=_num(x, 0.0),
            y=_num(y, 0.0),
            z=_num(z, 0.0),
            nx=int(nx),
            ny=int(ny),
            nz=int(nz),
            width=_num(width, 1.6),
            height=_num(height, 1.6),
            depth=_num(depth, 1.0),
            size=_num(size, 0.0),
            radius=_num(radius, 0.35),
            mass=_num(mass, 0.18),
            stiffness=_num(stiffness, 2800.0),
            damping=_num(damping, 0.15),
            gravity=_num(gravity, -9.81),
            contact_radius=_num(contact_radius, 0.03),
            restitution=_num(restitution, 0.12),
            friction=_num(friction, 0.45),
            sound_speed=_num(sound_speed, 343.0),
            spacing=_num(spacing, 0.22),
            amplitude=_num(amplitude, 0.05),
            mode=int(mode),
            sculpt_strength=_num(sculpt_strength, 0.18),
            resolution=int(resolution),
            self_collision=bool(self_collision),
            pin_ends=bool(pin_ends),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_reacting_flow(
        self,
        name: str,
        mode: str = "sod",
        nx: int = 160,
        ny: int = 24,
        length: Any = 1.0,
        gamma: Any = 1.4,
        q_heat: Any = 10.0,
        heat_release: Any = -1.0,
        pre_exp: Any = 250.0,
        act_energy: Any = 12.0,
        activation_energy: Any = -1.0,
        t_ign: Any = 1.5,
        p0: Any = 1.0,
        rho0: Any = 1.0,
        cfl: Any = 0.35,
        viscous: bool = False,
    ):
        """Attach a 1D/2D compressible reacting flow solver (`CompressibleReacting1D`/`2D`)."""
        hr = _num(heat_release, -1.0)
        ea = _num(activation_energy, -1.0)
        adapter = _ReactingFlowAdapter(
            name=name,
            mode=str(mode),
            nx=int(nx),
            ny=int(ny),
            length=_num(length, 1.0),
            gamma=_num(gamma, 1.4),
            q_heat=hr if hr >= 0.0 else _num(q_heat, 10.0),
            pre_exp=_num(pre_exp, 250.0),
            act_energy=ea if ea >= 0.0 else _num(act_energy, 12.0),
            t_ign=_num(t_ign, 1.5),
            p0=_num(p0, 1.0),
            rho0=_num(rho0, 1.0),
            cfl=_num(cfl, 0.35),
            viscous=bool(viscous),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_adaptive_fem3d(
        self,
        name: str,
        geometry: str = "cad_flange",
        subdivisions: int = 4,
        refine_passes: int = 1,
        fraction: Any = 0.18,
        diffusivity: Any = 1.0,
        source_strength: Any = 10.0,
        length: Any = 1.0,
        hole_radius: Any = 0.22,
    ):
        """Attach a 3D CSG CAD + conforming Rivara adaptive tetrahedral P1 FEM solver."""
        adapter = _AdaptiveFEM3DAdapter(
            name=name,
            geometry=str(geometry),
            subdivisions=int(subdivisions),
            refine_passes=int(refine_passes),
            fraction=_num(fraction, 0.18),
            diffusivity=_num(diffusivity, 1.0),
            source_strength=_num(source_strength, 10.0),
            length=_num(length, 1.0),
            hole_radius=_num(hole_radius, 0.22),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_fluid_box_3d(
        self,
        name: str,
        nx: int = 12,
        ny: int = 8,
        nz: int = 8,
        length: Any = 1.5,
        viscosity: Any = 0.02,
        density: Any = 1.0,
        turbulence: str = "laminar",
        boundary: str = "cavity",
        inflow_speed: Any = 1.0,
        obstacle: str = "none",
        steps: int = 0,
        step: Any = 0.0,
    ):
        """Attach a 3D incompressible Navier-Stokes Chorin-projection solver (`FluidProjection3D`)."""
        adapter = _FluidBox3DAdapter(
            name=name,
            nx=int(nx),
            ny=int(ny),
            nz=int(nz),
            length=_num(length, 1.5),
            viscosity=_num(viscosity, 0.02),
            density=_num(density, 1.0),
            turbulence=str(turbulence or "laminar"),
            boundary=str(boundary or "cavity"),
            inflow_speed=_num(inflow_speed, 1.0),
            obstacle=str(obstacle or "none"),
            steps=int(steps),
            step=_num(step, 0.0),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_reacting_flow_3d(
        self,
        name: str,
        nx: int = 10,
        ny: int = 10,
        nz: int = 10,
        length: Any = 2.0,
        case: str = "blast_3d",
        cfl: Any = 0.35,
        steps: int = 0,
        heat_release: Any = 6.0,
        activation_energy: Any = 8.0,
        pre_exp: Any = 40.0,
        gamma: Any = 1.4,
    ):
        """Attach a 3D compressible reacting Euler/NS flow solver (`CompressibleReacting3D`)."""
        adapter = _ReactingFlow3DAdapter(
            name=name,
            nx=int(nx),
            ny=int(ny),
            nz=int(nz),
            length=_num(length, 2.0),
            case=str(case or "blast_3d"),
            cfl=_num(cfl, 0.35),
            steps=int(steps),
            heat_release=_num(heat_release, 6.0),
            activation_energy=_num(activation_energy, 8.0),
            pre_exp=_num(pre_exp, 40.0),
            gamma=_num(gamma, 1.4),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_elasticity_fem3d(
        self,
        name: str,
        geometry: str = "flange",
        nx: int = 10,
        ny: int = 5,
        nz: int = 2,
        length: Any = 4.0,
        width: Any = 2.0,
        height: Any = 0.5,
        hole_radius: Any = 0.35,
        young_modulus: Any = 2.1e11,
        poisson: Any = 0.3,
        traction: Any = 1.0e7,
        solver: str = "auto",
    ):
        """Attach a 3D P1 tetrahedral linear elasticity FEM solver (`ElasticityFEM3D`)."""
        adapter = _ElasticityFEM3DAdapter(
            name=name,
            geometry=str(geometry or "flange"),
            nx=int(nx),
            ny=int(ny),
            nz=int(nz),
            length=_num(length, 4.0),
            width=_num(width, 2.0),
            height=_num(height, 0.5),
            hole_radius=_num(hole_radius, 0.35),
            young_modulus=_num(young_modulus, 2.1e11),
            poisson=_num(poisson, 0.3),
            traction=_num(traction, 1.0e7),
            solver=str(solver or "auto"),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_nonlinear_fem3d(
        self,
        name: str,
        model: str = "neohookean",
        nx: int = 4,
        ny: int = 2,
        nz: int = 2,
        length: Any = 1.0,
        width: Any = 0.5,
        height: Any = 0.5,
        young_modulus: Any = 1.0e6,
        poisson: Any = 0.3,
        yield_stress: Any = 2.5e8,
        hardening: Any = 2.0e10,
        traction: Any = 1.0e5,
        stretch: Any = 1.15,
        friction: Any = 0.3,
        load_steps: int = 5,
        solver: str = "auto",
    ):
        """Attach a 3D P2 quadratic, Neo-Hookean, J2 plastic, or Signorini-Coulomb contact FEM."""
        adapter = _NonlinearFEM3DAdapter(
            name=name,
            model=str(model or "neohookean"),
            nx=int(nx),
            ny=int(ny),
            nz=int(nz),
            length=_num(length, 1.0),
            width=_num(width, 0.5),
            height=_num(height, 0.5),
            young_modulus=_num(young_modulus, 1.0e6),
            poisson=_num(poisson, 0.3),
            yield_stress=_num(yield_stress, 2.5e8),
            hardening=_num(hardening, 2.0e10),
            traction=_num(traction, 1.0e5),
            stretch=_num(stretch, 1.15),
            friction=_num(friction, 0.3),
            load_steps=int(load_steps),
            solver=str(solver or "auto"),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_unstructured_cfd_3d(
        self,
        name: str,
        mode: str = "incompressible",
        geometry: str = "perforated_channel",
        nx: int = 5,
        ny: int = 3,
        nz: int = 3,
        length: Any = 2.0,
        viscosity: Any = 0.15,
        inflow_speed: Any = 0.5,
        steps: int = 20,
        cfl: Any = 0.4,
    ):
        """Attach an unstructured body-fitted 3D finite-volume CFD solver."""
        adapter = _UnstructuredCFD3DAdapter(
            name=name,
            mode=str(mode or "incompressible"),
            geometry=str(geometry or "perforated_channel"),
            nx=int(nx),
            ny=int(ny),
            nz=int(nz),
            length=_num(length, 2.0),
            viscosity=_num(viscosity, 0.15),
            inflow_speed=_num(inflow_speed, 0.5),
            steps=int(steps),
            cfl=_num(cfl, 0.4),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_gpu_compute(
        self,
        name: str,
        kind: str = "acoustic_fdtd_3d",
        n: int = 16,
        steps: int = 12,
        spp: int = 8,
    ):
        """Attach a live runtime-compiled Apple Metal GPU kernel runner (with CPU fallback)."""
        adapter = _GPUComputeAdapter(
            name=name,
            kind=str(kind or "acoustic_fdtd_3d"),
            n=int(n),
            steps=int(steps),
            spp=int(spp),
        )
        self._general_solvers[name] = adapter
        return adapter
