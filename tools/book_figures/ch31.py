"""Chapter 31's numbers and figures, "The black body": the modes of a box counted against their
continuum; Rayleigh and Jeans's line against Planck's law; Planck's interpolation drawn in his own
variable, the reciprocal of the entropy's second derivative; Bose's count of quanta in cells; the
FIRAS instrument and its 43 points of the cosmic background's spectrum, with their residuals.

Each drawing function returns one SVG element as text, for {{svg:ch31.NAME}}; each number function
returns what the text reads with {{eval:ch31.NAME()}}. The laws are engine/tier14d_statistics/
photons.py's; the constants are the SI's exact h, k and c; the measured spectrum is the file
simulation/datasets/files/firas_monopole_spec_v1_2026-10-18.txt (Fixsen et al. 1996, Table 4, as
NASA's LAMBDA archive serves it), and the temperature the record FIRAS (Fixsen 2009).
"""

import functools
import math
from pathlib import Path

from book_figures.ch0_marks import (
    SERIES,
    Frame,
    arrow,
    bar,
    decades,
    dots,
    key,
    line,
    number,
    segment,
    shade,
    svg,
    text,
    ticks,
    title,
)
from engine.tier11a_charge.units import ELEMENTARY_CHARGE, SPEED_OF_LIGHT
from engine.tier12_thermodynamics.units import BOLTZMANN
from engine.tier14d_statistics import photons
from engine.tier14d_statistics.units import PLANCK
from simulation.datasets.firas import FIRAS

GREEN, AMBER, VIOLET = SERIES[2], SERIES[3], SERIES[4]
H, K, C = PLANCK.value, BOLTZMANN.value, SPEED_OF_LIGHT.value
FILE = Path(__file__).resolve().parents[2] / "simulation/datasets/files/firas_monopole_spec_v1_2026-10-18.txt"
MJY_SR = 1e-20  # W m⁻² Hz⁻¹ sr⁻¹ in one MJy/sr


def temperature():
    """FIRAS's temperature as the record holds it (Fixsen 2009): value and standard uncertainty, K."""
    m = FIRAS["CMB temperature"]
    return m.value.value, m.sigma.value


# --- the modes of a box ------------------------------------------------------------------------------


@functools.lru_cache(maxsize=None)
def lattice_count(radius):
    """The positive integer triples (n_x, n_y, n_z) with n_x² + n_y² + n_z² < radius², counted."""
    r2 = radius * radius
    total = 0
    for nx in range(1, int(radius) + 1):
        for ny in range(1, int(radius) + 1):
            rest = r2 - nx * nx - ny * ny
            if rest <= 1:
                break
            nz = math.isqrt(rest - 1) if rest > 1 else 0  # the largest nz with nz² < rest
            total += max(nz, 0)
    return total


def octant_volume(radius):
    return math.pi * radius**3 / 6


RADII = (5, 10, 20, 40, 80, 160)


def count_ratio(radius):
    """The lattice count over the octant's volume."""
    return lattice_count(radius) / octant_volume(radius)


def surface_estimate(radius):
    """The count over the volume to first order: the points on the three coordinate planes are left out,
    about 3 × (πR²/4)/2 of them, so the count is πR³/6 − 3πR²/8 + O(R) and the ratio 1 − 9/(4R)."""
    return 1 - 9 / (4 * radius)


# --- the spectra ----------------------------------------------------------------------------------------


def peak_ghz():
    return photons.peak_root().value * K * temperature()[0] / H / 1e9


def peak_root():
    return photons.peak_root().value


def rj_over_planck(nu):
    t = temperature()[0]
    return photons.rayleigh_jeans_density(nu, t) / photons.planck_density(nu, t)


def rj_below_thz_over_total():
    t = temperature()[0]
    return photons.rayleigh_jeans_energy_below(1e12, t) / (photons.radiation_constant().value * t**4)


def total_density():
    return photons.radiation_constant().value * temperature()[0] ** 4


def radiation_constant():
    return photons.radiation_constant().value


def stefan_constant():
    """σ = a c/4, W m⁻² K⁻⁴."""
    return photons.radiation_constant().value * C / 4


def quadrature():
    """The engine's Simpson sum of u over ν at FIRAS's temperature, with Richardson's estimate, and its
    difference from a T⁴."""
    s, e = photons.planck_energy_density_by_quadrature(temperature()[0])
    return s, e, s - total_density()


