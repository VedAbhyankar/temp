"""General 1D and 2D pure-Python staggered-grid FDTD acoustic wave solvers (`AcousticWave1D`, `AcousticWave2D`).

Evolves the first-order acoustic pressure-velocity equations on arbitrary uniform grids with
spatially varying sound speed c(x) and density rho(x), reflecting/open/periodic/absorbing (Mur
1st-order) boundaries, thermoviscous damping, stationary or moving point sources (producing
Doppler shifts and supersonic Mach cones), and microphone probe histories suitable for direct
PCM `.wav` sonification via `simulation.observables.audio`.

Standard library, `mathematics/`, `physics/`, and `simulation/` only.
"""

from __future__ import annotations

import array
import math
from typing import Callable, Sequence

from simulation.solvers.field_grid import FieldWorldError
from simulation.solvers.state import FieldSlot, WorldState

_BC_MAP = {"rigid": 0, "open": 1, "periodic": 2, "absorbing": 3}


class AcousticWave1D:
    """1D pure-Python acoustic wave FDTD solver with arbitrary c(x)/rho(x) and probe recording."""

    def __init__(
        self,
        n: int,
        length: float,
        *,
        sound_speed: float | Sequence[float] = 343.0,
        density: float | Sequence[float] = 1.225,
        boundary: str = "rigid",
        damping: float = 0.0,
        backend: str = "python",
    ):
        if n < 4 or length <= 0.0:
            raise FieldWorldError(
                "A10.38", f"AcousticWave1D needs n >= 4 and length > 0, got n={n}, L={length}"
            )
        if boundary not in _BC_MAP:
            raise FieldWorldError(
                "A10.38", f"boundary must be one of {sorted(_BC_MAP)}, got {boundary!r}"
            )
        if backend not in ("auto", "python"):
            raise ValueError(f"backend must be 'auto' or 'python' (got {backend!r})")
        self.n = int(n)
        self.length = float(length)
        self.dx = self.length / (self.n - 1 if boundary != "periodic" else self.n)
        self.boundary = boundary
        self._bc_code = _BC_MAP[boundary]
        self.damping = float(damping)
        rho_list = (
            [float(density)] * self.n
            if isinstance(density, (int, float))
            else [float(x) for x in density]
        )
        c_list = (
            [float(sound_speed)] * self.n
            if isinstance(sound_speed, (int, float))
            else [float(x) for x in sound_speed]
        )
        if len(rho_list) != self.n or len(c_list) != self.n:
            raise FieldWorldError("A10.38", "density and sound_speed arrays must have length n")
        self.rho = array.array("d", rho_list)
        self.c = array.array("d", c_list)
        self.kappa = array.array("d", [r * c * c for r, c in zip(rho_list, c_list)])
        self.c_max = max(c_list)
        self.p = array.array("d", [0.0] * self.n)
        self.v = array.array("d", [0.0] * self.n)
        self.t = 0.0
        self.steps = 0
        self._probes: dict[str, tuple[int, list[float], list[float]]] = {}
        self.backend = "python"

    def set_pressure(self, fn: Callable[[float], float]) -> None:
        """Initialize pressure p(x) from a callable fn(x)."""
        for i in range(self.n):
            self.p[i] = float(fn(i * self.dx))

    def add_probe(self, name: str, x: float) -> int:
        """Attach a microphone pressure probe at position x (metres)."""
        idx = max(0, min(self.n - 1, int(round(x / self.dx))))
        self._probes[name] = (idx, [self.t], [float(self.p[idx])])
        return idx

    def probe_history(self, name: str) -> tuple[list[float], list[float]]:
        """Return (times, pressures) recorded at microphone probe `name`."""
        _, ts, ps = self._probes[name]
        return list(ts), list(ps)

    def energy(self) -> float:
        """Total discrete acoustic energy integral over the 1D domain."""
        total = 0.0
        for i in range(self.n):
            total += (self.p[i] * self.p[i]) / (2.0 * self.kappa[i])
        end = self.n if self.boundary == "periodic" else self.n - 1
        for i in range(end):
            rf = 0.5 * (self.rho[i] + self.rho[(i + 1) % self.n])
            total += 0.5 * rf * self.v[i] * self.v[i]
        return total * self.dx

    def _step_python(self, dt: float, src_idx: int, src_val: float) -> None:
        n, dx, bc, damp = self.n, self.dx, self._bc_code, self.damping
        inv_dx = 1.0 / dx
        d_fac = 1.0 / (1.0 + 0.5 * damp * dt)
        d_mul = 1.0 - 0.5 * damp * dt
        p, v, rho, kappa = self.p, self.v, self.rho, self.kappa
        p_left_old, p_right_old = p[0], p[n - 1]
        for i in range(n - 1):
            rf = 0.5 * (rho[i] + rho[i + 1])
            v[i] = (v[i] * d_mul - (dt / rf) * (p[i + 1] - p[i]) * inv_dx) * d_fac
        if bc == 2:
            rf = 0.5 * (rho[n - 1] + rho[0])
            v[n - 1] = (v[n - 1] * d_mul - (dt / rf) * (p[0] - p[n - 1]) * inv_dx) * d_fac
        else:
            v[n - 1] = 0.0
        for i in range(1, n - 1):
            p[i] = (p[i] * d_mul - dt * kappa[i] * (v[i] - v[i - 1]) * inv_dx) * d_fac
        if bc == 2:
            p[0] = (p[0] * d_mul - dt * kappa[0] * (v[0] - v[n - 1]) * inv_dx) * d_fac
            p[n - 1] = (p[n - 1] * d_mul - dt * kappa[n - 1] * (v[n - 1] - v[n - 2]) * inv_dx) * d_fac
        elif bc == 0:
            p[0] = (p[0] * d_mul - dt * kappa[0] * (v[0] * inv_dx)) * d_fac
            p[n - 1] = (p[n - 1] * d_mul - dt * kappa[n - 1] * (-v[n - 2] * inv_dx)) * d_fac
        elif bc == 1:
            p[0] = 0.0
            p[n - 1] = 0.0
        else:
            c0 = math.sqrt(kappa[0] / rho[0])
            cn = math.sqrt(kappa[n - 1] / rho[n - 1])
            p[0] = p[1] + ((c0 * dt - dx) / (c0 * dt + dx)) * (p[1] - p_left_old)
            p[n - 1] = p[n - 2] + ((cn * dt - dx) / (cn * dt + dx)) * (p[n - 2] - p_right_old)
        if 0 <= src_idx < n:
            p[src_idx] += dt * src_val

    def step(
        self,
        dt: float,
        steps: int = 1,
        *,
        source: Callable[[float], tuple[float, float]] | None = None,
    ) -> None:
        """Advance `steps` timesteps of size `dt`; optional `source(t) -> (x_pos, pressure_rate)`."""
        cfl = self.c_max * dt / self.dx
        if cfl > 1.0 + 1e-12:
            raise FieldWorldError("A10.38", f"AcousticWave1D CFL={cfl:.4g} exceeds 1.0 (A10.38)")
        for _ in range(int(steps)):
            src_idx, src_val = -1, 0.0
            if source is not None:
                sx, sval = source(self.t)
                src_idx = max(0, min(self.n - 1, int(round(sx / self.dx))))
                src_val = float(sval)
            self._step_python(dt, src_idx, src_val)
            self.t += dt
            self.steps += 1
            for idx, ts, ps in self._probes.values():
                ts.append(self.t)
                ps.append(float(self.p[idx]))


