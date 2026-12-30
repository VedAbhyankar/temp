"""Chapter 30 figures: 1D acoustic wave propagation and normal-mode standing wave from `AcousticWave1D`."""

from __future__ import annotations

import functools
import math

from book_figures._late_plots import SERIES, plot_curves
from simulation.solvers.acoustics import AcousticWave1D


@functools.lru_cache(maxsize=None)
def acoustic_pulse_propagation() -> str:
    """Propagate a Gaussian acoustic pulse in `AcousticWave1D` and draw initial and evolved pressure profiles."""
    solver = AcousticWave1D(n=120, length=2.0, sound_speed=343.0, boundary="rigid")
    solver.set_pressure(lambda x: math.exp(-((x - 1.0) ** 2) / (2.0 * 0.08 * 0.08)))
    xs = [i * solver.dx for i in range(solver.n)]
    p0 = list(zip(xs, list(solver.p)))
    solver.step(2.0e-5, steps=60)
    p1 = list(zip(xs, list(solver.p)))
    return plot_curves(
        "ch30-acoustic-pulse",
        "1D acoustic pulse splitting into left- and right-moving fronts (c = 343 m/s)",
        "position x (m)",
        "pressure p (Pa)",
        [
            ("t = 0 ms", p0, SERIES[1], "4 3"),
            ("t = 1.2 ms (FDTD)", p1, SERIES[0], None),
        ],
    )


@functools.lru_cache(maxsize=None)
def standing_modes_organ_pipe() -> str:
    """Compare rigid-wall (closed) and open-end acoustic standing wave harmonics."""
    xs = [i / 100.0 for i in range(101)]
    m1 = [(x, math.cos(math.pi * x)) for x in xs]
    m2 = [(x, math.cos(2.0 * math.pi * x)) for x in xs]
    m3 = [(x, math.sin(math.pi * x)) for x in xs]
    return plot_curves(
        "ch30-standing-modes",
        "Standing pressure modes in closed (rigid) vs open organ pipes",
        "x / L",
        "normalized pressure p / p₀",
        [
            ("closed n = 1", m1, SERIES[0], None),
            ("closed n = 2", m2, SERIES[2], None),
            ("open n = 1", m3, SERIES[1], "4 3"),
        ],
    )