def zeta4_bounds(terms=1000):
    """Σ 1/m⁴ for m up to `terms`, and that plus the tail's bound 1/(3 terms³): an enclosure of ζ(4)."""
    partial = math.fsum(1 / m**4 for m in range(1, terms + 1))
    return partial, partial + 1 / (3 * terms**3)


def zeta4_exact():
    return math.pi**4 / 90


def occupation_gap(x):
    """n̄ − (1/x − ½) at x, which lies between 0 and x/12."""
    return 1 / math.expm1(x) - (1 / x - 0.5)


# Planck's two constants of 1900, as his lecture of 1920 gives them, against the SI's
PLANCK_1900_H = 6.55e-27  # erg s (Planck 1922, p. 12)
PLANCK_1900_E = 4.69e-10  # esu (Planck 1922, p. 11)
RUTHERFORD_GEIGER_E = 4.65e-10  # esu (Planck 1922, p. 11)


def h_cgs():
    return H * 1e7  # J s to erg s


def e_esu():
    """The elementary charge in electrostatic units: e (C) × c (cm/s) / 10."""
    return ELEMENTARY_CHARGE.value * C * 100 / 10


def planck_h_short():
    return 100 * (1 - PLANCK_1900_H / h_cgs())


def planck_e_short():
    return 100 * (1 - PLANCK_1900_E / e_esu())


# --- FIRAS -------------------------------------------------------------------------------------------------


@functools.lru_cache(maxsize=None)
def firas():
    """The 43 rows: frequency in cm⁻¹, monopole in MJy/sr, residual and its σ and the Galaxy model in kJy/sr."""
    rows = []
    for raw in FILE.read_text().splitlines():
        if raw.startswith("#") or not raw.strip():
            continue
        f, i, r, s, g = raw.split()
        rows.append((float(f), float(i), float(r), float(s), float(g)))
    return rows


def intensity(nu, t):
    """B_ν = (c/4π) u(ν, T), in MJy/sr."""
    return C / (4 * math.pi) * photons.planck_density(nu, t) / MJY_SR


def dbdt(nu, t, step=1e-6):
    """∂B_ν/∂T by a central difference, in MJy/sr per K."""
    return (intensity(nu, t + step) - intensity(nu, t - step)) / (2 * step)


BASE_T = 2.725  # K: the black body the file's column 2 is built on


@functools.lru_cache(maxsize=None)
def residual_fit():
    """The residuals fitted by a shift of temperature, r ≈ (∂B/∂T) δT, weighted by 1/σ²: δT and its
    standard uncertainty in K, χ² of the residuals about zero and about the fit, and the number of points."""
    rows = firas()
    sw = sxy = 0.0
    chi_zero = 0.0
    for f, _, r, s, _ in rows:
        nu = f * 100 * C
        d = dbdt(nu, BASE_T) * 1e3  # kJy/sr per K
        sw += d * d / (s * s)
        sxy += d * r / (s * s)
        chi_zero += (r / s) ** 2
    dt = sxy / sw
    chi_fit = math.fsum(((r - dbdt(f * 100 * C, BASE_T) * 1e3 * dt) / s) ** 2 for f, _, r, s, _ in rows)
    return dt, 1 / math.sqrt(sw), chi_zero, chi_fit, len(rows)


def rms_over_peak():
    """The root mean square residual over the spectrum's peak brightness, in parts per million."""
    rows = firas()
    rms = math.sqrt(math.fsum(r * r for _, _, r, _, _ in rows) / len(rows))  # kJy/sr
    peak = max(i for _, i, _, _, _ in rows) * 1e3  # kJy/sr
    return rms / peak * 1e6


def peak_intensity():
    return max(i for _, i, _, _, _ in firas())


def least_sigma_over_peak():
    return min(s for _, _, _, s, _ in firas()) / (peak_intensity() * 1e3) * 1e6


def model_gap_sigma():
    """Fixsen's temperature against the file's base 2.725 K plus the fitted shift, in standard uncertainties
    of the fit alone."""
    dt, s, *_ = residual_fit()
    return (temperature()[0] - (BASE_T + dt)) / s


# --- drawings ----------------------------------------------------------------------------------------------


