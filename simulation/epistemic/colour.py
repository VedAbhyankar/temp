"""The colour a spectrum makes: spectra of emitters and surfaces, their Doppler shift, and the colour an eye sees,
through the CIE 1931 colour-matching functions to sRGB. Standard library only; the films read it (viz/film/seen.py).

A spectrum here is the spectral radiance L_nu(nu) in W m^-2 sr^-1 Hz^-1, a function of the frequency in Hz.

- Emitters: Planck's black body, L_nu = (c / 4 pi) u(nu, T), u from physics/quantum/statistics/photons.py
  (planck_density), scaled by a stated emissivity.
- Surfaces: a Lambertian reflector of reflectance R(lambda) under an irradiance E_nu reflects L_nu = R E_nu / pi.
- The Doppler shift: light that leaves a source at frequency nu arrives at nu' = D nu, D the Doppler factor. I_nu / nu^3
  is invariant along a ray (Liouville; Rybicki and Lightman, Radiative Processes in Astrophysics, 1979, section 4.9), so
  the radiance seen is L'_nu'(nu') = D^3 L_nu(nu' / D). Every wavelength moves to lambda / D and the whole spectrum
  scales by D^3: the colour and the brightness both follow from D, with no blend and no clamp.
- The eye: X, Y, Z = integral of L_lambda(lambda) times x-bar, y-bar, z-bar d lambda, over 360 nm to 830 nm in steps of
  1 nm (the CIE table, simulation/datasets/files/CIE_xyz_1931_2deg_2026-12-25.csv, doi:10.25039/CIE.DS.xvudnb9b), with
  L_lambda = L_nu c / lambda^2. Light outside 360 nm to 830 nm is not seen.
- To the screen: linear sRGB by the matrix of IEC 61966-2-1:1999 (the D65 white), an exposure (one number a film
  states), then the sRGB transfer function. A channel above 1 or below 0 lies outside the display's gamut: it is
  clipped there, and clipped() counts the share so a film can say where.

The reflectance of a surface named by a colour is a picture: reflectance_of(rgb) builds a smooth R(lambda) from three
broad bands (centres 465, 545 and 610 nm), each weighted by one channel of the colour; this curve is stated as a model.
"""

import math
from pathlib import Path

from physics.quantum.statistics.photons import planck_density

C = 299792458.0  # m/s, exact (SI 2019)
TABLE = Path(__file__).resolve().parents[1] / "datasets" / "files" / "CIE_xyz_1931_2deg_2026-12-25.csv"
SRGB_FROM_XYZ = ((3.2406, -1.5372, -0.4986), (-0.9689, 1.8758, 0.0415), (0.0557, -0.2040, 1.0570))  # IEC 61966-2-1
BANDS = ((610.0, 45.0), (545.0, 40.0), (465.0, 35.0))  # nm: the centres and widths of reflectance_of's three bands

_cmf = None


def colour_matching():
    """[(lambda in m, x-bar, y-bar, z-bar)] from the CIE table, 1 nm apart."""
    global _cmf
    if _cmf is None:
        rows = []
        for line in TABLE.read_text(encoding="utf-8").split():
            parts = line.split(",")
            if len(parts) == 4:
                rows.append((float(parts[0]) * 1e-9, float(parts[1]), float(parts[2]), float(parts[3])))
        _cmf = rows
    return _cmf


def black_body(temperature, emissivity=1.0):
    """The spectrum of a black body at `temperature` (K), times a grey emissivity: L_nu = emissivity c u / (4 pi)."""
    if temperature <= 0.0 or emissivity < 0.0:
        raise ValueError(f"a black body needs T > 0 and an emissivity >= 0; got {temperature}, {emissivity}")
    return lambda nu: emissivity * C / (4.0 * math.pi) * planck_density(nu, temperature)


def reflectance_of(rgb):
    """R(lambda) (lambda in m) of a surface drawn in colour rgb (each 0 to 1): three broad bands, at most 1 (a picture)."""
    weights = tuple(min(1.0, max(0.0, c)) for c in rgb)

    def r(lam):
        nm = lam * 1e9
        value = sum(w * math.exp(-0.5 * ((nm - mu) / s) ** 2) for w, (mu, s) in zip(weights, BANDS))
        return min(1.0, value + 0.04 * sum(weights) / 3.0)

    return r


def reflected(reflectance, irradiance):
    """A Lambertian reflector's spectrum: L_nu = R(lambda) E_nu / pi, E_nu the irradiance per Hz (W m^-2 Hz^-1)."""
    return lambda nu: reflectance(C / nu) * irradiance(nu) / math.pi


def filtered(spectrum, transmission):
    """A spectrum through a filter of transmission T(lambda)."""
    return lambda nu: transmission(C / nu) * spectrum(nu)


def seen_xyz(spectrum, d=1.0):
    """(X, Y, Z) in W m^-2 sr^-1 of a spectrum seen with Doppler factor d: L'_nu'(nu') = d^3 L_nu(nu' / d)."""
    if d <= 0.0:
        raise ValueError(f"a Doppler factor is positive; got {d}")
    x = y = z = 0.0
    step = 1e-9
    for lam, xb, yb, zb in colour_matching():
        nu = C / lam
        radiance = d**3 * spectrum(nu / d) * C / (lam * lam)  # L'_lambda' at the seen wavelength
        x += radiance * xb * step
        y += radiance * yb * step
        z += radiance * zb * step
    return x, y, z


def linear_srgb(xyz):
    """Linear sRGB of (X, Y, Z), unclipped."""
    return tuple(sum(m * v for m, v in zip(row, xyz)) for row in SRGB_FROM_XYZ)


def encode(value):
    """The sRGB transfer function of one linear channel in [0, 1]."""
    return 12.92 * value if value <= 0.0031308 else 1.055 * value ** (1.0 / 2.4) - 0.055


def display(xyz, exposure):
    """The displayed colour (each 0 to 1, sRGB-encoded) of (X, Y, Z) times `exposure`, and whether it clipped."""
    rgb = linear_srgb(tuple(exposure * v for v in xyz))
    out = any(c > 1.0 or c < 0.0 for c in rgb)
    return tuple(encode(min(1.0, max(0.0, c))) for c in rgb), out


class Table:
    """seen_xyz of one spectrum on a grid of Doppler factors from 1/32 to 32, read by interpolation in log D
    (2049 points: the step in ln D is 3.4e-3, so a colour between points is within 0.3 % of the computed one)."""

    LOW, HIGH, POINTS = 1.0 / 32.0, 32.0, 2049

    def __init__(self, spectrum):
        a, b = math.log(self.LOW), math.log(self.HIGH)
        self.step = (b - a) / (self.POINTS - 1)
        self.a = a
        self.spectrum = spectrum
        self.values = {}

    def _at(self, k):
        if k not in self.values:
            self.values[k] = seen_xyz(self.spectrum, math.exp(self.a + k * self.step))
        return self.values[k]

    def __call__(self, d):
        if not self.LOW <= d <= self.HIGH:
            return seen_xyz(self.spectrum, d)
        u = (math.log(d) - self.a) / self.step
        k = min(int(u), self.POINTS - 2)
        f = u - k
        p, q = self._at(k), self._at(k + 1)
        return tuple(x + f * (y - x) for x, y in zip(p, q))
