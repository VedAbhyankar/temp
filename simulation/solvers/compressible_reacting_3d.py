"""Pure-Python 3D conservative finite-volume compressible reacting flow solver.

Implements ideal-gas multi-species 3D Euler and Navier-Stokes equations using a 3D HLLC approximate
Riemann solver, unsplit 3D MUSCL-Hancock TVD reconstruction with the Van Leer slope limiter,
Sutherland viscosity, Fourier heat conduction, Fickian species diffusion, and Strang-split
Arrhenius finite-rate exothermic chemistry (reactants -> product Y).
"""

from __future__ import annotations

import math
from pathlib import Path

from simulation.solvers.compressible_reacting import (
    arrhenius_react_cell,
    exact_sod_solution,
    sutherland_viscosity,
    van_leer_slope,
)
from simulation.solvers.field_grid import FieldWorldError

TIER = (10, "")

_RHO_FLOOR = 1e-12
_P_FLOOR = 1e-12
_T_FLOOR = 1e-9
_VALID_BCS = ("transmissive", "reflective", "periodic")


def _pressure_from_conserved_3d(
    rho: float,
    rho_u: float,
    rho_v: float,
    rho_w: float,
    energy: float,
    rho_y: float,
    gamma: float,
    q_heat: float,
) -> float:
    """Compute static pressure from 3D conserved variables with chemical formation energy."""
    inv_rho = 1.0 / rho
    u = rho_u * inv_rho
    v = rho_v * inv_rho
    w = rho_w * inv_rho
    y = rho_y * inv_rho
    e_int = energy - 0.5 * rho * (u * u + v * v + w * w) - rho * q_heat * (1.0 - y)
    return (gamma - 1.0) * e_int


def _conserved_from_prim_3d(
    rho: float,
    u: float,
    v: float,
    w: float,
    p: float,
    y: float,
    gamma: float,
    q_heat: float,
) -> tuple[float, float, float, float, float, float]:
    """Convert 3D primitive state (rho, u, v, w, p, Y) into conserved variables."""
    e_tot = (
        p / (gamma - 1.0)
        + 0.5 * rho * (u * u + v * v + w * w)
        + rho * q_heat * (1.0 - y)
    )
    return (rho, rho * u, rho * v, rho * w, e_tot, rho * y)


def hllc_flux_3d(
    rho_l: float,
    un_l: float,
    ut1_l: float,
    ut2_l: float,
    p_l: float,
    y_l: float,
    rho_r: float,
    un_r: float,
    ut1_r: float,
    ut2_r: float,
    p_r: float,
    y_r: float,
    gamma: float,
    q_heat: float,
) -> tuple[float, float, float, float, float, float]:
    """Compute 3D HLLC approximate Riemann flux in local (normal, t1, t2) components."""
    rho_ls = max(rho_l, _RHO_FLOOR)
    rho_rs = max(rho_r, _RHO_FLOOR)
    p_ls = max(p_l, _P_FLOOR)
    p_rs = max(p_r, _P_FLOOR)
    gm1 = gamma - 1.0
    gp1_2g = (gamma + 1.0) / (2.0 * gamma)

    a_l = math.sqrt(gamma * p_ls / rho_ls)
    a_r = math.sqrt(gamma * p_rs / rho_rs)

    ke_l = 0.5 * (un_l * un_l + ut1_l * ut1_l + ut2_l * ut2_l)
    ke_r = 0.5 * (un_r * un_r + ut1_r * ut1_r + ut2_r * ut2_r)
    e_l = p_ls / gm1 + rho_ls * ke_l + rho_ls * q_heat * (1.0 - y_l)
    e_r = p_rs / gm1 + rho_rs * ke_r + rho_rs * q_heat * (1.0 - y_r)

    p_pvrs = 0.5 * (p_ls + p_rs) - 0.5 * (un_r - un_l) * 0.5 * (rho_ls + rho_rs) * 0.5 * (a_l + a_r)
    p_star = max(0.0, p_pvrs)
    q_l = 1.0 if p_star <= p_ls else math.sqrt(1.0 + gp1_2g * (p_star / p_ls - 1.0))
    q_r = 1.0 if p_star <= p_rs else math.sqrt(1.0 + gp1_2g * (p_star / p_rs - 1.0))

    s_l = un_l - a_l * q_l
    s_r = un_r + a_r * q_r

    if s_l >= 0.0:
        return (
            rho_ls * un_l,
            rho_ls * un_l * un_l + p_ls,
            rho_ls * un_l * ut1_l,
            rho_ls * un_l * ut2_l,
            (e_l + p_ls) * un_l,
            rho_ls * y_l * un_l,
        )
    if s_r <= 0.0:
        return (
            rho_rs * un_r,
            rho_rs * un_r * un_r + p_rs,
            rho_rs * un_r * ut1_r,
            rho_rs * un_r * ut2_r,
            (e_r + p_rs) * un_r,
            rho_rs * y_r * un_r,
        )

    m_l = rho_ls * (s_l - un_l)
    m_r = rho_rs * (s_r - un_r)
    denom = m_l - m_r
    s_star = (
        (p_rs - p_ls + un_l * m_l - un_r * m_r) / denom
        if abs(denom) > 1e-30
        else 0.5 * (un_l + un_r)
    )

    if s_star >= 0.0:
        f0 = rho_ls * un_l
        f1 = rho_ls * un_l * un_l + p_ls
        f2 = rho_ls * un_l * ut1_l
        f3 = rho_ls * un_l * ut2_l
        f4 = (e_l + p_ls) * un_l
        f5 = rho_ls * y_l * un_l
        fac = m_l / (s_l - s_star) if abs(s_l - s_star) > 1e-30 else rho_ls
        us0 = fac
        us1 = fac * s_star
        us2 = fac * ut1_l
        us3 = fac * ut2_l
        us4 = fac * (e_l / rho_ls + (s_star - un_l) * (s_star + p_ls / m_l))
        us5 = fac * y_l
        return (
            f0 + s_l * (us0 - rho_ls),
            f1 + s_l * (us1 - rho_ls * un_l),
            f2 + s_l * (us2 - rho_ls * ut1_l),
            f3 + s_l * (us3 - rho_ls * ut2_l),
            f4 + s_l * (us4 - e_l),
            f5 + s_l * (us5 - rho_ls * y_l),
        )

    f0 = rho_rs * un_r
    f1 = rho_rs * un_r * un_r + p_rs
    f2 = rho_rs * un_r * ut1_r
    f3 = rho_rs * un_r * ut2_r
    f4 = (e_r + p_rs) * un_r
    f5 = rho_rs * y_r * un_r
    fac = m_r / (s_r - s_star) if abs(s_r - s_star) > 1e-30 else rho_rs
    us0 = fac
    us1 = fac * s_star
    us2 = fac * ut1_r
    us3 = fac * ut2_r
    us4 = fac * (e_r / rho_rs + (s_star - un_r) * (s_star + p_rs / m_r))
    us5 = fac * y_r
    return (
        f0 + s_r * (us0 - rho_rs),
        f1 + s_r * (us1 - rho_rs * un_r),
        f2 + s_r * (us2 - rho_rs * ut1_r),
        f3 + s_r * (us3 - rho_rs * ut2_r),
        f4 + s_r * (us4 - e_r),
        f5 + s_r * (us5 - rho_rs * y_r),
    )


