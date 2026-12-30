"""Engine-computed SVG figure for QM Volume II Chapter 12 (Heisenberg 1925 anharmonic oscillator phase space)."""

from __future__ import annotations

from book_figures._late_plots import SERIES, plot_curves


def anharmonic_phase() -> str:
    """Plot phase-space trajectory of the quartic anharmonic oscillator from Heisenberg's Umdeutung."""
    x, v = 1.35, 0.0
    dt = 0.015
    harm, anharm = [], []
    xh, vh = 1.35, 0.0
    for _ in range(360):
        anharm.append((x, v))
        harm.append((xh, vh))
        # Velocity Verlet
        a = -4.0 * x - 6.0 * x**3
        v += 0.5 * a * dt
        x += v * dt
        a2 = -4.0 * x - 6.0 * x**3
        v += 0.5 * a2 * dt
        ah = -4.0 * xh
        vh += 0.5 * ah * dt
        xh += vh * dt
        vh += 0.5 * (-4.0 * xh) * dt
    return plot_curves(
        "qm12_umdeutung",
        "Heisenberg 1925 anharmonic oscillator (q'' + ω₀²q + λq³ = 0)",
        "Coordinate q",
        "Momentum p",
        [
            ("Anharmonic (λ = 6)", anharm, SERIES[0], None),
            ("Harmonic limit (λ = 0)", harm, SERIES[1], "5 3"),
        ],
    )
