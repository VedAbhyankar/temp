"""Light through a stack of thin layers with parallel faces: films, coatings, gaps.

Each layer is a medium of index n and thickness d. The waves bouncing between its faces
add with the phase they gather, and the characteristic matrix of each layer carries the
field across it exactly for a plane wave of one wavelength (A11.68):

    M = [[cos b, -i sin b / Y], [-i Y sin b, cos b]],  b = (2 pi / lambda) n d cos(theta)

Y = n cos(theta) for s-light, cos(theta) / n for p-light. A soap film, Newton's air
wedge, an anti-reflection coating, a stack of quarter waves and two glass blocks with an
air gap across which light tunnels are all stacks. Airy's sum of the bounces in one
layer is given beside, the same answer by another road.

Derivation: docs/notes/tier_notes/tier11d.md, "Thin films" and "Light where no ray can go".
"""

TIER = (11, "d")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, METRE, Quantity, require
from mathematics.special import trigonometric as functions
from mathematics.geometry.complex_numbers import ONE, Complex, I, cos, expi, sin
from physics.electromagnetism.optics.fresnel import cosine_refracted


class Layer:
    """A layer of a stack: its index (a number, Quantity or Complex) and thickness, metres."""

    __slots__ = ("index", "thickness")

    def __init__(self, index, thickness):
        self.index = index if isinstance(index, (Quantity, Complex)) else Quantity(index)
        self.thickness = require(thickness, METRE, "a layer's thickness")
        if thickness.lower < 0.0:  # A11.68: a layer has a thickness of zero or more
            raise ValueError(f"a layer's thickness cannot be negative: {thickness}")

    def __repr__(self):
        return f"Layer(n={self.index}, d={self.thickness})"


class Response:
    """What a stack does to a plane wave: the amplitude coefficients r and t (Complex) and
    the shares of power R reflected and T transmitted (A11.68)."""

    __slots__ = ("r", "t", "reflectance", "transmittance")

    def __init__(self, r, t, reflectance, transmittance):
        self.r, self.t = r, t
        self.reflectance, self.transmittance = reflectance, transmittance

    def __repr__(self):
        return f"Response(R={self.reflectance}, T={self.transmittance})"


def _admittance(n, cosine, polarization):
    """Y = n cos(theta) for s-light, cos(theta)/n for p-light (A11.68)."""
    if polarization == "s":
        return cosine * n
    if polarization == "p":
        return cosine / n
    raise ValueError(f"a stack takes s- or p-light, not {polarization!r}")  # A11.68


def stack(incident, layers, substrate, theta, wavelength, polarization="s"):
    """The response of `layers`, between the incident medium and the substrate, to a plane
    wave at angle `theta` (in the incident medium) of vacuum wavelength `wavelength` (A11.68).

        r = ((m11 + m12 Y_s) Y_0 - (m21 + m22 Y_s)) / ((m11 + m12 Y_s) Y_0 + (m21 + m22 Y_s))
        t = 2 Y_0 / ((m11 + m12 Y_s) Y_0 + (m21 + m22 Y_s))
        R = |r|^2,  T = Re(Y_s) / Re(Y_0) |t|^2

    `polarization` "unpolarized" gives the mean of s and p, its r and t those of s."""
    require(wavelength, METRE, "a wavelength")
    if polarization == "unpolarized":
        s = stack(incident, layers, substrate, theta, wavelength, "s")
        p = stack(incident, layers, substrate, theta, wavelength, "p")
        return Response(
            s.r,
            s.t,
            (s.reflectance + p.reflectance) * 0.5,
            (s.transmittance + p.transmittance) * 0.5,
        )
    n0 = incident if isinstance(incident, (Quantity, Complex)) else Quantity(incident)
    y0 = _admittance(n0, Complex(functions.cos(theta)), polarization)
    k0 = functions.TWO_PI / wavelength
    m11, m12, m21, m22 = ONE, Complex(0.0), Complex(0.0), ONE
    for layer in layers:
        c = cosine_refracted(n0, layer.index, theta)
        y = _admittance(layer.index, c, polarization)
        b = c * layer.index * (k0 * layer.thickness)  # the phase across the layer
        cb, sb = cos(b), sin(b)
        a11, a12, a21, a22 = cb, -I * sb / y, -I * y * sb, cb
        m11, m12, m21, m22 = (
            m11 * a11 + m12 * a21,
            m11 * a12 + m12 * a22,
            m21 * a11 + m22 * a21,
            m21 * a12 + m22 * a22,
        )
    ys = _admittance(substrate, cosine_refracted(n0, substrate, theta), polarization)
    front, back = (m11 + m12 * ys) * y0, m21 + m22 * ys
    r = (front - back) / (front + back)
    t = y0 * 2.0 / (front + back)
    incoming = y0.re
    if incoming.lower <= 0.0:  # A11.68: the incident medium carries the wave in
        raise ValueError("the incident medium must carry the wave in: a real index, theta < 90°")
    passing = ys.re if ys.re.lower > 0.0 else Quantity(0.0)  # a wave dying away carries none
    return Response(r, t, r.norm(), passing / incoming * t.norm())


def airy_sum(r12, r23, phase):
    """One layer's reflection by Airy's sum of its bounces (A11.68):

        r = (r12 + r23 e^(2 i delta)) / (1 + r12 r23 e^(2 i delta))

    r12, r23: the Fresnel coefficients of its two faces; phase: delta, the phase gathered
    crossing it once, (2 pi / lambda) n d cos(theta)."""
    turn = expi(phase * 2.0)
    return (r12 + r23 * turn) / (r23 * r12 * turn + 1.0)


def airy_intensity(r12, r23, phase):
    """|r|^2 of Airy's sum for real coefficients, in floats, for sampling a curve (A11.68):

        R = (r12^2 + r23^2 + 2 r12 r23 cos(2 delta)) / (1 + r12^2 r23^2 + 2 r12 r23 cos(2 delta))

    the same sum as airy_sum, with no ranges: a curve's samples are plotted, and each figure
    quoted from a curve comes from stack or airy_sum with its range."""
    turn = math.cos(2.0 * phase)
    cross = 2.0 * r12 * r23 * turn
    return (r12 * r12 + r23 * r23 + cross) / (1.0 + r12 * r12 * r23 * r23 + cross)


def quarter_wave(index, wavelength):
    """The thickness of a quarter-wave layer at normal incidence, lambda / (4 n)."""
    return require(wavelength, METRE, "a wavelength") / (4.0 * require(index, DIMENSIONLESS, "n"))
