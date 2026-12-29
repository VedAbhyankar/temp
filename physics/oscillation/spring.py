"""A spring, a dashpot and drag: forces between two ends, and on one body.

A spring pulls its two ends together along the line between them with Hooke's tension,
k (l - l_0), plus c (l - l_0)^3 where it has a cubic term, equal and opposite on its two
ends (A9.1). It has no mass, and stores 1/2 k (l - l_0)^2 + 1/4 c (l - l_0)^4 (A9.2). A
dashpot resists the rate at which its two ends part, along the same line; drag resists a
body's velocity (A9.3). A contact spring pushes two ends apart while they touch, by Hooke's
law or Hertz's, and cannot pull (A9.12).

Derivation: docs/notes/tier_notes/tier9.md, "Why Hooke's law is everywhere", "Damping" and
"A collision that takes time".
"""

TIER = (9, "")  # the tier that introduced this module

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    Quantity,
    between,
    require,
    sqrt,
)
from mathematics.core.units_dynamics import NEWTON
from mathematics.core.units_oscillation import CUBIC_STIFFNESS, DAMPING, STIFFNESS

OURS = "positive"  # A9.1 in our universe: a spring pulls back toward its rest length
SIGNS = (OURS, "either sign")  # A9.1 bent (A0.43): a stiffness below zero pushes away from it



def _sign(c):
    """The slope of |c| in c, on the side of zero its nominal value lies: +1 or -1; 0 at an exact zero, the centre of
    the slopes [-1, 1] at the kink (A1.3: a bond along an axis of a taxicab world pulls along that axis alone). The
    nominal side is taken where the range holds zero too, so the nominal run does not change with the ranges' width;
    the force there is one branch of the set the kink allows."""
    if c.value > 0.0:
        return Quantity(1.0, DIMENSIONLESS)
    if c.value < 0.0:
        return Quantity(-1.0, DIMENSIONLESS)
    return Quantity(0.0, DIMENSIONLESS)


def measured(separation, metric=None, side=None):
    """The separation's length by the scene's metric (A1.3), and the gradient of that length in the separation,
    along which a bond's force acts. Euclid's: |s| and s/|s|; manhattan: the sum of |s_i| and the signs of s_i;
    chebyshev: the largest |s_i| and the sign along its axis, 0 on the others (the nominal largest where no axis is
    surely the largest).

    side: a separation whose signs choose the branch of a bent metric's gradient, or None for the separation's own.
    A step that lands on a kink of the length takes the gradient of the side it came from, and the next sub-step the
    gradient of the side it goes to (A9.34): each sub-step then moves under one smooth law."""
    if metric is None or metric.name == "euclidean":
        length = separation.magnitude()
        return length, separation * (1.0 / length)
    length = metric.length(separation)
    branch = separation if side is None else side
    if metric.name == "manhattan":
        return length, type(separation)(*[_sign(c) for c in branch.components])
    sizes = [abs(c) for c in branch.components]
    top = [i for i, z in enumerate(sizes) if all(z.lower > o.upper for j, o in enumerate(sizes) if j != i)]
    if not top:  # no axis surely the largest: the nominal largest (a tie of sizes is a kink, as in _sign)
        top = [max(range(len(sizes)), key=lambda i: sizes[i].value)]
    return length, type(separation)(*[_sign(c) if i in top else Quantity(0.0, DIMENSIONLESS)
                                      for i, c in enumerate(branch.components)])


