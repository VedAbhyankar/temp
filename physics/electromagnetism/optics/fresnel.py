"""Light at a flat boundary between two media: Snell's law and Fresnel's equations.

Every function is a closed form in the engine's arithmetic, its range proven (A11.57).
Medium 1 holds the incident light, medium 2 the transmitted; n is a refractive index and
mu a relative permeability, 1 for glass, water and air. The angle is measured from the
normal. s-light has its E across the plane of incidence, p-light in it.

Derivation: docs/notes/tier_notes/tier11d.md, "Crests that keep in step" and "Fresnel's
coefficients".
"""

TIER = (11, "d")  # the tier that introduced this module

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    IndeterminateError,
    Quantity,
    require,
    sqrt,
)
from mathematics.special import trigonometric as functions
from mathematics.geometry.complex_numbers import Complex, sqrt as complex_sqrt

POLARIZATIONS = ("s", "p", "unpolarized")


class TotalReflection(ValueError):
    """No refracted wave keeps in step along the surface: the light reflects wholly (A11.57)."""


def _index(n, role):
    if isinstance(n, Complex):
        return n
    return require(n if isinstance(n, Quantity) else Quantity(n), DIMENSIONLESS, role)


def sine_refracted(n1, n2, theta1):
    """sin(theta2) = n1 sin(theta1) / n2, Snell's law (A11.57)."""
    return _index(n1, "an index n1") * functions.sin(theta1) / _index(n2, "an index n2")


def snell(n1, n2, theta1):
    """The refracted angle, theta2 = asin(n1 sin(theta1) / n2) (A11.57).

    Past the critical angle it raises TotalReflection; at the critical angle within the
    ranges it is undecided, and refused."""
    s = sine_refracted(n1, n2, theta1)
    if abs(s).lower > 1.0:  # A11.57: no refracted wave keeps in step along the surface
        raise TotalReflection(
            f"sin(theta2) = {s.value:.6g} > 1: past the critical angle, the light reflects "
            "wholly (A11.57)"
        )
    if abs(s).upper > 1.0:  # A11.57: the critical angle lies within the ranges
        raise IndeterminateError(f"sin(theta2) = {s} may reach 1: at the critical angle")
    return functions.asin(s)


def critical_angle(n1, n2):
    """asin(n2/n1), from the denser medium 1; refused unless n1 surely exceeds n2 (A11.57)."""
    ratio = _index(n2, "an index n2") / _index(n1, "an index n1")
    if ratio.upper >= 1.0:  # A11.57: total reflection needs the denser medium first
        raise ValueError(f"n2/n1 = {ratio.value:.6g}: a critical angle needs n1 > n2")
    return functions.asin(ratio)


def brewster_angle(n1, n2):
    """atan(n2/n1): the angle at which no p-light reflects (A11.57)."""
    return functions.atan(_index(n2, "an index n2") / _index(n1, "an index n1"))


def cosine_refracted(n1, n2, theta1):
    """cos(theta2) = sqrt(1 - sin^2(theta2)), complex past the critical angle (A11.57).

    Past it, cos(theta2) = +i sqrt(sin^2(theta2) - 1): the root whose wave dies away
    from the surface, e^(i k2 z cos theta2) = e^(-k2 z sqrt(sin^2 - 1))."""
    s = sine_refracted(n1, n2, theta1)
    return complex_sqrt(Complex(1.0 - s * s))


class Coefficients:
    """Fresnel's amplitude coefficients at one boundary, each a Complex (A11.57).

        r_s = (mu2 n1 c1 - mu1 n2 c2) / (mu2 n1 c1 + mu1 n2 c2)
        r_p = (mu1 n2 c1 - mu2 n1 c2) / (mu1 n2 c1 + mu2 n1 c2)
        t_s = 2 mu2 n1 c1 / (mu2 n1 c1 + mu1 n2 c2)
        t_p = 2 mu2 n1 c1 / (mu1 n2 c1 + mu2 n1 c2)

    c1 = cos(theta1), c2 = cos(theta2); at normal incidence r_s = (n1 - n2)/(n1 + n2)."""

    __slots__ = ("r_s", "r_p", "t_s", "t_p", "cos1", "cos2")

    def __init__(self, n1, n2, theta1, mu1=1.0, mu2=1.0):
        c1 = Complex(functions.cos(theta1))
        c2 = cosine_refracted(n1, n2, theta1)
        a, b = c1 * n1 * mu2, c2 * n2 * mu1  # s: mu2 n1 c1 and mu1 n2 c2
        c, d = c1 * n2 * mu1, c2 * n1 * mu2  # p: mu1 n2 c1 and mu2 n1 c2
        self.r_s, self.t_s = (a - b) / (a + b), a * 2.0 / (a + b)
        self.r_p, self.t_p = (c - d) / (c + d), a * 2.0 / (c + d)
        self.cos1, self.cos2 = c1, c2

    def r(self, polarization):
        return self.r_s if polarization == "s" else self.r_p

    def __repr__(self):
        return f"Coefficients(r_s={self.r_s}, r_p={self.r_p})"


