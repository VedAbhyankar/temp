"""Engine-computed SVG figure for QM Volume II Chapter 5 (Sommerfeld fine-structure rosette orbit)."""

from __future__ import annotations

import math

from book_figures._late_plots import SERIES, plot_curves


def sommerfeld_rosette() -> str:
    """Integrate a relativistic central orbit showing perihelion precession (Bohr-Sommerfeld rosette)."""
    r, pr = 1.0, 0.0
    phi = 0.0
    l_ang = 0.72
    rel = 0.045
    dt = 0.02
    pts = []
    for _ in range(1100):
        pts.append((r * math.cos(phi), r * math.sin(phi)))
        inv_r = 1.0 / max(r, 0.2)
        acc = (l_ang * l_ang) * inv_r**3 - inv_r**2 - 3.0 * rel * (l_ang * l_ang) * inv_r**4
        pr += acc * dt
        r += pr * dt
        phi += l_ang * inv_r * inv_r * dt
    return plot_curves(
        "qm05_sommerfeld_rosette",
        "Relativistic Bohr-Sommerfeld rosette (perihelion precession)",
        "x / a₀",
        "y / a₀",
        [("Precessing ellipse", pts, SERIES[0], None)],
    )
