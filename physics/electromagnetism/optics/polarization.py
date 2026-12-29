"""Polarization: the direction in which a light wave's E field swings, across the beam.

A steady beam's E is two phasors on two axes across it, Jones's vector (E_x, E_y) (A11.75).
A polarizer keeps the part along its axis: a 2 x 2 matrix. A wave plate delays one axis's
part by a phase. Malus's law, I = I0 cos^2(theta), is the polarizer's matrix acting on a beam
already polarized at theta to its axis. Unpolarized light is an even, incoherent mix of two
crossed states: each passes on its own and the intensities add.

Derivation: docs/notes/tier_notes/tier11d.md, "Polarization and Malus's law".
"""

TIER = (11, "d")  # the tier that introduced this module

from mathematics.core.quantity import Quantity
from mathematics.special import trigonometric as functions
from mathematics.geometry.complex_numbers import ONE, ZERO, Complex, expi

ROOT_HALF = functions.sin(functions.PI * 0.25)  # 1/sqrt(2), with its range


class Jones:
    """A beam's polarization and amplitude: E_x and E_y, each a Complex (A11.75)."""

    __slots__ = ("x", "y")

    def __init__(self, x, y):
        self.x = x if isinstance(x, Complex) else Complex(x)
        self.y = y if isinstance(y, Complex) else Complex(y)

    def intensity(self):
        """|E_x|^2 + |E_y|^2, in units of the beam's own."""
        return self.x.norm() + self.y.norm()

    def __repr__(self):
        return f"Jones({self.x}, {self.y})"


def linear(angle):
    """Light polarized along `angle` from the x axis, of unit intensity."""
    return Jones(functions.cos(angle), functions.sin(angle))


def circular(right_handed=True):
    """Circular light of unit intensity: (1, -i)/sqrt(2) right-handed, (1, i)/sqrt(2) left,
    seen facing the oncoming beam, the field written as e^(i(kz - omega t))."""
    turn = Complex(Quantity(0.0), -ROOT_HALF if right_handed else ROOT_HALF)
    return Jones(Complex(ROOT_HALF), turn)


class Element:
    """A 2 x 2 complex matrix acting on a Jones vector: a polarizer or a wave plate (A11.75)."""

    __slots__ = ("a", "b", "c", "d")

    def __init__(self, a, b, c, d):
        self.a, self.b, self.c, self.d = a, b, c, d

    def __call__(self, beam):
        return Jones(self.a * beam.x + self.b * beam.y, self.c * beam.x + self.d * beam.y)


def polarizer(angle):
    """An ideal polarizer, its axis at `angle`: the projection [[c^2, cs], [cs, s^2]] (A11.75)."""
    c, s = functions.cos(angle), functions.sin(angle)
    return Element(Complex(c * c), Complex(c * s), Complex(c * s), Complex(s * s))


def wave_plate(angle, retardance):
    """A plate whose slow axis at `angle` lags the fast by `retardance`, in radians: a quarter
    wave plate at pi/2, a half wave plate at pi (A11.75):

        M = f f^T + e^(i phi) g g^T,  g = (cos, sin) the slow axis, f = (-sin, cos) the fast"""
    c, s = functions.cos(angle), functions.sin(angle)
    lag = expi(retardance)
    return Element(
        Complex(s * s) + lag * (c * c),
        lag * (c * s) - Complex(s * c),
        lag * (c * s) - Complex(s * c),
        Complex(c * c) + lag * (s * s),
    )


def malus(angle):
    """Malus's law: the share of linearly polarized light a polarizer at `angle` to its plane
    passes, cos^2(angle) (A11.75)."""
    c = functions.cos(angle)
    return c * c


def through(elements, beam=None):
    """The intensity after `elements` in order; unpolarized light (beam None) as the mean of two
    crossed linear states, which add incoherently (A11.75)."""
    if beam is None:
        x, y = Jones(ONE, ZERO), Jones(ZERO, ONE)
        return (through(elements, x) + through(elements, y)) * 0.5
    for element in elements:
        beam = element(beam)
    return beam.intensity()