def mode_lattice():
    """Left: the modes of a square box as the integer points of a quarter plane, those inside a quarter circle
    of radius 8 filled. Right: the count of points inside an octant of radius R over the octant's volume,
    against R, approaching 1 as 1 − 9/(4R)."""
    body = [title(20, 18, "The modes of a box: integer points under a sphere")]
    f = Frame(40, 40, 220, 220, (0, 9), (0, 9))
    body.append(f.axes([(k, str(k)) for k in range(0, 10, 2)], [(k, str(k)) for k in range(0, 10, 2)], "n_x", "n_y"))
    pts_in = [(a, b) for a in range(1, 9) for b in range(1, 9) if a * a + b * b < 64]
    pts_out = [(a, b) for a in range(1, 9) for b in range(1, 9) if a * a + b * b >= 64]
    body.append(dots(f, pts_in, "range", 3.0))
    body.append(dots(f, pts_out, "ink-3", 2.6, hollow=True))
    arc = [(8 * math.cos(t * math.pi / 80), 8 * math.sin(t * math.pi / 80)) for t in range(41)]
    body.append(line(f, arc, "truth", 1.6))
    body.append(text(150, 290, f"{len(pts_in)} points against π·8²/4 = {math.pi * 16:.1f}", "middle", "ink-2", 10))
    g = Frame(350, 40, 260, 220, (3, 250), (0.4, 1.05), xlog=True)
    body.append(g.axes(decades(1, 2), ticks(0.4, 1.0, 0.2, digits=1), "radius R of the octant", "count / volume"))
    body.append(line(g, [(r, surface_estimate(r)) for r in (4, 6, 10, 20, 40, 80, 160, 250)], "truth", 1.4, "4 3"))
    body.append(dots(g, [(r, count_ratio(r)) for r in RADII], "range", 3.6))
    body.append(segment(g.x(3), g.y(1), g.x(250), g.y(1), "ink-3", 1.0, "2 3"))
    body.append(key(420, 230, [("range", "triples counted, 3 axes", "dot"), ("truth", "1 − 9/(4R)", "dash")]))
    return svg(640, 310, "mode lattice", "".join(body))


def spectra():
    """Planck's u(ν) at FIRAS's temperature beside Rayleigh and Jeans's line and Wien's exponential, on
    logarithmic axes from 1 GHz to 2 THz."""
    t = temperature()[0]
    frame = Frame(90, 40, 480, 250, (1e9, 2e12), (1e-25, 1e-17), xlog=True, ylog=True)
    body = [title(20, 18, f"The spectrum of a black body at {t} K")]
    body.append(frame.axes([(1e9, "1 GHz"), (1e10, "10 GHz"), (1e11, "100 GHz"), (1e12, "1 THz")],
                           decades(-25, -17, 2), "frequency ν", "u(ν), J m⁻³ Hz⁻¹"))  # fmt: skip
    nus = [10 ** (9 + k / 40) for k in range(0, 133)]
    body.append(line(frame, [(n, photons.planck_density(n, t)) for n in nus if photons.planck_density(n, t) > 1e-25],
                     "range", 2.4))  # fmt: skip
    body.append(line(frame, [(n, photons.rayleigh_jeans_density(n, t)) for n in nus
                             if photons.rayleigh_jeans_density(n, t) < 1e-17], "truth", 1.6, "5 3"))  # fmt: skip
    wien = [(n, 8 * math.pi * H * n**3 / C**3 * math.exp(-H * n / (K * t))) for n in nus]
    body.append(line(frame, [(n, w) for n, w in wien if w > 1e-25], AMBER, 1.4, "2 3"))
    peak = photons.peak_root().value * K * t / H
    body.append(segment(frame.x(peak), frame.y(1e-25), frame.x(peak), frame.y(photons.planck_density(peak, t)),
                        "ink-3", 1.0, "2 2"))  # fmt: skip
    body.append(text(frame.x(peak) + 4, frame.y(3e-25), f"peak {peak / 1e9:.1f} GHz", "start", "ink-2", 10))
    body.append(key(110, 70, [("range", "Planck"), ("truth", "Rayleigh–Jeans, kT a mode", "dash"),
                              (AMBER, "Wien's exponential", "dotted")]))  # fmt: skip
    return svg(640, 330, "black body spectra", "".join(body))


