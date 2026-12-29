"""Waves from one source, split and brought together, add with the phase of their path
difference: Young's slits, gratings, Newton's rings and Michelson's interferometer.

Light here is monochromatic and coherent: its parts keep a fixed phase to one another, and
the field at a point is the sum of their phasors (A11.69). The intensity is |sum|^2 beside
the intensity of one part. The ranges are proven for each closed form; a pattern sampled
along a screen is a set of such values.

Derivation: docs/notes/tier_notes/tier11d.md, "Two slits" and "Newton's rings".
"""

TIER = (11, "d")  # the tier that introduced this module

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    IndeterminateError,
    Quantity,
    require,
    sqrt,
)
from mathematics.special import trigonometric as functions
from mathematics.geometry.complex_numbers import ZERO, expi

SPREADING = {"plane": 0, "cylindrical": 1, "spherical": 2}  # a wave's amplitude ~ r^(-k/2)


def wavenumber(wavelength):
    """k = 2 pi / lambda."""
    return functions.TWO_PI / require(wavelength, METRE, "a wavelength")


def phase_of_path(length, wavelength):
    """The phase a wave gathers along an optical path: 2 pi L / lambda (A11.69)."""
    return require(length, METRE, "an optical path") * wavenumber(wavelength)


def field_at(sources, at, wavelength, spreading="plane", reference=None):
    """The phasor sum at `at` of coherent sources, each (place, amplitude) (A11.69):

        U = sum of a_j e^(i k r_j) (reference / r_j)^(s/2)

    spreading: "plane" (s = 0), "cylindrical" from a line across a flat scene (s = 1), or
    "spherical" from a point (s = 2); reference: the distance at which an amplitude is a_j."""
    if spreading not in SPREADING:  # A11.69
        raise ValueError(f"a wave spreads as one of {tuple(SPREADING)}, not {spreading!r}")
    k, total = wavenumber(wavelength), ZERO
    for place, amplitude in sources:
        r = (at - place).magnitude()
        term = expi(r * k) * amplitude
        if SPREADING[spreading]:
            ratio = reference / r
            weight = sqrt(ratio) if spreading == "cylindrical" else ratio
            term = term * weight
        total = total + term
    return total


def sinc(x):
    """sin(x)/x, 1 at x = 0; near zero by its series, 1 - x^2/6 + x^4/120, the next term
    x^6/5040 bounding the rest."""
    require(x, DIMENSIONLESS, "an angle")
    if abs(x).upper < 0.5:
        x2 = x * x
        return (1.0 - x2 / 6.0 + x2 * x2 / 120.0).widened_by(x2 * x2 * x2 / 5040.0)
    return functions.sin(x) / x


def single_slit(width, wavelength, theta):
    """Fraunhofer's single slit, I/I0 = sinc^2(pi a sin(theta) / lambda) (A11.70)."""
    beta = functions.PI * require(width, METRE, "a slit's width") * functions.sin(theta)
    beta = beta / require(wavelength, METRE, "a wavelength")
    s = sinc(beta)
    return s * s


def double_slit(separation, width, wavelength, theta):
    """Two slits in Fraunhofer's limit (A11.69, A11.70):

        I/I0 = cos^2(pi d sin(theta) / lambda) sinc^2(pi a sin(theta) / lambda)

    d: the distance between the slits' centres; a: each slit's width (zero for lines)."""
    return grating(2, separation, width, wavelength, theta)


def grating(slits, separation, width, wavelength, theta):
    """N slits a distance d apart, each a wide, in Fraunhofer's limit (A11.69, A11.70):

        I/I0 = (sin(N psi) / (N sin psi))^2 sinc^2(pi a sin(theta) / lambda),
        psi = pi d sin(theta) / lambda

    I0 is the intensity at theta = 0. Where sin(psi) may be zero, at a principal maximum,
    the array's factor is summed term by term."""
    if slits < 1:
        raise ValueError("a grating has at least one slit")
    sine = functions.sin(theta)
    psi = functions.PI * require(separation, METRE, "a slit separation") * sine / wavelength
    s = functions.sin(psi)
    if abs(s).lower > 0.0:
        array = functions.sin(psi * float(slits)) / (s * float(slits))
        array = array * array
    else:
        total = ZERO
        for j in range(slits):
            total = total + expi(psi * (2.0 * j))
        array = total.norm() / float(slits * slits)
    if width.value == 0.0 and width.radius == 0.0:
        return array
    return array * single_slit(width, wavelength, theta)


def orders(separation, wavelength):
    """Every order m of a grating, with its angle: sin(theta_m) = m lambda / d (A11.69).

    Returns [(m, theta_m)] for each m with |m lambda / d| surely below 1."""
    ratio = require(wavelength, METRE, "a wavelength") / require(separation, METRE, "d")
    found, m = [], 0
    while (ratio * float(m)).upper < 1.0:
        theta = functions.asin(ratio * float(m))
        found += [(m, theta)] if m == 0 else [(-m, -theta), (m, theta)]
        m += 1
    return sorted(found, key=lambda pair: pair[0])


