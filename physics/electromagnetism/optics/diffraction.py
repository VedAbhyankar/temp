"""Diffraction by scalar wave theory: slits, edges, round holes and discs.

Every point of a wavefront is the source of a wavelet (Huygens), and the field beyond an
aperture is the sum of the wavelets from its open parts with their phases (Fresnel).
Light is treated as one scalar wave, its polarization set aside (A11.70). The closed forms
(Fraunhofer's patterns, the on-axis field of a disc or a hole, Fresnel's integrals) carry
proven ranges; the integral over an aperture at any point is summed by Gauss-Legendre
panels, its error estimated from a run with twice the panels.

Derivation: docs/notes/tier_notes/tier11d.md, "The spot that should not be there".
"""

TIER = (11, "d")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, METRE, Quantity, require, sqrt
from mathematics.special import trigonometric as functions
from mathematics.geometry.complex_numbers import ONE, Complex, expi
from physics.electromagnetism.optics.interference import sinc, wavenumber

SERIES_REACH = 3.0  # Fresnel's integrals by their series up to |u| = 3, by DLMF 7.12 beyond


# --- Fresnel's integrals ---------------------------------------------------------------------


def fresnel_integrals(u):
    """(C(u), S(u)) = the integrals from 0 to u of cos(pi t^2 / 2) and sin(pi t^2 / 2) (A11.70).

    Up to |u| = 3 by their power series, each stopped where its terms fall below 1e-20 and
    bounded by the first left out. Beyond, by the auxiliary functions f and g of NIST's DLMF,
    7.12.2 and 7.12.3, whose remainders are at most their first terms left out (DLMF 7.12(ii)):

        C = 1/2 + f sin(pi u^2 / 2) - g cos(pi u^2 / 2)
        S = 1/2 - f cos(pi u^2 / 2) - g sin(pi u^2 / 2)
    """
    require(u, DIMENSIONLESS, "Fresnel's variable")
    if u.value < 0.0:
        c, s = fresnel_integrals(-u)
        return -c, -s
    if u.value + u.radius <= SERIES_REACH:
        return _series(u)
    return _asymptotic(u)


def _series(u):
    """C and S from their power series about 0."""
    x = Quantity(u.value)
    half_pi = functions.HALF_PI
    a = half_pi * x * x  # pi u^2 / 2
    c_term, s_term = x, x * a / 3.0
    c_total, s_total = c_term, s_term
    c_power, s_power = x, x * a  # u (pi u^2/2)^(2k) and u (pi u^2/2)^(2k+1), with the factorials
    k = 0
    while True:
        k += 1
        c_power = -c_power * a * a / float((2 * k - 1) * (2 * k))
        s_power = -s_power * a * a / float((2 * k) * (2 * k + 1))
        c_term, s_term = c_power / float(4 * k + 1), s_power / float(4 * k + 3)
        falling = 2 * k > a.value
        if falling and abs(c_term).upper < 1e-20 and abs(s_term).upper < 1e-20:
            break
        c_total, s_total = c_total + c_term, s_total + s_term
    c_total, s_total = c_total.widened_by(abs(c_term)), s_total.widened_by(abs(s_term))
    if u.radius:  # |C'| = |cos| <= 1, |S'| <= 1
        c_total = c_total.widened_by(Quantity(u.radius))
        s_total = s_total.widened_by(Quantity(u.radius))
    return c_total, s_total


def _asymptotic(u):
    """C and S from DLMF's auxiliary functions f and g, each summed while its terms fall."""
    x = Quantity(u.value)
    pz2 = functions.PI * x * x  # pi u^2
    lead = 1.0 / (functions.PI * x)
    f, g = Quantity(0.0), Quantity(0.0)
    f_term, g_term = lead, lead / pz2
    m = 0
    while True:
        next_f = -f_term * float((4 * m + 1) * (4 * m + 3)) / (pz2 * pz2)
        next_g = -g_term * float((4 * m + 3) * (4 * m + 5)) / (pz2 * pz2)
        f, g = f + f_term, g + g_term
        m += 1
        rising = abs(next_f).value > abs(f_term).value or abs(next_g).value > abs(g_term).value
        f_term, g_term = next_f, next_g
        if rising or (abs(f_term).upper < 1e-20 and abs(g_term).upper < 1e-20) or m > 60:
            break
    bound = abs(f_term) + abs(g_term)  # DLMF 7.12(ii): each remainder within its next term
    angle = pz2 * 0.5
    sn, cs = functions.sin(angle), functions.cos(angle)
    c = (f * sn - g * cs + 0.5).widened_by(bound)
    s = (0.5 - f * cs - g * sn).widened_by(bound)
    if u.radius:
        c, s = c.widened_by(Quantity(u.radius)), s.widened_by(Quantity(u.radius))
    return c, s


def fresnel_variable(offset, wavelength, distance):
    """v = x sqrt(2 / (lambda z)): a lateral distance x in Fresnel's units at distance z."""
    scale = sqrt(2.0 / (require(wavelength, METRE, "a wavelength") * distance))
    return require(offset, METRE, "an offset") * scale


