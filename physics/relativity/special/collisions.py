"""Collisions and emissions that keep the 4-momentum (A13.9), and the rest mass they leave.

A system's rest mass is the length of its total 4-momentum P = (E/c, p):

    M c = √(-P · P) = √((E/c - |p|)(E/c + |p|))

and it includes the system's internal energy: heat and the motion of its parts (A13.8).

Derivation: docs/notes/tier_notes/tier13b.md, "Heavier when stuck".
"""

TIER = (13, "b")  # the tier that introduced this module

from mathematics.core.quantity import sqrt
from physics.relativity.special import lorentz
from mathematics.geometry.spacetime import C, FourVector


def total(four_vectors):
    """The sum of 4-vectors."""
    found = None
    for p in four_vectors:
        found = p if found is None else found + p
    return found


def rest_mass(four_momentum, c=C):
    """M = √((E/c - |p|)(E/c + |p|))/c, the rest mass of a total 4-momentum (A13.8)."""
    if not isinstance(four_momentum, FourVector):
        raise TypeError("a rest mass is read from a 4-momentum (A13.2)")
    e, p = four_momentum.time_part, four_momentum.space_part.magnitude()
    gap = e - p
    if gap.lower <= 0.0:  # A13.8: a lightlike or spacelike total has no rest frame
        raise ValueError(f"a 4-momentum {four_momentum} whose energy may not exceed its momentum")
    return sqrt(gap * (e + p)) / c


def centre_of_momentum(four_momentum, c=C):
    """The proper velocity of the frame in which the total momentum is zero: u = p/M."""
    return (1.0 / rest_mass(four_momentum, c)) * four_momentum.space_part


def sticking(first, second):
    """Two bodies that stick: (M, u), the composite's rest mass and proper velocity, the
    4-momentum kept (A13.9) and the kinetic energy lost turned into rest mass (A13.8)."""
    whole = first.four_momentum + second.four_momentum
    mass = rest_mass(whole, first.c)
    return mass, (1.0 / mass) * whole.space_part


def elastic(first, second, line):
    """Two bodies that bounce elastically across `line`, the vector between their centres:
    their proper velocities after (A13.9).

    In the centre-of-momentum frame each momentum keeps its size and reverses its part along
    the line, p' = p - (2 (p · L)/(L · L)) L; the boost carries both back."""
    c = first.c
    whole = first.four_momentum + second.four_momentum
    frame = lorentz.Boost(proper_velocity=centre_of_momentum(whole, c), c=c)
    back = frame.inverse()
    after = []
    for body in (first, second):
        seen = frame.four_vector(body.four_momentum)
        p = seen.space_part
        turned = p - (2.0 * p.dot(line) / line.dot(line)) * line
        out = back.four_vector(FourVector.of(seen.time_part, turned))
        after.append((1.0 / body.mass) * out.space_part)
    return tuple(after)


def emit(body, flashes):
    """A body that sends out `flashes`: (M, u), its rest mass and proper velocity after, the
    4-momentum kept (A13.9) and the light's energy taken from its rest mass (A13.8)."""
    left = body.four_momentum - total(f.four_momentum for f in flashes)
    mass = rest_mass(left, body.c)
    return mass, (1.0 / mass) * left.space_part
