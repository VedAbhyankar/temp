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
from mathematics.core.units_energy import JOULE
from simulation.datasets import materials as materials_mod
from simulation.solvers import (
    acoustics as acoustics_mod,
    bridges as bridges_mod,
    dirac as dirac_mod,
    eigen_solver as eigen_mod,
    elasticity as elasticity_mod,
    fem2d as fem_mod,
    fluid_projection as fluid_mod,
    geometry as geometry_mod,
    lindblad as lindblad_mod,
    maxwell_fdtd as maxwell_mod,
    plasma as plasma_mod,
    qft_rg as qft_rg_mod,
    quantum as quantum_mod,
    spacetime_evolved as bssn_mod,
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


def _num(val: Any, default: float) -> float:
    if val is None:
        return float(default)
    return float(val.value if hasattr(val, "value") else val)


def _apply_stl_to_2d(solver: Any, stl_path: str, nx: int, ny: int, length: float) -> int:
    """Load an ASCII or binary STL file and apply its 2D voxelized footprint onto a 2D solver."""
    from pathlib import Path

    raw_p = str(stl_path or "").strip().strip('"').strip("'")
    if not raw_p:
        return 0
    path = Path(raw_p).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"obstacle_stl file not found: {raw_p}")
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
    ):
        self.name = name
        self.kind = "fluid_box"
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
            )
        else:
            self.solver = fluid_mod.FluidProjection2D(
                nx=nx, ny=ny, Lx=length, Ly=length, nu=viscosity, boundary="cavity",
                lid_velocity=lid_speed, smagorinsky_cs=smagorinsky_cs,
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
        self.solver.step(dt)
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