def _ghost_1d(idx: int, n: int, bc: str) -> tuple[int, float]:
    """Map out-of-range cell index to valid interior index and normal-velocity reflection sign."""
    if 0 <= idx < n:
        return (idx, 1.0)
    if bc == "periodic":
        if idx < 0:
            return (n + idx, 1.0)
        return (idx - n, 1.0)
    if bc == "reflective":
        if idx < 0:
            return (-1 - idx, -1.0)
        return (2 * n - 1 - idx, -1.0)
    # transmissive (zero-gradient outflow)
    return (0 if idx < 0 else n - 1, 1.0)


class CompressibleReacting3D:
    """3D conservative finite-volume multi-species reacting Euler / Navier-Stokes solver."""

    def __init__(
        self,
        nx: int,
        ny: int,
        nz: int,
        x0: float = 0.0,
        x1: float = 1.0,
        y0: float = 0.0,
        y1: float = 1.0,
        z0: float = 0.0,
        z1: float = 1.0,
        *,
        gamma: float = 1.4,
        r_gas: float = 1.0,
        q_heat: float = 0.0,
        pre_exp: float = 0.0,
        act_energy: float = 0.0,
        t_ign: float = 0.0,
        viscous: bool = False,
        mu0: float = 1.716e-5,
        t_ref_suth: float = 273.15,
        s_suth: float = 110.4,
        prandtl: float = 0.72,
        schmidt: float = 1.0,
        boundary: str | tuple[str, str, str] = "transmissive",
    ):
        if nx < 2 or ny < 2 or nz < 2:  # A10.30
            raise FieldWorldError(
                "A10.30", f"3D compressible grid requires at least 2 cells per axis (got {nx}x{ny}x{nz})"
            )
        if x1 <= x0 or y1 <= y0 or z1 <= z0:  # A10.30
            raise FieldWorldError("A10.30", "domain extents must satisfy x1 > x0, y1 > y0, z1 > z0")
        if gamma <= 1.0 or r_gas <= 0.0:  # A10.30
            raise FieldWorldError("A10.30", "gamma must exceed 1 and r_gas must be positive")
        if isinstance(boundary, str):
            bcs = (boundary, boundary, boundary)
        else:
            bcs = tuple(boundary)
            if len(bcs) != 3:  # A10.30
                raise FieldWorldError("A10.30", f"boundary tuple must have length 3 (got {bcs!r})")
        for axis_bc in bcs:
            if axis_bc not in _VALID_BCS:  # A10.30
                raise FieldWorldError("A10.30", f"unknown boundary mode {axis_bc!r}")

        self.nx = int(nx)
        self.ny = int(ny)
        self.nz = int(nz)
        self.x0 = float(x0)
        self.x1 = float(x1)
        self.y0 = float(y0)
        self.y1 = float(y1)
        self.z0 = float(z0)
        self.z1 = float(z1)
        self.dx = (self.x1 - self.x0) / self.nx
        self.dy = (self.y1 - self.y0) / self.ny
        self.dz = (self.z1 - self.z0) / self.nz
        self.gamma = float(gamma)
        self.r_gas = float(r_gas)
        self.q_heat = float(q_heat)
        self.pre_exp = float(pre_exp)
        self.act_energy = float(act_energy)
        self.t_ign = float(t_ign)
        self.viscous = bool(viscous)
        self.mu0 = float(mu0)
        self.t_ref_suth = float(t_ref_suth)
        self.s_suth = float(s_suth)
        self.prandtl = float(prandtl)
        self.schmidt = float(schmidt)
        self.boundary_x, self.boundary_y, self.boundary_z = bcs
        self.boundary = bcs[0] if (bcs[0] == bcs[1] == bcs[2]) else bcs
        self.t = 0.0
        self.steps = 0

        n = self.nx * self.ny * self.nz
        self.rho: list[float] = [1.0] * n
        self.rho_u: list[float] = [0.0] * n
        self.rho_v: list[float] = [0.0] * n
        self.rho_w: list[float] = [0.0] * n
        self.energy: list[float] = [1.0 / (self.gamma - 1.0) + self.q_heat] * n
        self.rho_y: list[float] = [0.0] * n

    def cell_coords(self) -> list[tuple[float, float, float]]:
        """Return (x, y, z) coordinates of every cell center in row-major order."""
        return [
            (
                self.x0 + (i + 0.5) * self.dx,
                self.y0 + (j + 0.5) * self.dy,
                self.z0 + (k + 0.5) * self.dz,
            )
            for k in range(self.nz)
            for j in range(self.ny)
            for i in range(self.nx)
        ]

    def set_primitives(
        self,
        rho: list[float],
        u: list[float],
        v: list[float],
        w: list[float],
        p: list[float],
        y: list[float] | None = None,
    ) -> None:
        """Initialize conserved state from 3D primitive arrays."""
        n = self.nx * self.ny * self.nz
        if len(rho) != n or len(u) != n or len(v) != n or len(w) != n or len(p) != n:
            raise ValueError("primitive arrays must all have length nx * ny * nz")
        y_vals = [0.0] * n if y is None else y
        if len(y_vals) != n:
            raise ValueError("progress array y must have length nx * ny * nz")
        for idx in range(n):
            rv = max(_RHO_FLOOR, float(rho[idx]))
            pv = max(_P_FLOOR, float(p[idx]))
            yv = min(1.0, max(0.0, float(y_vals[idx])))
            r0, ru, rv_m, rw_m, en, ry = _conserved_from_prim_3d(
                rv, float(u[idx]), float(v[idx]), float(w[idx]), pv, yv, self.gamma, self.q_heat
            )
            self.rho[idx] = r0
            self.rho_u[idx] = ru
            self.rho_v[idx] = rv_m
            self.rho_w[idx] = rw_m
            self.energy[idx] = en
            self.rho_y[idx] = ry

    def _prim_at(self, i: int, j: int, k: int) -> tuple[float, float, float, float, float, float]:
        """Sample primitive state (rho, u, v, w, p, Y) with axis boundary conditions."""
        ii, su = _ghost_1d(i, self.nx, self.boundary_x)
        jj, sv = _ghost_1d(j, self.ny, self.boundary_y)
        kk, sw = _ghost_1d(k, self.nz, self.boundary_z)
        idx = (kk * self.ny + jj) * self.nx + ii
        r = max(_RHO_FLOOR, self.rho[idx])
        inv_r = 1.0 / r
        u = su * self.rho_u[idx] * inv_r
        v = sv * self.rho_v[idx] * inv_r
        w = sw * self.rho_w[idx] * inv_r
        y = min(1.0, max(0.0, self.rho_y[idx] * inv_r))
        p = max(
            _P_FLOOR,
            _pressure_from_conserved_3d(
                r,
                self.rho_u[idx],
                self.rho_v[idx],
                self.rho_w[idx],
                self.energy[idx],
                self.rho_y[idx],
                self.gamma,
                self.q_heat,
            ),
        )
        return (r, u, v, w, p, y)

    def primitives(
        self,
    ) -> tuple[list[float], list[float], list[float], list[float], list[float], list[float]]:
        """Return (rho, u, v, w, p, Y) primitive cell-centered lists."""
        n = self.nx * self.ny * self.nz
        rho = [0.0] * n
        u = [0.0] * n
        v = [0.0] * n
        w = [0.0] * n
        p = [0.0] * n
        y = [0.0] * n
        for idx in range(n):
            rv = max(_RHO_FLOOR, self.rho[idx])
            inv_r = 1.0 / rv
            uv = self.rho_u[idx] * inv_r
            vv = self.rho_v[idx] * inv_r
            wv = self.rho_w[idx] * inv_r
            yv = min(1.0, max(0.0, self.rho_y[idx] * inv_r))
            pv = max(
                _P_FLOOR,
                (self.gamma - 1.0)
                * (
                    self.energy[idx]
                    - 0.5 * rv * (uv * uv + vv * vv + wv * wv)
                    - rv * self.q_heat * (1.0 - yv)
                ),
            )
            rho[idx] = rv
            u[idx] = uv
            v[idx] = vv
            w[idx] = wv
            p[idx] = pv
            y[idx] = yv
        return (rho, u, v, w, p, y)

    def pressure(self) -> list[float]:
        """Return static pressure in every cell."""
        return self.primitives()[4]

    def temperature(self) -> list[float]:
        """Return ideal-gas temperature p / (rho * R) in every cell."""
        rho, _, _, _, p, _ = self.primitives()
        return [max(_T_FLOOR, p[i] / (rho[i] * self.r_gas)) for i in range(len(rho))]

    def progress(self) -> list[float]:
        """Return reaction product mass fraction Y in [0, 1] for every cell."""
        return self.primitives()[5]

    def mach(self) -> list[float]:
        """Return local Mach number |u| / sqrt(gamma * p / rho) in every cell."""
        rho, u, v, w, p, _ = self.primitives()
        out = []
        for i in range(len(rho)):
            speed = math.sqrt(u[i] * u[i] + v[i] * v[i] + w[i] * w[i])
            a = math.sqrt(self.gamma * p[i] / rho[i])
            out.append(speed / a)
        return out

    def total_mass(self) -> float:
        """Return domain-integrated mass."""
        return sum(self.rho) * self.dx * self.dy * self.dz

    def total_momentum(self) -> tuple[float, float, float]:
        """Return domain-integrated momentum vector (Px, Py, Pz)."""
        dv = self.dx * self.dy * self.dz
        return (sum(self.rho_u) * dv, sum(self.rho_v) * dv, sum(self.rho_w) * dv)

    def total_energy(self) -> float:
        """Return domain-integrated total energy (kinetic + thermal + chemical)."""
        return sum(self.energy) * self.dx * self.dy * self.dz

    def cfl_dt(self, cfl: float = 0.3) -> float:
        """Return explicit 3D CFL-limited time step."""
        smax_x = 0.0
        smax_y = 0.0
        smax_z = 0.0
        nu_max = 0.0
        gamma = self.gamma
        for idx in range(len(self.rho)):
            r = max(_RHO_FLOOR, self.rho[idx])
            inv_r = 1.0 / r
            u = self.rho_u[idx] * inv_r
            v = self.rho_v[idx] * inv_r
            w = self.rho_w[idx] * inv_r
            p = max(
                _P_FLOOR,
                _pressure_from_conserved_3d(
                    r,
                    self.rho_u[idx],
                    self.rho_v[idx],
                    self.rho_w[idx],
                    self.energy[idx],
                    self.rho_y[idx],
                    gamma,
                    self.q_heat,
                ),
            )
            a = math.sqrt(gamma * p * inv_r)
            smax_x = max(smax_x, abs(u) + a)
            smax_y = max(smax_y, abs(v) + a)
            smax_z = max(smax_z, abs(w) + a)
            if self.viscous:
                temp = p / (r * self.r_gas)
                mu = sutherland_viscosity(temp, self.mu0, self.t_ref_suth, self.s_suth)
                nu_max = max(nu_max, mu * inv_r)
        rate = smax_x / self.dx + smax_y / self.dy + smax_z / self.dz
        if self.viscous and nu_max > 0.0:
            rate += 2.0 * nu_max * (
                1.0 / (self.dx * self.dx) + 1.0 / (self.dy * self.dy) + 1.0 / (self.dz * self.dz)
            )
        if rate <= 0.0:
            return 1e-6
        return float(cfl) / rate

    def _react_substep(self, dt_r: float) -> None:
        """Apply Arrhenius exothermic chemistry cellwise at constant (rho, u, v, w, E)."""
        if self.pre_exp <= 0.0 or dt_r <= 0.0:
            return
        gamma = self.gamma
        r_gas = self.r_gas
        q_heat = self.q_heat
        pre_exp = self.pre_exp
        act_e = self.act_energy
        t_ign = self.t_ign
        for idx in range(len(self.rho)):
            r = max(_RHO_FLOOR, self.rho[idx])
            inv_r = 1.0 / r
            ru = self.rho_u[idx]
            rv = self.rho_v[idx]
            rw = self.rho_w[idx]
            e_kin = 0.5 * (ru * ru + rv * rv + rw * rw) * inv_r
            y_old = min(1.0, max(0.0, self.rho_y[idx] * inv_r))
            y_new = arrhenius_react_cell(
                r, e_kin, self.energy[idx], y_old, dt_r, gamma, r_gas, q_heat, pre_exp, act_e, t_ign
            )
            self.rho_y[idx] = r * y_new

    def _hydro_step(self, dt: float) -> None:
        """Advance one unsplit 3D MUSCL-Hancock TVD step with HLLC fluxes."""
        nx, ny, nz = self.nx, self.ny, self.nz
        gamma = self.gamma
        q_heat = self.q_heat
        dtdx = dt / self.dx
        dtdy = dt / self.dy
        dtdz = dt / self.dz
        hx = 0.5 * dtdx
        hy = 0.5 * dtdy
        hz = 0.5 * dtdz

        sx = nx + 2
        sy = ny + 2
        sz = nz + 2
        sxy_e = sx * sy
        n_ext = sx * sy * sz
        zero6 = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        qw_h = [zero6] * n_ext
        qe_h = [zero6] * n_ext
        qs_h = [zero6] * n_ext
        qn_h = [zero6] * n_ext
        qb_h = [zero6] * n_ext
        qf_h = [zero6] * n_ext

        def _pred(
            u_vec: tuple[float, float, float, float, float, float],
            q_orig: tuple[float, float, float, float, float, float],
            du0: float,
            du1: float,
            du2: float,
            du3: float,
            du4: float,
            du5: float,
        ) -> tuple[float, float, float, float, float, float]:
            r_p = u_vec[0] - du0
            if r_p <= _RHO_FLOOR:
                return q_orig
            ru_p = u_vec[1] - du1
            rv_p = u_vec[2] - du2
            rw_p = u_vec[3] - du3
            e_p = u_vec[4] - du4
            ry_p = u_vec[5] - du5
            p_p = _pressure_from_conserved_3d(r_p, ru_p, rv_p, rw_p, e_p, ry_p, gamma, q_heat)
            if p_p <= _P_FLOOR:
                return q_orig
            inv_r = 1.0 / r_p
            return (
                r_p,
                ru_p * inv_r,
                rv_p * inv_r,
                rw_p * inv_r,
                p_p,
                min(1.0, max(0.0, ry_p * inv_r)),
            )

        for ek in range(sz):
            k = ek - 1
            for ej in range(sy):
                j = ej - 1
                for ei in range(sx):
                    i = ei - 1
                    qc = self._prim_at(i, j, k)
                    ql = self._prim_at(i - 1, j, k)
                    qr = self._prim_at(i + 1, j, k)
                    qd = self._prim_at(i, j - 1, k)
                    qu = self._prim_at(i, j + 1, k)
                    qb = self._prim_at(i, j, k - 1)
                    qf = self._prim_at(i, j, k + 1)

                    sx_r = van_leer_slope(qc[0] - ql[0], qr[0] - qc[0])
                    sx_u = van_leer_slope(qc[1] - ql[1], qr[1] - qc[1])
                    sx_v = van_leer_slope(qc[2] - ql[2], qr[2] - qc[2])
                    sx_w = van_leer_slope(qc[3] - ql[3], qr[3] - qc[3])
                    sx_p = van_leer_slope(qc[4] - ql[4], qr[4] - qc[4])
                    sx_y = van_leer_slope(qc[5] - ql[5], qr[5] - qc[5])

                    sy_r = van_leer_slope(qc[0] - qd[0], qu[0] - qc[0])
                    sy_u = van_leer_slope(qc[1] - qd[1], qu[1] - qc[1])
                    sy_v = van_leer_slope(qc[2] - qd[2], qu[2] - qc[2])
                    sy_w = van_leer_slope(qc[3] - qd[3], qu[3] - qc[3])
                    sy_p = van_leer_slope(qc[4] - qd[4], qu[4] - qc[4])
                    sy_y = van_leer_slope(qc[5] - qd[5], qu[5] - qc[5])

                    sz_r = van_leer_slope(qc[0] - qb[0], qf[0] - qc[0])
                    sz_u = van_leer_slope(qc[1] - qb[1], qf[1] - qc[1])
                    sz_v = van_leer_slope(qc[2] - qb[2], qf[2] - qc[2])
                    sz_w = van_leer_slope(qc[3] - qb[3], qf[3] - qc[3])
                    sz_p = van_leer_slope(qc[4] - qb[4], qf[4] - qc[4])
                    sz_y = van_leer_slope(qc[5] - qb[5], qf[5] - qc[5])

                    qw = (
                        qc[0] - 0.5 * sx_r, qc[1] - 0.5 * sx_u, qc[2] - 0.5 * sx_v,
                        qc[3] - 0.5 * sx_w, qc[4] - 0.5 * sx_p, min(1.0, max(0.0, qc[5] - 0.5 * sx_y)),
                    )
                    qe = (
                        qc[0] + 0.5 * sx_r, qc[1] + 0.5 * sx_u, qc[2] + 0.5 * sx_v,
                        qc[3] + 0.5 * sx_w, qc[4] + 0.5 * sx_p, min(1.0, max(0.0, qc[5] + 0.5 * sx_y)),
                    )
                    if qw[0] <= _RHO_FLOOR or qe[0] <= _RHO_FLOOR or qw[4] <= _P_FLOOR or qe[4] <= _P_FLOOR:
                        qw = qe = qc

                    qs = (
                        qc[0] - 0.5 * sy_r, qc[1] - 0.5 * sy_u, qc[2] - 0.5 * sy_v,
                        qc[3] - 0.5 * sy_w, qc[4] - 0.5 * sy_p, min(1.0, max(0.0, qc[5] - 0.5 * sy_y)),
                    )
                    qn = (
                        qc[0] + 0.5 * sy_r, qc[1] + 0.5 * sy_u, qc[2] + 0.5 * sy_v,
                        qc[3] + 0.5 * sy_w, qc[4] + 0.5 * sy_p, min(1.0, max(0.0, qc[5] + 0.5 * sy_y)),
                    )
                    if qs[0] <= _RHO_FLOOR or qn[0] <= _RHO_FLOOR or qs[4] <= _P_FLOOR or qn[4] <= _P_FLOOR:
                        qs = qn = qc

                    qbk = (
                        qc[0] - 0.5 * sz_r, qc[1] - 0.5 * sz_u, qc[2] - 0.5 * sz_v,
                        qc[3] - 0.5 * sz_w, qc[4] - 0.5 * sz_p, min(1.0, max(0.0, qc[5] - 0.5 * sz_y)),
                    )
                    qfr = (
                        qc[0] + 0.5 * sz_r, qc[1] + 0.5 * sz_u, qc[2] + 0.5 * sz_v,
                        qc[3] + 0.5 * sz_w, qc[4] + 0.5 * sz_p, min(1.0, max(0.0, qc[5] + 0.5 * sz_y)),
                    )
                    if qbk[0] <= _RHO_FLOOR or qfr[0] <= _RHO_FLOOR or qbk[4] <= _P_FLOOR or qfr[4] <= _P_FLOOR:
                        qbk = qfr = qc

                    uw = _conserved_from_prim_3d(qw[0], qw[1], qw[2], qw[3], qw[4], qw[5], gamma, q_heat)
                    ue = _conserved_from_prim_3d(qe[0], qe[1], qe[2], qe[3], qe[4], qe[5], gamma, q_heat)
                    us = _conserved_from_prim_3d(qs[0], qs[1], qs[2], qs[3], qs[4], qs[5], gamma, q_heat)
                    un = _conserved_from_prim_3d(qn[0], qn[1], qn[2], qn[3], qn[4], qn[5], gamma, q_heat)
                    ubk = _conserved_from_prim_3d(qbk[0], qbk[1], qbk[2], qbk[3], qbk[4], qbk[5], gamma, q_heat)
                    ufr = _conserved_from_prim_3d(qfr[0], qfr[1], qfr[2], qfr[3], qfr[4], qfr[5], gamma, q_heat)

                    dfx0 = (qe[0] * qe[1]) - (qw[0] * qw[1])
                    dfx1 = (qe[0] * qe[1] * qe[1] + qe[4]) - (qw[0] * qw[1] * qw[1] + qw[4])
                    dfx2 = (qe[0] * qe[1] * qe[2]) - (qw[0] * qw[1] * qw[2])
                    dfx3 = (qe[0] * qe[1] * qe[3]) - (qw[0] * qw[1] * qw[3])
                    dfx4 = ((ue[4] + qe[4]) * qe[1]) - ((uw[4] + qw[4]) * qw[1])
                    dfx5 = (qe[0] * qe[5] * qe[1]) - (qw[0] * qw[5] * qw[1])

                    dfy0 = (qn[0] * qn[2]) - (qs[0] * qs[2])
                    dfy1 = (qn[0] * qn[1] * qn[2]) - (qs[0] * qs[1] * qs[2])
                    dfy2 = (qn[0] * qn[2] * qn[2] + qn[4]) - (qs[0] * qs[2] * qs[2] + qs[4])
                    dfy3 = (qn[0] * qn[2] * qn[3]) - (qs[0] * qs[2] * qs[3])
                    dfy4 = ((un[4] + qn[4]) * qn[2]) - ((us[4] + qs[4]) * qs[2])
                    dfy5 = (qn[0] * qn[5] * qn[2]) - (qs[0] * qs[5] * qs[2])

                    dfz0 = (qfr[0] * qfr[3]) - (qbk[0] * qbk[3])
                    dfz1 = (qfr[0] * qfr[1] * qfr[3]) - (qbk[0] * qbk[1] * qbk[3])
                    dfz2 = (qfr[0] * qfr[2] * qfr[3]) - (qbk[0] * qbk[2] * qbk[3])
                    dfz3 = (qfr[0] * qfr[3] * qfr[3] + qfr[4]) - (qbk[0] * qbk[3] * qbk[3] + qbk[4])
                    dfz4 = ((ufr[4] + qfr[4]) * qfr[3]) - ((ubk[4] + qbk[4]) * qbk[3])
                    dfz5 = (qfr[0] * qfr[5] * qfr[3]) - (qbk[0] * qbk[5] * qbk[3])

                    du0 = hx * dfx0 + hy * dfy0 + hz * dfz0
                    du1 = hx * dfx1 + hy * dfy1 + hz * dfz1
                    du2 = hx * dfx2 + hy * dfy2 + hz * dfz2
                    du3 = hx * dfx3 + hy * dfy3 + hz * dfz3
                    du4 = hx * dfx4 + hy * dfy4 + hz * dfz4
                    du5 = hx * dfx5 + hy * dfy5 + hz * dfz5

                    eidx = ek * sxy_e + ej * sx + ei
                    qw_h[eidx] = _pred(uw, qw, du0, du1, du2, du3, du4, du5)
                    qe_h[eidx] = _pred(ue, qe, du0, du1, du2, du3, du4, du5)
                    qs_h[eidx] = _pred(us, qs, du0, du1, du2, du3, du4, du5)
                    qn_h[eidx] = _pred(un, qn, du0, du1, du2, du3, du4, du5)
                    qb_h[eidx] = _pred(ubk, qbk, du0, du1, du2, du3, du4, du5)
                    qf_h[eidx] = _pred(ufr, qfr, du0, du1, du2, du3, du4, du5)

        n = nx * ny * nz
        sxy = nx * ny
        drho = [0.0] * n
        dru = [0.0] * n
        drv = [0.0] * n
        drw = [0.0] * n
        de = [0.0] * n
        dry = [0.0] * n

        cp = gamma * self.r_gas / (gamma - 1.0)
        inv_dx = 1.0 / self.dx
        inv_dy = 1.0 / self.dy
        inv_dz = 1.0 / self.dz
        inv_2dx = 0.5 * inv_dx
        inv_2dy = 0.5 * inv_dy
        inv_2dz = 0.5 * inv_dz

        # x-direction faces (normal u, tangents v, w)
        for k in range(nz):
            ek = k + 1
            for j in range(ny):
                ej = j + 1
                row_e = ek * sxy_e + ej * sx
                row = k * sxy + j * nx
                for fi in range(nx + 1):
                    ql = qe_h[row_e + fi]
                    qr = qw_h[row_e + fi + 1]
                    f0, f1, f2, f3, f4, f5 = hllc_flux_3d(
                        ql[0], ql[1], ql[2], ql[3], ql[4], ql[5],
                        qr[0], qr[1], qr[2], qr[3], qr[4], qr[5],
                        gamma, q_heat,
                    )
                    if self.viscous:
                        pl_n = self._prim_at(fi - 1, j, k)
                        pr_n = self._prim_at(fi, j, k)
                        tl = pl_n[4] / (pl_n[0] * self.r_gas)
                        tr = pr_n[4] / (pr_n[0] * self.r_gas)
                        mu_f = sutherland_viscosity(0.5 * (tl + tr), self.mu0, self.t_ref_suth, self.s_suth)
                        dudx = (pr_n[1] - pl_n[1]) * inv_dx
                        dvdx = (pr_n[2] - pl_n[2]) * inv_dx
                        dwdx = (pr_n[3] - pl_n[3]) * inv_dx
                        p_lu = self._prim_at(fi - 1, j + 1, k)
                        p_ld = self._prim_at(fi - 1, j - 1, k)
                        p_ru = self._prim_at(fi, j + 1, k)
                        p_rd = self._prim_at(fi, j - 1, k)
                        dudy = 0.5 * ((p_lu[1] - p_ld[1]) + (p_ru[1] - p_rd[1])) * inv_2dy
                        dvdy = 0.5 * ((p_lu[2] - p_ld[2]) + (p_ru[2] - p_rd[2])) * inv_2dy
                        p_lf = self._prim_at(fi - 1, j, k + 1)
                        p_lb = self._prim_at(fi - 1, j, k - 1)
                        p_rf = self._prim_at(fi, j, k + 1)
                        p_rb = self._prim_at(fi, j, k - 1)
                        dudz = 0.5 * ((p_lf[1] - p_lb[1]) + (p_rf[1] - p_rb[1])) * inv_2dz
                        dwdz = 0.5 * ((p_lf[3] - p_lb[3]) + (p_rf[3] - p_rb[3])) * inv_2dz
                        div_u = dudx + dvdy + dwdz
                        tau_xx = mu_f * (2.0 * dudx - (2.0 / 3.0) * div_u)
                        tau_xy = mu_f * (dudy + dvdx)
                        tau_xz = mu_f * (dudz + dwdx)
                        kf = mu_f * cp / self.prandtl
                        uf = 0.5 * (pl_n[1] + pr_n[1])
                        vf = 0.5 * (pl_n[2] + pr_n[2])
                        wf = 0.5 * (pl_n[3] + pr_n[3])
                        qx = -kf * (tr - tl) * inv_dx
                        jx = -(mu_f / self.schmidt) * (pr_n[5] - pl_n[5]) * inv_dx
                        f1 -= tau_xx
                        f2 -= tau_xy
                        f3 -= tau_xz
                        f4 -= (uf * tau_xx + vf * tau_xy + wf * tau_xz - qx)
                        f5 += jx
                    if fi > 0:
                        kl = row + fi - 1
                        drho[kl] -= dtdx * f0
                        dru[kl] -= dtdx * f1
                        drv[kl] -= dtdx * f2
                        drw[kl] -= dtdx * f3
                        de[kl] -= dtdx * f4
                        dry[kl] -= dtdx * f5
                    if fi < nx:
                        kr = row + fi
                        drho[kr] += dtdx * f0
                        dru[kr] += dtdx * f1
                        drv[kr] += dtdx * f2
                        drw[kr] += dtdx * f3
                        de[kr] += dtdx * f4
                        dry[kr] += dtdx * f5

        # y-direction faces (normal v, tangents u, w)
        for k in range(nz):
            ek = k + 1
            for fj in range(ny + 1):
                for i in range(nx):
                    ei = i + 1
                    ql = qn_h[ek * sxy_e + fj * sx + ei]
                    qr = qs_h[ek * sxy_e + (fj + 1) * sx + ei]
                    f0, fn, ft1, ft2, f4, f5 = hllc_flux_3d(
                        ql[0], ql[2], ql[1], ql[3], ql[4], ql[5],
                        qr[0], qr[2], qr[1], qr[3], qr[4], qr[5],
                        gamma, q_heat,
                    )
                    f1 = ft1
                    f2 = fn
                    f3 = ft2
                    if self.viscous:
                        pd_n = self._prim_at(i, fj - 1, k)
                        pu_n = self._prim_at(i, fj, k)
                        td = pd_n[4] / (pd_n[0] * self.r_gas)
                        tu = pu_n[4] / (pu_n[0] * self.r_gas)
                        mu_f = sutherland_viscosity(0.5 * (td + tu), self.mu0, self.t_ref_suth, self.s_suth)
                        dudy = (pu_n[1] - pd_n[1]) * inv_dy
                        dvdy = (pu_n[2] - pd_n[2]) * inv_dy
                        dwdy = (pu_n[3] - pd_n[3]) * inv_dy
                        p_dr = self._prim_at(i + 1, fj - 1, k)
                        p_dl = self._prim_at(i - 1, fj - 1, k)
                        p_ur = self._prim_at(i + 1, fj, k)
                        p_ul = self._prim_at(i - 1, fj, k)
                        dudx = 0.5 * ((p_dr[1] - p_dl[1]) + (p_ur[1] - p_ul[1])) * inv_2dx
                        dvdx = 0.5 * ((p_dr[2] - p_dl[2]) + (p_ur[2] - p_ul[2])) * inv_2dx
                        p_df = self._prim_at(i, fj - 1, k + 1)
                        p_db = self._prim_at(i, fj - 1, k - 1)
                        p_uf = self._prim_at(i, fj, k + 1)
                        p_ub = self._prim_at(i, fj, k - 1)
                        dvdz = 0.5 * ((p_df[2] - p_db[2]) + (p_uf[2] - p_ub[2])) * inv_2dz
                        dwdz = 0.5 * ((p_df[3] - p_db[3]) + (p_uf[3] - p_ub[3])) * inv_2dz
                        div_u = dudx + dvdy + dwdz
                        tau_yy = mu_f * (2.0 * dvdy - (2.0 / 3.0) * div_u)
                        tau_xy = mu_f * (dudy + dvdx)
                        tau_yz = mu_f * (dwdy + dvdz)
                        kf = mu_f * cp / self.prandtl
                        uf = 0.5 * (pd_n[1] + pu_n[1])
                        vf = 0.5 * (pd_n[2] + pu_n[2])
                        wf = 0.5 * (pd_n[3] + pu_n[3])
                        qy = -kf * (tu - td) * inv_dy
                        jy = -(mu_f / self.schmidt) * (pu_n[5] - pd_n[5]) * inv_dy
                        f1 -= tau_xy
                        f2 -= tau_yy
                        f3 -= tau_yz
                        f4 -= (uf * tau_xy + vf * tau_yy + wf * tau_yz - qy)
                        f5 += jy
                    if fj > 0:
                        kd = k * sxy + (fj - 1) * nx + i
                        drho[kd] -= dtdy * f0
                        dru[kd] -= dtdy * f1
                        drv[kd] -= dtdy * f2
                        drw[kd] -= dtdy * f3
                        de[kd] -= dtdy * f4
                        dry[kd] -= dtdy * f5
                    if fj < ny:
                        ku = k * sxy + fj * nx + i
                        drho[ku] += dtdy * f0
                        dru[ku] += dtdy * f1
                        drv[ku] += dtdy * f2
                        drw[ku] += dtdy * f3
                        de[ku] += dtdy * f4
                        dry[ku] += dtdy * f5

        # z-direction faces (normal w, tangents u, v)
        for fk in range(nz + 1):
            for j in range(ny):
                ej = j + 1
                for i in range(nx):
                    ei = i + 1
                    ql = qf_h[fk * sxy_e + ej * sx + ei]
                    qr = qb_h[(fk + 1) * sxy_e + ej * sx + ei]
                    f0, fn, ft1, ft2, f4, f5 = hllc_flux_3d(
                        ql[0], ql[3], ql[1], ql[2], ql[4], ql[5],
                        qr[0], qr[3], qr[1], qr[2], qr[4], qr[5],
                        gamma, q_heat,
                    )
                    f1 = ft1
                    f2 = ft2
                    f3 = fn
                    if self.viscous:
                        pb_n = self._prim_at(i, j, fk - 1)
                        pf_n = self._prim_at(i, j, fk)
                        tb = pb_n[4] / (pb_n[0] * self.r_gas)
                        tf = pf_n[4] / (pf_n[0] * self.r_gas)
                        mu_f = sutherland_viscosity(0.5 * (tb + tf), self.mu0, self.t_ref_suth, self.s_suth)
                        dudz = (pf_n[1] - pb_n[1]) * inv_dz
                        dvdz = (pf_n[2] - pb_n[2]) * inv_dz
                        dwdz = (pf_n[3] - pb_n[3]) * inv_dz
                        p_br = self._prim_at(i + 1, j, fk - 1)
                        p_bl = self._prim_at(i - 1, j, fk - 1)
                        p_fr = self._prim_at(i + 1, j, fk)
                        p_fl = self._prim_at(i - 1, j, fk)
                        dudx = 0.5 * ((p_br[1] - p_bl[1]) + (p_fr[1] - p_fl[1])) * inv_2dx
                        dwdx = 0.5 * ((p_br[3] - p_bl[3]) + (p_fr[3] - p_fl[3])) * inv_2dx
                        p_bu = self._prim_at(i, j + 1, fk - 1)
                        p_bd = self._prim_at(i, j - 1, fk - 1)
                        p_fu = self._prim_at(i, j + 1, fk)
                        p_fd = self._prim_at(i, j - 1, fk)
                        dvdy = 0.5 * ((p_bu[2] - p_bd[2]) + (p_fu[2] - p_fd[2])) * inv_2dy
                        dwdy = 0.5 * ((p_bu[3] - p_bd[3]) + (p_fu[3] - p_fd[3])) * inv_2dy
                        div_u = dudx + dvdy + dwdz
                        tau_zz = mu_f * (2.0 * dwdz - (2.0 / 3.0) * div_u)
                        tau_xz = mu_f * (dudz + dwdx)
                        tau_yz = mu_f * (dvdz + dwdy)
                        kf = mu_f * cp / self.prandtl
                        uf = 0.5 * (pb_n[1] + pf_n[1])
                        vf = 0.5 * (pb_n[2] + pf_n[2])
                        wf = 0.5 * (pb_n[3] + pf_n[3])
                        qz = -kf * (tf - tb) * inv_dz
                        jz = -(mu_f / self.schmidt) * (pf_n[5] - pb_n[5]) * inv_dz
                        f1 -= tau_xz
                        f2 -= tau_yz
                        f3 -= tau_zz
                        f4 -= (uf * tau_xz + vf * tau_yz + wf * tau_zz - qz)
                        f5 += jz
                    if fk > 0:
                        kb = (fk - 1) * sxy + j * nx + i
                        drho[kb] -= dtdz * f0
                        dru[kb] -= dtdz * f1
                        drv[kb] -= dtdz * f2
                        drw[kb] -= dtdz * f3
                        de[kb] -= dtdz * f4
                        dry[kb] -= dtdz * f5
                    if fk < nz:
                        kf_i = fk * sxy + j * nx + i
                        drho[kf_i] += dtdz * f0
                        dru[kf_i] += dtdz * f1
                        drv[kf_i] += dtdz * f2
                        drw[kf_i] += dtdz * f3
                        de[kf_i] += dtdz * f4
                        dry[kf_i] += dtdz * f5

        for idx in range(n):
            r_n = max(_RHO_FLOOR, self.rho[idx] + drho[idx])
            ru_n = self.rho_u[idx] + dru[idx]
            rv_n = self.rho_v[idx] + drv[idx]
            rw_n = self.rho_w[idx] + drw[idx]
            e_n = self.energy[idx] + de[idx]
            ry_n = min(r_n, max(0.0, self.rho_y[idx] + dry[idx]))
            p_n = _pressure_from_conserved_3d(r_n, ru_n, rv_n, rw_n, e_n, ry_n, gamma, q_heat)
            if p_n < _P_FLOOR:
                inv_r = 1.0 / r_n
                e_n = (
                    _P_FLOOR / (gamma - 1.0)
                    + 0.5 * (ru_n * ru_n + rv_n * rv_n + rw_n * rw_n) * inv_r
                    + r_n * q_heat * (1.0 - ry_n * inv_r)
                )
            self.rho[idx] = r_n
            self.rho_u[idx] = ru_n
            self.rho_v[idx] = rv_n
            self.rho_w[idx] = rw_n
            self.energy[idx] = e_n
            self.rho_y[idx] = ry_n

    def step(self, dt: float, steps: int = 1) -> None:
        """Advance the 3D reacting flow by `steps` Strang-split time steps."""
        dt = float(dt)
        if not math.isfinite(dt) or dt <= 0.0:  # A10.38
            raise FieldWorldError("A10.38", f"time step dt must be finite and positive (got {dt!r})")
        for _ in range(int(steps)):
            self._react_substep(0.5 * dt)
            self._hydro_step(dt)
            self._react_substep(0.5 * dt)
            self.t += dt
            self.steps += 1

    def advance(self, t_end: float, *, cfl: float = 0.3) -> None:
        """Advance from self.t to t_end using adaptive 3D CFL steps."""
        t_end = float(t_end)
        while self.t < t_end - 1e-15:
            dt = min(self.cfl_dt(cfl), t_end - self.t)
            self.step(dt, steps=1)

    def to_vtu(self, path: str | Path) -> Path:
        """Export the 3D grid and compressible flow fields to ParaView XML .vtu."""
        from simulation.solvers._mesh_io import VTK_HEXAHEDRON, export_vtu_mesh

        nx, ny, nz = self.nx, self.ny, self.nz
        pnx = nx + 1
        pny = ny + 1
        vertices = [
            (self.x0 + i * self.dx, self.y0 + j * self.dy, self.z0 + k * self.dz)
            for k in range(nz + 1)
            for j in range(pny)
            for i in range(pnx)
        ]

        def _pid(i: int, j: int, k: int) -> int:
            return (k * pny + j) * pnx + i

        cells = [
            (
                _pid(i, j, k),
                _pid(i + 1, j, k),
                _pid(i + 1, j + 1, k),
                _pid(i, j + 1, k),
                _pid(i, j, k + 1),
                _pid(i + 1, j, k + 1),
                _pid(i + 1, j + 1, k + 1),
                _pid(i, j + 1, k + 1),
            )
            for k in range(nz)
            for j in range(ny)
            for i in range(nx)
        ]
        rho, u, v, w, p, y = self.primitives()
        n = nx * ny * nz
        cell_data = {
            "density": rho,
            "velocity": [(u[i], v[i], w[i]) for i in range(n)],
            "pressure": p,
            "temperature": [max(_T_FLOOR, p[i] / (rho[i] * self.r_gas)) for i in range(n)],
            "progress": y,
        }
        return export_vtu_mesh(vertices, cells, [VTK_HEXAHEDRON] * n, None, cell_data, path)


