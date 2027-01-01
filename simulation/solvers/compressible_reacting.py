"""Pure-Python 1D and 2D conservative finite-volume compressible reacting flow solvers.

Implements ideal-gas multi-species Euler and Navier-Stokes equations using an HLLC approximate
Riemann solver, MUSCL-Hancock TVD reconstruction with the Van Leer slope limiter, Sutherland
viscosity, and Arrhenius finite-rate exothermic chemistry (fuel + oxidizer -> product Y).
"""

from __future__ import annotations

import math

from simulation.solvers.field_grid import FieldWorldError

TIER = (10, "")

_RHO_FLOOR = 1e-12
_P_FLOOR = 1e-12
_T_FLOOR = 1e-9
_MAX_REACT_SUBSTEPS = 256


def sutherland_viscosity(
    temperature: float,
    mu0: float = 1.716e-5,
    t_ref: float = 273.15,
    s_const: float = 110.4,
) -> float:
    """Return dynamic viscosity from Sutherland's law for gas temperature in kelvin."""
    t_s = max(float(temperature), _T_FLOOR)
    ratio = t_s / t_ref
    return mu0 * (ratio * math.sqrt(ratio)) * ((t_ref + s_const) / (t_s + s_const))


def van_leer_slope(d_left: float, d_right: float) -> float:
    """Return the symmetric Van Leer TVD limited slope for adjacent differences."""
    prod = d_left * d_right
    if prod <= 0.0:
        return 0.0
    denom = d_left + d_right
    if denom == 0.0:
        return 0.0
    return (2.0 * prod) / denom


def _pressure_from_conserved_1d(
    rho: float, rho_u: float, energy: float, rho_y: float, gamma: float, q_heat: float
) -> float:
    """Compute static pressure from 1D conserved variables including chemical formation energy."""
    u = rho_u / rho
    y = rho_y / rho
    e_int = energy - 0.5 * rho * u * u - rho * q_heat * (1.0 - y)
    return (gamma - 1.0) * e_int


def _pressure_from_conserved_2d(
    rho: float, rho_u: float, rho_v: float, energy: float, rho_y: float, gamma: float, q_heat: float
) -> float:
    """Compute static pressure from 2D conserved variables including chemical formation energy."""
    inv_rho = 1.0 / rho
    u = rho_u * inv_rho
    v = rho_v * inv_rho
    y = rho_y * inv_rho
    e_int = energy - 0.5 * rho * (u * u + v * v) - rho * q_heat * (1.0 - y)
    return (gamma - 1.0) * e_int


def _conserved_from_prim_1d(
    rho: float, u: float, p: float, y: float, gamma: float, q_heat: float
) -> tuple[float, float, float, float]:
    """Convert 1D primitive state (rho, u, p, Y) into conserved state (rho, rho*u, E, rho*Y)."""
    e_tot = p / (gamma - 1.0) + 0.5 * rho * u * u + rho * q_heat * (1.0 - y)
    return (rho, rho * u, e_tot, rho * y)


def _conserved_from_prim_2d(
    rho: float, u: float, v: float, p: float, y: float, gamma: float, q_heat: float
) -> tuple[float, float, float, float, float]:
    """Convert 2D primitive state (rho, u, v, p, Y) into conserved state."""
    e_tot = p / (gamma - 1.0) + 0.5 * rho * (u * u + v * v) + rho * q_heat * (1.0 - y)
    return (rho, rho * u, rho * v, e_tot, rho * y)


def hllc_flux_1d(
    rho_l: float,
    u_l: float,
    p_l: float,
    y_l: float,
    rho_r: float,
    u_r: float,
    p_r: float,
    y_r: float,
    gamma: float,
    q_heat: float,
) -> tuple[float, float, float, float]:
    """Compute 1D HLLC approximate Riemann flux across a face separating left and right states."""
    rho_ls = max(rho_l, _RHO_FLOOR)
    rho_rs = max(rho_r, _RHO_FLOOR)
    p_ls = max(p_l, _P_FLOOR)
    p_rs = max(p_r, _P_FLOOR)
    gm1 = gamma - 1.0
    gp1_2g = (gamma + 1.0) / (2.0 * gamma)

    a_l = math.sqrt(gamma * p_ls / rho_ls)
    a_r = math.sqrt(gamma * p_rs / rho_rs)

    e_l = p_ls / gm1 + 0.5 * rho_ls * u_l * u_l + rho_ls * q_heat * (1.0 - y_l)
    e_r = p_rs / gm1 + 0.5 * rho_rs * u_r * u_r + rho_rs * q_heat * (1.0 - y_r)

    p_pvrs = 0.5 * (p_ls + p_rs) - 0.5 * (u_r - u_l) * 0.5 * (rho_ls + rho_rs) * 0.5 * (a_l + a_r)
    p_star = max(0.0, p_pvrs)
    q_l = 1.0 if p_star <= p_ls else math.sqrt(1.0 + gp1_2g * (p_star / p_ls - 1.0))
    q_r = 1.0 if p_star <= p_rs else math.sqrt(1.0 + gp1_2g * (p_star / p_rs - 1.0))

    s_l = u_l - a_l * q_l
    s_r = u_r + a_r * q_r

    if s_l >= 0.0:
        return (rho_ls * u_l, rho_ls * u_l * u_l + p_ls, (e_l + p_ls) * u_l, rho_ls * y_l * u_l)
    if s_r <= 0.0:
        return (rho_rs * u_r, rho_rs * u_r * u_r + p_rs, (e_r + p_rs) * u_r, rho_rs * y_r * u_r)

    m_l = rho_ls * (s_l - u_l)
    m_r = rho_rs * (s_r - u_r)
    denom = m_l - m_r
    s_star = (p_rs - p_ls + u_l * m_l - u_r * m_r) / denom if abs(denom) > 1e-30 else 0.5 * (u_l + u_r)

    if s_star >= 0.0:
        f0 = rho_ls * u_l
        f1 = rho_ls * u_l * u_l + p_ls
        f2 = (e_l + p_ls) * u_l
        f3 = rho_ls * y_l * u_l
        fac = m_l / (s_l - s_star) if abs(s_l - s_star) > 1e-30 else rho_ls
        us0 = fac
        us1 = fac * s_star
        us2 = fac * (e_l / rho_ls + (s_star - u_l) * (s_star + p_ls / m_l))
        us3 = fac * y_l
        return (
            f0 + s_l * (us0 - rho_ls),
            f1 + s_l * (us1 - rho_ls * u_l),
            f2 + s_l * (us2 - e_l),
            f3 + s_l * (us3 - rho_ls * y_l),
        )

    f0 = rho_rs * u_r
    f1 = rho_rs * u_r * u_r + p_rs
    f2 = (e_r + p_rs) * u_r
    f3 = rho_rs * y_r * u_r
    fac = m_r / (s_r - s_star) if abs(s_r - s_star) > 1e-30 else rho_rs
    us0 = fac
    us1 = fac * s_star
    us2 = fac * (e_r / rho_rs + (s_star - u_r) * (s_star + p_rs / m_r))
    us3 = fac * y_r
    return (
        f0 + s_r * (us0 - rho_rs),
        f1 + s_r * (us1 - rho_rs * u_r),
        f2 + s_r * (us2 - e_r),
        f3 + s_r * (us3 - rho_rs * y_r),
    )