def planck_R():
    """Planck's own variable, R = −1/(d²S/dU²) of one resonator, against its energy U, both in units of
    hν and k: Wien's law gives R ∝ U, the long-wave measurements R ∝ U², and Planck's interpolation the sum."""
    frame = Frame(80, 40, 480, 250, (0, 3), (0, 6))
    body = [title(20, 18, "Planck's interpolation of October 1900, in his variable R")]
    body.append(frame.axes(ticks(0, 3, 0.5, digits=1), ticks(0, 6, 1), "resonator energy U, in units of hν",
                           "R = −1/(d²S/dU²), in units of (hν)²/k"))  # fmt: skip
    us = [k / 50 for k in range(0, 151)]
    body.append(line(frame, [(u, u) for u in us], AMBER, 1.8, "2 3"))
    body.append(line(frame, [(u, u * u) for u in us if u * u <= 6], "truth", 1.8, "5 3"))
    body.append(line(frame, [(u, u + u * u) for u in us if u + u * u <= 6], "range", 2.4))
    body.append(key(110, 70, [(AMBER, "Wien: R = U", "dotted"), ("truth", "Rubens and Kurlbaum: R = U²", "dash"),
                              ("range", "Planck: R = U + U²")]))  # fmt: skip
    return svg(640, 330, "Planck's R", "".join(body))


def stars_and_bars():
    """Four indistinguishable quanta in three cells: each arrangement is a row of four marks and two
    walls, and there are C(6, 2) = 15 of them; three are drawn."""
    body = [title(20, 18, "Four quanta in three cells: an arrangement is a row of marks and walls")]
    rows = (("●●|●|●", "2, 1, 1"), ("●●●●||", "4, 0, 0"), ("|●●|●●", "0, 2, 2"))
    for k, (pattern, counts) in enumerate(rows):
        y = 60 + 50 * k
        x = 60
        for ch in pattern:
            if ch == "●":
                body.append(f'<circle cx="{x}" cy="{y}" r="8" style="fill:#1d5fc8"/>')
                x += 24
            else:
                body.append(segment(x - 2, y - 16, x - 2, y + 16, "ink", 2.4))
                x += 14
        body.append(text(300, y + 4, f"cells hold {counts}", "start", "ink-2", 11))
    body.append(text(60, 220, "6 places, 2 of them walls: C(6, 2) = 15 arrangements in all", "start", "ink", 11))
    return svg(640, 240, "stars and bars", "".join(body))


def firas_instrument():
    """FIRAS in outline, after Mather et al. (1999): the sky horn, a Winston cone admitting a circle of the
    sky 7° across, with the external calibrator that can fill it; a polarizing Michelson interferometer of
    Martin and Puplett's form whose second input is an internal reference; detectors; everything at 1.5 K
    in a dewar of superfluid helium under a conical sunshade. Schematic, not to scale."""
    body = [title(20, 18, "FIRAS in outline (schematic, after Mather et al. 1999)")]
    body.append(f'<rect x="40" y="70" width="560" height="200" rx="14" style="fill:#eef3fb;stroke:#5a6470"/>')
    body.append(text(590, 262, "1.5 K, superfluid helium", "end", "ink-2", 10))
    # sky horn
    body.append(f'<polygon points="90,70 150,70 135,150 105,150" style="fill:#fff;stroke:#333"/>')
    body.append(text(120, 168, "sky horn", "middle", "ink-2", 10))
    body.append(segment(70, 40, 120, 70, "ink-3", 1.0, "3 3") + segment(170, 40, 120, 70, "ink-3", 1.0, "3 3"))
    body.append(text(120, 38, "sky, 7° across", "middle", "ink-2", 10))
    # calibrator
    body.append(f'<polygon points="200,40 260,40 245,62 215,62" style="fill:#e8e2d0;stroke:#6b6455"/>')
    body.append(text(230, 34, "external calibrator", "middle", "ink-2", 10))
    body.append(arrow(200, 52, -40, 18, "ink-2", 1.2, 5))
    body.append(text(268, 56, "swings in to fill the horn", "start", "ink-2", 9))
    # reference
    body.append(f'<rect x="96" y="200" width="48" height="30" style="fill:#e8e2d0;stroke:#6b6455"/>')
    body.append(text(120, 248, "internal reference", "middle", "ink-2", 10))
    # interferometer
    body.append(f'<rect x="250" y="110" width="200" height="110" style="fill:#fff;stroke:#333"/>')
    body.append(text(350, 160, "polarizing Michelson", "middle", "ink", 11))
    body.append(text(350, 176, "interferometer (Martin–Puplett)", "middle", "ink-2", 10))
    body.append(arrow(135, 130, 112, 0, "range", 1.6) + arrow(144, 215, 103, -20, "range", 1.6))
    body.append(f'<rect x="500" y="110" width="60" height="40" style="fill:#fff;stroke:#333"/>')
    body.append(f'<rect x="500" y="170" width="60" height="40" style="fill:#fff;stroke:#333"/>')
    body.append(text(530, 134, "detector", "middle", "ink-2", 9) + text(530, 194, "detector", "middle", "ink-2", 9))
    body.append(arrow(450, 140, 48, -8, "range", 1.4) + arrow(450, 190, 48, 0, "range", 1.4))
    body.append(text(350, 296, "the instrument records the difference of sky (or calibrator) and reference",
                     "middle", "ink-2", 10))  # fmt: skip
    return svg(640, 310, "FIRAS outline", "".join(body))