def edge(offset, wavelength, distance):
    """The intensity beside a straight edge, over the open wave's (A11.70):

        I/I0 = ((C(v) + 1/2)^2 + (S(v) + 1/2)^2) / 2,  v = x sqrt(2 / (lambda z))

    x is measured from the edge's geometric shadow, positive into the light. A quarter of
    the open intensity reaches the shadow's line; the light's side fringes."""
    c, s = fresnel_integrals(fresnel_variable(offset, wavelength, distance))
    return ((c + 0.5) * (c + 0.5) + (s + 0.5) * (s + 0.5)) * 0.5


def slit(width, offset, wavelength, distance):
    """The intensity at `offset` across from the middle of a slit of `width` lit by a plane
    wave, `distance` behind it, over the open wave's, by Fresnel's integrals (A11.70):

        I/I0 = ((C(v2) - C(v1))^2 + (S(v2) - S(v1))^2) / 2,  v = (x' - x) sqrt(2 / (lambda z))
    """
    half = require(width, METRE, "a slit's width") * 0.5
    c1, s1 = fresnel_integrals(fresnel_variable(-half - offset, wavelength, distance))
    c2, s2 = fresnel_integrals(fresnel_variable(half - offset, wavelength, distance))
    dc, ds = c2 - c1, s2 - s1
    return (dc * dc + ds * ds) * 0.5


def fresnel_number(aperture, wavelength, distance):
    """F = a^2 / (lambda L): many wavelengths of path across the aperture's half-width a
    when F >> 1, where rays hold; Fraunhofer's far field when F << 1 (A11.60, A11.70)."""
    a = require(aperture, METRE, "an aperture's half-width")
    return a * a / (require(wavelength, METRE, "a wavelength") * distance)


# --- round apertures and obstacles --------------------------------------------------------


def airy_pattern(radius, wavelength, theta):
    """A round hole of radius a in Fraunhofer's limit, I/I0 = (2 J1(x) / x)^2,
    x = k a sin(theta) (A11.70); the first dark ring at x = 3.8317."""
    x = wavenumber(wavelength) * require(radius, METRE, "a radius") * functions.sin(theta)
    if abs(x).upper < 0.5:  # 2 J1(x)/x = 1 - x^2/8 + x^4/192 - ..., the next term bounding
        x2 = x * x
        ratio = (1.0 - x2 / 8.0 + x2 * x2 / 192.0).widened_by(x2 * x2 * x2 / 9216.0)
    else:
        ratio = functions.bessel_j(1, x) * 2.0 / x
    return ratio * ratio


def first_dark_ring(diameter, wavelength):
    """sin(theta_1) = j_1 lambda / (pi D), j_1 = 3.8317 the first zero of J1: about
    1.22 lambda / D, Rayleigh's limit of a round lens's resolution (A11.70)."""
    j1 = functions.bessel_zero(1, 3.83)
    ratio = j1 * require(wavelength, METRE, "a wavelength") / (functions.PI * diameter)
    return functions.asin(ratio)


def disc_on_axis(radius, distance):
    """On the axis a distance z behind an opaque disc of radius a lit by a plane wave, the
    intensity over the open wave's, by the Rayleigh-Sommerfeld integral, exact (A11.70):

        I/I0 = z^2 / (z^2 + a^2)

    Bright at every distance: the spot Poisson drew from Fresnel's theory as an absurdity
    and Arago saw. It is independent of the wavelength."""
    z, a = require(distance, METRE, "a distance"), require(radius, METRE, "a radius")
    return z * z / (z * z + a * a)


def hole_on_axis(radius, distance, wavelength):
    """On the axis behind a round hole, the intensity over the open wave's, exact (A11.70):

        U/U0 = 1 - (z / R) e^(i k (R - z)),  R = sqrt(z^2 + a^2)

    It swings between nearly 0 and nearly 4 as the hole holds an even or odd number of
    Fresnel's zones."""
    z, a = require(distance, METRE, "a distance"), require(radius, METRE, "a radius")
    reach = sqrt(z * z + a * a)
    field = ONE - expi((reach - z) * wavenumber(wavelength)) * (z / reach)
    return field.norm()


# --- the integral over an aperture, by panels ------------------------------------------------

_NODES = (  # Gauss-Legendre, 8 points on [-1, 1]
    (-0.9602898564975363, 0.1012285362903763),
    (-0.7966664774136267, 0.2223810344533745),
    (-0.5255324099163290, 0.3137066458778873),
    (-0.1834346424956498, 0.3626837833783620),
    (0.1834346424956498, 0.3626837833783620),
    (0.5255324099163290, 0.3137066458778873),
    (0.7966664774136267, 0.2223810344533745),
    (0.9602898564975363, 0.1012285362903763),
)


def _panels(f, low, high, count):
    """The integral of f from low to high by `count` Gauss-Legendre panels, in floats."""
    width, total = (high - low) / count, 0j
    for p in range(count):
        middle = low + (p + 0.5) * width
        for node, weight in _NODES:
            total += weight * f(middle + 0.5 * width * node)
    return total * 0.5 * width


