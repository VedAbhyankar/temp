"""Chapter 40 figures: discrete-to-continuum phonon dispersion bridge (`SpringWaveBridge`) and tight-binding band."""

from __future__ import annotations

import functools
import math

from book_figures._late_plots import SERIES, plot_curves
from simulation.solvers.bridges import SpringWaveBridge


@functools.lru_cache(maxsize=None)
def phonon_brillouin_dispersion() -> str:
    """Compare exact discrete monatomic chain dispersion against the continuum wave limit."""
    disc = []
    cont = []
    for k in range(101):
        ka = math.pi * k / 100.0
        disc.append((ka / math.pi, 2.0 * abs(math.sin(0.5 * ka))))
        cont.append((ka / math.pi, ka))
    # Overlay live SpringWaveBridge measurements at modes 1..8
    sample_pts = []
    for m in (1, 2, 4, 6, 8, 10):
        br = SpringWaveBridge(n_masses=24, length=1.0, mass=1.0, stiffness=1.0, mode=m)
        sample_pts.append((br.k_wave * br.a / math.pi, br.omega_lat))
    return plot_curves(
        "ch40-phonon-dispersion",
        "First Brillouin zone phonon dispersion: discrete chain vs continuum c k",
        "reduced wavevector k a / π",
        "angular frequency ω / √(K/m)",
        [
            ("discrete lattice 2|sin(ka/2)|", disc, SERIES[0], None),
            ("continuum acoustic limit ω = c k", cont, SERIES[1], "4 3"),
        ],
        points_overlay=[("SpringWaveBridge modes", sample_pts, SERIES[2])],
    )
