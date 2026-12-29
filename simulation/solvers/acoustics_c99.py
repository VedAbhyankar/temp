"""General 1D and 2D C99 staggered-grid FDTD acoustic wave solvers (`AcousticWave1D`, `AcousticWave2D`).

Evolves the first-order acoustic pressure-velocity equations on arbitrary uniform grids with
spatially varying sound speed c(x) and density rho(x), reflecting/open/periodic/absorbing (Mur
1st-order) boundaries, thermoviscous damping, stationary or moving point sources (producing real
Doppler shifts and supersonic Mach cones), and microphone probe histories suitable for direct
PCM `.wav` sonification via `simulation.observables.audio`.

Standard library, `mathematics/`, `physics/`, and `simulation/` only.
"""

from __future__ import annotations

import array
import ctypes
import math
from typing import Callable, Sequence

from simulation.solvers.codegen import build_float_library
from simulation.solvers.field_grid import FieldWorldError
from simulation.solvers.state import FieldSlot, WorldState

_BC_MAP = {"rigid": 0, "open": 1, "periodic": 2, "absorbing": 3}

_C99_SOURCE = r"""
#include <math.h>

void acoustic1d_step(
    int n, int bc, double dx, double dt, double damp,
    const double *rho, const double *kappa,
    double *p, double *v,
    int src_idx, double src_val
) {
    double inv_dx = 1.0 / dx;
    double d_fac = 1.0 / (1.0 + 0.5 * damp * dt);
    double d_mul = 1.0 - 0.5 * damp * dt;
    double p_left_old = p[0];
    double p_right_old = p[n - 1];

    /* 1. Update staggered velocities v[i] at i + 1/2 */
    for (int i = 0; i < n - 1; ++i) {
        double rho_f = 0.5 * (rho[i] + rho[i + 1]);
        double grad_p = (p[i + 1] - p[i]) * inv_dx;
        v[i] = (v[i] * d_mul - (dt / rho_f) * grad_p) * d_fac;
    }
    if (bc == 2) {
        double rho_f = 0.5 * (rho[n - 1] + rho[0]);
        double grad_p = (p[0] - p[n - 1]) * inv_dx;
        v[n - 1] = (v[n - 1] * d_mul - (dt / rho_f) * grad_p) * d_fac;
    } else {
        v[n - 1] = 0.0;
    }

    /* 2. Update cell-centered pressures p[i] */
    for (int i = 1; i < n - 1; ++i) {
        double div_v = (v[i] - v[i - 1]) * inv_dx;
        p[i] = (p[i] * d_mul - dt * kappa[i] * div_v) * d_fac;
    }
    if (bc == 2) {
        double div0 = (v[0] - v[n - 1]) * inv_dx;
        double divn = (v[n - 1] - v[n - 2]) * inv_dx;
        p[0] = (p[0] * d_mul - dt * kappa[0] * div0) * d_fac;
        p[n - 1] = (p[n - 1] * d_mul - dt * kappa[n - 1] * divn) * d_fac;
    } else if (bc == 0) {
        /* Rigid reflecting walls: v = 0 at outer faces */
        p[0] = (p[0] * d_mul - dt * kappa[0] * (v[0] * inv_dx)) * d_fac;
        p[n - 1] = (p[n - 1] * d_mul - dt * kappa[n - 1] * (-v[n - 2] * inv_dx)) * d_fac;
    } else if (bc == 1) {
        /* Pressure-release open ends: p = 0 */
        p[0] = 0.0;
        p[n - 1] = 0.0;
    } else {
        /* Mur 1st-order absorbing boundaries */
        double c0 = sqrt(kappa[0] / rho[0]);
        double cn = sqrt(kappa[n - 1] / rho[n - 1]);
        double a0 = (c0 * dt - dx) / (c0 * dt + dx);
        double an = (cn * dt - dx) / (cn * dt + dx);
        p[0] = p[1] + a0 * (p[1] - p_left_old);
        p[n - 1] = p[n - 2] + an * (p[n - 2] - p_right_old);
    }

    if (src_idx >= 0 && src_idx < n) {
        p[src_idx] += dt * src_val;
    }
}

void acoustic2d_step(
    int nx, int ny, int bc, double dx, double dy, double dt, double damp,
    const double *rho, const double *kappa,
    double *p, double *vx, double *vy,
    int src_x, int src_y, double src_val
) {
    double inv_dx = 1.0 / dx;
    double inv_dy = 1.0 / dy;
    double d_fac = 1.0 / (1.0 + 0.5 * damp * dt);
    double d_mul = 1.0 - 0.5 * damp * dt;

    /* 1. Staggered vx at (i + 1/2, j) and vy at (i, j + 1/2) */
    for (int j = 0; j < ny; ++j) {
        int row = j * nx;
        for (int i = 0; i < nx - 1; ++i) {
            double rf = 0.5 * (rho[row + i] + rho[row + i + 1]);
            vx[row + i] = (vx[row + i] * d_mul - (dt / rf) * (p[row + i + 1] - p[row + i]) * inv_dx) * d_fac;
        }
        if (bc == 2) {
            double rf = 0.5 * (rho[row + nx - 1] + rho[row]);
            vx[row + nx - 1] = (vx[row + nx - 1] * d_mul - (dt / rf) * (p[row] - p[row + nx - 1]) * inv_dx) * d_fac;
        } else {
            vx[row + nx - 1] = 0.0;
        }
    }
    for (int j = 0; j < ny - 1; ++j) {
        int row = j * nx;
        int rowp = (j + 1) * nx;
        for (int i = 0; i < nx; ++i) {
            double rf = 0.5 * (rho[row + i] + rho[rowp + i]);
            vy[row + i] = (vy[row + i] * d_mul - (dt / rf) * (p[rowp + i] - p[row + i]) * inv_dy) * d_fac;
        }
    }
    int last_row = (ny - 1) * nx;
    for (int i = 0; i < nx; ++i) {
        if (bc == 2) {
            double rf = 0.5 * (rho[last_row + i] + rho[i]);
            vy[last_row + i] = (vy[last_row + i] * d_mul - (dt / rf) * (p[i] - p[last_row + i]) * inv_dy) * d_fac;
        } else {
            vy[last_row + i] = 0.0;
        }
    }

    /* 2. Cell-centered pressures p[j * nx + i] */
    for (int j = 0; j < ny; ++j) {
        int row = j * nx;
        int rowm = (j == 0 ? ny - 1 : j - 1) * nx;
        for (int i = 0; i < nx; ++i) {
            if (bc == 1 && (i == 0 || i == nx - 1 || j == 0 || j == ny - 1)) {
                p[row + i] = 0.0;
                continue;
            }
            double vx_r = (i == nx - 1 && bc != 2) ? 0.0 : vx[row + i];
            double vx_l = (i == 0) ? (bc == 2 ? vx[row + nx - 1] : 0.0) : vx[row + i - 1];
            double vy_u = (j == ny - 1 && bc != 2) ? 0.0 : vy[row + i];
            double vy_d = (j == 0) ? (bc == 2 ? vy[last_row + i] : 0.0) : vy[rowm + i];
            double div_v = (vx_r - vx_l) * inv_dx + (vy_u - vy_d) * inv_dy;
            p[row + i] = (p[row + i] * d_mul - dt * kappa[row + i] * div_v) * d_fac;
        }
    }

    if (bc == 3) {
        /* Simple sponge damping strip along outer 4 cells for absorbing 2D boundaries */
        int pad = 4;
        for (int j = 0; j < ny; ++j) {
            for (int i = 0; i < nx; ++i) {
                int dist = i;
                if (nx - 1 - i < dist) dist = nx - 1 - i;
                if (j < dist) dist = j;
                if (ny - 1 - j < dist) dist = ny - 1 - j;
                if (dist < pad) {
                    double frac = (double)(pad - dist) / (double)pad;
                    double atten = exp(-0.18 * frac * frac);
                    p[j * nx + i] *= atten;
                    vx[j * nx + i] *= atten;
                    vy[j * nx + i] *= atten;
                }
            }
        }
    }

    if (src_x >= 0 && src_x < nx && src_y >= 0 && src_y < ny) {
        p[src_y * nx + src_x] += dt * src_val;
    }
}
"""

