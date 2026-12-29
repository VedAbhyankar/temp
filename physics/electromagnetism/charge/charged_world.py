"""Charged bodies stepped together by Boris through the fields of fixed sources and of each other.

Each step drifts every charge by its half-step velocity, reads E and B at the new places, and
turns and kicks each velocity (A11.12). The other charges act by Coulomb's law from their
present places (A11.8). Their slow-speed magnetic field is left out of this world: magnetic
forces between moving charges break the third law (A11.13), and `magnetic.SlowCharge` reads
that field where a scene asks for it.

Derivation: docs/notes/tier_notes/tier11a.md, "The step that turns a velocity".
"""

TIER = (11, "a")  # the tier that introduced this module

from mathematics.core.quantity import Quantity, require
from mathematics.geometry.vector import Vector
from mathematics.core.units_dynamics import KILOGRAM
from mathematics.analysis.calculus import sqrt
from physics.electromagnetism.charge import electrostatics, lorentz
from physics.electromagnetism.charge.coulomb import OURS
from physics.electromagnetism.charge.units import COULOMB, SPEED_OF_LIGHT, TESLA, VOLT


class Charge:
    """A body's mass, charge, place and velocity at the start of a run (A11.1)."""

    def __init__(self, mass, charge, place, velocity):
        require(mass, KILOGRAM, "a mass")
        require(charge, COULOMB, "a charge")  # A11.1
        self.mass, self.charge, self.place, self.velocity = mass, charge, place, velocity


class ChargedWorld:
    """Charges moved by the Lorentz force, a Boris step at a time (A11.6, A11.12).

    electric: fixed sources of E (electrostatics.Source); magnetic: sources of B (field_at)
    interacting: whether the charges push one another by Coulomb's law (A11.3)
    """

    def __init__(self, charges, dt, electric=(), magnetic=(), interacting=True, law=OURS):
        self.bodies, self.dt = list(charges), dt
        self.electric, self.magnetic = list(electric), list(magnetic)
        self.interacting, self.law = interacting, law
        self.places = [body.place for body in self.bodies]
        self.halves = [self._half(i, body.velocity, 0.5 * dt) for i, body in enumerate(self.bodies)]
        self.steps = 0

    def _half(self, i, v, dt):
        """The velocity half a step away from v at the charge's place, by Boris."""
        body, at = self.bodies[i], self.places[i]
        return lorentz.boris_velocity(
            v, body.charge, body.mass, self.electric_at(at, i), self.magnetic_at(at), dt
        )

    def electric_at(self, at, skip=None):
        """E at `at` from the sources and every charge but `skip`, in V/m (A11.4, A11.8)."""
        total = electrostatics.field_of(self.electric, at)
        if self.interacting:
            for j, (body, x) in enumerate(zip(self.bodies, self.places)):
                if j != skip:
                    d = at - x
                    r = sqrt(d.dot(d))
                    total = total + (self.law.strength(body.charge, r) / r) * d
        return total

    def magnetic_at(self, at):
        """B at `at` from the sources, in teslas: a vector in space, B_z in a plane (A11.4)."""
        total = Vector.zero(3, TESLA) if at.axes == 3 else Quantity(0.0, TESLA)
        for source in self.magnetic:
            total = total + source.field_at(at)
        return total

    def step(self):
        """Drift every charge, then turn and kick each velocity at its new place (A11.12)."""
        self.places = [x + self.dt * v for x, v in zip(self.places, self.halves)]
        self.halves = [self._half(i, v, self.dt) for i, v in enumerate(self.halves)]
        self.steps += 1

    @property
    def time(self):
        return self.steps * self.dt

    def velocities(self):
        """Each charge's velocity now, read half a step back from its half-step velocity."""
        return [self._half(i, v, -0.5 * self.dt) for i, v in enumerate(self.halves)]

    def kinetic_energy(self):
        total = None
        for body, v in zip(self.bodies, self.velocities()):
            share = 0.5 * body.mass * v.dot(v)
            total = share if total is None else total + share
        return total

    def potential_energy(self):
        """q phi of each charge in the sources' field, and k q_i q_j / r of each pair (A11.3)."""
        total = Quantity(0.0, VOLT * COULOMB)
        for i, (body, x) in enumerate(zip(self.bodies, self.places)):
            total = total + body.charge * electrostatics.potential_of(self.electric, x)
            if not self.interacting:
                continue
            for other, y in zip(self.bodies[i + 1 :], self.places[i + 1 :]):
                d = x - y
                total = total + body.charge * self.law.potential(other.charge, sqrt(d.dot(d)))
        return total

    def betas(self):
        """Each charge's speed over c, read so that a fast charge is flagged (A11.14)."""
        return [sqrt(v.dot(v)) / SPEED_OF_LIGHT for v in self.velocities()]