def hllc_flux_2d(
    rho_l: float,
    un_l: float,
    ut_l: float,
    p_l: float,
    y_l: float,
    rho_r: float,
    un_r: float,
    ut_r: float,
    p_r: float,
    y_r: float,
    gamma: float,
    q_heat: float,
) -> tuple[float, float, float, float, float]:
    """Compute 2D HLLC flux in local (normal, tangent) components across a face."""
    rho_ls = max(rho_l, _RHO_FLOOR)
    rho_rs = max(rho_r, _RHO_FLOOR)
    p_ls = max(p_l, _P_FLOOR)
    p_rs = max(p_r, _P_FLOOR)
    gm1 = gamma - 1.0
    gp1_2g = (gamma + 1.0) / (2.0 * gamma)

    a_l = math.sqrt(gamma * p_ls / rho_ls)
    a_r = math.sqrt(gamma * p_rs / rho_rs)

    ke_l = 0.5 * (un_l * un_l + ut_l * ut_l)
    ke_r = 0.5 * (un_r * un_r + ut_r * ut_r)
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
            rho_ls * un_l * ut_l,
            (e_l + p_ls) * un_l,
            rho_ls * y_l * un_l,
        )
    if s_r <= 0.0:
        return (
            rho_rs * un_r,
            rho_rs * un_r * un_r + p_rs,
            rho_rs * un_r * ut_r,
            (e_r + p_rs) * un_r,
            rho_rs * y_r * un_r,
        )

    m_l = rho_ls * (s_l - un_l)
    m_r = rho_rs * (s_r - un_r)
    denom = m_l - m_r
    s_star = (p_rs - p_ls + un_l * m_l - un_r * m_r) / denom if abs(denom) > 1e-30 else 0.5 * (un_l + un_r)

    if s_star >= 0.0:
        f0 = rho_ls * un_l
        f1 = rho_ls * un_l * un_l + p_ls
        f2 = rho_ls * un_l * ut_l
        f3 = (e_l + p_ls) * un_l
        f4 = rho_ls * y_l * un_l
        fac = m_l / (s_l - s_star) if abs(s_l - s_star) > 1e-30 else rho_ls
        us0 = fac
        us1 = fac * s_star
        us2 = fac * ut_l
        us3 = fac * (e_l / rho_ls + (s_star - un_l) * (s_star + p_ls / m_l))
        us4 = fac * y_l
        return (
            f0 + s_l * (us0 - rho_ls),
            f1 + s_l * (us1 - rho_ls * un_l),
            f2 + s_l * (us2 - rho_ls * ut_l),
            f3 + s_l * (us3 - e_l),
            f4 + s_l * (us4 - rho_ls * y_l),
        )

    f0 = rho_rs * un_r
    f1 = rho_rs * un_r * un_r + p_rs
    f2 = rho_rs * un_r * ut_r
    f3 = (e_r + p_rs) * un_r
    f4 = rho_rs * y_r * un_r
    fac = m_r / (s_r - s_star) if abs(s_r - s_star) > 1e-30 else rho_rs
    us0 = fac
    us1 = fac * s_star
    us2 = fac * ut_r
    us3 = fac * (e_r / rho_rs + (s_star - un_r) * (s_star + p_rs / m_r))
    us4 = fac * y_r
    return (
        f0 + s_r * (us0 - rho_rs),
        f1 + s_r * (us1 - rho_rs * un_r),
        f2 + s_r * (us2 - rho_rs * ut_r),
        f3 + s_r * (us3 - e_r),
        f4 + s_r * (us4 - rho_rs * y_r),
    )


def arrhenius_react_cell(
    rho: float,
    e_kin: float,
    e_total: float,
    y_prod: float,
    dt: float,
    gamma: float,
    r_gas: float,
    q_heat: float,
    pre_exp: float,
    act_energy: float,
    t_ign: float,
) -> float:
    """Integrate dY/dt = A (1 - Y) exp(-Ea / (R T)) at constant (rho, u, E) using adaptive RK4."""
    if pre_exp <= 0.0 or dt <= 0.0 or y_prod >= 1.0:
        return min(1.0, max(0.0, y_prod))
    y = min(1.0, max(0.0, y_prod))
    cv = r_gas / (gamma - 1.0)
    rho_cv = rho * cv
    e_sens_base = e_total - e_kin

    def _temp(yv: float) -> float:
        return max(_T_FLOOR, (e_sens_base - rho * q_heat * (1.0 - yv)) / rho_cv)

    def _k_rate(temp: float) -> float:
        if temp < t_ign:
            return 0.0
        arg = -act_energy / (r_gas * temp)
        if arg < -700.0:
            return 0.0
        return pre_exp * math.exp(arg)

    def _rate(yv: float) -> float:
        if yv >= 1.0:
            return 0.0
        return (1.0 - yv) * _k_rate(_temp(yv))

    t_loc = 0.0
    d_t_dy = q_heat / cv
    for _ in range(_MAX_REACT_SUBSTEPS):
        rem = dt - t_loc
        if rem <= 1e-15 * dt or y >= 1.0:
            break
        temp = _temp(y)
        kr = _k_rate(temp)
        if kr <= 0.0:
            break
        h = rem
        h_k = 0.15 / kr
        if h_k < h:
            h = h_k
        dt_rate = kr * (1.0 - y) * d_t_dy
        if dt_rate > 0.0:
            h_t = 0.15 * temp / dt_rate
            if h_t < h:
                h = h_t
        if h < rem / _MAX_REACT_SUBSTEPS:
            # Implicit backward-Euler Newton fallback for stiff Arrhenius ignition/burn.
            y_n = y
            y_new = min(1.0, max(y_n, 1.0 - (1.0 - y_n) * math.exp(-kr * rem)))
            for _ in range(16):
                r_loc = _rate(y_new)
                f_val = y_new - y_n - rem * r_loc
                if abs(f_val) <= 1e-12:
                    break
                eps = 1e-7 * max(1e-3, 1.0 - y_new)
                y_p = min(1.0, y_new + eps)
                dr_dy = (_rate(y_p) - r_loc) / (y_p - y_new) if y_p > y_new else -kr
                jac = 1.0 - rem * dr_dy
                if abs(jac) < 1e-15:
                    break
                step = f_val / jac
                y_next = min(1.0, max(y_n, y_new - step))
                if abs(y_next - y_new) <= 1e-12:
                    y_new = y_next
                    break
                y_new = y_next
            y = y_new
            t_loc = dt
            break
        k1 = _rate(y)
        k2 = _rate(min(1.0, max(0.0, y + 0.5 * h * k1)))
        k3 = _rate(min(1.0, max(0.0, y + 0.5 * h * k2)))
        k4 = _rate(min(1.0, max(0.0, y + h * k3)))
        y = min(1.0, max(0.0, y + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)))
        t_loc += h
    return y


def _sod_pressure_func(p: float, rho_k: float, p_k: float, a_k: float, gamma: float) -> tuple[float, float]:
    """Evaluate exact Riemann pressure function f_K(p) and derivative df_K/dp."""
    gm1 = gamma - 1.0
    gp1 = gamma + 1.0
    if p <= p_k:
        pr = p / p_k
        exp_f = gm1 / (2.0 * gamma)
        f = (2.0 * a_k / gm1) * (pr ** exp_f - 1.0)
        df = (1.0 / (rho_k * a_k)) * (pr ** (-(gp1 / (2.0 * gamma))))
        return (f, df)
    a_con = 2.0 / (gp1 * rho_k)
    b_con = gm1 / gp1 * p_k
    sq = math.sqrt(a_con / (p + b_con))
    f = (p - p_k) * sq
    df = sq * (1.0 - 0.5 * (p - p_k) / (p + b_con))
    return (f, df)