def coefficients(n1, n2, theta1, mu1=1.0, mu2=1.0):
    """Fresnel's r_s, r_p, t_s, t_p at the boundary (A11.57)."""
    return Coefficients(_index(n1, "an index n1"), _index(n2, "an index n2"), theta1, mu1, mu2)


def reflectance(n1, n2, theta1, polarization="unpolarized", mu1=1.0, mu2=1.0):
    """The reflected share of the incident power, |r|^2; unpolarized light, the mean of
    s and p (A11.57)."""
    _checked(polarization)
    found = coefficients(n1, n2, theta1, mu1, mu2)
    if polarization == "unpolarized":
        return (found.r_s.norm() + found.r_p.norm()) * 0.5
    return found.r(polarization).norm()


def transmittance(n1, n2, theta1, polarization="unpolarized", mu1=1.0, mu2=1.0):
    """The transmitted share of the power, 1 - R across a boundary of two lossless media;
    zero past the critical angle, where no power crosses (A11.57)."""
    for n in (n1, n2):
        if isinstance(n, Complex):  # A11.57: an absorbing medium takes what is not reflected
            raise ValueError("an absorbing medium keeps part of the power: T is not 1 - R")
    s = sine_refracted(n1, n2, theta1)
    if abs(s).lower > 1.0:  # A11.57: past the critical angle no power crosses
        return Quantity(0.0)
    return 1.0 - reflectance(n1, n2, theta1, polarization, mu1, mu2)


def evanescent_depth(n1, n2, theta1, wavelength):
    """The distance in which the field beyond a totally reflecting surface falls e-fold:

        1 / kappa,  kappa = (2 pi / lambda) sqrt(n1^2 sin^2(theta1) - n2^2)

    lambda: the wavelength in vacuum. Refused short of the critical angle (A11.57)."""
    require(wavelength, METRE, "a wavelength")
    n1, n2 = _index(n1, "an index n1"), _index(n2, "an index n2")
    s = n1 * functions.sin(theta1)
    excess = s * s - n2 * n2
    if excess.lower <= 0.0:  # A11.57: short of the critical angle the wave travels on
        raise ValueError("short of the critical angle there is no evanescent field")
    return wavelength / (functions.TWO_PI * sqrt(excess))


def frustrated_transmission(n1, n2, theta1, gap, wavelength):
    """The share of s-light crossing a gap of index n2 and width d between two blocks of
    index n1, past the critical angle, where no ray crosses (A11.57):

        T = 1 / (1 + ((k1^2 + kappa^2) / (2 k1 kappa))^2 sinh^2(kappa d))

    k1 = (2 pi / lambda) n1 cos(theta1), the normal wavenumber in the block; kappa, the decay
    constant in the gap, 1 / evanescent_depth. The barrier formula of a particle that tunnels."""
    require(gap, METRE, "a gap")
    kappa = 1.0 / evanescent_depth(n1, n2, theta1, wavelength)
    k1 = functions.TWO_PI / wavelength * _index(n1, "an index n1") * functions.cos(theta1)
    ratio = (k1 * k1 + kappa * kappa) / (k1 * kappa * 2.0)
    stretch = functions.sinh(kappa * gap)
    return 1.0 / (1.0 + ratio * ratio * stretch * stretch)


def reflection_phases(n1, n2, theta1):
    """(phase of r_s, phase of r_p) in radians: past the critical angle |r| = 1 and the
    phases differ, the shift Fresnel's rhomb turns into a quarter wave (A11.57)."""
    found = coefficients(n1, n2, theta1)
    return found.r_s.phase(), found.r_p.phase()


def _checked(polarization):
    if polarization not in POLARIZATIONS:  # A11.57: s, p, or their incoherent mean
        raise ValueError(f"a polarization is one of {POLARIZATIONS}, not {polarization!r}")
