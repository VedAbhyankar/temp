"""Pure-Python Plasma Physics solvers: 1D Ideal/Resistive MHD and 1D1V Vlasov-Poisson.

- `MHD1D`: conservative 1D ideal/resistive magnetohydrodynamics using the Rusanov (Local Lax-Friedrichs)
  finite-volume flux for `(rho, rho*vx, rho*vy, By, E)` with constant normal magnetic field `Bx`
  and optional Ohmic resistivity `eta`, capturing Brio-Wu shocks, Alfven waves, and magnetosonic modes.
- `VlasovPoisson1D`: 1D1V phase-space kinetic plasma solver using Cheng-Knorr Strang split-step
  semi-Lagrangian advection (`x` half-step, spectral Poisson `E(x)` solve, `v` full-step, `x` half-step),
  capturing exact linear Landau damping and nonlinear two-stream instability.

Standard library, `mathematics/`, `physics/`, and `simulation/` only (`A0.49`, zero numpy/scipy).
"""

from __future__ import annotations

import array
import math
from typing import Callable

from simulation.solvers.field_grid import FieldWorldError
from simulation.solvers.state import FieldSlot, WorldState


class MHD1D:
    """1D conservative Rusanov finite-volume ideal/resistive MHD solver."""

    def __init__(
        self,
        cells: int,
        length: float,
        *,
        gamma: float = 5.0 / 3.0,
        bx: float = 0.75,
        eta: float = 0.0,
        boundary: str = "periodic",
    ):
        if cells < 8 or length <= 0.0 or gamma <= 1.0:
            raise FieldWorldError("A10.38", "MHD1D needs cells >= 8, length > 0, gamma > 1")
        if boundary not in ("periodic", "open"):
            raise FieldWorldError("A10.38", f"unsupported MHD1D boundary {boundary!r}")
        self.n = int(cells)
        self.length = float(length)
        self.dx = self.length / self.n
        self.gamma = float(gamma)
        self.bx = float(bx)
        self.eta = max(0.0, float(eta))
        self.boundary = boundary
        # Conservative variables: rho, mx=rho*vx, my=rho*vy, by, E
        self.rho = array.array("d", [1.0] * self.n)
        self.mx = array.array("d", [0.0] * self.n)
        self.my = array.array("d", [0.0] * self.n)
        self.by = array.array("d", [0.0] * self.n)
        self.en = array.array("d", [1.0 / (self.gamma - 1.0) + 0.5 * self.bx * self.bx] * self.n)
        self.t = 0.0
        self.steps = 0

    def set_alfven_wave(self, rho0: float = 1.0, p0: float = 1.0, amp: float = 0.1, mode: int = 1) -> None:
        """Initialize a clean travelling Alfven wave (vy, By perturbation)."""
        k_wave = 2.0 * math.pi * mode / self.length
        v_a = abs(self.bx) / math.sqrt(rho0)
        for i in range(self.n):
            x = (i + 0.5) * self.dx
            s = math.sin(k_wave * x)
            by = amp * s
            vy = -amp * s / math.sqrt(rho0) * (1.0 if self.bx >= 0.0 else -1.0)
            self.rho[i] = rho0
            self.mx[i] = 0.0
            self.my[i] = rho0 * vy
            self.by[i] = by
            self.en[i] = p0 / (self.gamma - 1.0) + 0.5 * rho0 * vy * vy + 0.5 * (self.bx * self.bx + by * by)
        _ = v_a

    def set_brio_wu(self) -> None:
        """Initialize the canonical Brio-Wu MHD shock tube (gamma=2 or 5/3)."""
        half = self.n // 2
        for i in range(self.n):
            if i < half:
                rho, p, by = 1.0, 1.0, 1.0
            else:
                rho, p, by = 0.125, 0.1, -1.0
            self.rho[i] = rho
            self.mx[i] = 0.0
            self.my[i] = 0.0
            self.by[i] = by
            self.en[i] = p / (self.gamma - 1.0) + 0.5 * (self.bx * self.bx + by * by)

    def _prim(self, i: int) -> tuple[float, float, float, float, float]:
        r = max(1e-9, self.rho[i])
        vx = self.mx[i] / r
        vy = self.my[i] / r
        by = self.by[i]
        kin = 0.5 * r * (vx * vx + vy * vy)
        mag = 0.5 * (self.bx * self.bx + by * by)
        p = max(1e-9, (self.gamma - 1.0) * (self.en[i] - kin - mag))
        return r, vx, vy, by, p

    def _fast_speed(self, r: float, by: float, p: float) -> float:
        cs2 = self.gamma * p / r
        va2 = (self.bx * self.bx + by * by) / r
        vax2 = (self.bx * self.bx) / r
        disc = max(0.0, (cs2 + va2) ** 2 - 4.0 * cs2 * vax2)
        return math.sqrt(0.5 * (cs2 + va2 + math.sqrt(disc)))

    def _flux(self, r: float, vx: float, vy: float, by: float, p: float, en: float) -> tuple[float, float, float, float, float]:
        ptot = p + 0.5 * (self.bx * self.bx + by * by)
        return (
            r * vx,
            r * vx * vx + ptot - self.bx * self.bx,
            r * vx * vy - self.bx * by,
            vx * by - vy * self.bx,
            (en + ptot) * vx - self.bx * (vx * self.bx + vy * by),
        )

    def energy(self) -> float:
        return float(sum(self.en) * self.dx)

    def magnetic_energy(self) -> float:
        return float(sum(0.5 * (self.bx * self.bx + b * b) for b in self.by) * self.dx)

    def step(self, dt: float, steps: int = 1) -> None:
        """Advance `steps` Rusanov finite-volume MHD steps."""
        n, dx = self.n, self.dx
        periodic = self.boundary == "periodic"
        for _ in range(int(steps)):
            prims = [self._prim(i) for i in range(n)]
            max_sig = max(abs(vx) + self._fast_speed(r, by, p) for r, vx, _, by, p in prims)
            cfl = max_sig * dt / dx
            if cfl > 1.0 + 1e-12:
                raise FieldWorldError("A10.38", f"MHD1D CFL={cfl:.4g} exceeds 1.0 (A10.38)")
            fluxes = [self._flux(*prims[i], self.en[i]) for i in range(n)]
            # Interface Rusanov fluxes F_{i+1/2} for i = -1 .. n-1
            f_iface: list[tuple[float, float, float, float, float]] = []
            for edge in range(n + 1):
                il = (edge - 1) % n if periodic else max(0, min(n - 1, edge - 1))
                ir = edge % n if periodic else max(0, min(n - 1, edge))
                rl, vxl, _, byl, pl = prims[il]
                rr, vxr, _, byr, pr = prims[ir]
                smax = max(abs(vxl) + self._fast_speed(rl, byl, pl), abs(vxr) + self._fast_speed(rr, byr, pr))
                ul = (self.rho[il], self.mx[il], self.my[il], self.by[il], self.en[il])
                ur = (self.rho[ir], self.mx[ir], self.my[ir], self.by[ir], self.en[ir])
                fl, fr = fluxes[il], fluxes[ir]
                f_iface.append(tuple(0.5 * (fl[c] + fr[c]) - 0.5 * smax * (ur[c] - ul[c]) for c in range(5)))

            dtdx = dt / dx
            for i in range(n):
                fl = f_iface[i]
                fr = f_iface[i + 1]
                self.rho[i] -= dtdx * (fr[0] - fl[0])
                self.mx[i] -= dtdx * (fr[1] - fl[1])
                self.my[i] -= dtdx * (fr[2] - fl[2])
                self.by[i] -= dtdx * (fr[3] - fl[3])
                self.en[i] -= dtdx * (fr[4] - fl[4])
            if self.eta > 0.0:
                old_by = list(self.by)
                diff = self.eta * dt / (dx * dx)
                for i in range(n):
                    il = (i - 1) % n if periodic else max(0, i - 1)
                    ir = (i + 1) % n if periodic else min(n - 1, i + 1)
                    self.by[i] += diff * (old_by[ir] - 2.0 * old_by[i] + old_by[il])
            self.t += dt
            self.steps += 1


