"""Engine-computed SVG figure for QM Volume II Chapter 14 (Action-angle adiabatic invariance)."""

from __future__ import annotations

import math

from book_figures._late_plots import SERIES, plot_curves


def adiabatic_invariant() -> str:
    """Evolve a slowly stiffened harmonic oscillator verifying J = E/ω remains adiabatically invariant."""
    q, p = 1.0, 0.0
    dt = 0.01
    e_curve, j_curve = [], []
    for k in range(1800):
        t = k * dt
        w = 1.0 + 0.14 * t
        en = 0.5 * (p * p + w * w * q * q)
        if k % 15 == 0:
            e_curve.append((t, en))
            j_curve.append((t, en / w))
        a = -w * w * q
        p += 0.5 * a * dt
        q += p * dt
        w2 = 1.0 + 0.14 * (t + dt)
        p += 0.5 * (-w2 * w2 * q) * dt
    return plot_curves(
        "qm14_adiabatic",
        "Ehrenfest adiabatic invariance: E(t) grows while J = E/ω holds",
        "Time t",
        "Energy E / Action J",
        [
            ("Energy E(t)", e_curve, SERIES[0], None),
            ("Action invariant J = E(t)/ω(t)", j_curve, SERIES[1], "5 3"),
        ],
    )
