"""Guided light: a fibre that keeps light by total reflection, and metal plates that pass
only waves above a cutoff.

A ray inside a core of index n1 clad in n2 < n1 stays in while it meets the wall beyond the
critical angle; the rays that enter from outside at less than asin(NA / n0) are kept, NA =
sqrt(n1^2 - n2^2) (A11.76). The waves the core can hold are counted by V = (2 pi a / lambda) NA:
below the first zero of J0, 2.405, a round core holds one. Between two flat perfect conductors
a apart, a wave whose E lies along the plates must vanish at both: it fits only above the
frequency m c / (2a), and below it dies along the guide.

Derivation: docs/notes/tier_notes/tier11d.md, "Metal, cages and guides".
"""

TIER = (11, "d")  # the tier that introduced this module

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    Dimension,
    IndeterminateError,
    Quantity,
    require,
    sqrt,
)
from mathematics.special import trigonometric as functions

HERTZ = Dimension(time=-1)
METRE_PER_SECOND = Dimension(length=1, time=-1)


def _n(n):
    return require(n if isinstance(n, Quantity) else Quantity(float(n)), DIMENSIONLESS, "n")


def numerical_aperture(core, cladding):
    """NA = sqrt(n1^2 - n2^2), refused unless the core's index surely exceeds the cladding's
    (A11.76)."""
    n1, n2 = _n(core), _n(cladding)
    square = n1 * n1 - n2 * n2
    if square.lower <= 0.0:  # A11.76: a guide's core must be denser than its cladding
        raise ValueError(f"a core of {n1.value:g} in a cladding of {n2.value:g} guides nothing")
    return sqrt(square)


def acceptance_angle(core, cladding, outside=1.0):
    """The widest angle to the axis at which light entering the end is kept, asin(NA / n0);
    every angle, pi/2, where NA reaches n0 (A11.76)."""
    ratio = numerical_aperture(core, cladding) / _n(outside)
    if ratio.lower >= 1.0:
        return functions.HALF_PI
    if ratio.upper >= 1.0:  # A11.76: the half-angle is undecided at NA = n0
        raise IndeterminateError("NA reaches n0 within its range: the acceptance is undecided")
    return functions.asin(ratio)


def v_number(radius, wavelength, core, cladding):
    """V = (2 pi a / lambda) NA, the fibre's normalized frequency (A11.76)."""
    a, lam = require(radius, METRE, "a core radius"), require(wavelength, METRE, "a wavelength")
    return functions.TWO_PI * a / lam * numerical_aperture(core, cladding)


def single_mode(v):
    """Whether a round step-index core holds one mode: V below 2.405, the first zero of J0
    (A11.76). Undecided where V's range holds the zero."""
    edge = functions.bessel_zero(0, 2.4)
    if v.upper < edge.lower:
        return True
    if v.lower > edge.upper:
        return False
    raise IndeterminateError(f"V = {v} meets J0's first zero within its range (A11.76)")


def mode_count(v):
    """About V^2 / 2 modes in a round step-index core with V >> 1: an estimate (A11.76)."""
    return v * v * 0.5


def least_bend_radius(half_width, core, cladding):
    """The tightest bend, measured to the guide's middle, that still turns every ray running
    along it by total reflection (A11.76):

        R >= a (n1 + n2) / (n1 - n2)

    The ray hugging the inner wall meets the outer at sin(i) = (R - a)/(R + a), least of all."""
    n1, n2 = _n(core), _n(cladding)
    return require(half_width, METRE, "a half-width") * (n1 + n2) / (n1 - n2)


def plate_cutoff(separation, order, light_speed):
    """The lowest frequency of the order-m wave between two perfect conductors a apart, E along
    the plates: f_m = m c / (2a) (A11.76)."""
    a = require(separation, METRE, "a separation")
    return require(light_speed, METRE_PER_SECOND, "c") * float(order) / (a * 2.0)


def guided_speed(frequency, cutoff, light_speed):
    """The group speed of a guided wave above its cutoff, c sqrt(1 - (f_c / f)^2); refused at
    or below the cutoff, where the wave does not travel (A11.76)."""
    ratio = require(cutoff, HERTZ, "a cutoff") / require(frequency, HERTZ, "a frequency")
    square = 1.0 - ratio * ratio
    if square.lower <= 0.0:  # A11.76: below the cutoff the wave dies along the guide
        raise ValueError("at or below the cutoff the wave dies along the guide")
    return light_speed * sqrt(square)


def decay_length(frequency, cutoff, light_speed):
    """Below the cutoff, the distance along the guide in which the wave falls e-fold (A11.76):

    1 / kappa,  kappa = (2 pi / c) sqrt(f_c^2 - f^2)"""
    f, f_c = require(frequency, HERTZ, "a frequency"), require(cutoff, HERTZ, "a cutoff")
    square = f_c * f_c - f * f
    if square.lower <= 0.0:  # A11.76: above the cutoff the wave travels on
        raise ValueError("above the cutoff the wave travels: it has no decay length")
    return light_speed / (functions.TWO_PI * sqrt(square))