def firas_spectrum():
    """The 43 frequencies of FIRAS with Planck's law at Fixsen's temperature and Rayleigh and Jeans's line,
    intensity in MJy/sr against frequency in cm⁻¹."""
    t = temperature()[0]
    rows = firas()
    frame = Frame(80, 40, 480, 250, (0, 23), (0, 420))
    body = [title(20, 18, "The cosmic background's spectrum, COBE FIRAS")]
    body.append(frame.axes(ticks(0, 22, 2), ticks(0, 400, 100), "frequency, cm⁻¹ (1 cm⁻¹ = 29.98 GHz)",
                           "intensity, MJy/sr"))  # fmt: skip
    ws = [k / 10 for k in range(1, 231)]
    body.append(line(frame, [(w, intensity(w * 100 * C, t)) for w in ws], "range", 2.0))
    rj = [(w, C / (4 * math.pi) * photons.rayleigh_jeans_density(w * 100 * C, t) / MJY_SR) for w in ws]
    body.append(line(frame, [(w, v) for w, v in rj if v <= 420], "truth", 1.6, "5 3"))
    body.append(dots(frame, [(f, i) for f, i, _, _, _ in rows], "ink", 2.6))
    body.append(key(340, 70, [("ink", "FIRAS, 43 frequencies", "dot"), ("range", f"Planck at {t} K"),
                              ("truth", "Rayleigh–Jeans", "dash")]))  # fmt: skip
    return svg(640, 330, "FIRAS spectrum", "".join(body))


def firas_residuals():
    """The residuals of the spectrum from a black body of 2.725 K, each with its standard uncertainty,
    beside the shape a shift of temperature makes, (∂B/∂T) δT at the fitted δT. The axis is cut at
    ±150 kJy/sr; the last point, −432 ± 282 kJy/sr at 21.33 cm⁻¹, lies below it."""
    from book_figures.ch0_marks import clipped

    rows = firas()
    dt, *_ = residual_fit()
    frame = Frame(80, 40, 480, 230, (0, 23), (-150, 150))
    body = [title(20, 18, "What remains: FIRAS minus a black body at 2.725 K")]
    body.append(frame.axes(ticks(0, 22, 2), ticks(-150, 150, 50), "frequency, cm⁻¹", "residual, kJy/sr"))
    marks = [segment(frame.x(0), frame.y(0), frame.x(23), frame.y(0), "ink-3", 1.0)]
    for f, _, r, s, _ in rows:
        marks.append(bar(frame, f, r - s, r + s, "range", 1.2, 2.5))
    marks.append(dots(frame, [(f, r) for f, _, r, _, _ in rows], "range", 2.8))
    ws = [k / 10 for k in range(20, 222)]
    marks.append(line(frame, [(w, dbdt(w * 100 * C, BASE_T) * 1e3 * dt) for w in ws], "truth", 1.6, "5 3"))
    body.append(clipped(frame, "firas-residuals", "".join(marks)))
    body.append(arrow(frame.x(21.33), frame.y(-120), 0, 22, "range", 1.4, 5))
    body.append(text(frame.x(21.1), frame.y(-100), "−432 ± 282", "end", "ink-2", 9))
    body.append(key(330, 66, [("range", "residual ± one σ", "dot"),
                              ("truth", f"(∂B/∂T) δT, δT = {dt * 1e6:.2f} µK", "dash")]))  # fmt: skip
    body.append(text(320, 300, f"the peak brightness is {peak_intensity():.0f} MJy/sr: 50 kJy/sr is "
                     f"{50 / (peak_intensity() * 1e3) * 1e6:.0f} parts per million of it", "middle", "ink-2", 10))  # fmt: skip
    return svg(640, 320, "FIRAS residuals", "".join(body))