def exact_sod_solution(
    x: float,
    t: float,
    *,
    x0: float = 0.5,
    gamma: float = 1.4,
    left: tuple[float, float, float] = (1.0, 0.0, 1.0),
    right: tuple[float, float, float] = (0.125, 0.0, 0.1),
) -> tuple[float, float, float]:
    """Return exact ideal-gas 1D Riemann solution (rho, u, p) at position x and time t."""
    rho_l, u_l, p_l = left
    rho_r, u_r, p_r = right
    if t <= 0.0:
        return left if x < x0 else right
    gm1 = gamma - 1.0
    gp1 = gamma + 1.0
    a_l = math.sqrt(gamma * p_l / rho_l)
    a_r = math.sqrt(gamma * p_r / rho_r)

    p_star = 0.5 * (p_l + p_r)
    for _ in range(40):
        fl, dfl = _sod_pressure_func(p_star, rho_l, p_l, a_l, gamma)
        fr, dfr = _sod_pressure_func(p_star, rho_r, p_r, a_r, gamma)
        dp = (fl + fr + (u_r - u_l)) / (dfl + dfr)
        p_next = max(1e-12, p_star - dp)
        if abs(p_next - p_star) <= 1e-13 * max(1.0, p_star):
            p_star = p_next
            break
        p_star = p_next

    fl, _ = _sod_pressure_func(p_star, rho_l, p_l, a_l, gamma)
    fr, _ = _sod_pressure_func(p_star, rho_r, p_r, a_r, gamma)
    u_star = 0.5 * (u_l + u_r + fr - fl)

    s = (x - x0) / t
    if s <= u_star:
        if p_star > p_l:
            s_l = u_l - a_l * math.sqrt((gp1 / (2.0 * gamma)) * (p_star / p_l) + gm1 / (2.0 * gamma))
            if s <= s_l:
                return (rho_l, u_l, p_l)
            pr = p_star / p_l
            rho_sl = rho_l * ((pr + gm1 / gp1) / (gm1 / gp1 * pr + 1.0))
            return (rho_sl, u_star, p_star)
        s_hl = u_l - a_l
        if s <= s_hl:
            return (rho_l, u_l, p_l)
        a_sl = a_l * ((p_star / p_l) ** (gm1 / (2.0 * gamma)))
        s_tl = u_star - a_sl
        if s >= s_tl:
            rho_sl = rho_l * ((p_star / p_l) ** (1.0 / gamma))
            return (rho_sl, u_star, p_star)
        u_fan = (2.0 / gp1) * (a_l + 0.5 * gm1 * u_l + s)
        c_fan = (2.0 / gp1) * (a_l + 0.5 * gm1 * (u_l - s))
        rho_fan = rho_l * (c_fan / a_l) ** (2.0 / gm1)
        p_fan = p_l * (c_fan / a_l) ** (2.0 * gamma / gm1)
        return (rho_fan, u_fan, p_fan)

    if p_star > p_r:
        s_r = u_r + a_r * math.sqrt((gp1 / (2.0 * gamma)) * (p_star / p_r) + gm1 / (2.0 * gamma))
        if s >= s_r:
            return (rho_r, u_r, p_r)
        pr = p_star / p_r
        rho_sr = rho_r * ((pr + gm1 / gp1) / (gm1 / gp1 * pr + 1.0))
        return (rho_sr, u_star, p_star)
    s_hr = u_r + a_r
    if s >= s_hr:
        return (rho_r, u_r, p_r)
    a_sr = a_r * ((p_star / p_r) ** (gm1 / (2.0 * gamma)))
    s_tr = u_star + a_sr
    if s <= s_tr:
        rho_sr = rho_r * ((p_star / p_r) ** (1.0 / gamma))
        return (rho_sr, u_star, p_star)
    u_fan = (2.0 / gp1) * (-a_r + 0.5 * gm1 * u_r + s)
    c_fan = (2.0 / gp1) * (a_r - 0.5 * gm1 * (u_r - s))
    rho_fan = rho_r * (c_fan / a_r) ** (2.0 / gm1)
    p_fan = p_r * (c_fan / a_r) ** (2.0 * gamma / gm1)
    return (rho_fan, u_fan, p_fan)


def chapman_jouguet_speed(p0: float, rho0: float, q_heat: float, gamma: float = 1.4) -> dict[str, float]:
    """Return theoretical 1D ZND Chapman-Jouguet detonation speed and post-shock states."""
    c0 = math.sqrt(gamma * p0 / rho0)
    q_tilde = (gamma * gamma - 1.0) * q_heat / (2.0 * c0 * c0)
    m_cj = math.sqrt(q_tilde) + math.sqrt(1.0 + q_tilde)
    d_cj = m_cj * c0
    gp1 = gamma + 1.0
    gm1 = gamma - 1.0
    m2 = m_cj * m_cj
    p_cj = p0 * (1.0 + gamma * m2) / gp1
    rho_cj = rho0 * gp1 * m2 / (1.0 + gamma * m2)
    u_cj = d_cj * (1.0 - rho0 / rho_cj)
    p_vn = p0 * (2.0 * gamma * m2 - gm1) / gp1
    rho_vn = rho0 * gp1 * m2 / (gm1 * m2 + 2.0)
    u_vn = d_cj * (1.0 - rho0 / rho_vn)
    return {
        "c0": c0,
        "q_tilde": q_tilde,
        "M_CJ": m_cj,
        "D_CJ": d_cj,
        "p_CJ": p_cj,
        "rho_CJ": rho_cj,
        "u_CJ": u_cj,
        "p_vN": p_vn,
        "rho_vN": rho_vn,
        "u_vN": u_vn,
    }


def _ghost_index_1d(idx: int, n: int, boundary: str) -> tuple[int, float]:
    """Return (clamped_index, normal_velocity_sign) for a 1D ghost cell index."""
    if 0 <= idx < n:
        return (idx, 1.0)
    if boundary == "periodic":
        return (idx % n, 1.0)
    if boundary == "reflective":
        if idx < 0:
            return (-1 - idx, -1.0)
        return (2 * n - 1 - idx, -1.0)
    # transmissive zero-gradient outflow
    return (0 if idx < 0 else n - 1, 1.0)