_LIB_CACHE = None


def _get_lib():
    global _LIB_CACHE
    if _LIB_CACHE is not None:
        return _LIB_CACHE
    try:
        lib = build_float_library(_C99_SOURCE)
        dptr = ctypes.POINTER(ctypes.c_double)
        lib.acoustic1d_step.argtypes = [
            ctypes.c_int, ctypes.c_int, ctypes.c_double, ctypes.c_double, ctypes.c_double,
            dptr, dptr, dptr, dptr, ctypes.c_int, ctypes.c_double,
        ]
        lib.acoustic1d_step.restype = None
        lib.acoustic2d_step.argtypes = [
            ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_double, ctypes.c_double,
            ctypes.c_double, ctypes.c_double, dptr, dptr, dptr, dptr, dptr,
            ctypes.c_int, ctypes.c_int, ctypes.c_double,
        ]
        lib.acoustic2d_step.restype = None
        _LIB_CACHE = lib
    except Exception:  # noqa: BLE001
        _LIB_CACHE = False
    return _LIB_CACHE


def _ptr(buf: array.array):
    return ctypes.cast(buf.buffer_info()[0], ctypes.POINTER(ctypes.c_double))


class AcousticWave1D:
    """1D acoustic wave FDTD solver with C99 kernel, arbitrary c(x)/rho(x), and probe recording."""

    def __init__(
        self,
        n: int,
        length: float,
        *,
        sound_speed: float | Sequence[float] = 343.0,
        density: float | Sequence[float] = 1.225,
        boundary: str = "rigid",
        damping: float = 0.0,
        backend: str = "auto",
    ):
        if n < 4 or length <= 0.0:
            raise FieldWorldError("A10.38", f"AcousticWave1D needs n >= 4 and length > 0, got n={n}, L={length}")
        if boundary not in _BC_MAP:
            raise FieldWorldError("A10.38", f"boundary must be one of {sorted(_BC_MAP)}, got {boundary!r}")
        self.n = int(n)
        self.length = float(length)
        self.dx = self.length / (self.n - 1 if boundary != "periodic" else self.n)
        self.boundary = boundary
        self._bc_code = _BC_MAP[boundary]
        self.damping = float(damping)
        rho_list = [float(density)] * self.n if isinstance(density, (int, float)) else [float(x) for x in density]
        c_list = [float(sound_speed)] * self.n if isinstance(sound_speed, (int, float)) else [float(x) for x in sound_speed]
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
        lib = _get_lib() if backend in ("auto", "c99") else False
        self._lib = lib if lib else None
        self.backend = "c99" if self._lib is not None else "python"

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
            if self._lib is not None:
                self._lib.acoustic1d_step(
                    self.n, self._bc_code, self.dx, dt, self.damping,
                    _ptr(self.rho), _ptr(self.kappa), _ptr(self.p), _ptr(self.v),
                    src_idx, src_val,
                )
            else:
                self._step_python(dt, src_idx, src_val)
            self.t += dt
            self.steps += 1
            for idx, ts, ps in self._probes.values():
                ts.append(self.t)
                ps.append(float(self.p[idx]))


