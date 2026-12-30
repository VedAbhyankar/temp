"""Pure-Python 2D continuum elastodynamics solver (Navier-Cauchy Lame stress-velocity FDTD).

Evolves the first-order velocity-stress equations for an isotropic linear elastic continuum:

    rho dv_x/dt = d sigma_xx / dx + d sigma_xy / dy
    rho dv_y/dt = d sigma_xy / dx + d sigma_yy / dy
    d sigma_xx / dt = (lam + 2 mu) dv_x/dx + lam dv_y/dy
    d sigma_yy / dt = lam dv_x/dx + (lam + 2 mu) dv_y/dy
    d sigma_xy / dt = mu (dv_x/dy + dv_y/dx)

capturing exact P-wave (c_P = sqrt((lam + 2 mu) / rho)) and S-wave (c_S = sqrt(mu / rho))
propagation, reflection, mode conversion, and optional Kelvin-Voigt damping.

Standard library, `mathematics/`, `physics/`, and `simulation/` only (`A0.49`, zero numpy/scipy).
"""

from __future__ import annotations

import array
import math
from typing import Callable

from simulation.solvers.field_grid import FieldWorldError
from simulation.solvers.state import FieldSlot, WorldState


class ElasticSolid2D:
    """2D staggered-grid Navier-Cauchy elastodynamics solver with Lame parameters (lam, mu)."""

    def __init__(
        self,
        nx: int,
        ny: int,
        lx: float,
        ly: float,
        *,
        density: float = 2700.0,
        lame_lambda: float = 5.0e10,
        lame_mu: float = 2.6e10,
        damping: float = 0.0,
        boundary: str = "free",
    ):
        if nx < 6 or ny < 6 or lx <= 0.0 or ly <= 0.0:
            raise FieldWorldError("A10.38", "ElasticSolid2D needs nx, ny >= 6 and lx, ly > 0")
        if density <= 0.0 or lame_mu <= 0.0 or (lame_lambda + 2.0 * lame_mu) <= 0.0:
            raise FieldWorldError("A10.38", "ElasticSolid2D needs rho > 0, mu > 0, and lam + 2 mu > 0")
        if boundary not in ("free", "fixed", "periodic", "absorbing"):
            raise FieldWorldError("A10.38", f"unsupported elastic boundary {boundary!r}")
        self.nx, self.ny = int(nx), int(ny)
        self.lx, self.ly = float(lx), float(ly)
        self.dx = self.lx / (self.nx if boundary == "periodic" else self.nx - 1)
        self.dy = self.ly / (self.ny if boundary == "periodic" else self.ny - 1)
        self.rho = float(density)
        self.lam = float(lame_lambda)
        self.mu = float(lame_mu)
        self.damping = max(0.0, float(damping))
        self.boundary = boundary
        self.c_p = math.sqrt((self.lam + 2.0 * self.mu) / self.rho)
        self.c_s = math.sqrt(self.mu / self.rho)
        n = self.nx * self.ny
        self.vx = array.array("d", [0.0] * n)
        self.vy = array.array("d", [0.0] * n)
        self.sxx = array.array("d", [0.0] * n)
        self.syy = array.array("d", [0.0] * n)
        self.sxy = array.array("d", [0.0] * n)
        self.t = 0.0
        self.steps = 0
        self.solid_mask: list[bool] | None = None
        self._sponge: list[tuple[int, float]] = []
        if boundary == "absorbing":
            pad = max(2, min(4, min(self.nx, self.ny) // 4))
            for j in range(self.ny):
                for i in range(self.nx):
                    d = min(i, self.nx - 1 - i, j, self.ny - 1 - j)
                    if d < pad:
                        frac = (pad - d) / float(pad)
                        self._sponge.append((j * self.nx + i, math.exp(-0.20 * frac * frac)))

    def set_gaussian_stress(
        self,
        amplitude: float = 1.0e6,
        *,
        shear_ratio: float = 0.0,
        x0: float | None = None,
        y0: float | None = None,
        width: float | None = None,
    ) -> None:
        """Seed an explosive (isotropic P) and/or shear (S) Gaussian stress pulse."""
        cx = 0.5 * self.lx if x0 is None else float(x0)
        cy = 0.5 * self.ly if y0 is None else float(y0)
        sig = 0.12 * min(self.lx, self.ly) if width is None else max(1e-9, float(width))
        inv2 = 1.0 / (2.0 * sig * sig)
        for j in range(self.ny):
            y = j * self.dy
            row = j * self.nx
            for i in range(self.nx):
                x = i * self.dx
                g = amplitude * math.exp(-((x - cx) ** 2 + (y - cy) ** 2) * inv2)
                self.sxx[row + i] = g
                self.syy[row + i] = g
                self.sxy[row + i] = shear_ratio * g

    def energy(self) -> float:
        """Total elastic kinetic + strain energy integral."""
        kin = 0.0
        strain = 0.0
        lam, mu = self.lam, self.mu
        denom = 4.0 * mu * (lam + mu)
        vx, vy = self.vx, self.vy
        sxx, syy, sxy = self.sxx, self.syy, self.sxy
        for k in range(self.nx * self.ny):
            kin += 0.5 * self.rho * (vx[k] * vx[k] + vy[k] * vy[k])
            tr = sxx[k] + syy[k]
            dev = sxx[k] - syy[k]
            strain += (tr * tr) / (8.0 * (lam + mu)) + (dev * dev) / (8.0 * mu) + (sxy[k] * sxy[k]) / (2.0 * mu)
        _ = denom
        return (kin + strain) * self.dx * self.dy

    def speed_field(self) -> list[float]:
        return [math.hypot(self.vx[k], self.vy[k]) for k in range(self.nx * self.ny)]

    def apply_sdf(self, sdf, z_slice: float = 0.0) -> int:
        """Rasterize a CSG/SDF shape as a clamped rigid obstacle mask and return masked cell count."""
        from simulation.solvers.geometry import voxelize_sdf_2d

        mask = voxelize_sdf_2d(sdf, self.nx, self.ny, self.lx, self.ly, z_slice=z_slice)
        self.solid_mask = [bool(flag) for flag in mask]
        for k, flag in enumerate(self.solid_mask):
            if flag:
                self.vx[k] = 0.0
                self.vy[k] = 0.0
        return sum(1 for flag in self.solid_mask if flag)

    def step(
        self,
        dt: float,
        steps: int = 1,
        *,
        source: Callable[[float], tuple[float, float, float, float]] | None = None,
    ) -> None:
        """Advance `steps` elastodynamic steps; optional `source(t) -> (x, y, fx, fy)`."""
        cfl = self.c_p * dt * math.hypot(1.0 / self.dx, 1.0 / self.dy)
        if cfl > 1.0 + 1e-12:
            raise FieldWorldError("A10.38", f"ElasticSolid2D CFL={cfl:.4g} exceeds 1.0 (A10.38)")
        nx, ny = self.nx, self.ny
        inv_dx, inv_dy = 1.0 / self.dx, 1.0 / self.dy
        dt_rho = dt / self.rho
        lam, mu = self.lam, self.mu
        c11 = lam + 2.0 * mu
        d_mul = 1.0 - 0.5 * self.damping * dt
        d_fac = 1.0 / (1.0 + 0.5 * self.damping * dt)
        vx, vy = self.vx, self.vy
        sxx, syy, sxy = self.sxx, self.syy, self.sxy
        periodic = self.boundary == "periodic"
        fixed = self.boundary == "fixed"
        free = self.boundary == "free"

        for _ in range(int(steps)):
            # 1. Velocity update
            for j in range(ny):
                row = j * nx
                jm_row = ((j - 1) % ny) * nx
                for i in range(nx):
                    k = row + i
                    if (fixed and (i == 0 or i == nx - 1 or j == 0 or j == ny - 1)) or (
                        self.solid_mask is not None and self.solid_mask[k]
                    ):
                        vx[k] = 0.0
                        vy[k] = 0.0
                        continue
                    im = (i - 1) % nx
                    dsxx_dx = (sxx[k] - (sxx[row + im] if (i > 0 or periodic) else 0.0)) * inv_dx
                    dsxy_dy = (sxy[k] - (sxy[jm_row + i] if (j > 0 or periodic) else 0.0)) * inv_dy
                    dsxy_dx = (sxy[k] - (sxy[row + im] if (i > 0 or periodic) else 0.0)) * inv_dx
                    dsyy_dy = (syy[k] - (syy[jm_row + i] if (j > 0 or periodic) else 0.0)) * inv_dy
                    vx[k] = (vx[k] * d_mul + dt_rho * (dsxx_dx + dsxy_dy)) * d_fac
                    vy[k] = (vy[k] * d_mul + dt_rho * (dsxy_dx + dsyy_dy)) * d_fac

            if source is not None:
                sx, sy, fx, fy = source(self.t)
                ix = max(0, min(nx - 1, int(round(sx / self.dx))))
                iy = max(0, min(ny - 1, int(round(sy / self.dy))))
                k = iy * nx + ix
                vx[k] += dt_rho * float(fx)
                vy[k] += dt_rho * float(fy)

            # 2. Stress update
            for j in range(ny):
                row = j * nx
                jp_row = ((j + 1) % ny) * nx
                for i in range(nx):
                    k = row + i
                    if free and (i == 0 or i == nx - 1 or j == 0 or j == ny - 1):
                        sxx[k] = syy[k] = sxy[k] = 0.0
                        continue
                    ip = (i + 1) % nx
                    dvx_dx = ((vx[row + ip] if (i + 1 < nx or periodic) else 0.0) - vx[k]) * inv_dx
                    dvy_dy = ((vy[jp_row + i] if (j + 1 < ny or periodic) else 0.0) - vy[k]) * inv_dy
                    dvx_dy = ((vx[jp_row + i] if (j + 1 < ny or periodic) else 0.0) - vx[k]) * inv_dy
                    dvy_dx = ((vy[row + ip] if (i + 1 < nx or periodic) else 0.0) - vy[k]) * inv_dx
                    sxx[k] += dt * (c11 * dvx_dx + lam * dvy_dy)
                    syy[k] += dt * (lam * dvx_dx + c11 * dvy_dy)
                    sxy[k] += dt * mu * (dvx_dy + dvy_dx)

            if self._sponge:
                for k, att in self._sponge:
                    vx[k] *= att
                    vy[k] *= att
                    sxx[k] *= att
                    syy[k] *= att
                    sxy[k] *= att

            self.t += dt
            self.steps += 1


class ElasticSolidTerm:
    """`WorldRunner` term adapter wrapping `ElasticSolid2D`."""

    kind = "field"

    def __init__(self, name: str, solver: ElasticSolid2D, *, source=None):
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
        comps = {
            "speed": self.solver.speed_field(),
            "vx": list(self.solver.vx),
            "vy": list(self.solver.vy),
            "sxx": list(self.solver.sxx),
        }
        grid_meta = {"axes": 2, "shape": [self.solver.ny, self.solver.nx], "h": [self.solver.dx, self.solver.dy]}
        state.fields[self.name] = FieldSlot(grid=grid_meta, components=comps)