class Spring:
    """Hooke's law between two ends: a stiffness, a rest length, a cubic term (A9.1, A9.2).

    stiffness: k in N/m, surely positive (surely nonzero, of either sign, where a scene's
    universe bends A9.1 and passes signs="either sign"); rest_length: l_0 in m, at least zero;
    cubic: c in N/m^3, or None for none. A spring of zero rest length and no cubic term
    pulls with k times the separation itself, the same law in every direction."""

    __slots__ = ("stiffness", "rest_length", "cubic")

    def __init__(self, stiffness, rest_length, cubic=None, signs=OURS):
        require(stiffness, STIFFNESS, "a stiffness")
        require(rest_length, METRE, "a rest length")
        if signs not in SIGNS:
            raise ValueError(f"a stiffness's signs are one of {SIGNS}, not {signs!r}")
        if signs == OURS and stiffness.lower <= 0.0:  # A9.1: a spring pulls back toward rest
            raise ValueError(f"a spring's stiffness is surely positive, not {stiffness} (A9.1)")
        if stiffness.lower <= 0.0 <= stiffness.upper:  # A9.1, bent or not: surely not zero
            raise ValueError(f"a spring's stiffness is surely not zero, not {stiffness} (A9.1)")
        if rest_length.lower < 0.0:  # A9.1: a length is never negative
            raise ValueError(f"a rest length is at least zero, not {rest_length} (A9.1)")
        if cubic is not None:
            require(cubic, CUBIC_STIFFNESS, "a cubic stiffness")
        self.stiffness, self.rest_length, self.cubic = stiffness, rest_length, cubic

    def tension(self, length):
        """The pull along the spring at a length l: k (l - l_0) + c (l - l_0)^3 (A9.1)."""
        stretch = length - self.rest_length
        found = self.stiffness * stretch
        if self.cubic is not None:
            found = found + self.cubic * stretch * stretch * stretch
        return found

    def pull(self, here, there, metric=None, side=None):
        """The force on the end at `here` from the spring whose other end is at `there`:
        the tension along the gradient of the length by the scene's metric (A9.1, A1.3), on
        the branch `side` chooses at a kink (A9.34). The other end feels its opposite."""
        separation = there - here
        if self._linear() and (metric is None or metric.name == "euclidean"):  # A9.1
            return separation * self.stiffness
        length, along = measured(separation, metric, side)  # A1.3: zero rest length too, k L along the length's gradient
        return along * self.tension(length)

    def energy(self, length):
        """The energy stored at a length l: 1/2 k (l - l_0)^2 + 1/4 c (l - l_0)^4 (A9.2)."""
        stretch = length - self.rest_length
        found = self.stiffness * stretch * stretch * 0.5
        if self.cubic is not None:
            found = found + self.cubic * stretch * stretch * stretch * stretch * 0.25
        return found

    def _linear(self):
        return self.cubic is None and self.rest_length.value == 0.0 == self.rest_length.radius


class Dashpot:
    """A damper between two ends: it resists the rate at which they part, along the line
    between them, with b times that rate (A9.3). b is surely at least zero, unless the
    scene names the outside source that feeds a damping below zero (a wind, walkers)."""

    __slots__ = ("damping", "source")

    def __init__(self, damping, source=None):
        self.damping, self.source = checked_damping(damping, source), source

    def pull(self, here, there, velocity_here, velocity_there, metric=None, side=None):
        """The force on the end at `here`: b ((v_there - v_here) . g) g, g the gradient of
        the length by the scene's metric, u = s/|s| in Euclid's (A9.3, A1.3)."""
        _, along = measured(there - here, metric, side)
        rate = (velocity_there - velocity_here).dot(along)
        return along * (self.damping * rate)


def checked_damping(damping, source=None):
    """A damping coefficient in kg/s, surely at least zero unless an outside source feeds it."""
    require(damping, DAMPING, "a damping coefficient")
    if damping.lower < 0.0 and source is None:  # A9.3: energy below zero needs a source
        raise ValueError(
            f"a damping of {damping} takes energy from nowhere: below zero it needs the outside "
            "source that feeds it, a wind or walkers (A9.3)"
        )
    return damping


def drag(damping, velocity):
    """The linear drag on a body: -b v (A9.3)."""
    return velocity * (-damping)