class CompressibleReacting1D:
    """1D conservative finite-volume compressible reacting Euler / Navier-Stokes solver."""

    def __init__(
        self,
        nx: int,
        x_min: float = 0.0,
        x_max: float = 1.0,
        *,
        gamma: float = 1.4,
        r_gas: float = 1.0,
        q_heat: float = 0.0,
        pre_exp: float = 0.0,
        act_energy: float = 0.0,
        t_ign: float = 0.0,
        stoich_ratio: float = 1.0,
        fuel_y0: float = 0.5,
        oxidizer_y0: float = 0.5,
        boundary: str = "transmissive",
        viscous: bool = False,
        mu0: float = 1.716e-5,
        t_ref_suth: float = 273.15,
        s_suth: float = 110.4,
        prandtl: float = 0.72,
        schmidt: float = 0.72,
    ):
        if nx < 4:
            raise FieldWorldError("A10.30", f"1D compressible grid requires at least 4 cells (got {nx})")
        if x_max <= x_min or gamma <= 1.0 or r_gas <= 0.0:
            raise FieldWorldError("A10.30", "domain extent, gamma > 1, and R_gas > 0 must be valid")
        if boundary not in ("transmissive", "reflective", "periodic"):
            raise FieldWorldError("A10.30", f"unknown boundary mode {boundary!r}")

        self.nx = int(nx)
        self.x_min = float(x_min)
        self.x_max = float(x_max)
        self.dx = (self.x_max - self.x_min) / self.nx
        self.gamma = float(gamma)
        self.r_gas = float(r_gas)
        self.q_heat = float(q_heat)
        self.pre_exp = max(0.0, float(pre_exp))
        self.act_energy = max(0.0, float(act_energy))
        self.t_ign = max(0.0, float(t_ign))
        self.stoich_ratio = float(stoich_ratio)
        self.fuel_y0 = float(fuel_y0)
        self.oxidizer_y0 = float(oxidizer_y0)
        self.boundary = boundary
        self.viscous = bool(viscous)
        self.mu0 = float(mu0)
        self.t_ref_suth = float(t_ref_suth)
        self.s_suth = float(s_suth)
        self.prandtl = max(1e-6, float(prandtl))
        self.schmidt = max(1e-6, float(schmidt))
        self.t = 0.0
        self.steps = 0

        self.rho = [1.0] * self.nx
        self.rho_u = [0.0] * self.nx
        self.energy = [1.0 / (self.gamma - 1.0) + self.q_heat] * self.nx
        self.rho_y = [0.0] * self.nx

    def cell_centers(self) -> list[float]:
        """Return cell-center x coordinates."""
        return [self.x_min + (i + 0.5) * self.dx for i in range(self.nx)]

    def set_primitives(self, rho: list[float], u: list[float], p: list[float], y: list[float] | None = None) -> None:
        """Initialize conserved state arrays from cell-centered primitive lists."""
        n = self.nx
        if len(rho) != n or len(u) != n or len(p) != n:
            raise ValueError("primitive array lengths must match nx")
        y_arr = y if y is not None else [0.0] * n
        if len(y_arr) != n:
            raise ValueError("progress variable array length must match nx")
        for i in range(n):
            rc, ruc, ec, ryc = _conserved_from_prim_1d(
                max(_RHO_FLOOR, float(rho[i])),
                float(u[i]),
                max(_P_FLOOR, float(p[i])),
                min(1.0, max(0.0, float(y_arr[i]))),
                self.gamma,
                self.q_heat,
            )
            self.rho[i] = rc
            self.rho_u[i] = ruc
            self.energy[i] = ec
            self.rho_y[i] = ryc

    def _prim_at(self, idx: int) -> tuple[float, float, float, float]:
        ci, sign_u = _ghost_index_1d(idx, self.nx, self.boundary)
        r = max(self.rho[ci], _RHO_FLOOR)
        u = sign_u * (self.rho_u[ci] / r)
        y = min(1.0, max(0.0, self.rho_y[ci] / r))
        p = max(_P_FLOOR, _pressure_from_conserved_1d(r, self.rho_u[ci], self.energy[ci], self.rho_y[ci], self.gamma, self.q_heat))
        return (r, u, p, y)

    def primitives(self) -> tuple[list[float], list[float], list[float], list[float]]:
        """Return (rho, u, p, Y) cell-centered primitive arrays."""
        n = self.nx
        r_out = [0.0] * n
        u_out = [0.0] * n
        p_out = [0.0] * n
        y_out = [0.0] * n
        for i in range(n):
            r = self.rho[i]
            u = self.rho_u[i] / r
            y = self.rho_y[i] / r
            p = _pressure_from_conserved_1d(r, self.rho_u[i], self.energy[i], self.rho_y[i], self.gamma, self.q_heat)
            r_out[i] = r
            u_out[i] = u
            p_out[i] = p
            y_out[i] = y
        return (r_out, u_out, p_out, y_out)

    def pressure(self) -> list[float]:
        """Return static pressure in each cell."""
        return self.primitives()[2]

    def velocity(self) -> list[float]:
        """Return velocity u in each cell."""
        return self.primitives()[1]

    def progress(self) -> list[float]:
        """Return product progress variable Y in each cell."""
        return self.primitives()[3]

    def temperature(self) -> list[float]:
        """Return gas temperature T = p / (rho * R_gas) in each cell."""
        r_arr, _, p_arr, _ = self.primitives()
        return [p_arr[i] / (r_arr[i] * self.r_gas) for i in range(self.nx)]

    def fuel_fraction(self) -> list[float]:
        """Return unburned fuel mass fraction from product progress variable Y."""
        y_arr = self.progress()
        return [max(0.0, self.fuel_y0 * (1.0 - yv)) for yv in y_arr]

    def oxidizer_fraction(self) -> list[float]:
        """Return remaining oxidizer mass fraction from stoichiometric depletion."""
        y_arr = self.progress()
        return [max(0.0, self.oxidizer_y0 - self.stoich_ratio * self.fuel_y0 * yv) for yv in y_arr]

    def sound_speed(self) -> list[float]:
        """Return local acoustic speed sqrt(gamma * p / rho)."""
        r_arr, _, p_arr, _ = self.primitives()
        return [math.sqrt(self.gamma * max(p_arr[i], _P_FLOOR) / max(r_arr[i], _RHO_FLOOR)) for i in range(self.nx)]

    def mach(self) -> list[float]:
        """Return local Mach number |u| / a."""
        _, u_arr, _, _ = self.primitives()
        a_arr = self.sound_speed()
        return [abs(u_arr[i]) / a_arr[i] for i in range(self.nx)]

    def total_mass(self) -> float:
        """Return integrated domain mass sum(rho) * dx."""
        return math.fsum(self.rho) * self.dx

    def total_momentum(self) -> float:
        """Return integrated x-momentum sum(rho * u) * dx."""
        return math.fsum(self.rho_u) * self.dx

    def total_energy(self) -> float:
        """Return integrated total energy (including chemical energy) sum(E) * dx."""
        return math.fsum(self.energy) * self.dx

    def max_wave_speed(self) -> float:
        """Return maximum characteristic speed max(|u| + a) over all cells."""
        peak = 0.0
        for i in range(self.nx):
            r = max(self.rho[i], _RHO_FLOOR)
            u = abs(self.rho_u[i] / r)
            p = max(_P_FLOOR, _pressure_from_conserved_1d(r, self.rho_u[i], self.energy[i], self.rho_y[i], self.gamma, self.q_heat))
            a = math.sqrt(self.gamma * p / r)
            s = u + a
            if s > peak:
                peak = s
        return peak

    def cfl_dt(self, cfl: float = 0.4) -> float:
        """Return CFL-limited stable time step."""
        s_max = max(self.max_wave_speed(), 1e-12)
        dt = float(cfl) * self.dx / s_max
        if self.viscous:
            t_arr = self.temperature()
            max_nu = max(sutherland_viscosity(t_arr[i], self.mu0, self.t_ref_suth, self.s_suth) / max(self.rho[i], _RHO_FLOOR) for i in range(self.nx))
            if max_nu > 0.0:
                dt_v = 0.25 * self.dx * self.dx / (max_nu * max(1.0, self.gamma / self.prandtl, 1.0 / self.schmidt))
                if dt_v < dt:
                    dt = dt_v
        return dt

    def _react_substep(self, dt_r: float) -> None:
        """Advance Arrhenius chemistry across all cells at constant (rho, u, E)."""
        if self.pre_exp <= 0.0 or dt_r <= 0.0:
            return
        for i in range(self.nx):
            r = self.rho[i]
            ru = self.rho_u[i]
            e_kin = 0.5 * ru * ru / r
            y0 = self.rho_y[i] / r
            y1 = arrhenius_react_cell(
                r, e_kin, self.energy[i], y0, dt_r,
                self.gamma, self.r_gas, self.q_heat, self.pre_exp, self.act_energy, self.t_ign,
            )
            self.rho_y[i] = r * y1

    def _hydro_step(self, dt: float) -> None:
        """Advance one 1D MUSCL-Hancock TVD step with HLLC fluxes and optional Sutherland viscosity."""
        n = self.nx
        gamma = self.gamma
        q_heat = self.q_heat
        dtdx = dt / self.dx
        half_dtdx = 0.5 * dtdx

        # Reconstruct and predict half-step edge states for cells -1 .. n.
        n_ext = n + 2
        ul_pred = [(0.0, 0.0, 0.0, 0.0)] * n_ext
        ur_pred = [(0.0, 0.0, 0.0, 0.0)] * n_ext
        for idx in range(n_ext):
            gi = idx - 1
            qm = self._prim_at(gi - 1)
            qc = self._prim_at(gi)
            qp = self._prim_at(gi + 1)
            dr = van_leer_slope(qc[0] - qm[0], qp[0] - qc[0])
            du = van_leer_slope(qc[1] - qm[1], qp[1] - qc[1])
            dp = van_leer_slope(qc[2] - qm[2], qp[2] - qc[2])
            dy = van_leer_slope(qc[3] - qm[3], qp[3] - qc[3])

            rl, rr = qc[0] - 0.5 * dr, qc[0] + 0.5 * dr
            ul, ur = qc[1] - 0.5 * du, qc[1] + 0.5 * du
            pl, pr = qc[2] - 0.5 * dp, qc[2] + 0.5 * dp
            yl, yr = qc[3] - 0.5 * dy, qc[3] + 0.5 * dy
            if rl <= _RHO_FLOOR or rr <= _RHO_FLOOR or pl <= _P_FLOOR or pr <= _P_FLOOR:
                rl = rr = qc[0]
                ul = ur = qc[1]
                pl = pr = qc[2]
                yl = yr = qc[3]
            else:
                yl = min(1.0, max(0.0, yl))
                yr = min(1.0, max(0.0, yr))

            u_l = _conserved_from_prim_1d(rl, ul, pl, yl, gamma, q_heat)
            u_r = _conserved_from_prim_1d(rr, ur, pr, yr, gamma, q_heat)
            fl = (rl * ul, rl * ul * ul + pl, (u_l[2] + pl) * ul, rl * yl * ul)
            fr = (rr * ur, rr * ur * ur + pr, (u_r[2] + pr) * ur, rr * yr * ur)
            ul_h = (
                u_l[0] - half_dtdx * (fr[0] - fl[0]),
                u_l[1] - half_dtdx * (fr[1] - fl[1]),
                u_l[2] - half_dtdx * (fr[2] - fl[2]),
                u_l[3] - half_dtdx * (fr[3] - fl[3]),
            )
            ur_h = (
                u_r[0] - half_dtdx * (fr[0] - fl[0]),
                u_r[1] - half_dtdx * (fr[1] - fl[1]),
                u_r[2] - half_dtdx * (fr[2] - fl[2]),
                u_r[3] - half_dtdx * (fr[3] - fl[3]),
            )
            pl_h = _pressure_from_conserved_1d(max(ul_h[0], _RHO_FLOOR), ul_h[1], ul_h[2], ul_h[3], gamma, q_heat)
            pr_h = _pressure_from_conserved_1d(max(ur_h[0], _RHO_FLOOR), ur_h[1], ur_h[2], ur_h[3], gamma, q_heat)
            if ul_h[0] > _RHO_FLOOR and ur_h[0] > _RHO_FLOOR and pl_h > _P_FLOOR and pr_h > _P_FLOOR:
                ul_pred[idx] = (ul_h[0], ul_h[1] / ul_h[0], pl_h, min(1.0, max(0.0, ul_h[3] / ul_h[0])))
                ur_pred[idx] = (ur_h[0], ur_h[1] / ur_h[0], pr_h, min(1.0, max(0.0, ur_h[3] / ur_h[0])))
            else:
                ul_pred[idx] = (rl, ul, pl, yl)
                ur_pred[idx] = (rr, ur, pr, yr)

        # Compute HLLC fluxes at n + 1 interfaces.
        fluxes = [(0.0, 0.0, 0.0, 0.0)] * (n + 1)
        for f_idx in range(n + 1):
            ql = ur_pred[f_idx]
            qr = ul_pred[f_idx + 1]
            fluxes[f_idx] = hllc_flux_1d(ql[0], ql[1], ql[2], ql[3], qr[0], qr[1], qr[2], qr[3], gamma, q_heat)

        if self.viscous:
            cp = gamma * self.r_gas / (gamma - 1.0)
            inv_dx = 1.0 / self.dx
            for f_idx in range(n + 1):
                ql = self._prim_at(f_idx - 1)
                qr = self._prim_at(f_idx)
                tl = ql[2] / (ql[0] * self.r_gas)
                tr = qr[2] / (qr[0] * self.r_gas)
                tf = 0.5 * (tl + tr)
                mu_f = sutherland_viscosity(tf, self.mu0, self.t_ref_suth, self.s_suth)
                k_f = mu_f * cp / self.prandtl
                rho_f = 0.5 * (ql[0] + qr[0])
                u_f = 0.5 * (ql[1] + qr[1])
                tau_xx = (4.0 / 3.0) * mu_f * (qr[1] - ql[1]) * inv_dx
                q_cond = -k_f * (tr - tl) * inv_dx
                j_y = -(mu_f / self.schmidt) * (qr[3] - ql[3]) * inv_dx
                fl = fluxes[f_idx]
                fluxes[f_idx] = (fl[0], fl[1] - tau_xx, fl[2] - (u_f * tau_xx - q_cond), fl[3] + j_y)

        for i in range(n):
            fl = fluxes[i]
            fr = fluxes[i + 1]
            r_n = max(_RHO_FLOOR, self.rho[i] - dtdx * (fr[0] - fl[0]))
            ru_n = self.rho_u[i] - dtdx * (fr[1] - fl[1])
            e_n = self.energy[i] - dtdx * (fr[2] - fl[2])
            ry_n = min(r_n, max(0.0, self.rho_y[i] - dtdx * (fr[3] - fl[3])))
            p_n = _pressure_from_conserved_1d(r_n, ru_n, e_n, ry_n, gamma, q_heat)
            if p_n < _P_FLOOR:
                e_n = _P_FLOOR / (gamma - 1.0) + 0.5 * ru_n * ru_n / r_n + r_n * q_heat * (1.0 - ry_n / r_n)
            self.rho[i] = r_n
            self.rho_u[i] = ru_n
            self.energy[i] = e_n
            self.rho_y[i] = ry_n

    def step(self, dt: float, steps: int = 1) -> None:
        """Advance the 1D reacting flow by `steps` Strang-split time steps of length `dt`."""
        dt = float(dt)
        if not math.isfinite(dt) or dt <= 0.0:  # A10.38
            raise FieldWorldError("A10.38", f"time step dt must be finite and positive (got {dt!r})")
        for _ in range(int(steps)):
            self._react_substep(0.5 * dt)
            self._hydro_step(dt)
            self._react_substep(0.5 * dt)
            self.t += dt
            self.steps += 1

    def advance(self, t_end: float, *, cfl: float = 0.4) -> None:
        """Advance the 1D simulation from self.t to t_end using adaptive CFL steps."""
        t_end = float(t_end)
        while self.t < t_end - 1e-15:
            dt = min(self.cfl_dt(cfl), t_end - self.t)
            self.step(dt, steps=1)


