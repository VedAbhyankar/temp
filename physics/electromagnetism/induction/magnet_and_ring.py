"""A point magnet on a ring's axis and the ring: the flux the magnet sends through the ring
drives the ring's current, and the current pushes the magnet back.

The magnet sits z from the ring's plane, its moment p along the axis. The EMF is
-dPhi/dt = -Phi'(z) w, w = dz/dt; the force on the magnet along the axis is F = I Phi'(z),
and the ring feels -F (A11.31). The magnet is carried at a set speed, or moves free under F
and a steady pull, by velocity Verlet; the ring takes its exact step between (A11.24).

Derivation: docs/notes/tier_notes/tier11b.md, "Lenz, or why the magnet is pushed back".
"""

TIER = (11, "b")  # the tier that introduced this module

from mathematics.core.quantity import METRE_PER_SECOND, Quantity, between, require
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from mathematics.core.units_energy import JOULE
from physics.electromagnetism.charge.units import AMPERE_METRE_SQUARED
from physics.electromagnetism.induction.flux import dipole_flux_on_axis, slope
from physics.electromagnetism.induction.ring import faraday_emf


class AxialRun:
    """A ring and a point magnet on its axis, stepped together by h.

    offset, velocity: the magnet's z from the ring's plane and its dz/dt
    mass: None for a magnet carried at its velocity; else the magnet moves free
    pull: a steady force on a free magnet along +z, such as its weight (negative: toward -z)"""

    def __init__(self, ring, moment, offset, velocity, h, mass=None, pull=None):
        require(moment, AMPERE_METRE_SQUARED, "a magnetic moment")
        require(velocity, METRE_PER_SECOND, "a velocity")
        if mass is not None:
            require(mass, KILOGRAM, "a mass")
        self.ring, self.moment, self.mass, self.h = ring, moment, mass, h
        self.offset, self.velocity = offset, velocity
        self.pull = Quantity(0.0, NEWTON) if pull is None else pull
        self.time = 0.0 * h
        self.start_energy = self.kinetic_energy()

    def flux(self, offset=None):
        """The magnet's flux through the ring, at its offset or at the one given (A11.19)."""
        at = self.offset if offset is None else offset
        return dipole_flux_on_axis(self.moment, self.ring.radius, at)

    def flux_slope(self, offset=None):
        """dPhi/dz at the magnet's offset, by a dual (A5.18)."""
        return slope(self.flux, self.offset if offset is None else offset)

    def emf(self):
        """The ring's EMF, -dPhi/dt = -Phi'(z) w, with the ring's sign of Faraday's law (A11.20)."""
        return faraday_emf(self.flux_slope() * self.velocity, self.ring.lenz_sign)

    def force_on_magnet(self, offset=None, current=None):
        """F = I dPhi/dz along the axis; the ring feels -F, so their momenta change by equal and
        opposite amounts (A11.31)."""
        at = self.offset if offset is None else offset
        flowing = self.ring.current if current is None else current
        return flowing * self.flux_slope(at)

    def force_on_ring(self):
        """The ring's own force along the axis, I dPhi/dz_ring at the magnet held still: -F."""
        here = self.offset

        def through(ring_place):
            return self.flux(here - ring_place)

        return self.ring.current * slope(through, 0.0 * here)

    def kinetic_energy(self):
        """(1/2) m w^2 of a free magnet; zero for a carried one, whose carrier is outside."""
        if self.mass is None:
            return Quantity(0.0, JOULE)
        return 0.5 * self.mass * self.velocity * self.velocity

    def _rate_bound(self, reach, speeds):
        """A bound on |dEMF/dt| over a step: the EMF's slope -s (Phi'' w^2 + Phi' dw/dt),
        evaluated over the step's span of offsets and speeds."""
        curvature = slope(lambda z: slope(self.flux, z), reach)
        rate = curvature * speeds * speeds
        if self.mass is not None:
            rate = rate + slope(self.flux, reach) * self._acceleration_span(reach)
        return abs(rate)

    def _acceleration_span(self, reach):
        """The free magnet's dw/dt over the step: (I Phi'(z) + pull)/m, I within the ring's
        current widened by the step's settled current."""
        settled = self.emf() / self.ring.resistance
        current = between(self.ring.current, settled)
        return (current * slope(self.flux, reach) + self.pull) / self.mass

    def step(self):
        """One step: the ring by its exact step under the EMF at the step's start (A11.24),
        then the magnet, carried or by velocity Verlet under F and the pull."""
        h = self.h
        travel = self.velocity * h
        reach = between(self.offset, self.offset + travel).widened_by(abs(travel))
        speeds = abs(self.velocity)
        if self.mass is not None:
            change = abs(self._acceleration_span(reach)) * h
            speeds = speeds.widened_by(change)
        bound = self._rate_bound(reach, speeds)
        start_force = self.force_on_magnet()
        self.ring.step(h, self.emf(), bound)
        if self.mass is None:
            self.offset = self.offset + travel
        else:
            a0 = (start_force + self.pull) / self.mass
            self.offset = self.offset + travel + 0.5 * a0 * h * h
            a1 = (self.force_on_magnet() + self.pull) / self.mass
            self.velocity = self.velocity + 0.5 * (a0 + a1) * h
        self.time = self.time + h

    def run_until(self, predicate, limit=10**7):
        """Step until predicate(run) holds; the steps taken."""
        for count in range(limit):
            if predicate(self):
                return count
            self.step()
        raise RuntimeError(f"the run did not finish in {limit} steps")
