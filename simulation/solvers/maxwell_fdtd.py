"""Pure-Python 2D and 3D Yee staggered-grid Maxwell FDTD solvers with Drude dispersive media.

Evolves Maxwell's curl equations in 2D (TMz: Ez, Hx, Hy) and 3D (Ex, Ey, Ez, Hx, Hy, Hz) on
uniform Cartesian grids with spatially varying relative permittivity eps_r, conductivity sigma,
optional Drude dispersive polarization current (plasma frequency omega_p, collision rate gamma_d),
sponge/Mur absorbing boundaries, point/Gaussian/plane sources, and two-way coupling to moving
charged bodies (Lorentz force + current deposition).

Standard library, `mathematics/`, `physics/`, and `simulation/` only (`A0.49`, zero numpy/scipy).
"""

from __future__ import annotations

import array
import math
from typing import Callable, Sequence

from simulation.solvers.field_grid import FieldWorldError
from simulation.solvers.state import FieldSlot, WorldState

EPS0 = 8.8541878128e-12
MU0 = 1.25663706212e-6
C0 = 299792458.0


class MaxwellFDTD2D:
    """2D TMz Yee FDTD solver (Ez, Hx, Hy) with conductivity, Drude dispersion, and absorbing boundaries."""

    def __init__(
        self,
        nx: int,
        ny: int,
        lx: float,
        ly: float,
        *,
        eps_r: float | Sequence[float] = 1.0,
        sigma: float | Sequence[float] = 0.0,
        omega_p: float = 0.0,
        gamma_d: float = 0.0,
        c0: float = 1.0,
        eps0: float = 1.0,
        boundary: str = "absorbing",
    ):
        if nx < 6 or ny < 6 or lx <= 0.0 or ly <= 0.0:
            raise FieldWorldError("A10.38", "MaxwellFDTD2D needs nx, ny >= 6 and lx, ly > 0")
        if boundary not in ("absorbing", "periodic", "pec"):
            raise FieldWorldError("A10.38", f"unsupported Maxwell boundary {boundary!r}")
        self.nx, self.ny = int(nx), int(ny)
        self.lx, self.ly = float(lx), float(ly)
        self.dx = self.lx / (self.nx if boundary == "periodic" else self.nx - 1)
        self.dy = self.ly / (self.ny if boundary == "periodic" else self.ny - 1)
        self.boundary = boundary
        self.c0 = float(c0)
        self.eps0 = float(eps0)
        self.mu0 = 1.0 / (self.eps0 * self.c0 * self.c0)
        self.omega_p = float(omega_p)
        self.gamma_d = float(gamma_d)
        n = self.nx * self.ny
        er = [float(eps_r)] * n if isinstance(eps_r, (int, float)) else [float(x) for x in eps_r]
        sg = [float(sigma)] * n if isinstance(sigma, (int, float)) else [float(x) for x in sigma]
        if len(er) != n or len(sg) != n:
            raise FieldWorldError("A10.38", "eps_r and sigma must have length nx * ny")
        self.eps = array.array("d", [self.eps0 * max(1.0, x) for x in er])
        self.sigma = array.array("d", [max(0.0, x) for x in sg])
        self.ez = array.array("d", [0.0] * n)
        self.hx = array.array("d", [0.0] * n)
        self.hy = array.array("d", [0.0] * n)
        self.jp = array.array("d", [0.0] * n)
        self.jz_ext = array.array("d", [0.0] * n)
        self.t = 0.0
        self.steps = 0
        self.pec_mask: list[bool] | None = None
        self._sponge: list[tuple[int, float]] = []
        if boundary == "absorbing":
            pad = max(2, min(4, min(self.nx, self.ny) // 4))
            for j in range(self.ny):
                for i in range(self.nx):
                    d = min(i, self.nx - 1 - i, j, self.ny - 1 - j)
                    if d < pad:
                        frac = (pad - d) / float(pad)
                        self._sponge.append((j * self.nx + i, math.exp(-0.22 * frac * frac)))

    def apply_sdf(self, sdf, z_slice: float = 0.0) -> int:
        """Rasterize a CSG/SDF shape as a perfect electric conductor (PEC) mask and return cell count."""
        from simulation.solvers.geometry import voxelize_sdf_2d

        mask = voxelize_sdf_2d(sdf, self.nx, self.ny, self.lx, self.ly, z_slice=z_slice)
        self.pec_mask = mask
        for k, is_pec in enumerate(mask):
            if is_pec:
                self.ez[k] = 0.0
                self.jp[k] = 0.0
        return sum(1 for flag in mask if flag)

    def set_gaussian_pulse(
        self,
        amplitude: float = 1.0,
        x0: float | None = None,
        y0: float | None = None,
        width: float | None = None,
    ) -> None:
        """Seed Ez with a smooth 2D Gaussian electromagnetic pulse."""
        cx = 0.5 * self.lx if x0 is None else float(x0)
        cy = 0.5 * self.ly if y0 is None else float(y0)
        sig = 0.12 * min(self.lx, self.ly) if width is None else max(1e-9, float(width))
        inv2 = 1.0 / (2.0 * sig * sig)
        for j in range(self.ny):
            y = j * self.dy
            row = j * self.nx
            for i in range(self.nx):
                x = i * self.dx
                self.ez[row + i] = amplitude * math.exp(-((x - cx) ** 2 + (y - cy) ** 2) * inv2)

    def energy(self) -> float:
        """Total discrete electromagnetic energy integral int (eps Ez^2 + mu (Hx^2 + Hy^2))/2 dA."""
        total = 0.0
        mu = self.mu0
        ez, hx, hy, eps = self.ez, self.hx, self.hy, self.eps
        for k in range(self.nx * self.ny):
            total += 0.5 * eps[k] * ez[k] * ez[k] + 0.5 * mu * (hx[k] * hx[k] + hy[k] * hy[k])
        return total * self.dx * self.dy

    def sample_fields(self, x: float, y: float) -> tuple[float, float, float]:
        """Interpolate (Ez, Bx=mu0*Hx, By=mu0*Hy) at point (x, y)."""
        ix = max(0, min(self.nx - 1, int(round(x / self.dx))))
        iy = max(0, min(self.ny - 1, int(round(y / self.dy))))
        k = iy * self.nx + ix
        return float(self.ez[k]), float(self.mu0 * self.hx[k]), float(self.mu0 * self.hy[k])

    def deposit_current(self, x: float, y: float, jz: float) -> None:
        """Deposit external current density Jz at (x, y) onto the nearest Yee cell."""
        ix = max(0, min(self.nx - 1, int(round(x / self.dx))))
        iy = max(0, min(self.ny - 1, int(round(y / self.dy))))
        self.jz_ext[iy * self.nx + ix] += float(jz) / (self.dx * self.dy)

    def clear_external_current(self) -> None:
        for k in range(len(self.jz_ext)):
            self.jz_ext[k] = 0.0

    def step(
        self,
        dt: float,
        steps: int = 1,
        *,
        source: Callable[[float], tuple[float, float, float]] | None = None,
    ) -> None:
        """Advance `steps` Yee timesteps of size `dt`."""
        cfl = self.c0 * dt * math.hypot(1.0 / self.dx, 1.0 / self.dy)
        if cfl > 1.0 + 1e-12:
            raise FieldWorldError("A10.38", f"MaxwellFDTD2D CFL={cfl:.4g} exceeds 1.0 (A10.38)")
        nx, ny = self.nx, self.ny
        inv_dx, inv_dy = 1.0 / self.dx, 1.0 / self.dy
        dt_mu = dt / self.mu0
        ez, hx, hy = self.ez, self.hx, self.hy
        eps, sigma, jp, jz_ext = self.eps, self.sigma, self.jp, self.jz_ext
        periodic = self.boundary == "periodic"
        pec = self.boundary == "pec"
        use_drude = self.omega_p > 0.0
        drude_a = (1.0 - 0.5 * self.gamma_d * dt) / (1.0 + 0.5 * self.gamma_d * dt) if use_drude else 0.0
        drude_b = (self.eps0 * self.omega_p * self.omega_p * dt) / (1.0 + 0.5 * self.gamma_d * dt) if use_drude else 0.0

        for _ in range(int(steps)):
            # 1. Update Hx, Hy at half step
            for j in range(ny):
                row = j * nx
                jp_row = ((j + 1) % ny) * nx
                for i in range(nx):
                    k = row + i
                    if j + 1 < ny or periodic:
                        hx[k] -= dt_mu * (ez[jp_row + i] - ez[k]) * inv_dy
                    if i + 1 < nx or periodic:
                        ip = (i + 1) % nx
                        hy[k] += dt_mu * (ez[row + ip] - ez[k]) * inv_dx

            # 2. Update Drude polarization current Jp (if dispersive)
            if use_drude:
                for k in range(nx * ny):
                    jp[k] = drude_a * jp[k] + drude_b * ez[k]

            # 3. Update Ez with conductivity and currents
            for j in range(ny):
                row = j * nx
                jm_row = ((j - 1) % ny) * nx
                for i in range(nx):
                    k = row + i
                    if pec and (i == 0 or i == nx - 1 or j == 0 or j == ny - 1):
                        ez[k] = 0.0
                        continue
                    if self.pec_mask is not None and self.pec_mask[k]:
                        ez[k] = 0.0
                        continue
                    dhy_dx = (hy[k] - (hy[row + ((i - 1) % nx)] if (i > 0 or periodic) else 0.0)) * inv_dx
                    dhx_dy = (hx[k] - (hx[jm_row + i] if (j > 0 or periodic) else 0.0)) * inv_dy
                    curl_h = dhy_dx - dhx_dy
                    sig_term = 0.5 * sigma[k] * dt / eps[k]
                    rhs = curl_h - jp[k] - jz_ext[k]
                    ez[k] = ((1.0 - sig_term) * ez[k] + (dt / eps[k]) * rhs) / (1.0 + sig_term)

            if self._sponge:
                for k, att in self._sponge:
                    ez[k] *= att
                    hx[k] *= att
                    hy[k] *= att

            if source is not None:
                sx, sy, sval = source(self.t)
                ix = max(0, min(nx - 1, int(round(sx / self.dx))))
                iy = max(0, min(ny - 1, int(round(sy / self.dy))))
                ez[iy * nx + ix] += dt * float(sval)

            self.t += dt
            self.steps += 1


class MaxwellFDTD3D:
    """Pure-Python 3D full-vector Yee Maxwell FDTD solver (Ex, Ey, Ez, Hx, Hy, Hz) with Drude dispersion."""

    def __init__(
        self,
        nx: int,
        ny: int,
        nz: int,
        lx: float,
        ly: float,
        lz: float,
        *,
        eps_r: float = 1.0,
        sigma: float = 0.0,
        omega_p: float = 0.0,
        gamma_d: float = 0.0,
        c0: float = 1.0,
        eps0: float = 1.0,
        boundary: str = "absorbing",
    ):
        if nx < 4 or ny < 4 or nz < 4 or lx <= 0.0 or ly <= 0.0 or lz <= 0.0:
            raise FieldWorldError("A10.38", "MaxwellFDTD3D needs nx, ny, nz >= 4 and positive lengths")
        if boundary not in ("absorbing", "periodic", "pec"):
            raise FieldWorldError("A10.38", f"unsupported Maxwell3D boundary {boundary!r}")
        self.nx, self.ny, self.nz = int(nx), int(ny), int(nz)
        self.lx, self.ly, self.lz = float(lx), float(ly), float(lz)
        self.dx = self.lx / (self.nx if boundary == "periodic" else self.nx - 1)
        self.dy = self.ly / (self.ny if boundary == "periodic" else self.ny - 1)
        self.dz = self.lz / (self.nz if boundary == "periodic" else self.nz - 1)
        self.boundary = boundary
        self.c0 = float(c0)
        self.eps0 = float(eps0)
        self.eps = self.eps0 * max(1.0, float(eps_r))
        self.mu0 = 1.0 / (self.eps0 * self.c0 * self.c0)
        self.sigma = max(0.0, float(sigma))
        self.omega_p = max(0.0, float(omega_p))
        self.gamma_d = max(0.0, float(gamma_d))
        n = self.nx * self.ny * self.nz
        self.ex = array.array("d", [0.0] * n)
        self.ey = array.array("d", [0.0] * n)
        self.ez = array.array("d", [0.0] * n)
        self.hx = array.array("d", [0.0] * n)
        self.hy = array.array("d", [0.0] * n)
        self.hz = array.array("d", [0.0] * n)
        self.jpx = array.array("d", [0.0] * n)
        self.jpy = array.array("d", [0.0] * n)
        self.jpz = array.array("d", [0.0] * n)
        self.t = 0.0
        self.steps = 0
        self.pec_mask: list[bool] | None = None
        self._sponge: list[tuple[int, float]] = []
        if boundary == "absorbing":
            pad = max(1, min(2, min(self.nx, self.ny, self.nz) // 4))
            for k in range(self.nz):
                for j in range(self.ny):
                    for i in range(self.nx):
                        d = min(i, self.nx - 1 - i, j, self.ny - 1 - j, k, self.nz - 1 - k)
                        if d < pad:
                            frac = (pad - d) / float(pad)
                            idx = (k * self.ny + j) * self.nx + i
                            self._sponge.append((idx, math.exp(-0.22 * frac * frac)))

    def _idx(self, i: int, j: int, k: int) -> int:
        return (k * self.ny + j) * self.nx + i

    def set_dipole_pulse(self, amplitude: float = 1.0) -> None:
        """Seed a centered 3D Gaussian Ez dipole pulse."""
        cx, cy, cz = 0.5 * self.lx, 0.5 * self.ly, 0.5 * self.lz
        sig = 0.18 * min(self.lx, self.ly, self.lz)
        inv2 = 1.0 / (2.0 * sig * sig)
        for k in range(self.nz):
            z = k * self.dz
            for j in range(self.ny):
                y = j * self.dy
                for i in range(self.nx):
                    x = i * self.dx
                    r2 = (x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2
                    self.ez[self._idx(i, j, k)] = amplitude * math.exp(-r2 * inv2)

    def energy(self) -> float:
        """Total discrete 3D electromagnetic energy integral."""
        e_sum = 0.0
        h_sum = 0.0
        ex, ey, ez = self.ex, self.ey, self.ez
        hx, hy, hz = self.hx, self.hy, self.hz
        for idx in range(self.nx * self.ny * self.nz):
            e_sum += ex[idx] * ex[idx] + ey[idx] * ey[idx] + ez[idx] * ez[idx]
            h_sum += hx[idx] * hx[idx] + hy[idx] * hy[idx] + hz[idx] * hz[idx]
        return (0.5 * self.eps * e_sum + 0.5 * self.mu0 * h_sum) * self.dx * self.dy * self.dz

    def midplane_ez(self) -> list[float]:
        """Return 2D midplane (z = nz // 2) Ez slice for visualization."""
        kz = self.nz // 2
        off = kz * self.ny * self.nx
        return list(self.ez[off : off + self.ny * self.nx])

    def apply_sdf(self, sdf) -> int:
        """Rasterize a 3D CSG/SDF obstacle as a perfect electric conductor (PEC) mask and return cell count."""
        from simulation.solvers.geometry import voxelize_sdf_3d

        mask = voxelize_sdf_3d(sdf, self.nx, self.ny, self.nz, self.lx, self.ly, self.lz)
        self.pec_mask = [bool(flag) for flag in mask]
        count = 0
        for idx, flag in enumerate(self.pec_mask):
            if flag:
                self.ex[idx] = self.ey[idx] = self.ez[idx] = 0.0
                self.jpx[idx] = self.jpy[idx] = self.jpz[idx] = 0.0
                count += 1
        return count

    def step(self, dt: float, steps: int = 1) -> None:
        """Advance `steps` 3D Yee timesteps of size `dt`."""
        cfl = self.c0 * dt * math.sqrt(1.0 / (self.dx * self.dx) + 1.0 / (self.dy * self.dy) + 1.0 / (self.dz * self.dz))
        if cfl > 1.0 + 1e-12:
            raise FieldWorldError("A10.38", f"MaxwellFDTD3D CFL={cfl:.4g} exceeds 1.0 (A10.38)")
        nx, ny, nz = self.nx, self.ny, self.nz
        inv_dx, inv_dy, inv_dz = 1.0 / self.dx, 1.0 / self.dy, 1.0 / self.dz
        dt_mu = dt / self.mu0
        dt_eps = dt / self.eps
        sig_term = 0.5 * self.sigma * dt_eps
        e_a = (1.0 - sig_term) / (1.0 + sig_term)
        e_b = dt_eps / (1.0 + sig_term)
        use_drude = self.omega_p > 0.0
        drude_a = (1.0 - 0.5 * self.gamma_d * dt) / (1.0 + 0.5 * self.gamma_d * dt) if use_drude else 0.0
        drude_b = (self.eps0 * self.omega_p * self.omega_p * dt) / (1.0 + 0.5 * self.gamma_d * dt) if use_drude else 0.0
        periodic = self.boundary == "periodic"
        pec = self.boundary == "pec"
        ex, ey, ez = self.ex, self.ey, self.ez
        hx, hy, hz = self.hx, self.hy, self.hz
        jpx, jpy, jpz = self.jpx, self.jpy, self.jpz
        plane = nx * ny

        for _ in range(int(steps)):
            # 1. Update H = (Hx, Hy, Hz)
            for k in range(nz):
                kp = ((k + 1) % nz) * plane
                k0 = k * plane
                for j in range(ny):
                    jp = ((j + 1) % ny) * nx
                    j0 = j * nx
                    for i in range(nx):
                        idx = k0 + j0 + i
                        ip = (i + 1) % nx
                        dez_dy = (ez[k0 + jp + i] - ez[idx]) * inv_dy if (j + 1 < ny or periodic) else 0.0
                        dey_dz = (ey[kp + j0 + i] - ey[idx]) * inv_dz if (k + 1 < nz or periodic) else 0.0
                        dex_dz = (ex[kp + j0 + i] - ex[idx]) * inv_dz if (k + 1 < nz or periodic) else 0.0
                        dez_dx = (ez[k0 + j0 + ip] - ez[idx]) * inv_dx if (i + 1 < nx or periodic) else 0.0
                        dey_dx = (ey[k0 + j0 + ip] - ey[idx]) * inv_dx if (i + 1 < nx or periodic) else 0.0
                        dex_dy = (ex[k0 + jp + i] - ex[idx]) * inv_dy if (j + 1 < ny or periodic) else 0.0
                        hx[idx] -= dt_mu * (dez_dy - dey_dz)
                        hy[idx] -= dt_mu * (dex_dz - dez_dx)
                        hz[idx] -= dt_mu * (dey_dx - dex_dy)

            # 2. Drude polarization current
            if use_drude:
                for idx in range(nx * ny * nz):
                    jpx[idx] = drude_a * jpx[idx] + drude_b * ex[idx]
                    jpy[idx] = drude_a * jpy[idx] + drude_b * ey[idx]
                    jpz[idx] = drude_a * jpz[idx] + drude_b * ez[idx]

            # 3. Update E = (Ex, Ey, Ez)
            for k in range(nz):
                km = ((k - 1) % nz) * plane
                k0 = k * plane
                for j in range(ny):
                    jm = ((j - 1) % ny) * nx
                    j0 = j * nx
                    for i in range(nx):
                        idx = k0 + j0 + i
                        if (pec and (i == 0 or i == nx - 1 or j == 0 or j == ny - 1 or k == 0 or k == nz - 1)) or (
                            self.pec_mask is not None and self.pec_mask[idx]
                        ):
                            ex[idx] = ey[idx] = ez[idx] = 0.0
                            continue
                        im = (i - 1) % nx
                        dhz_dy = (hz[idx] - (hz[k0 + jm + i] if (j > 0 or periodic) else 0.0)) * inv_dy
                        dhy_dz = (hy[idx] - (hy[km + j0 + i] if (k > 0 or periodic) else 0.0)) * inv_dz
                        dhx_dz = (hx[idx] - (hx[km + j0 + i] if (k > 0 or periodic) else 0.0)) * inv_dz
                        dhz_dx = (hz[idx] - (hz[k0 + j0 + im] if (i > 0 or periodic) else 0.0)) * inv_dx
                        dhy_dx = (hy[idx] - (hy[k0 + j0 + im] if (i > 0 or periodic) else 0.0)) * inv_dx
                        dhx_dy = (hx[idx] - (hx[k0 + jm + i] if (j > 0 or periodic) else 0.0)) * inv_dy
                        ex[idx] = e_a * ex[idx] + e_b * ((dhz_dy - dhy_dz) - jpx[idx])
                        ey[idx] = e_a * ey[idx] + e_b * ((dhx_dz - dhz_dx) - jpy[idx])
                        ez[idx] = e_a * ez[idx] + e_b * ((dhy_dx - dhx_dy) - jpz[idx])

            if self._sponge:
                for idx, att in self._sponge:
                    ex[idx] *= att
                    ey[idx] *= att
                    ez[idx] *= att
                    hx[idx] *= att
                    hy[idx] *= att
                    hz[idx] *= att

            self.t += dt
            self.steps += 1


class MaxwellFDTDTerm:
    """`WorldRunner` term adapter wrapping `MaxwellFDTD2D` or `MaxwellFDTD3D`."""

    kind = "field"

    def __init__(self, name: str, solver: MaxwellFDTD2D | MaxwellFDTD3D, *, source=None):
        self.name = name
        self.solver = solver
        self.source = source

    def install(self, state: WorldState) -> None:
        self._sync(state)

    def step(self, state: WorldState, dt: float) -> None:
        if isinstance(self.solver, MaxwellFDTD2D):
            self.solver.step(dt, 1, source=self.source)
        else:
            self.solver.step(dt, 1)
        self._sync(state)

    advance = step

    def energy(self, state: WorldState) -> float:
        _ = state
        return float(self.solver.energy())

    def _sync(self, state: WorldState) -> None:
        if isinstance(self.solver, MaxwellFDTD2D):
            comps = {"ez": list(self.solver.ez), "hx": list(self.solver.hx), "hy": list(self.solver.hy)}
            grid_meta = {"axes": 2, "shape": [self.solver.ny, self.solver.nx], "h": [self.solver.dx, self.solver.dy]}
        else:
            comps = {"ez": self.solver.midplane_ez()}
            grid_meta = {
                "axes": 3,
                "shape": [self.solver.ny, self.solver.nx],
                "shape_3d": [self.solver.nz, self.solver.ny, self.solver.nx],
                "h": [self.solver.dx, self.solver.dy, self.solver.dz],
            }
        state.fields[self.name] = FieldSlot(grid=grid_meta, components=comps)