def sod_shock_3d(
    nx: int = 80,
    ny: int = 4,
    nz: int = 4,
    *,
    x0: float = 0.5,
    gamma: float = 1.4,
    left: tuple[float, float, float] = (1.0, 0.0, 1.0),
    right: tuple[float, float, float] = (0.125, 0.0, 0.1),
) -> CompressibleReacting3D:
    """Create a 3D planar Sod shock tube along the x-axis on [0, 1] x [0, 0.1] x [0, 0.1]."""
    sol = CompressibleReacting3D(
        nx, ny, nz,
        0.0, 1.0, 0.0, 0.1, 0.0, 0.1,
        gamma=gamma,
        boundary=("transmissive", "reflective", "reflective"),
    )
    coords = sol.cell_coords()
    rho = [left[0] if x < x0 else right[0] for x, _, _ in coords]
    u = [left[1] if x < x0 else right[1] for x, _, _ in coords]
    v = [0.0] * len(coords)
    w = [0.0] * len(coords)
    p = [left[2] if x < x0 else right[2] for x, _, _ in coords]
    sol.set_primitives(rho, u, v, w, p)
    return sol


def sod_l1_error_3d(solver: CompressibleReacting3D, *, x0: float = 0.5) -> float:
    """Compute volume-averaged L1 density error of a 3D planar Sod shock vs exact Riemann state."""
    rho, _, _, _, _, _ = solver.primitives()
    coords = solver.cell_coords()
    err = 0.0
    for idx, (x, _, _) in enumerate(coords):
        rho_ex, _, _ = exact_sod_solution(x, solver.t, x0=x0, gamma=solver.gamma)
        err += abs(rho[idx] - rho_ex)
    return err / len(coords)