class CompressibleReacting2D:
    """2D unsplit MUSCL-Hancock HLLC finite-volume compressible reacting Euler / Navier-Stokes solver."""

    def __init__(
        self,
        nx: int,
        ny: int,
        x_min: float = 0.0,
        x_max: float = 1.0,
        y_min: float = 0.0,
        y_max: float = 1.0,
        *,
        gamma: float = 1.4,
        r_gas: float = 1.0,
        q_heat: float = 0.0,
        pre_exp: float = 0.0,
        act_energy: float = 0.0,
        t_ign: float = 0.0,
        boundary: str = "reflective",
        viscous: bool = False,
        mu0: float = 1.716e-5,
        t_ref_suth: float = 273.15,
        s_suth: float = 110.4,
        prandtl: float = 0.72,
        schmidt: float = 0.72,
    ):
        if nx < 4 or ny < 4:
            raise FieldWorldError("A10.30", f"2D compressible grid requires at least 4 cells per axis (got {nx} x {ny})")
        if x_max <= x_min or y_max <= y_min or gamma <= 1.0 or r_gas <= 0.0:
            raise FieldWorldError("A10.30", "domain extents, gamma > 1, and R_gas > 0 must be valid")
        if boundary not in ("transmissive", "reflective", "periodic"):
            raise FieldWorldError("A10.30", f"unknown boundary mode {boundary!r}")

        self.nx = int(nx)
        self.ny = int(ny)
        self.x_min = float(x_min)
        self.x_max = float(x_max)
        self.y_min = float(y_min)
        self.y_max = float(y_max)
        self.dx = (self.x_max - self.x_min) / self.nx
        self.dy = (self.y_max - self.y_min) / self.ny
        self.gamma = float(gamma)
        self.r_gas = float(r_gas)
        self.q_heat = float(q_heat)
        self.pre_exp = max(0.0, float(pre_exp))
        self.act_energy = max(0.0, float(act_energy))
        self.t_ign = max(0.0, float(t_ign))
        self.boundary = boundary
        self.viscous = bool(viscous)
        self.mu0 = float(mu0)
        self.t_ref_suth = float(t_ref_suth)
        self.s_suth = float(s_suth)
        self.prandtl = max(1e-6, float(prandtl))
        self.schmidt = max(1e-6, float(schmidt))
        self.t = 0.0
        self.steps = 0

        n = self.nx * self.ny
        self.rho = [1.0] * n
        self.rho_u = [0.0] * n
        self.rho_v = [0.0] * n
        self.energy = [1.0 / (self.gamma - 1.0) + self.q_heat] * n
        self.rho_y = [0.0] * n

    def cell_coords(self) -> list[tuple[float, float]]:
        """Return (x, y) coordinates of every cell center in row-major order."""
        return [
            (self.x_min + (i + 0.5) * self.dx, self.y_min + (j + 0.5) * self.dy)
            for j in range(self.ny)
            for i in range(self.nx)
        ]

    def set_primitives(
        self,
        rho: list[float],
        u: list[float],
        v: list[float],
        p: list[float],
        y: list[float] | None = None,
    ) -> None:
        """Initialize 2D conserved state arrays from cell-centered primitive lists."""
        n = self.nx * self.ny
        if len(rho) != n or len(u) != n or len(v) != n or len(p) != n:
            raise ValueError("primitive array lengths must match nx * ny")
        y_arr = y if y is not None else [0.0] * n
        if len(y_arr) != n:
            raise ValueError("progress variable array length must match nx * ny")
        for k in range(n):
            rc, ruc, rvc, ec, ryc = _conserved_from_prim_2d(
                max(_RHO_FLOOR, float(rho[k])),
                float(u[k]),
                float(v[k]),
                max(_P_FLOOR, float(p[k])),
                min(1.0, max(0.0, float(y_arr[k]))),
                self.gamma,
                self.q_heat,
            )
            self.rho[k] = rc
            self.rho_u[k] = ruc
            self.rho_v[k] = rvc
            self.energy[k] = ec
            self.rho_y[k] = ryc

    def _prim_at(self, i: int, j: int) -> tuple[float, float, float, float, float]:
        ci, sign_u = _ghost_index_1d(i, self.nx, self.boundary)
        cj, sign_v = _ghost_index_1d(j, self.ny, self.boundary)
        k = cj * self.nx + ci
        r = max(self.rho[k], _RHO_FLOOR)
        u = sign_u * (self.rho_u[k] / r)
        v = sign_v * (self.rho_v[k] / r)
        y = min(1.0, max(0.0, self.rho_y[k] / r))
        p = max(
            _P_FLOOR,
            _pressure_from_conserved_2d(r, self.rho_u[k], self.rho_v[k], self.energy[k], self.rho_y[k], self.gamma, self.q_heat),
        )
        return (r, u, v, p, y)

    def primitives(self) -> tuple[list[float], list[float], list[float], list[float], list[float]]:
        """Return (rho, u, v, p, Y) cell-centered flat row-major arrays."""
        n = self.nx * self.ny
        r_out = [0.0] * n
        u_out = [0.0] * n
        v_out = [0.0] * n
        p_out = [0.0] * n
        y_out = [0.0] * n
        for k in range(n):
            r = self.rho[k]
            inv_r = 1.0 / r
            u = self.rho_u[k] * inv_r
            v = self.rho_v[k] * inv_r
            y = self.rho_y[k] * inv_r
            p = _pressure_from_conserved_2d(r, self.rho_u[k], self.rho_v[k], self.energy[k], self.rho_y[k], self.gamma, self.q_heat)
            r_out[k] = r
            u_out[k] = u
            v_out[k] = v
            p_out[k] = p
            y_out[k] = y
        return (r_out, u_out, v_out, p_out, y_out)

    def pressure(self) -> list[float]:
        """Return static pressure field."""
        return self.primitives()[3]

    def temperature(self) -> list[float]:
        """Return gas temperature field T = p / (rho * R_gas)."""
        r_arr, _, _, p_arr, _ = self.primitives()
        return [p_arr[k] / (r_arr[k] * self.r_gas) for k in range(len(r_arr))]

    def progress(self) -> list[float]:
        """Return product progress variable Y field."""
        return self.primitives()[4]

    def total_mass(self) -> float:
        """Return integrated domain mass."""
        return math.fsum(self.rho) * self.dx * self.dy

    def total_energy(self) -> float:
        """Return integrated total energy including chemical energy."""
        return math.fsum(self.energy) * self.dx * self.dy

    def cfl_dt(self, cfl: float = 0.35) -> float:
        """Return CFL-limited stable 2D time step."""
        rate_max = 1e-12
        inv_dx = 1.0 / self.dx
        inv_dy = 1.0 / self.dy
        for k in range(self.nx * self.ny):
            r = max(self.rho[k], _RHO_FLOOR)
            inv_r = 1.0 / r
            u = abs(self.rho_u[k] * inv_r)
            v = abs(self.rho_v[k] * inv_r)
            p = max(
                _P_FLOOR,
                _pressure_from_conserved_2d(r, self.rho_u[k], self.rho_v[k], self.energy[k], self.rho_y[k], self.gamma, self.q_heat),
            )
            a = math.sqrt(self.gamma * p * inv_r)
            rate = (u + a) * inv_dx + (v + a) * inv_dy
            if rate > rate_max:
                rate_max = rate
        dt = float(cfl) / rate_max
        if self.viscous:
            t_arr = self.temperature()
            max_nu = max(
                sutherland_viscosity(t_arr[k], self.mu0, self.t_ref_suth, self.s_suth) / max(self.rho[k], _RHO_FLOOR)
                for k in range(len(t_arr))
            )
            if max_nu > 0.0:
                h_min = min(self.dx, self.dy)
                dt_v = 0.2 * h_min * h_min / (max_nu * max(1.0, self.gamma / self.prandtl, 1.0 / self.schmidt))
                if dt_v < dt:
                    dt = dt_v
        return dt

    def _react_substep(self, dt_r: float) -> None:
        """Advance Arrhenius chemistry across all 2D cells at constant (rho, u, v, E)."""
        if self.pre_exp <= 0.0 or dt_r <= 0.0:
            return
        for k in range(self.nx * self.ny):
            r = self.rho[k]
            ru = self.rho_u[k]
            rv = self.rho_v[k]
            e_kin = 0.5 * (ru * ru + rv * rv) / r
            y0 = self.rho_y[k] / r
            y1 = arrhenius_react_cell(
                r, e_kin, self.energy[k], y0, dt_r,
                self.gamma, self.r_gas, self.q_heat, self.pre_exp, self.act_energy, self.t_ign,
            )
            self.rho_y[k] = r * y1

    def _hydro_step(self, dt: float) -> None:
        """Advance one unsplit 2D MUSCL-Hancock TVD step with HLLC normal fluxes."""
        nx, ny = self.nx, self.ny
        gamma = self.gamma
        q_heat = self.q_heat
        dtdx = dt / self.dx
        dtdy = dt / self.dy
        hx = 0.5 * dtdx
        hy = 0.5 * dtdy

        sx = nx + 2
        sy = ny + 2
        n_ext = sx * sy
        qw_h = [(0.0, 0.0, 0.0, 0.0, 0.0)] * n_ext
        qe_h = [(0.0, 0.0, 0.0, 0.0, 0.0)] * n_ext
        qs_h = [(0.0, 0.0, 0.0, 0.0, 0.0)] * n_ext
        qn_h = [(0.0, 0.0, 0.0, 0.0, 0.0)] * n_ext

        for ej in range(sy):
            j = ej - 1
            erow = ej * sx
            for ei in range(sx):
                i = ei - 1
                qc = self._prim_at(i, j)
                ql = self._prim_at(i - 1, j)
                qr = self._prim_at(i + 1, j)
                qd = self._prim_at(i, j - 1)
                qu = self._prim_at(i, j + 1)

                drx = van_leer_slope(qc[0] - ql[0], qr[0] - qc[0])
                dux = van_leer_slope(qc[1] - ql[1], qr[1] - qc[1])
                dvx = van_leer_slope(qc[2] - ql[2], qr[2] - qc[2])
                dpx = van_leer_slope(qc[3] - ql[3], qr[3] - qc[3])
                dyx = van_leer_slope(qc[4] - ql[4], qr[4] - qc[4])

                dry = van_leer_slope(qc[0] - qd[0], qu[0] - qc[0])
                duy = van_leer_slope(qc[1] - qd[1], qu[1] - qc[1])
                dvy = van_leer_slope(qc[2] - qd[2], qu[2] - qc[2])
                dpy = van_leer_slope(qc[3] - qd[3], qu[3] - qc[3])
                dyy = van_leer_slope(qc[4] - qd[4], qu[4] - qc[4])

                qw = (qc[0] - 0.5 * drx, qc[1] - 0.5 * dux, qc[2] - 0.5 * dvx, qc[3] - 0.5 * dpx, min(1.0, max(0.0, qc[4] - 0.5 * dyx)))
                qe = (qc[0] + 0.5 * drx, qc[1] + 0.5 * dux, qc[2] + 0.5 * dvx, qc[3] + 0.5 * dpx, min(1.0, max(0.0, qc[4] + 0.5 * dyx)))
                if qw[0] <= _RHO_FLOOR or qe[0] <= _RHO_FLOOR or qw[3] <= _P_FLOOR or qe[3] <= _P_FLOOR:
                    qw = qe = qc

                qs = (qc[0] - 0.5 * dry, qc[1] - 0.5 * duy, qc[2] - 0.5 * dvy, qc[3] - 0.5 * dpy, min(1.0, max(0.0, qc[4] - 0.5 * dyy)))
                qn = (qc[0] + 0.5 * dry, qc[1] + 0.5 * duy, qc[2] + 0.5 * dvy, qc[3] + 0.5 * dpy, min(1.0, max(0.0, qc[4] + 0.5 * dyy)))
                if qs[0] <= _RHO_FLOOR or qn[0] <= _RHO_FLOOR or qs[3] <= _P_FLOOR or qn[3] <= _P_FLOOR:
                    qs = qn = qc

                uw = _conserved_from_prim_2d(qw[0], qw[1], qw[2], qw[3], qw[4], gamma, q_heat)
                ue = _conserved_from_prim_2d(qe[0], qe[1], qe[2], qe[3], qe[4], gamma, q_heat)
                us = _conserved_from_prim_2d(qs[0], qs[1], qs[2], qs[3], qs[4], gamma, q_heat)
                un = _conserved_from_prim_2d(qn[0], qn[1], qn[2], qn[3], qn[4], gamma, q_heat)

                dfx0 = (qe[0] * qe[1]) - (qw[0] * qw[1])
                dfx1 = (qe[0] * qe[1] * qe[1] + qe[3]) - (qw[0] * qw[1] * qw[1] + qw[3])
                dfx2 = (qe[0] * qe[1] * qe[2]) - (qw[0] * qw[1] * qw[2])
                dfx3 = ((ue[3] + qe[3]) * qe[1]) - ((uw[3] + qw[3]) * qw[1])
                dfx4 = (qe[0] * qe[4] * qe[1]) - (qw[0] * qw[4] * qw[1])

                dfy0 = (qn[0] * qn[2]) - (qs[0] * qs[2])
                dfy1 = (qn[0] * qn[1] * qn[2]) - (qs[0] * qs[1] * qs[2])
                dfy2 = (qn[0] * qn[2] * qn[2] + qn[3]) - (qs[0] * qs[2] * qs[2] + qs[3])
                dfy3 = ((un[3] + qn[3]) * qn[2]) - ((us[3] + qs[3]) * qs[2])
                dfy4 = (qn[0] * qn[4] * qn[2]) - (qs[0] * qs[4] * qs[2])

                du0 = hx * dfx0 + hy * dfy0
                du1 = hx * dfx1 + hy * dfy1
                du2 = hx * dfx2 + hy * dfy2
                du3 = hx * dfx3 + hy * dfy3
                du4 = hx * dfx4 + hy * dfy4

                def _pred(u_vec: tuple[float, float, float, float, float], q_orig: tuple[float, float, float, float, float]) -> tuple[float, float, float, float, float]:
                    r_p = u_vec[0] - du0
                    if r_p <= _RHO_FLOOR:
                        return q_orig
                    ru_p = u_vec[1] - du1
                    rv_p = u_vec[2] - du2
                    e_p = u_vec[3] - du3
                    ry_p = u_vec[4] - du4
                    p_p = _pressure_from_conserved_2d(r_p, ru_p, rv_p, e_p, ry_p, gamma, q_heat)
                    if p_p <= _P_FLOOR:
                        return q_orig
                    inv_r = 1.0 / r_p
                    return (r_p, ru_p * inv_r, rv_p * inv_r, p_p, min(1.0, max(0.0, ry_p * inv_r)))

                idx = erow + ei
                qw_h[idx] = _pred(uw, qw)
                qe_h[idx] = _pred(ue, qe)
                qs_h[idx] = _pred(us, qs)
                qn_h[idx] = _pred(un, qn)

        # Accumulate x-direction HLLC fluxes across vertical faces.
        drho = [0.0] * (nx * ny)
        dru = [0.0] * (nx * ny)
        drv = [0.0] * (nx * ny)
        de = [0.0] * (nx * ny)
        dry = [0.0] * (nx * ny)

        cp = gamma * self.r_gas / (gamma - 1.0)
        inv_dx = 1.0 / self.dx
        inv_dy = 1.0 / self.dy
        inv_2dx = 0.5 * inv_dx
        inv_2dy = 0.5 * inv_dy

        for j in range(ny):
            erow = (j + 1) * sx
            row = j * nx
            for fi in range(nx + 1):
                ql = qe_h[erow + fi]
                qr = qw_h[erow + fi + 1]
                f0, f1, f2, f3, f4 = hllc_flux_2d(
                    ql[0], ql[1], ql[2], ql[3], ql[4],
                    qr[0], qr[1], qr[2], qr[3], qr[4],
                    gamma, q_heat,
                )
                if self.viscous:
                    pl_n = self._prim_at(fi - 1, j)
                    pr_n = self._prim_at(fi, j)
                    tl = pl_n[3] / (pl_n[0] * self.r_gas)
                    tr = pr_n[3] / (pr_n[0] * self.r_gas)
                    mu_f = sutherland_viscosity(0.5 * (tl + tr), self.mu0, self.t_ref_suth, self.s_suth)
                    dudx = (pr_n[1] - pl_n[1]) * inv_dx
                    dvdx = (pr_n[2] - pl_n[2]) * inv_dx
                    u_l_up = self._prim_at(fi - 1, j + 1)
                    u_l_dn = self._prim_at(fi - 1, j - 1)
                    u_r_up = self._prim_at(fi, j + 1)
                    u_r_dn = self._prim_at(fi, j - 1)
                    dudy = 0.5 * ((u_l_up[1] - u_l_dn[1]) + (u_r_up[1] - u_r_dn[1])) * inv_2dy
                    dvdy = 0.5 * ((u_l_up[2] - u_l_dn[2]) + (u_r_up[2] - u_r_dn[2])) * inv_2dy
                    div_u = dudx + dvdy
                    tau_xx = mu_f * (2.0 * dudx - (2.0 / 3.0) * div_u)
                    tau_xy = mu_f * (dudy + dvdx)
                    k_f = mu_f * cp / self.prandtl
                    u_f = 0.5 * (pl_n[1] + pr_n[1])
                    v_f = 0.5 * (pl_n[2] + pr_n[2])
                    q_x = -k_f * (tr - tl) * inv_dx
                    j_x = -(mu_f / self.schmidt) * (pr_n[4] - pl_n[4]) * inv_dx
                    f1 -= tau_xx
                    f2 -= tau_xy
                    f3 -= (u_f * tau_xx + v_f * tau_xy - q_x)
                    f4 += j_x
                if fi > 0:
                    kl = row + fi - 1
                    drho[kl] -= dtdx * f0
                    dru[kl] -= dtdx * f1
                    drv[kl] -= dtdx * f2
                    de[kl] -= dtdx * f3
                    dry[kl] -= dtdx * f4
                if fi < nx:
                    kr = row + fi
                    drho[kr] += dtdx * f0
                    dru[kr] += dtdx * f1
                    drv[kr] += dtdx * f2
                    de[kr] += dtdx * f3
                    dry[kr] += dtdx * f4

        # Accumulate y-direction HLLC fluxes across horizontal faces (normal v, tangent u).
        for fj in range(ny + 1):
            for i in range(nx):
                ql = qn_h[fj * sx + i + 1]
                qr = qs_h[(fj + 1) * sx + i + 1]
                f0, fn, ft, f3, f4 = hllc_flux_2d(
                    ql[0], ql[2], ql[1], ql[3], ql[4],
                    qr[0], qr[2], qr[1], qr[3], qr[4],
                    gamma, q_heat,
                )
                f1 = ft
                f2 = fn
                if self.viscous:
                    pd_n = self._prim_at(i, fj - 1)
                    pu_n = self._prim_at(i, fj)
                    td = pd_n[3] / (pd_n[0] * self.r_gas)
                    tu = pu_n[3] / (pu_n[0] * self.r_gas)
                    mu_f = sutherland_viscosity(0.5 * (td + tu), self.mu0, self.t_ref_suth, self.s_suth)
                    dudy = (pu_n[1] - pd_n[1]) * inv_dy
                    dvdy = (pu_n[2] - pd_n[2]) * inv_dy
                    u_d_r = self._prim_at(i + 1, fj - 1)
                    u_d_l = self._prim_at(i - 1, fj - 1)
                    u_u_r = self._prim_at(i + 1, fj)
                    u_u_l = self._prim_at(i - 1, fj)
                    dudx = 0.5 * ((u_d_r[1] - u_d_l[1]) + (u_u_r[1] - u_u_l[1])) * inv_2dx
                    dvdx = 0.5 * ((u_d_r[2] - u_d_l[2]) + (u_u_r[2] - u_u_l[2])) * inv_2dx
                    div_u = dudx + dvdy
                    tau_yy = mu_f * (2.0 * dvdy - (2.0 / 3.0) * div_u)
                    tau_xy = mu_f * (dudy + dvdx)
                    k_f = mu_f * cp / self.prandtl
                    u_f = 0.5 * (pd_n[1] + pu_n[1])
                    v_f = 0.5 * (pd_n[2] + pu_n[2])
                    q_y = -k_f * (tu - td) * inv_dy
                    j_y = -(mu_f / self.schmidt) * (pu_n[4] - pd_n[4]) * inv_dy
                    f1 -= tau_xy
                    f2 -= tau_yy
                    f3 -= (u_f * tau_xy + v_f * tau_yy - q_y)
                    f4 += j_y
                if fj > 0:
                    kd = (fj - 1) * nx + i
                    drho[kd] -= dtdy * f0
                    dru[kd] -= dtdy * f1
                    drv[kd] -= dtdy * f2
                    de[kd] -= dtdy * f3
                    dry[kd] -= dtdy * f4
                if fj < ny:
                    ku = fj * nx + i
                    drho[ku] += dtdy * f0
                    dru[ku] += dtdy * f1
                    drv[ku] += dtdy * f2
                    de[ku] += dtdy * f3
                    dry[ku] += dtdy * f4

        for k in range(nx * ny):
            r_n = max(_RHO_FLOOR, self.rho[k] + drho[k])
            ru_n = self.rho_u[k] + dru[k]
            rv_n = self.rho_v[k] + drv[k]
            e_n = self.energy[k] + de[k]
            ry_n = min(r_n, max(0.0, self.rho_y[k] + dry[k]))
            p_n = _pressure_from_conserved_2d(r_n, ru_n, rv_n, e_n, ry_n, gamma, q_heat)
            if p_n < _P_FLOOR:
                inv_r = 1.0 / r_n
                e_n = _P_FLOOR / (gamma - 1.0) + 0.5 * (ru_n * ru_n + rv_n * rv_n) * inv_r + r_n * q_heat * (1.0 - ry_n * inv_r)
            self.rho[k] = r_n
            self.rho_u[k] = ru_n
            self.rho_v[k] = rv_n
            self.energy[k] = e_n
            self.rho_y[k] = ry_n

    def step(self, dt: float, steps: int = 1) -> None:
        """Advance the 2D reacting flow by `steps` Strang-split time steps of length `dt`."""
        dt = float(dt)
        if not math.isfinite(dt) or dt <= 0.0:  # A10.38
            raise FieldWorldError("A10.38", f"time step dt must be finite and positive (got {dt!r})")
        for _ in range(int(steps)):
            self._react_substep(0.5 * dt)
            self._hydro_step(dt)
            self._react_substep(0.5 * dt)
            self.t += dt
            self.steps += 1

    def advance(self, t_end: float, *, cfl: float = 0.35) -> None:
        """Advance the 2D simulation from self.t to t_end using adaptive CFL steps."""
        t_end = float(t_end)
        while self.t < t_end - 1e-15:
            dt = min(self.cfl_dt(cfl), t_end - self.t)
            self.step(dt, steps=1)