class AcousticWave2D:
    """2D pure-Python acoustic wave FDTD solver with moving Doppler/Mach sources and audio probes."""

    def __init__(
        self,
        nx: int,
        ny: int,
        lx: float,
        ly: float,
        *,
        sound_speed: float | Sequence[float] = 343.0,
        density: float | Sequence[float] = 1.225,
        boundary: str = "absorbing",
        damping: float = 0.0,
        nonlinearity_beta: float = 0.0,
        backend: str = "python",
    ):
        if nx < 8 or ny < 8 or lx <= 0.0 or ly <= 0.0:
            raise FieldWorldError("A10.38", "AcousticWave2D needs nx, ny >= 8 and lx, ly > 0")
        if boundary not in _BC_MAP:
            raise FieldWorldError(
                "A10.38", f"boundary must be one of {sorted(_BC_MAP)}, got {boundary!r}"
            )
        if backend not in ("auto", "python"):
            raise ValueError(f"backend must be 'auto' or 'python' (got {backend!r})")
        self.nx, self.ny = int(nx), int(ny)
        self.lx, self.ly = float(lx), float(ly)
        self.dx = self.lx / (self.nx - 1 if boundary != "periodic" else self.nx)
        self.dy = self.ly / (self.ny - 1 if boundary != "periodic" else self.ny)
        self.boundary = boundary
        self._bc_code = _BC_MAP[boundary]
        self.damping = float(damping)
        self.nonlinearity_beta = float(nonlinearity_beta)
        n = self.nx * self.ny
        self.solid_mask = bytearray(n)
        self.absorber_mask = array.array("d", [1.0] * n)
        rho_list = (
            [float(density)] * n
            if isinstance(density, (int, float))
            else [float(x) for x in density]
        )
        c_list = (
            [float(sound_speed)] * n
            if isinstance(sound_speed, (int, float))
            else [float(x) for x in sound_speed]
        )
        if len(rho_list) != n or len(c_list) != n:
            raise FieldWorldError("A10.38", "density and sound_speed arrays must have length nx * ny")
        self.rho = array.array("d", rho_list)
        self.c = array.array("d", c_list)
        self.kappa = array.array("d", [r * c * c for r, c in zip(rho_list, c_list)])
        self.c_max = max(c_list)
        self.p = array.array("d", [0.0] * n)
        self.vx = array.array("d", [0.0] * n)
        self.vy = array.array("d", [0.0] * n)
        self.t = 0.0
        self.steps = 0
        self._probes: dict[str, tuple[int, list[float], list[float]]] = {}
        self.backend = "python"
        # Precompute face inverse densities and absorbing sponge table once
        self._inv_rho_x = array.array(
            "d",
            [
                2.0 / (rho_list[j * self.nx + i] + rho_list[j * self.nx + ((i + 1) % self.nx)])
                for j in range(self.ny)
                for i in range(self.nx)
            ],
        )
        self._inv_rho_y = array.array(
            "d",
            [
                2.0 / (rho_list[j * self.nx + i] + rho_list[((j + 1) % self.ny) * self.nx + i])
                for j in range(self.ny)
                for i in range(self.nx)
            ],
        )
        self._sponge: list[tuple[int, float]] = []
        if self._bc_code == 3:
            pad = 4
            for j in range(self.ny):
                for i in range(self.nx):
                    dist = min(i, self.nx - 1 - i, j, self.ny - 1 - j)
                    if dist < pad:
                        frac = (pad - dist) / float(pad)
                        self._sponge.append((j * self.nx + i, math.exp(-0.18 * frac * frac)))

    def pressure_field(self) -> list[float]:
        """Return flat row-major pressure array of length ny * nx."""
        return list(self.p)

    def add_solid_box(self, x0: float, y0: float, x1: float, y1: float) -> int:
        """Mark an internal rigid solid obstacle box where normal velocities vanish."""
        count = 0
        for j in range(self.ny):
            y = j * self.dy
            if y0 <= y <= y1:
                row = j * self.nx
                for i in range(self.nx):
                    x = i * self.dx
                    if x0 <= x <= x1:
                        self.solid_mask[row + i] = 1
                        count += 1
        return count

    def apply_sdf(self, sdf, z_slice: float = 0.0) -> int:
        """Apply a CSG/SDF obstacle mask (`simulation.solvers.geometry.SDF`) onto this 2D acoustic grid."""
        from simulation.solvers.geometry import voxelize_sdf_2d

        mask = voxelize_sdf_2d(sdf, self.nx, self.ny, self.lx, self.ly, z_slice=z_slice)
        count = 0
        for k, flag in enumerate(mask):
            if flag:
                self.solid_mask[k] = 1
                count += 1
        return count

    def add_absorber_box(self, x0: float, y0: float, x1: float, y1: float, attenuation: float = 0.92) -> int:
        """Mark an internal acoustic absorber region with per-step damping factor in (0, 1]."""
        att = max(0.1, min(1.0, float(attenuation)))
        count = 0
        for j in range(self.ny):
            y = j * self.dy
            if y0 <= y <= y1:
                row = j * self.nx
                for i in range(self.nx):
                    x = i * self.dx
                    if x0 <= x <= x1:
                        self.absorber_mask[row + i] = min(self.absorber_mask[row + i], att)
                        count += 1
        return count

    def sample_pressure(self, x: float, y: float) -> float:
        """Return pressure at (x, y) via nearest cell lookup."""
        ix = max(0, min(self.nx - 1, int(round(x / self.dx))))
        iy = max(0, min(self.ny - 1, int(round(y / self.dy))))
        return float(self.p[iy * self.nx + ix])

    def inject_normal_velocity(self, x: float, y: float, vn: float, dt: float) -> None:
        """Inject vibrating-boundary normal velocity flux into the acoustic pressure field."""
        ix = max(0, min(self.nx - 1, int(round(x / self.dx))))
        iy = max(0, min(self.ny - 1, int(round(y / self.dy))))
        k = iy * self.nx + ix
        self.p[k] += dt * self.kappa[k] * float(vn) / min(self.dx, self.dy)

    def add_probe(self, name: str, x: float, y: float) -> tuple[int, int]:
        """Attach a microphone probe at (x, y) in metres."""
        ix = max(0, min(self.nx - 1, int(round(x / self.dx))))
        iy = max(0, min(self.ny - 1, int(round(y / self.dy))))
        flat = iy * self.nx + ix
        self._probes[name] = (flat, [self.t], [float(self.p[flat])])
        return ix, iy

    def probe_history(self, name: str) -> tuple[list[float], list[float]]:
        _, ts, ps = self._probes[name]
        return list(ts), list(ps)

    def energy(self) -> float:
        """Total discrete acoustic energy integral over the 2D domain."""
        total = 0.0
        for k in range(self.nx * self.ny):
            total += (self.p[k] * self.p[k]) / (2.0 * self.kappa[k])
            total += 0.5 * self.rho[k] * (self.vx[k] * self.vx[k] + self.vy[k] * self.vy[k])
        return total * self.dx * self.dy

    def _step_python(self, dt: float, sx: int, sy: int, sval: float) -> None:
        nx, ny, bc = self.nx, self.ny, self._bc_code
        inv_dx, inv_dy = 1.0 / self.dx, 1.0 / self.dy
        dt_inv_dx, dt_inv_dy = dt * inv_dx, dt * inv_dy
        d_fac = 1.0 / (1.0 + 0.5 * self.damping * dt)
        d_mul = 1.0 - 0.5 * self.damping * dt
        p, vx, vy, kappa = self.p, self.vx, self.vy, self.kappa
        inv_rx, inv_ry = self._inv_rho_x, self._inv_rho_y
        nx_m1 = nx - 1
        ny_m1 = ny - 1
        for j in range(ny):
            row = j * nx
            for i in range(nx_m1):
                k = row + i
                vx[k] = (vx[k] * d_mul - dt_inv_dx * inv_rx[k] * (p[k + 1] - p[k])) * d_fac
            end_k = row + nx_m1
            if bc == 2:
                vx[end_k] = (vx[end_k] * d_mul - dt_inv_dx * inv_rx[end_k] * (p[row] - p[end_k])) * d_fac
            else:
                vx[end_k] = 0.0
        for j in range(ny_m1):
            row = j * nx
            rowp = row + nx
            for i in range(nx):
                k = row + i
                vy[k] = (vy[k] * d_mul - dt_inv_dy * inv_ry[k] * (p[rowp + i] - p[k])) * d_fac
        last_row = ny_m1 * nx
        if bc == 2:
            for i in range(nx):
                k = last_row + i
                vy[k] = (vy[k] * d_mul - dt_inv_dy * inv_ry[k] * (p[i] - p[k])) * d_fac
        else:
            for i in range(nx):
                vy[last_row + i] = 0.0
        # Interior pressure update (branch-free for linear; nonlinear kappa_eff when beta != 0)
        beta = self.nonlinearity_beta
        for j in range(1, ny_m1):
            row = j * nx
            rowm = row - nx
            for i in range(1, nx_m1):
                k = row + i
                div_v = (vx[k] - vx[k - 1]) * inv_dx + (vy[k] - vy[rowm + i]) * inv_dy
                k_eff = kappa[k]
                if beta != 0.0:
                    # Westervelt/Burgers nonlinear steepening: c_eff^2 = c0^2 (1 + 2 beta p / kappa)
                    k_eff = kappa[k] * max(0.25, min(4.0, 1.0 + 2.0 * beta * p[k] / kappa[k]))
                p[k] = (p[k] * d_mul - dt * k_eff * div_v) * d_fac
        # Perimeter cells
        for j in range(ny):
            row = j * nx
            rowm = (ny_m1 if j == 0 else j - 1) * nx
            cols = range(nx) if (j == 0 or j == ny_m1) else (0, nx_m1)
            for i in cols:
                k = row + i
                if bc == 1 and (i == 0 or i == nx_m1 or j == 0 or j == ny_m1):
                    p[k] = 0.0
                    continue
                vx_r = 0.0 if (i == nx_m1 and bc != 2) else vx[k]
                vx_l = (vx[row + nx_m1] if bc == 2 else 0.0) if i == 0 else vx[k - 1]
                vy_u = 0.0 if (j == ny_m1 and bc != 2) else vy[k]
                vy_d = (vy[last_row + i] if bc == 2 else 0.0) if j == 0 else vy[rowm + i]
                div_v = (vx_r - vx_l) * inv_dx + (vy_u - vy_d) * inv_dy
                p[k] = (p[k] * d_mul - dt * kappa[k] * div_v) * d_fac
        if self._sponge:
            for k, att in self._sponge:
                p[k] *= att
                vx[k] *= att
                vy[k] *= att
        solid = self.solid_mask
        absorber = self.absorber_mask
        for k in range(nx * ny):
            if solid[k]:
                vx[k] = 0.0
                vy[k] = 0.0
                p[k] = 0.0
            elif absorber[k] < 1.0:
                att = absorber[k]
                p[k] *= att
                vx[k] *= att
                vy[k] *= att
        if 0 <= sx < nx and 0 <= sy < ny:
            p[sy * nx + sx] += dt * sval

    def step(
        self,
        dt: float,
        steps: int = 1,
        *,
        source: Callable[[float], tuple[float, float, float]] | None = None,
    ) -> None:
        """Advance `steps` timesteps; optional `source(t) -> (x, y, pressure_rate)`."""
        cfl = self.c_max * dt * math.hypot(1.0 / self.dx, 1.0 / self.dy)
        if cfl > 1.0 + 1e-12:
            raise FieldWorldError("A10.38", f"AcousticWave2D CFL={cfl:.4g} exceeds 1.0 (A10.38)")
        for _ in range(int(steps)):
            sx, sy, sval = -1, -1, 0.0
            if source is not None:
                x_pos, y_pos, val = source(self.t)
                sx = max(0, min(self.nx - 1, int(round(x_pos / self.dx))))
                sy = max(0, min(self.ny - 1, int(round(y_pos / self.dy))))
                sval = float(val)
            self._step_python(dt, sx, sy, sval)
            self.t += dt
            self.steps += 1
            for flat, ts, ps in self._probes.values():
                ts.append(self.t)
                ps.append(float(self.p[flat]))