class AcousticWave2D:
    """2D acoustic wave FDTD solver with C99 kernel, moving Doppler/Mach sources, and VTK/audio probes."""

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
        backend: str = "auto",
    ):
        if nx < 8 or ny < 8 or lx <= 0.0 or ly <= 0.0:
            raise FieldWorldError("A10.38", "AcousticWave2D needs nx, ny >= 8 and lx, ly > 0")
        if boundary not in _BC_MAP:
            raise FieldWorldError("A10.38", f"boundary must be one of {sorted(_BC_MAP)}, got {boundary!r}")
        self.nx, self.ny = int(nx), int(ny)
        self.lx, self.ly = float(lx), float(ly)
        self.dx = self.lx / (self.nx - 1 if boundary != "periodic" else self.nx)
        self.dy = self.ly / (self.ny - 1 if boundary != "periodic" else self.ny)
        self.boundary = boundary
        self._bc_code = _BC_MAP[boundary]
        self.damping = float(damping)
        n = self.nx * self.ny
        rho_list = [float(density)] * n if isinstance(density, (int, float)) else [float(x) for x in density]
        c_list = [float(sound_speed)] * n if isinstance(sound_speed, (int, float)) else [float(x) for x in sound_speed]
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
        lib = _get_lib() if backend in ("auto", "c99") else False
        self._lib = lib if lib else None
        self.backend = "c99" if self._lib is not None else "python"

    def pressure_field(self) -> list[float]:
        """Return flat row-major pressure array of length ny * nx."""
        return list(self.p)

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
        d_fac = 1.0 / (1.0 + 0.5 * self.damping * dt)
        d_mul = 1.0 - 0.5 * self.damping * dt
        p, vx, vy, rho, kappa = self.p, self.vx, self.vy, self.rho, self.kappa
        for j in range(ny):
            row = j * nx
            for i in range(nx - 1):
                rf = 0.5 * (rho[row + i] + rho[row + i + 1])
                vx[row + i] = (vx[row + i] * d_mul - (dt / rf) * (p[row + i + 1] - p[row + i]) * inv_dx) * d_fac
            if bc == 2:
                rf = 0.5 * (rho[row + nx - 1] + rho[row])
                vx[row + nx - 1] = (vx[row + nx - 1] * d_mul - (dt / rf) * (p[row] - p[row + nx - 1]) * inv_dx) * d_fac
            else:
                vx[row + nx - 1] = 0.0
        for j in range(ny - 1):
            row, rowp = j * nx, (j + 1) * nx
            for i in range(nx):
                rf = 0.5 * (rho[row + i] + rho[rowp + i])
                vy[row + i] = (vy[row + i] * d_mul - (dt / rf) * (p[rowp + i] - p[row + i]) * inv_dy) * d_fac
        last_row = (ny - 1) * nx
        for i in range(nx):
            if bc == 2:
                rf = 0.5 * (rho[last_row + i] + rho[i])
                vy[last_row + i] = (vy[last_row + i] * d_mul - (dt / rf) * (p[i] - p[last_row + i]) * inv_dy) * d_fac
            else:
                vy[last_row + i] = 0.0
        for j in range(ny):
            row = j * nx
            rowm = (ny - 1 if j == 0 else j - 1) * nx
            for i in range(nx):
                if bc == 1 and (i in (0, nx - 1) or j in (0, ny - 1)):
                    p[row + i] = 0.0
                    continue
                vx_r = 0.0 if (i == nx - 1 and bc != 2) else vx[row + i]
                vx_l = (vx[row + nx - 1] if bc == 2 else 0.0) if i == 0 else vx[row + i - 1]
                vy_u = 0.0 if (j == ny - 1 and bc != 2) else vy[row + i]
                vy_d = (vy[last_row + i] if bc == 2 else 0.0) if j == 0 else vy[rowm + i]
                div_v = (vx_r - vx_l) * inv_dx + (vy_u - vy_d) * inv_dy
                p[row + i] = (p[row + i] * d_mul - dt * kappa[row + i] * div_v) * d_fac
        if bc == 3:
            pad = 4
            for j in range(ny):
                for i in range(nx):
                    dist = min(i, nx - 1 - i, j, ny - 1 - j)
                    if dist < pad:
                        frac = (pad - dist) / float(pad)
                        att = math.exp(-0.18 * frac * frac)
                        k = j * nx + i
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
            if self._lib is not None:
                self._lib.acoustic2d_step(
                    self.nx, self.ny, self._bc_code, self.dx, self.dy, dt, self.damping,
                    _ptr(self.rho), _ptr(self.kappa), _ptr(self.p), _ptr(self.vx), _ptr(self.vy),
                    sx, sy, sval,
                )
            else:
                self._step_python(dt, sx, sy, sval)
            self.t += dt
            self.steps += 1
            for flat, ts, ps in self._probes.values():
                ts.append(self.t)
                ps.append(float(self.p[flat]))


class AcousticTerm:
    """`WorldRunner` term adapter wrapping `AcousticWave1D` or `AcousticWave2D`."""

    kind = "field"

    def __init__(self, name: str, solver: AcousticWave1D | AcousticWave2D, *, source=None):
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
        if isinstance(self.solver, AcousticWave2D):
            comps = {"p": list(self.solver.p), "vx": list(self.solver.vx), "vy": list(self.solver.vy)}
            grid_meta = {"axes": 2, "shape": [self.solver.ny, self.solver.nx], "h": [self.solver.dx, self.solver.dy]}
        else:
            comps = {"p": list(self.solver.p), "v": list(self.solver.v)}
            grid_meta = {"axes": 1, "shape": [self.solver.n], "h": [self.solver.dx]}
        state.fields[self.name] = FieldSlot(grid=grid_meta, components=comps)