def sod_shock_tube(
    nx: int = 400,
    *,
    x0: float = 0.5,
    gamma: float = 1.4,
    left: tuple[float, float, float] = (1.0, 0.0, 1.0),
    right: tuple[float, float, float] = (0.125, 0.0, 0.1),
) -> CompressibleReacting1D:
    """Create the classic 1D Sod shock tube problem on [0, 1]."""
    sol = CompressibleReacting1D(nx, 0.0, 1.0, gamma=gamma, boundary="transmissive")
    xs = sol.cell_centers()
    rho = [left[0] if x < x0 else right[0] for x in xs]
    u = [left[1] if x < x0 else right[1] for x in xs]
    p = [left[2] if x < x0 else right[2] for x in xs]
    sol.set_primitives(rho, u, p)
    return sol


def znd_detonation_1d(
    nx: int = 320,
    length: float = 20.0,
    *,
    gamma: float = 1.4,
    p0: float = 1.0,
    rho0: float = 1.0,
    q_heat: float = 10.0,
    pre_exp: float = 250.0,
    act_energy: float = 12.0,
    t_ign: float = 1.5,
    ignition_width: float = 1.2,
) -> CompressibleReacting1D:
    """Create a 1D ZND detonation tube initialized with a burned high-pressure ignition slab."""
    cj = chapman_jouguet_speed(p0, rho0, q_heat, gamma=gamma)
    sol = CompressibleReacting1D(
        nx,
        0.0,
        length,
        gamma=gamma,
        r_gas=1.0,
        q_heat=q_heat,
        pre_exp=pre_exp,
        act_energy=act_energy,
        t_ign=t_ign,
        boundary="transmissive",
    )
    xs = sol.cell_centers()
    rho = []
    u = []
    p = []
    y = []
    for x in xs:
        if x < ignition_width:
            rho.append(cj["rho_CJ"] * 1.05)
            u.append(cj["u_CJ"] * 1.05)
            p.append(cj["p_CJ"] * 1.15)
            y.append(1.0)
        else:
            rho.append(rho0)
            u.append(0.0)
            p.append(p0)
            y.append(0.0)
    sol.set_primitives(rho, u, p, y)
    return sol
