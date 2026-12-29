"""Fixed sources of an electric field: point charges, shells, dipoles and a uniform field.

Each source gives its potential phi at a place, in volts, and its field E = -grad phi, in
V/m, by dual numbers (A5.18, A11.5). Fields of several sources add (A11.4). A source is held
where it is put: a scene moves charged bodies, and these stay.

Derivation: docs/notes/tier_notes/tier11a.md, "The field and its potential" and "Why the inverse square".
"""

TIER = (11, "a")  # the tier that introduced this module

from mathematics.core.quantity import METRE, IndeterminateError, Quantity, require
from mathematics.geometry.vector import Vector
from physics.gravitation import potential
from mathematics.analysis.calculus import sqrt
from mathematics.special import elementary as functions
from physics.electromagnetism.charge.coulomb import OURS, _nonzero
from physics.electromagnetism.charge.units import COULOMB, COULOMB_METRE, VOLT, VOLT_PER_METRE


class Source:
    """A fixed source of E, read at any place (A11.4, A11.5)."""

    def potential_at(self, at):
        """phi at `at`, in volts."""
        raise NotImplementedError

    def field_at(self, at):
        """E = -grad phi at `at`, in V/m, by dual numbers (A11.5)."""
        return potential.force_from(self.potential_at, at)


class PointCharge(Source):
    """A charge q held at a place: phi = k q / r (A11.3)."""

    def __init__(self, at, charge, law=OURS):
        require(charge, COULOMB, "a charge")  # A11.1
        self.at, self.charge, self.law = at, charge, law

    def potential_at(self, at):
        return self.law.potential(self.charge, _distance(at, self.at))


class Shell(Source):
    """A thin sphere carrying Q spread evenly, its potential in closed form for any exponent.

        phi(r) = k Q [(R + r)^(1-delta) - |R - r|^(1-delta)] / (2 R r (1 + delta)(1 - delta))

    which is k Q / R at every r inside and k Q / r outside when delta = 0 (A11.3, A11.18).
    """

    def __init__(self, centre, radius, charge, law=OURS):
        require(charge, COULOMB, "a charge")  # A11.1
        self.centre, self.radius, self.charge, self.law = centre, radius, charge, law

    def potential_at(self, at):
        r, big = _distance(at, self.centre), self.radius
        gap = big - r
        if gap.lower <= 0.0 <= gap.upper:  # A0.11: on the shell the field jumps
            raise IndeterminateError(f"a place {r!r} from the centre may lie on the shell")
        law = self.law
        if not _nonzero(law.delta):
            return law.sign * law.k * self.charge / (big if gap.lower > 0.0 else r)
        if r.lower <= 0.0:  # A0.11: the closed form is 0/0 at the centre
            raise IndeterminateError("a bent law's shell is read away from its centre")
        near, far = (gap if gap.lower > 0.0 else -gap), big + r
        spread = _bent_power(far, law) - _bent_power(near, law)
        scale = 2.0 * big * r * (1.0 + law.delta) * (1.0 - law.delta)
        return law.sign * law.k * self.charge * (spread / scale)  # k's range factored once


def _bent_power(length, law):
    """length^(1 - delta) r0^delta: a length, so that phi stays in volts (A11.18)."""
    return length * functions.power(length / law.reference, -law.delta)


class ElectricDipole(Source):
    """A point dipole of moment p: phi = k p . (x - at) / |x - at|^3 (A11.4)."""

    def __init__(self, at, moment, law=OURS):
        require(moment[0], COULOMB_METRE, "a dipole moment")
        self.at, self.moment, self.law = at, moment, law

    def potential_at(self, at):
        d = at - self.at
        r = _distance(at, self.at)
        return self.law.sign * self.law.k * self.moment.dot(d) / (r * r * r)


class UniformElectricField(Source):
    """The same E everywhere, as between two wide plates: phi = -E . (x - origin)."""

    def __init__(self, field, origin=None):
        require(field[0], VOLT_PER_METRE, "an electric field")
        self.field = field
        self.origin = origin if origin is not None else Vector.zero(field.axes, METRE)

    def potential_at(self, at):
        return -self.field.dot(at - self.origin)

    def field_at(self, at):
        return self.field


def potential_of(sources, at):
    """The potential of several sources at `at`: the sum of theirs (A11.4)."""
    total = Quantity(0.0, VOLT)
    for source in sources:
        total = total + source.potential_at(at)
    return total


def field_of(sources, at):
    """The field of several sources at `at`: the sum of theirs (A11.4)."""
    total = Vector.zero(at.axes, VOLT_PER_METRE)
    for source in sources:
        total = total + source.field_at(at)
    return total


def _distance(a, b):
    """|a - b|, its slope carried for a dual place."""
    d = a - b
    return sqrt(d.dot(d))
