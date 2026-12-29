"""Coulomb's law, gravitation's twin, and the electric interaction among charged bodies.

    F on 1 from 2 = k q1 q2 (x1 - x2) / |x1 - x2|^3        U = k q1 q2 / r

This module is a near-duplicate of Tier 5's gravitation (`tier5_gravitation/gravity.py` and
`fields.Gravitation`), written so on purpose: the spec forbids a generic inverse-square class
until a third such force exists. The twins share one geometry, a conserved source whose lines
spread over a sphere's area. They differ in three ways:

- charge has two signs, so like charges push apart, where every two masses pull together;
- k e^2 / (G m_p^2) = 1.2356 x 10^36 between two protons;
- a moving charge also makes a magnetic field (`magnetic.py`).

The law's exponent may be bent to 2 + delta (A11.3) and its sign turned (A11.81), alternate
universes a scene chooses with scene.bend, set beside the measured bounds on delta (A0.43).

Derivation: docs/notes/tier_notes/tier11a.md, "Gravitation's twin".
"""

TIER = (11, "a")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, METRE, Quantity, require
from mathematics.geometry.metric import EUCLIDEAN
from mathematics.geometry.vector import Vector
from physics.gravitation import potential
from physics.gravitation.fields import Field
from mathematics.special import elementary as functions
from physics.electromagnetism.charge.units import COULOMB, COULOMB_CONSTANT, VOLT, VOLT_PER_METRE

ONE_METRE = Quantity(1.0, METRE)  # the length at which a bent law agrees with Coulomb's


class Law:
    """Coulomb's law as a universe holds it: k q1 q2 (r0/r)^delta / r^2, its sign `sign` (A11.3).

    delta: the exponent's excess over 2, zero in our universe, within LEAST_EXCESS and
        MOST_EXCESS in another (A11.3)
    sign: +1, like charges repel; -1, like charges attract (A11.81)
    """

    def __init__(self, delta=0.0, sign=1.0, constant=COULOMB_CONSTANT, reference=ONE_METRE):
        if sign not in (1.0, -1.0):  # A11.81: a universe's law has one of two signs
            raise ValueError(f"Coulomb's law has the sign +1 or -1, not {sign!r}")
        checked_excess(delta)  # A11.3: the exponent 2 + delta, delta within the bend's range
        self.delta, self.sign, self.k, self.reference = delta, float(sign), constant, reference

    @property
    def bent(self):
        """Whether this law departs from ours, so that every reading flags it (A11.18)."""
        return self.sign != 1.0 or _nonzero(self.delta)

    def potential(self, charge, distance):
        """phi = sign k q (r0/r)^delta / ((1 + delta) r), in volts; k q / r in our universe."""
        if not _nonzero(self.delta):
            return self.sign * self.k * charge / distance
        falloff = functions.power(distance / self.reference, -self.delta)
        return self.sign * self.k * charge * (falloff / ((1.0 + self.delta) * distance))

    def strength(self, charge, distance):
        """|E| along r-hat = sign k q (r0/r)^delta / r^2, in V/m; k q / r^2 in our universe."""
        if not _nonzero(self.delta):
            return self.sign * self.k * charge / (distance * distance)
        falloff = functions.power(distance / self.reference, -self.delta)
        return self.sign * self.k * charge * (falloff / (distance * distance))


LEAST_EXCESS, MOST_EXCESS = -0.5, 1.0  # delta's range: phi's 1 / (1 + delta) stays finite


def checked_excess(delta):
    """delta as a plain number, refused outside LEAST_EXCESS to MOST_EXCESS (A11.3)."""
    value = delta.value if isinstance(delta, Quantity) else float(delta)
    if isinstance(delta, Quantity) and delta.dimension != DIMENSIONLESS:
        raise ValueError(f"the exponent's excess is a plain number, not {delta}")
    if not LEAST_EXCESS <= value <= MOST_EXCESS:  # A11.3: within the range a bend allows
        raise ValueError(
            f"the exponent's excess delta lies within {LEAST_EXCESS:g} and {MOST_EXCESS:g}, "
            f"not {value:g}"
        )
    return value


OURS = Law()


def _nonzero(delta):
    """Whether an exponent's excess is a number other than zero."""
    return isinstance(delta, Quantity) or float(delta) != 0.0


def coulomb_force(q1, x1, q2, x2, law=OURS, metric=EUCLIDEAN):
    """The force on charge 1 from charge 2, along the line between them (A11.3).

        F = k q1 q2 (x1 - x2) / |x1 - x2|^3

    Gravitation's twin: `gravity.force` with G m1 m2 turned to -k q1 q2.
    """
    require(q1, COULOMB, "a charge")
    require(q2, COULOMB, "a charge")
    d = x1 - x2
    r = metric.length(d, potential.sqrt)
    return law.strength(q2, r) * q1 * metric.direction(d, potential.sqrt)