def reacting_blast_3d(
    nx: int = 20,
    ny: int = 20,
    nz: int = 20,
    length: float = 2.0,
    *,
    gamma: float = 1.4,
    r_gas: float = 1.0,
    q_heat: float = 6.0,
    pre_exp: float = 40.0,
    act_energy: float = 8.0,
    t_ign: float = 1.1,
    r_core: float = 0.35,
    p_core: float = 8.0,
    rho_core: float = 2.0,
    p_amb: float = 1.0,
    rho_amb: float = 1.0,
    viscous: bool = False,
    boundary: str = "reflective",
) -> CompressibleReacting3D:
    """Create a symmetric 3D spherical exothermic reacting blast centered in [0, L]^3."""
    sol = CompressibleReacting3D(
        nx, ny, nz,
        0.0, length, 0.0, length, 0.0, length,
        gamma=gamma,
        r_gas=r_gas,
        q_heat=q_heat,
        pre_exp=pre_exp,
        act_energy=act_energy,
        t_ign=t_ign,
        viscous=viscous,
        boundary=boundary,
    )
    cx = 0.5 * length
    cy = 0.5 * length
    cz = 0.5 * length
    r2_core = r_core * r_core
    coords = sol.cell_coords()
    rho = []
    u = []
    v = []
    w = []
    p = []
    y = []
    for x, yc, z in coords:
        r2 = (x - cx) * (x - cx) + (yc - cy) * (yc - cy) + (z - cz) * (z - cz)
        if r2 <= r2_core:
            rho.append(rho_core)
            p.append(p_core)
            y.append(0.15)
        else:
            rho.append(rho_amb)
            p.append(p_amb)
            y.append(0.0)
        u.append(0.0)
        v.append(0.0)
        w.append(0.0)
    sol.set_primitives(rho, u, v, w, p, y)
    return sol