def integrated(f, low, high, wavelength_scale):
    """The integral of a complex function of a float from low to high, with an estimate of
    its error: panels a tenth of `wavelength_scale` wide, then twice as many; the gap
    between the two runs is the estimate (A11.70). Returns (value, estimated error)."""
    count = max(4, int(math.ceil(10.0 * (high - low) / wavelength_scale)))
    coarse = _panels(f, low, high, count)
    fine = _panels(f, low, high, 2 * count)
    return fine, abs(fine - coarse) + 1e-15 * (abs(fine) + 1.0)


def line_aperture(openings, offset, distance, wavelength):
    """The field in a flat scene a distance z behind a straight screen with openings
    [(start, end)], lit by a plane wave at normal incidence, over the open wave's (A11.70).

        U = sqrt(k / (2 pi)) e^(-i pi/4) integral of (z/r) e^(i k r) / sqrt(r) dx',
        r = sqrt((x - x')^2 + z^2)

    The Rayleigh-Sommerfeld integral in two dimensions with Hankel's wave taken far from
    the aperture, kr >> 1. Returns a Complex whose ranges hold the panels' estimated error;
    the open wave's U is e^(ikz)."""
    z = require(distance, METRE, "a distance").value
    x = require(offset, METRE, "an offset").value
    lam = require(wavelength, METRE, "a wavelength").value
    k = 2.0 * math.pi / lam
    if k * z < 50.0:  # A11.70: Hankel's far form needs many wavelengths of distance
        raise ValueError(f"the screen is {z / lam:.3g} wavelengths away: kr >> 1 fails")
    front = math.sqrt(k / (2.0 * math.pi)) * _turn(-0.25 * math.pi)

    def wavelet(xp):
        r = math.hypot(x - xp, z)
        return (z / r) * _turn(k * r) / math.sqrt(r)

    total, error = 0j, 0.0
    for start, end in openings:
        a, b = require(start, METRE, "an opening's edge").value, end.value
        # a panel a tenth of the local fringe: the phase changes by at most k (b - a) across
        scale = lam * z / max(abs(x - a), abs(x - b), lam)
        value, estimate = integrated(wavelet, a, b, min(scale, lam * 50.0, b - a))
        total, error = total + value, error + estimate
    total *= front
    error *= abs(front)
    return Complex(
        Quantity(total.real, DIMENSIONLESS, error), Quantity(total.imag, DIMENSIONLESS, error)
    )


def round_obstacle(radius, offset, distance, wavelength):
    """The intensity a distance z behind an opaque disc of radius a, at a distance rho from
    the axis, over the open wave's, in Fresnel's approximation (A11.70):

        U = 1 - (k / (i z)) e^(i k rho^2 / 2z) integral from 0 to a of
                e^(i k r^2 / 2z) J0(k rho r / z) r dr

    the open wave less the light the disc's own area would pass. Returns a Quantity whose
    range holds the panels' estimated error and the approximation's bounded gap to the
    Rayleigh-Sommerfeld integral."""
    a = require(radius, METRE, "a radius").value
    z = require(distance, METRE, "a distance").value
    rho = require(offset, METRE, "an offset").value
    k = 2.0 * math.pi / require(wavelength, METRE, "a wavelength").value
    if k * rho * a / z > 25.0:  # A11.70: J0's series is summed for arguments up to 25
        raise ValueError("so far from the axis J0's argument passes 25: the pattern is not summed")

    def ring(r):
        return _turn(k * r * r / (2.0 * z)) * _j0(k * rho * r / z) * r

    zone = math.sqrt(z * 2.0 * math.pi / k)  # a Fresnel zone's radius scale
    value, estimate = integrated(ring, 0.0, a, min(zone, a))
    field = 1.0 - (k / (1j * z)) * _turn(k * rho * rho / (2.0 * z)) * value
    # Fresnel's approximation against the Rayleigh-Sommerfeld integral, bounded term by term with
    # s = a + rho, the farthest a wavelet's foot lies from the point's own: the phase k s^4/(8 z^3),
    # the obliquity and distance (z/R)^2 within s^2/z^2, the 1/(i k R) term (A11.70)
    s = a + rho
    paraxial = (
        k * k * a * a * s**4 / (16.0 * z**4)
        + k * a * a * s * s / (2.0 * z**3)
        + a * a / (2.0 * z * z)
    )
    spread = (k / z) * estimate + paraxial
    intensity = abs(field) ** 2
    return Quantity(intensity, DIMENSIONLESS, 2.0 * abs(field) * spread + spread * spread)


def _j0(x):
    """J0 in floats from its series, for the panels' integrand (|x| <= 25)."""
    half, term, total, k = 0.5 * x, 1.0, 1.0, 0
    while True:
        k += 1
        term *= -(half * half) / (k * k)
        total += term
        if abs(term) < 1e-17 and k > half:
            return total


def _turn(phase):
    """e^(i phase) as a float complex number, for the panels' integrands."""
    return complex(math.cos(phase), math.sin(phase))
