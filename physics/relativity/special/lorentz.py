"""The Lorentz transformation between inertial frames, and what follows from it: γ, the
proper velocity, rapidities, the composition of velocities and the Doppler factor.

A frame moving at velocity v sees an event (ct, x) at

    c t' = γ (c t - β · x),    x' = x + (γ^2/(γ + 1)) (β · x) β - γ (c t) β,    β = v/c

written in vector operations with no division by |v| (A13.4). A body's velocity is carried
as its proper velocity u = γ v, from which γ = √(1 + u · u/c^2) and γ - 1 follow with no
subtraction of nearly equal numbers (A13.5).

Derivation: docs/notes/tier_notes/tier13b.md, "The Lorentz transformation".
"""

TIER = (13, "b")  # the tier that introduced this module

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE_PER_SECOND,
    IndeterminateError,
    require,
    sqrt,
)
from mathematics.geometry.vector import Vector
from mathematics.special import hyperbolic as functions
from mathematics.geometry.spacetime import C, FourVector


class FasterThanLightError(IndeterminateError):
    """A speed whose range reaches the speed of light: no frame moves so, no body is pushed
    so (A13.4)."""


def _velocity(v, role):
    """v, checked to be a vector of metres per second."""
    if not isinstance(v, Vector) or v.dimension != METRE_PER_SECOND:
        raise TypeError(f"{role} is a vector of metres per second, not {v!r}")
    return v


def beta(v, c=C):
    """|v|/c: a speed as a share of light's."""
    return _velocity(v, "a velocity").magnitude() / c


def gamma_of_speed(speed, c=C):
    """γ = 1/√((1 - β)(1 + β)) of a speed, β = speed/c; refused where β's range reaches 1 (A13.4)."""
    b = speed / c
    require(b, DIMENSIONLESS, "a speed over c")
    short = 1.0 - abs(b)
    if short.lower <= 0.0:  # A13.4: no body and no frame reaches c
        raise FasterThanLightError(f"a speed of {speed} reaches the speed of light, {c}")
    return 1.0 / sqrt(short * (1.0 + abs(b)))


def proper_velocity(v, c=C):
    """u = γ v, the body's displacement per second of its own clock; refused at c (A13.4)."""
    return gamma_of_speed(_velocity(v, "a velocity").magnitude(), c) * v


_to_proper = proper_velocity  # Boost's keyword shares the function's name


def gamma(u, c=C):
    """γ = √(1 + u · u/c^2), from the proper velocity u (A13.5)."""
    return sqrt(1.0 + _velocity(u, "a proper velocity").dot(u) / (c * c))


def gamma_minus_one(u, c=C):
    """γ - 1 = (u · u/c^2)/(γ + 1), with no cancellation at any speed (A13.5)."""
    share = _velocity(u, "a proper velocity").dot(u) / (c * c)
    return share / (sqrt(1.0 + share) + 1.0)


def velocity(u, c=C):
    """v = (1/γ) u: the velocity of a body whose proper velocity is u."""
    return (1.0 / gamma(u, c)) * u


class Boost:
    """The Lorentz transformation to a frame moving at `velocity`, or at proper velocity
    `proper_velocity` (A13.4).

    four_vector(a), or event(a), gives the 4-vector a as that frame sees it; inverse() is
    the boost back. A velocity whose speed's range reaches c is refused (A13.4)."""

    __slots__ = ("velocity", "proper_velocity", "gamma", "c")

    def __init__(self, velocity=None, *, proper_velocity=None, c=C):
        if (velocity is None) == (proper_velocity is None):
            raise TypeError("a boost is given by its velocity or by its proper velocity")
        if proper_velocity is None:
            proper_velocity = _to_proper(velocity, c)  # A13.4
        self.proper_velocity = _velocity(proper_velocity, "a frame's proper velocity")
        self.gamma = gamma(self.proper_velocity, c)
        self.velocity = (1.0 / self.gamma) * self.proper_velocity
        self.c = c

    def four_vector(self, a):
        """The 4-vector a, (a0, a), in the moving frame, with w = u/c = γ β:

        a0' = γ a0 - w · a,  a' = a + ((w · a)/(γ + 1)) w - a0 w"""
        if not isinstance(a, FourVector):
            raise TypeError(f"a boost acts on a 4-vector, not {a!r}")
        g, w = self.gamma, (1.0 / self.c) * self.proper_velocity
        time_part, space = a.time_part, a.space_part
        along = w.dot(space)
        moved = space + (along / (g + 1.0)) * w - time_part * w
        return FourVector.of(g * time_part - along, moved)

    event = four_vector

    def inverse(self):
        """The boost back, to the frame moving at -v."""
        return Boost(proper_velocity=-self.proper_velocity, c=self.c)

    def __repr__(self):
        return f"Boost({self.velocity})"


def relative_velocity(of, seen_from, c=C):
    """The velocity of a body moving at `of`, seen from a frame moving at `seen_from` (A13.11).

        u' = (1/(1 - u · v/c^2)) [ (1/γ_v) u - v + (γ_v/((1 + γ_v) c^2)) (u · v) v ]

    worked as the body's 4-velocity (γ c, γ u) carried by the frame's boost, so the ranges
    stay narrow near c. Galileo's u - v is its limit (A1.13). Each speed lies below c (A13.4)."""
    u = proper_velocity(_velocity(of, "a velocity"), c)  # A13.4: the body moves below c
    frame = Boost(_velocity(seen_from, "a frame's velocity"), c=c)  # A13.4: so does the frame
    return velocity(frame.four_vector(FourVector.of(gamma(u, c) * c, u)).space_part, c)


def add_proper_velocities(frame, within, c=C):
    """The proper velocity of a body whose proper velocity is `within` in a frame whose
    proper velocity is `frame`: its 4-velocity (γ c, u) carried back by the boost (A13.11).

    Composed in proper velocities, a chain of boosts keeps its ranges narrow at any speed."""
    inner = FourVector.of(gamma(within, c) * c, within)
    return (
        Boost(proper_velocity=-_velocity(frame, "a frame's proper velocity"), c=c)
        .four_vector(inner)
        .space_part
    )


def add_velocities(frame, within, c=C):
    """The velocity of a body moving at `within` in a frame that moves at `frame`: Lorentz's
    sum, which reaches c for neither (A13.11).

        frame ⊕ within = relative_velocity(within, -frame)"""
    composed = add_proper_velocities(proper_velocity(frame, c), proper_velocity(within, c), c)
    return velocity(composed, c)


def rapidity(v, c=C):
    """The rapidity φ = asinh(|u|/c) of a velocity: along one line, rapidities add (A13.5)."""
    return functions.asinh(proper_velocity(v, c).magnitude() / c)


def speed_of_rapidity(phi, c=C):
    """The speed tanh(φ) c of a rapidity φ."""
    return functions.tanh(require(phi, DIMENSIONLESS, "a rapidity")) * c


def doppler(beta_value, cosine):
    """f_received/f_sent of light from a source moving at β, `cosine` the cosine of the angle,
    in the receiver's frame, between the source's velocity and its line to the receiver.

        f_received / f_sent = 1/(γ (1 - β cos θ))"""
    require(beta_value, DIMENSIONLESS, "a speed over c")
    require(cosine, DIMENSIONLESS, "a cosine")
    g = gamma_of_speed(beta_value, 1.0)  # A13.4
    return 1.0 / (g * (1.0 - beta_value * cosine))
