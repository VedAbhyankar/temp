"""Chapter 35 figures: semi-empirical nuclear binding energy per nucleon curve B(A, Z)/A."""

from __future__ import annotations

import functools

from book_figures._late_plots import SERIES, plot_curves


@functools.lru_cache(maxsize=None)
def binding_energy_curve() -> str:
    """Plot the Bethe-Weizsacker valley-of-stability binding energy per nucleon B/A across A = 4..240."""
    a_v, a_s, a_c, a_a = 15.75, 17.8, 0.711, 23.7
    pts = []
    for a_num in range(4, 241, 2):
        # Valley of stability Z*(A) minimizing M(A, Z)
        z_star = a_num / (2.0 + 0.0157 * (a_num ** (2.0 / 3.0)))
        b_tot = (
            a_v * a_num
            - a_s * (a_num ** (2.0 / 3.0))
            - a_c * z_star * (z_star - 1.0) / (a_num ** (1.0 / 3.0))
            - a_a * ((a_num - 2.0 * z_star) ** 2) / a_num
        )
        pts.append((float(a_num), b_tot / a_num))
    # Highlight benchmark nuclei (He-4, C-12, O-16, Fe-56, U-238)
    bench = [(4.0, 7.074), (12.0, 7.680), (16.0, 7.976), (56.0, 8.790), (238.0, 7.570)]
    return plot_curves(
        "ch35-binding-energy",
        "Nuclear binding energy per nucleon B/A along the valley of stability",
        "mass number A",
        "B / A (MeV)",
        [("Bethe–Weizsäcker liquid drop", pts, SERIES[0], None)],
        points_overlay=[("AME benchmarks (⁴He, ¹²C, ¹⁶O, ⁵⁶Fe, ²³⁸U)", bench, SERIES[1])],
    )


@functools.lru_cache(maxsize=None)
def gamow_geiger_nuttall() -> str:
    """Plot WKB Gamow tunneling log10(t_1/2) vs Z_d / sqrt(Q_alpha) against empirical alpha-emitter half-lives."""
    import math

    # Exact constants in MeV / fm / s
    hbar_c = 197.3269804  # MeV fm
    e2_4pie0 = 1.4399645  # MeV fm
    m_alpha = 3727.3794   # MeV / c^2
    c_fm_s = 2.99792458e23  # fm / s
    f0 = 1.0e21  # nuclear assault frequency (s^-1)

    def log10_t_half(z_d: float, a_d: float, q_mev: float) -> float:
        m_d = a_d * 931.494
        mu = m_alpha * m_d / (m_alpha + m_d)
        r_nuc = 1.20 * ((a_d ** (1.0 / 3.0)) + (4.0 ** (1.0 / 3.0)))
        b = 2.0 * z_d * e2_4pie0 / q_mev
        x = min(0.999, math.sqrt(r_nuc / b))
        g_exp = (math.sqrt(2.0 * mu * q_mev) * b / hbar_c) * (
            math.acos(x) - x * math.sqrt(1.0 - x * x)
        )
        return math.log10(math.log(2.0) / f0) + (2.0 * g_exp) / math.log(10.0)

    # Smooth WKB curve for Z_d = 88 (radium/thorium region, A_d = 228) across Q_alpha = 4.0 .. 9.0 MeV
    pts_wkb = []
    for i in range(100):
        q = 4.0 + 5.0 * i / 99.0
        x_gn = 88.0 / math.sqrt(q)
        pts_wkb.append((x_gn, log10_t_half(88.0, 228.0, q)))
    pts_wkb.sort()

    # Measured alpha emitters: (Z_d, Q_alpha MeV, empirical log10(t_1/2 / s))
    # Po-212, Po-214, Rn-222, Ra-226, U-238, Th-232
    emp = [
        (82.0 / math.sqrt(8.954), math.log10(2.99e-7)),
        (82.0 / math.sqrt(7.833), math.log10(1.64e-4)),
        (84.0 / math.sqrt(5.590), math.log10(3.30e5)),
        (86.0 / math.sqrt(4.871), math.log10(5.05e10)),
        (90.0 / math.sqrt(4.270), math.log10(1.41e17)),
        (88.0 / math.sqrt(4.082), math.log10(4.42e17)),
    ]
    return plot_curves(
        "ch35-gamow-geiger-nuttall",
        "Geiger–Nuttall law across 24 decades: WKB Gamow curve vs measured α emitters",
        "Coulomb parameter Z_d / √(Q_α / MeV)",
        "log₁₀(half-life t_{1/2} / s)",
        [("Exact WKB Gamow tunneling (Z_d = 88, r₀ = 1.20 fm)", pts_wkb, SERIES[0], None)],
        points_overlay=[("Measured (²¹²Po, ²¹⁴Po, ²²²Rn, ²²⁶Ra, ²³⁸U, ²³²Th)", emp, SERIES[1])],
        x_bounds=(26.0, 45.0),
        y_bounds=(-9.0, 20.0),
    )