class ContactSpring:
    """A contact that pushes and cannot pull (A9.12). While its two ends are closer than
    `reach`, it pushes them apart along the line between them; apart, it gives no force.

        Hooke's law:  F = k d                      U = 1/2 k d^2
        Hertz's law:  F = (4/3) E sqrt(R d) d      U = (8/15) E sqrt(R d) d^2

    d = reach - l is the compression; E the contact's modulus in Pa (E* of two bodies) and
    R its radius (R* of two bodies). Make one by ContactSpring.hooke or ContactSpring.hertz."""

    __slots__ = ("law", "reach", "stiffness", "modulus", "radius", "friction", "creep")

    def __init__(self, law, reach, stiffness=None, modulus=None, radius=None, friction=None, creep=None):
        require(reach, METRE, "a contact's reach")
        if reach.lower <= 0.0:  # A9.12: two ends touch at a distance surely above zero
            raise ValueError(f"a contact's reach is surely above zero, not {reach} (A9.12)")
        if law == "hooke":
            require(stiffness, STIFFNESS, "a contact's stiffness")
            if stiffness.lower <= 0.0:  # A9.12: a contact pushes its ends apart
                raise ValueError(
                    f"a contact's stiffness is surely positive, not {stiffness} (A9.12)"
                )
        elif law == "hertz":
            require(modulus, NEWTON / (METRE * METRE), "a contact's modulus")
            require(radius, METRE, "a contact's radius")
            if modulus.lower <= 0.0 or radius.lower <= 0.0:  # A9.12: Hertz's law pushes
                raise ValueError("a Hertz contact's modulus and radius are surely positive (A9.12)")
        else:
            raise ValueError(f"a contact's law is 'hooke' or 'hertz', not {law!r} (A9.12)")
        self.law, self.reach = law, reach
        self.stiffness, self.modulus, self.radius = stiffness, modulus, radius
        if (friction is None) != (creep is None):  # A9.33: Coulomb's coefficient and its creep speed together
            raise ValueError("a contact's friction needs its coefficient and its creep speed together (A9.33)")
        if friction is not None:
            require(friction, DIMENSIONLESS, "a contact's coefficient of friction")
            require(creep, METRE_PER_SECOND, "a contact's creep speed")
            if friction.lower < 0.0:  # A9.33: friction opposes the sliding (mu >= 0)
                raise ValueError(f"a contact's coefficient of friction is at least zero, not {friction} (A9.33)")
            if creep.lower <= 0.0:  # A9.33: the creep speed rounds Coulomb's corner at zero sliding
                raise ValueError(f"a contact's creep speed is surely above zero, not {creep} (A9.33)")
        self.friction, self.creep = friction, creep

    @classmethod
    def hooke(cls, stiffness, reach):
        return cls("hooke", reach, stiffness=stiffness)

    @classmethod
    def hertz(cls, modulus, radius, reach):
        return cls("hertz", reach, modulus=modulus, radius=radius)

    def push(self, length):
        """The force pushing the two ends apart at a distance l, at least zero (A9.12)."""
        return self._clamped(length, self._push)

    def pull(self, here, there, metric=None, side=None):
        """The force on the end at `here` from a contact whose other end is at `there`: the
        push along the gradient of the distance by the scene's metric, away from there, or
        zero apart (A9.12, A1.3); at a kink, on the branch `side` chooses (A9.34)."""
        length, along = measured(there - here, metric, side)
        return along * (self.push(length) * -1.0)

    def rub(self, here, there, velocity_here, velocity_there, metric=None, side=None):
        """The friction on the end at `here` from a contact whose other end is at `there` (A9.33): Coulomb's
        mu N against the sliding, rounded at zero sliding by the creep speed v_c,

            F = mu N w / sqrt(|w|^2 + v_c^2),   w = the part of v_there - v_here across the normal,

        the normal n the push's direction made a unit vector. |F| <= mu N always; F -> mu N w/|w| once |w| >> v_c,
        Coulomb's kinetic friction; below v_c the contact creeps, a viscous grip of mu N / v_c. Zero apart, and
        zero for a contact with no friction. The other end feels the opposite."""
        if self.friction is None:
            return (there - here) * Quantity(0.0, NEWTON / METRE)
        length, along = measured(there - here, metric, side)
        normal = along * (1.0 / along.magnitude())
        moving = velocity_there - velocity_here
        across = moving - normal * moving.dot(normal)
        sliding = across.magnitude()  # |w| by squares is at least zero (A1.3)
        size = sqrt(sliding * sliding + self.creep * self.creep)
        return across * (self.friction * self.push(length) / size)

    def energy(self, length):
        """The energy stored at a distance l, at least zero (A9.12)."""
        return self._clamped(length, self._energy)

    def _push(self, compression):
        if self.law == "hooke":
            return self.stiffness * compression
        return self.modulus * sqrt(self.radius * compression) * compression * (4.0 / 3.0)

    def _energy(self, compression):
        if self.law == "hooke":
            return self.stiffness * compression * compression * 0.5
        found = self.modulus * sqrt(self.radius * compression) * compression * compression
        return found * (8.0 / 15.0)

    def _clamped(self, length, law):
        """law(d) for d = reach - l where the ends surely touch; zero where they are surely
        apart; between, the range from zero to law at the largest compression the range
        allows, since each law grows with d from zero (A9.12)."""
        compression = self.reach - length
        if compression.lower >= 0.0:
            return law(compression)
        dimension = law(Quantity(0.0, METRE)).dimension
        if compression.upper <= 0.0:  # A9.12: apart, a contact gives no force
            return Quantity(0.0, dimension)
        largest = law(Quantity(compression.upper, METRE)).upper
        # A9.12: the range runs from zero to the law at the largest compression; its nominal value is the law at the
        # nominal compression (zero where the nominal ends are apart), so the nominal run does not feel a push its
        # range only allows (the range's midpoint pushed ends that were apart once the ranges had grown)
        nominal = law(Quantity(compression.value, METRE)).value if compression.value > 0.0 else 0.0
        return Quantity.from_ends(min(max(nominal, 0.0), largest), 0.0, largest, dimension)