class VlasovPoisson1D:
    """1D1V semi-Lagrangian Strang-split Vlasov-Poisson kinetic plasma solver."""

    def __init__(
        self,
        nx: int = 32,
        nv: int = 32,
        lx: float = 4.0 * math.pi,
        v_max: float = 6.0,
        *,
        init_fn: Callable[[float, float], float] | None = None,
    ):
        if nx < 8 or nv < 8 or lx <= 0.0 or v_max <= 0.0:
            raise FieldWorldError("A10.38", "VlasovPoisson1D needs nx, nv >= 8 and positive spans")
        self.nx, self.nv = int(nx), int(nv)
        self.lx = float(lx)
        self.v_max = float(v_max)
        self.dx = self.lx / self.nx
        self.dv = (2.0 * self.v_max) / self.nv
        self.xs = [i * self.dx for i in range(self.nx)]
        self.vs = [-self.v_max + (j + 0.5) * self.dv for j in range(self.nv)]
        self.f = array.array("d", [0.0] * (self.nx * self.nv))
        self.e_field = array.array("d", [0.0] * self.nx)
        if init_fn is None:
            # Default: Landau damping perturbed Maxwellian
            k0 = 2.0 * math.pi / self.lx
            inv_rt = 1.0 / math.sqrt(2.0 * math.pi)
            for j, v in enumerate(self.vs):
                fv = inv_rt * math.exp(-0.5 * v * v)
                row = j * self.nx
                for i, x in enumerate(self.xs):
                    self.f[row + i] = fv * (1.0 + 0.05 * math.cos(k0 * x))
        else:
            for j, v in enumerate(self.vs):
                row = j * self.nx
                for i, x in enumerate(self.xs):
                    self.f[row + i] = max(0.0, float(init_fn(x, v)))
        self.t = 0.0
        self.steps = 0
        self._solve_poisson()

    def set_two_stream(self, v0: float = 2.0, amp: float = 0.05) -> None:
        """Initialize the classic two-stream kinetic instability."""
        k0 = 2.0 * math.pi / self.lx
        inv_rt = 1.0 / math.sqrt(2.0 * math.pi)
        for j, v in enumerate(self.vs):
            fv = 0.5 * inv_rt * (math.exp(-0.5 * (v - v0) ** 2) + math.exp(-0.5 * (v + v0) ** 2))
            row = j * self.nx
            for i, x in enumerate(self.xs):
                self.f[row + i] = fv * (1.0 + amp * math.cos(k0 * x))
        self._solve_poisson()

    def density(self) -> list[float]:
        nx, nv, dv = self.nx, self.nv, self.dv
        out = [0.0] * nx
        for j in range(nv):
            row = j * nx
            for i in range(nx):
                out[i] += self.f[row + i] * dv
        return out

    def _solve_poisson(self) -> None:
        """Solve dE/dx = 1 - n(x) on periodic [0, Lx) via exact discrete Fourier modes."""
        nx = self.nx
        dens = self.density()
        mean_n = sum(dens) / nx
        rhs = [mean_n - dens[i] for i in range(nx)]
        # Direct DFT for pure-Python arbitrary nx (fast for nx <= 128)
        two_pi = 2.0 * math.pi
        e_out = [0.0] * nx
        half = nx // 2
        for m in range(1, half + 1):
            k_val = two_pi * m / self.lx
            re = 0.0
            im = 0.0
            for i in range(nx):
                ang = two_pi * m * i / nx
                re += rhs[i] * math.cos(ang)
                im -= rhs[i] * math.sin(ang)
            re /= nx
            im /= nx
            # E_hat = rhs_hat / (i k) = (im - i re) / k
            ere = im / k_val
            eim = -re / k_val
            w = 1.0 if (m == half and nx % 2 == 0) else 2.0
            for i in range(nx):
                ang = two_pi * m * i / nx
                e_out[i] += w * (ere * math.cos(ang) - eim * math.sin(ang))
        for i in range(nx):
            self.e_field[i] = e_out[i]

    def _advect_x(self, dt: float) -> None:
        nx, nv, lx, dx = self.nx, self.nv, self.lx, self.dx
        new_f = array.array("d", self.f)
        for j, v in enumerate(self.vs):
            row = j * nx
            shift = (v * dt) / dx
            for i in range(nx):
                pos = (i - shift) % nx
                i0 = int(math.floor(pos)) % nx
                i1 = (i0 + 1) % nx
                w = pos - math.floor(pos)
                new_f[row + i] = (1.0 - w) * self.f[row + i0] + w * self.f[row + i1]
        self.f = new_f

    def _advect_v(self, dt: float) -> None:
        nx, nv, dv = self.nx, self.nv, self.dv
        new_f = array.array("d", self.f)
        for i in range(nx):
            e_val = self.e_field[i]
            shift = (-e_val * dt) / dv  # q/m = -1 for electrons
            for j in range(nv):
                pos = j - shift
                if pos < 0.0 or pos > nv - 1.0:
                    new_f[j * nx + i] = 0.0
                else:
                    j0 = int(math.floor(pos))
                    j1 = min(nv - 1, j0 + 1)
                    w = pos - j0
                    new_f[j * nx + i] = (1.0 - w) * self.f[j0 * nx + i] + w * self.f[j1 * nx + i]
        self.f = new_f

    def electric_energy(self) -> float:
        return float(0.5 * sum(e * e for e in self.e_field) * self.dx)

    def kinetic_energy(self) -> float:
        nx, nv, dx, dv = self.nx, self.nv, self.dx, self.dv
        total = 0.0
        for j, v in enumerate(self.vs):
            v2 = 0.5 * v * v
            row = j * nx
            for i in range(nx):
                total += v2 * self.f[row + i]
        return float(total * dx * dv)

    def energy(self) -> float:
        return self.kinetic_energy() + self.electric_energy()

    def step(self, dt: float, steps: int = 1) -> None:
        """Advance `steps` Cheng-Knorr Strang-split Vlasov-Poisson timesteps."""
        if dt <= 0.0:
            raise FieldWorldError("A10.38", f"VlasovPoisson1D dt must be positive, got {dt}")
        for _ in range(int(steps)):
            self._advect_x(0.5 * dt)
            self._solve_poisson()
            self._advect_v(dt)
            self._advect_x(0.5 * dt)
            self._solve_poisson()
            self.t += dt
            self.steps += 1


class PlasmaTerm:
    """`WorldRunner` term adapter wrapping `MHD1D` or `VlasovPoisson1D`."""

    kind = "field"

    def __init__(self, name: str, solver: MHD1D | VlasovPoisson1D):
        self.name = name
        self.solver = solver

    def install(self, state: WorldState) -> None:
        self._sync(state)

    def step(self, state: WorldState, dt: float) -> None:
        self.solver.step(dt, 1)
        self._sync(state)

    advance = step

    def energy(self, state: WorldState) -> float:
        _ = state
        return float(self.solver.energy())

    def _sync(self, state: WorldState) -> None:
        if isinstance(self.solver, MHD1D):
            comps = {"rho": list(self.solver.rho), "by": list(self.solver.by)}
            grid_meta = {"axes": 1, "shape": [self.solver.n], "h": [self.solver.dx]}
        else:
            comps = {"f": list(self.solver.f), "e": list(self.solver.e_field)}
            grid_meta = {"axes": 2, "shape": [self.solver.nv, self.solver.nx], "h": [self.solver.dx, self.solver.dv]}
        state.fields[self.name] = FieldSlot(grid=grid_meta, components=comps)