def resolving_power(slits, order):
    """lambda / delta lambda = m N: the least difference of wavelength a grating of N lit
    slits separates in order m (Rayleigh's criterion)."""
    return Quantity(float(abs(order) * slits))


def fringe_positions(separation, wavelength, distance, count):
    """The bright fringes of two slits on a flat screen `distance` away (A11.69):

    y_m = L tan(asin(m lambda / d)),  m = 0, 1, ..., count - 1"""
    found = []
    for m, theta in orders(separation, wavelength):
        if 0 <= m < count:
            found.append(require(distance, METRE, "a distance") * functions.tan(theta))
    return found


def michelson(path_difference, wavelength):
    """The share of the light leaving a Michelson interferometer toward its detector, two
    equal beams whose round trips differ by `path_difference` (A11.69):

        I/I_max = (1 + cos(2 pi delta / lambda)) / 2 = cos^2(pi delta / lambda)"""
    c = functions.cos(phase_of_path(path_difference, wavelength) * 0.5)
    return c * c


def ether_fringe_shift(arm, speed, wavelength, light_speed):
    """The fringe shift an ether wind predicts when Michelson's interferometer turns through a
    right angle, its arms of length L, the Earth moving at v through a still ether (A11.69):

        delta N = (4 L / lambda) (1 / (1 - beta^2) - 1 / sqrt(1 - beta^2)),  beta = v / c

    The arm along the wind takes 2L/c / (1 - beta^2) there and back, the arm across it
    2L/c / sqrt(1 - beta^2); turning swaps them. To lowest order delta N = 2 L beta^2 / lambda."""
    beta = require(speed, METRE / SECOND, "a speed") / require(light_speed, METRE / SECOND, "c")
    square = beta * beta
    if square.upper >= 1.0:  # A11.69: the round trip along the wind never ends at v >= c
        raise ValueError("an ether wind at or past c: the light along the arm never returns")
    along, across = 1.0 / (1.0 - square), 1.0 / sqrt(1.0 - square)
    return require(arm, METRE, "an arm") * 4.0 / wavelength * (along - across)


def fringes_counted(displacement, wavelength):
    """The bright fringes that pass as one mirror moves by d: 2 d / lambda, each a half
    wavelength of mirror travel (A11.69)."""
    return require(displacement, METRE, "a displacement") * 2.0 / wavelength


def coherence_length(wavelength, spread):
    """lambda^2 / delta lambda: the path difference over which light of spectral width
    delta lambda keeps its fringes."""
    return require(wavelength, METRE, "a wavelength") ** 2 / require(spread, METRE, "a spread")


def gap_under_a_lens(radius_of_curvature, distance):
    """The air gap between a spherical lens surface and the flat it rests on, at a distance
    r from the contact point: R - sqrt(R^2 - r^2), exact."""
    R = require(radius_of_curvature, METRE, "a radius of curvature")
    r = require(distance, METRE, "a distance from the centre")
    inside = R * R - r * r
    if inside.lower < 0.0:  # beyond the lens's own radius there is no surface
        raise IndeterminateError(f"r = {r} reaches past the surface's radius {R}")
    return R - sqrt(inside)


def newtons_ring(order, radius_of_curvature, wavelength, bright):
    """The radius of Newton's ring of `order` in reflected light (A11.69):

        dark:   r_m = sqrt(m lambda R)          (the centre, m = 0, is dark)
        bright: r_m = sqrt((m - 1/2) lambda R)

    from the gap t = r^2 / (2R) and the half-wave flip at the lower glass, to first order in
    t/R; gap_under_a_lens gives the exact gap."""
    m = float(order) - (0.5 if bright else 0.0)
    if m < 0.0:
        raise ValueError("ring orders start at 0 for dark rings, at 1 for bright ones")
    return sqrt(Quantity(m) * require(wavelength, METRE, "a wavelength") * radius_of_curvature)


def cherenkov_angle(n, beta):
    """The half-angle between a charge's path and the cone of light it leaves moving at
    v = beta c through a medium of index n, faster than light there (A11.69):

        cos(theta) = 1 / (n beta)

    The wavelets from each point of the path add in phase on the cone, Huygens's construction.
    Refused where n beta <= 1: no cone forms below the medium's speed of light."""
    ratio = 1.0 / (require(n, DIMENSIONLESS, "n") * require(beta, DIMENSIONLESS, "beta"))
    if ratio.upper >= 1.0:  # A11.69: below c/n the wavelets never add in phase
        raise ValueError("the charge moves slower than light in the medium: no cone")
    return functions.acos(ratio)