def coulomb_potential_energy(q1, x1, q2, x2, law=OURS, metric=EUCLIDEAN):
    """The two charges' potential energy, k q1 q2 / r, zero when they are far apart (A11.3)."""
    return q1 * law.potential(q2, metric.distance(x1, x2, potential.sqrt))


class ElectricInteraction(Field):
    """Every two charged members push or pull each other by Coulomb's law (A11.1, A11.3).

    The charges belong to the interaction, one for each member, in the order of the members'
    indices: the Environment holds exactly `members()` for it (A11.1). Its field and potential
    are per coulomb of a test charge: E in V/m and phi in volts.
    """

    kind = "electric"
    reads = "electric"  # A5.12: read per coulomb, in volts and V/m, apart from gravitation

    def __init__(self, charges=None, formulation="potential", law=OURS):
        super().__init__(formulation)
        self.charges = dict(charges or {})  # body index -> charge, in coulombs
        for charge in self.charges.values():
            require(charge, COULOMB, "a charge")  # A11.1
        self.law = law

    def members(self):
        """The indices of the charged bodies, in order."""
        return sorted(self.charges)

    def total_charge(self):
        """The members' total charge, which no step changes (A11.1)."""
        total = Quantity(0.0, COULOMB)
        for charge in self.charges.values():
            total = total + charge
        return total

    def _ordered(self, count):
        """The members' charges in index order, as many as the Environment hands over (A11.1)."""
        if count != len(self.charges):  # A11.1: one charge for each member
            raise ValueError(f"{count} members were handed over for {len(self.charges)} charges")
        return [self.charges[i] for i in self.members()]

    def parameters(self):
        """k, written once from mu0 and c (A11.2, A5.23)."""
        return [self.law.k]

    def given(self, values):
        if id(self.law.k) not in values:
            return self
        law = Law(self.law.delta, self.law.sign, values[id(self.law.k)], self.law.reference)
        return self._with("law", law)

    def potential_energy(self, masses, positions, metric):
        charges, total = self._ordered(len(positions)), None
        for i in range(len(positions)):
            for j in range(i + 1, len(positions)):
                u = coulomb_potential_energy(
                    charges[i], positions[i], charges[j], positions[j], self.law, metric
                )
                total = u if total is None else total + u
        return total

    def forces(self, masses, positions, metric):
        charges, found = self._ordered(len(positions)), []
        for i, (q, x) in enumerate(zip(charges, positions)):
            total = None
            for j, (other, at) in enumerate(zip(charges, positions)):
                if j != i:
                    push = self._pair_force(q, x, other, at, metric)  # A2.18: one end each
                    total = push if total is None else total + push
            found.append(
                total if total is not None else Vector.zero(x.axes, VOLT * COULOMB / METRE)
            )
        return found

    def _pair_force(self, q1, x1, q2, x2, metric):
        """The force on 1 from 2: the law itself, or -grad U by dual numbers (A5.4, A11.5)."""
        if self.formulation == "force":
            return coulomb_force(q1, x1, q2, x2, self.law, metric)
        return potential.force_from(
            lambda at: coulomb_potential_energy(q1, at, q2, x2, self.law, metric), x1
        )

    def potential_at(self, at, masses, positions, metric):
        """phi at `at`, in volts: the sum of k q / r over the members (A11.4)."""
        total = Quantity(0.0, VOLT)
        for q, x in zip(self._ordered(len(positions)), positions):
            total = total + self.law.potential(q, metric.distance(at, x, potential.sqrt))
        return total

    def field_at(self, at, masses, positions, metric):
        """E at `at`, in V/m: -grad phi by dual numbers, or the law's sum (A11.4, A11.5)."""
        if self.formulation == "potential":
            return potential.force_from(
                lambda place: self.potential_at(place, masses, positions, metric), at
            )
        total = Vector.zero(at.axes, VOLT_PER_METRE)
        for q, x in zip(self._ordered(len(positions)), positions):
            d = at - x
            r = metric.length(d, potential.sqrt)
            total = total + self.law.strength(q, r) * metric.direction(d, potential.sqrt)
        return total

    def conservative(self, metric):
        """The negative gradient of an energy (A5.13): as gravitation's twin."""
        return self.formulation == "potential" or metric.name == "euclidean"

    def central(self, metric):
        """Along the line between the charges (A5.13): as gravitation's twin."""
        return self.formulation == "force" or metric.name == "euclidean"