class AcousticWave3D:
    """Pure-Python 3D staggered-grid FDTD acoustic solver with obstacle masks and virtual microphones."""

    def __init__(
        self,
        nx: int,
        ny: int,
        nz: int,
        lx: float,
        ly: float,
        lz: float,
        *,
        sound_speed: float = 343.0,
        density: float = 1.225,
        boundary: str = "rigid",
        damping: float = 0.0,
        nonlinearity_beta: float = 0.0,
    ):
        if nx < 4 or ny < 4 or nz < 4 or lx <= 0.0 or ly <= 0.0 or lz <= 0.0:
            raise FieldWorldError("A10.38", "AcousticWave3D needs nx, ny, nz >= 4 and positive lengths")
        if boundary not in _BC_MAP:
            raise FieldWorldError("A10.38", f"boundary must be one of {sorted(_BC_MAP)}, got {boundary!r}")
        self.nx, self.ny, self.nz = int(nx), int(ny), int(nz)
        self.lx, self.ly, self.lz = float(lx), float(ly), float(lz)
        self.dx = self.lx / (self.nx if boundary == "periodic" else self.nx - 1)
        self.dy = self.ly / (self.ny if boundary == "periodic" else self.ny - 1)
        self.dz = self.lz / (self.nz if boundary == "periodic" else self.nz - 1)
        self.boundary = boundary
        self._bc_code = _BC_MAP[boundary]
        self.c0 = float(sound_speed)
        self.rho0 = float(density)
        self.kappa0 = self.rho0 * self.c0 * self.c0
        self.damping = max(0.0, float(damping))
        self.nonlinearity_beta = float(nonlinearity_beta)
        n = self.nx * self.ny * self.nz
        self.p = array.array("d", [0.0] * n)
        self.vx = array.array("d", [0.0] * n)
        self.vy = array.array("d", [0.0] * n)
        self.vz = array.array("d", [0.0] * n)
        self.solid_mask = bytearray(n)
        self.t = 0.0
        self.steps = 0
        self._probes: dict[str, tuple[int, list[float], list[float]]] = {}
        self._sponge: list[tuple[int, float]] = []
        if self._bc_code == 3:
            pad = max(1, min(2, min(self.nx, self.ny, self.nz) // 4))
            for k in range(self.nz):
                for j in range(self.ny):
                    for i in range(self.nx):
                        dist = min(i, self.nx - 1 - i, j, self.ny - 1 - j, k, self.nz - 1 - k)
                        if dist < pad:
                            frac = (pad - dist) / float(pad)
                            self._sponge.append(((k * self.ny + j) * self.nx + i, math.exp(-0.20 * frac * frac)))

    def _idx(self, i: int, j: int, k: int) -> int:
        return (k * self.ny + j) * self.nx + i

    def set_gaussian_pulse(
        self,
        amplitude: float = 1.0,
        x0: float | None = None,
        y0: float | None = None,
        z0: float | None = None,
        width: float | None = None,
    ) -> None:
        """Seed a 3D spherical Gaussian pressure pulse."""
        cx = 0.5 * self.lx if x0 is None else float(x0)
        cy = 0.5 * self.ly if y0 is None else float(y0)
        cz = 0.5 * self.lz if z0 is None else float(z0)
        sig = 0.16 * min(self.lx, self.ly, self.lz) if width is None else max(1e-9, float(width))
        inv2 = 1.0 / (2.0 * sig * sig)
        for k in range(self.nz):
            z = k * self.dz
            for j in range(self.ny):
                y = j * self.dy
                for i in range(self.nx):
                    x = i * self.dx
                    r2 = (x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2
                    self.p[self._idx(i, j, k)] = amplitude * math.exp(-r2 * inv2)

    def add_solid_box(self, x0: float, y0: float, z0: float, x1: float, y1: float, z1: float) -> int:
        count = 0
        for k in range(self.nz):
            z = k * self.dz
            if not (z0 <= z <= z1):
                continue
            for j in range(self.ny):
                y = j * self.dy
                if not (y0 <= y <= y1):
                    continue
                for i in range(self.nx):
                    x = i * self.dx
                    if x0 <= x <= x1:
                        self.solid_mask[self._idx(i, j, k)] = 1
                        count += 1
        return count

    def apply_sdf(self, sdf) -> int:
        """Apply a 3D CSG/SDF obstacle mask (`simulation.solvers.geometry.SDF`) onto this 3D acoustic grid."""
        from simulation.solvers.geometry import voxelize_sdf_3d

        mask = voxelize_sdf_3d(sdf, self.nx, self.ny, self.nz, self.lx, self.ly, self.lz)
        count = 0
        for idx, flag in enumerate(mask):
            if flag:
                self.solid_mask[idx] = 1
                self.p[idx] = 0.0
                self.vx[idx] = self.vy[idx] = self.vz[idx] = 0.0
                count += 1
        return count

    def add_probe(self, name: str, x: float, y: float, z: float) -> tuple[int, int, int]:
        ix = max(0, min(self.nx - 1, int(round(x / self.dx))))
        iy = max(0, min(self.ny - 1, int(round(y / self.dy))))
        iz = max(0, min(self.nz - 1, int(round(z / self.dz))))
        flat = self._idx(ix, iy, iz)
        self._probes[name] = (flat, [self.t], [float(self.p[flat])])
        return ix, iy, iz

    def probe_history(self, name: str) -> tuple[list[float], list[float]]:
        _, ts, ps = self._probes[name]
        return list(ts), list(ps)

    def midplane_pressure(self) -> list[float]:
        kz = self.nz // 2
        off = kz * self.ny * self.nx
        return list(self.p[off : off + self.ny * self.nx])

    def energy(self) -> float:
        inv_2k = 0.5 / self.kappa0
        half_rho = 0.5 * self.rho0
        p, vx, vy, vz = self.p, self.vx, self.vy, self.vz
        total = 0.0
        for idx in range(self.nx * self.ny * self.nz):
            total += inv_2k * p[idx] * p[idx] + half_rho * (vx[idx] * vx[idx] + vy[idx] * vy[idx] + vz[idx] * vz[idx])
        return total * self.dx * self.dy * self.dz

    def step(
        self,
        dt: float,
        steps: int = 1,
        *,
        source: Callable[[float], tuple[float, float, float, float]] | None = None,
    ) -> None:
        cfl = self.c0 * dt * math.sqrt(1.0 / (self.dx * self.dx) + 1.0 / (self.dy * self.dy) + 1.0 / (self.dz * self.dz))
        if cfl > 1.0 + 1e-12:
            raise FieldWorldError("A10.38", f"AcousticWave3D CFL={cfl:.4g} exceeds 1.0 (A10.38)")
        nx, ny, nz = self.nx, self.ny, self.nz
        plane = nx * ny
        inv_dx, inv_dy, inv_dz = 1.0 / self.dx, 1.0 / self.dy, 1.0 / self.dz
        dt_rho = dt / self.rho0
        d_mul = 1.0 - 0.5 * self.damping * dt
        d_fac = 1.0 / (1.0 + 0.5 * self.damping * dt)
        p, vx, vy, vz = self.p, self.vx, self.vy, self.vz
        periodic = self._bc_code == 2
        is_open = self._bc_code == 1
        beta = self.nonlinearity_beta
        kappa0 = self.kappa0
        solid = self.solid_mask

        for _ in range(int(steps)):
            for k in range(nz):
                k0 = k * plane
                kp = ((k + 1) % nz) * plane
                for j in range(ny):
                    j0 = j * nx
                    jp = ((j + 1) % ny) * nx
                    for i in range(nx):
                        idx = k0 + j0 + i
                        if i + 1 < nx or periodic:
                            vx[idx] = (vx[idx] * d_mul - dt_rho * (p[k0 + j0 + ((i + 1) % nx)] - p[idx]) * inv_dx) * d_fac
                        else:
                            vx[idx] = 0.0
                        if j + 1 < ny or periodic:
                            vy[idx] = (vy[idx] * d_mul - dt_rho * (p[k0 + jp + i] - p[idx]) * inv_dy) * d_fac
                        else:
                            vy[idx] = 0.0
                        if k + 1 < nz or periodic:
                            vz[idx] = (vz[idx] * d_mul - dt_rho * (p[kp + j0 + i] - p[idx]) * inv_dz) * d_fac
                        else:
                            vz[idx] = 0.0

            for k in range(nz):
                k0 = k * plane
                km = ((k - 1) % nz) * plane
                for j in range(ny):
                    j0 = j * nx
                    jm = ((j - 1) % ny) * nx
                    for i in range(nx):
                        idx = k0 + j0 + i
                        if solid[idx]:
                            p[idx] = vx[idx] = vy[idx] = vz[idx] = 0.0
                            continue
                        if is_open and (i == 0 or i == nx - 1 or j == 0 or j == ny - 1 or k == 0 or k == nz - 1):
                            p[idx] = 0.0
                            continue
                        vx_l = vx[k0 + j0 + ((i - 1) % nx)] if (i > 0 or periodic) else 0.0
                        vy_d = vy[k0 + jm + i] if (j > 0 or periodic) else 0.0
                        vz_b = vz[km + j0 + i] if (k > 0 or periodic) else 0.0
                        div_v = (vx[idx] - vx_l) * inv_dx + (vy[idx] - vy_d) * inv_dy + (vz[idx] - vz_b) * inv_dz
                        k_eff = kappa0 * max(0.25, min(4.0, 1.0 + 2.0 * beta * p[idx] / kappa0)) if beta != 0.0 else kappa0
                        p[idx] = (p[idx] * d_mul - dt * k_eff * div_v) * d_fac

            if self._sponge:
                for idx, att in self._sponge:
                    p[idx] *= att
                    vx[idx] *= att
                    vy[idx] *= att
                    vz[idx] *= att
            if source is not None:
                sx, sy, sz, sval = source(self.t)
                ix = max(0, min(nx - 1, int(round(sx / self.dx))))
                iy = max(0, min(ny - 1, int(round(sy / self.dy))))
                iz = max(0, min(nz - 1, int(round(sz / self.dz))))
                p[self._idx(ix, iy, iz)] += dt * float(sval)

            self.t += dt
            self.steps += 1
            for flat, ts, ps in self._probes.values():
                ts.append(self.t)
                ps.append(float(self.p[flat]))


class VibroAcousticCouplingTerm:
    """Two-way (default) or labelled one-way coupling between a vibrating structure and `AcousticWave2D`.

    In two-way mode (`two_way=True`, default per GOAL.md):
      - Structure velocity `v_struct` injects normal acoustic volume flux into the acoustic medium.
      - Local acoustic pressure `p(x_s, y_s)` exerts reaction force `-area * p` back onto the structure.
    In one-way mode (`two_way=False`), records the omitted fluid-loading model error `|area * p / (m omega^2)|`.
    """

    kind = "coupling"

    def __init__(
        self,
        name: str,
        acoustic: AcousticWave2D,
        body_name: str,
        *,
        x: float,
        y: float,
        area: float = 0.05,
        two_way: bool = True,
    ):
        self.name = name
        self.acoustic = acoustic
        self.body_name = body_name
        self.x = float(x)
        self.y = float(y)
        self.area = float(area)
        self.two_way = bool(two_way)
        self.max_back_force = 0.0

    def install(self, state: WorldState) -> None:
        state.scalars.setdefault(f"{self.name}.model_error_force", 0.0)

    def step(self, state: WorldState, dt: float) -> None:
        vel = state.velocities.get(self.body_name)
        if not vel:
            return
        vn = float(vel[0])
        self.acoustic.inject_normal_velocity(self.x, self.y, vn, dt)
        p_loc = self.acoustic.sample_pressure(self.x, self.y)
        back_force = -self.area * p_loc
        self.max_back_force = max(self.max_back_force, abs(back_force))
        if self.two_way:
            mass = max(1e-12, float(state.masses.get(self.body_name, 1.0)))
            vel[0] = vn + (back_force / mass) * dt
            state.scalars[f"{self.name}.model_error_force"] = 0.0
        else:
            state.scalars[f"{self.name}.model_error_force"] = self.max_back_force

    advance = step

    def energy(self, state: WorldState) -> float:
        _ = state
        return 0.0


class AcousticTerm:
    """`WorldRunner` term adapter wrapping `AcousticWave1D`, `AcousticWave2D`, or `AcousticWave3D`."""

    kind = "field"

    def __init__(self, name: str, solver: AcousticWave1D | AcousticWave2D | AcousticWave3D, *, source=None):
        self.name = name
        self.solver = solver
        self.source = source

    def install(self, state: WorldState) -> None:
        self._sync(state)

    def step(self, state: WorldState, dt: float) -> None:
        self.solver.step(dt, 1, source=self.source)
        self._sync(state)

    advance = step

    def energy(self, state: WorldState) -> float:
        _ = state
        return float(self.solver.energy())

    def _sync(self, state: WorldState) -> None:
        if isinstance(self.solver, AcousticWave3D):
            comps = {"p": self.solver.midplane_pressure()}
            grid_meta = {
                "axes": 3,
                "shape": [self.solver.ny, self.solver.nx],
                "shape_3d": [self.solver.nz, self.solver.ny, self.solver.nx],
                "h": [self.solver.dx, self.solver.dy, self.solver.dz],
            }
        elif isinstance(self.solver, AcousticWave2D):
            comps = {"p": list(self.solver.p), "vx": list(self.solver.vx), "vy": list(self.solver.vy)}
            grid_meta = {
                "axes": 2,
                "shape": [self.solver.ny, self.solver.nx],
                "h": [self.solver.dx, self.solver.dy],
            }
        else:
            comps = {"p": list(self.solver.p), "v": list(self.solver.v)}
            grid_meta = {"axes": 1, "shape": [self.solver.n], "h": [self.solver.dx]}
        state.fields[self.name] = FieldSlot(grid=grid_meta, components=comps)
