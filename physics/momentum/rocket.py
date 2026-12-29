"""A body that sheds mass: the rocket, from the conservation of momentum (A4.13, A4.14).

A body of mass m moving at v throws a parcel dm out at the velocity u relative to what
remains. The pair, body and parcel, is a closed system over the instant, so its momentum
is kept exactly:

    m v = (m - dm) v' + dm (v' + u),  so  v' = v - (dm / m) u.

A run of parcels dm_k from m_0 down to m_N adds up -u sum dm_k / m_k, a left sum of the
integral of dm / m; the right sum, with m_(k+1) for m_k, bounds it from the other side, so

    sum dm_k / m_k  <=  ln(m_0 / m_N)  <=  sum dm_k / m_(k+1),

and the two sums close on ln(m_0 / m_N), Tsiolkovsky's logarithm, as the parcels shrink:
their gap is sum dm_k (1/m_(k+1) - 1/m_k), which for equal parcels is dm (1/m_N - 1/m_0).
A dropped stage is the same split with no relative velocity (A4.14).

Derivation: docs/notes/tier_notes/tier4.md, "A body that sheds mass".
"""

TIER = (4, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, METRE_PER_SECOND, SECOND, Quantity, require
from physics.dynamics.closed_form import POSITIVE, checked_mass, checked_vector
from physics.dynamics.particle import Particle
from mathematics.core.units_dynamics import KILOGRAM

KILOGRAM_PER_SECOND = KILOGRAM / SECOND  # a mass flow


def thrust(flow, exhaust_velocity):
    """The push of a mass flow thrown out at `exhaust_velocity` relative to the body (A4.13).

        T = -mdot u,  mdot >= 0 the mass thrown out per second

    T points against the exhaust; its size is mdot |u|, in kg/s times m/s, newtons."""
    require(flow, KILOGRAM_PER_SECOND, "a mass flow")
    if flow.lower < 0.0:  # A4.13: a body sheds mass; it takes none in
        raise ValueError(f"a mass flow thrown out is 0 kg/s or more: {flow!r} (A4.13)")
    checked_vector(exhaust_velocity, METRE_PER_SECOND, "an exhaust velocity")
    return exhaust_velocity * (-flow)


def shed(mass, velocity, parcel, exhaust_velocity, signs=POSITIVE):
    """The body's mass and velocity after it throws out `parcel` at `exhaust_velocity`
    relative to what remains, the momentum of body and parcel kept (A4.13).

        m v = (m - dm) v' + dm (v' + u)   gives   v' = v - (dm / m) u
    """
    mass = checked_mass(mass, signs)  # A2.2, as the universe has it
    checked_vector(velocity, METRE_PER_SECOND, "a velocity")
    checked_vector(exhaust_velocity, METRE_PER_SECOND, "an exhaust velocity")
    require(parcel, KILOGRAM, "a parcel of mass")
    if parcel.lower < 0.0 or parcel.upper >= mass.lower:  # A4.13: 0 <= dm < m
        raise ValueError(f"a body of {mass!r} sheds a parcel of 0 kg or more, below its mass, "
                         f"not {parcel!r} (A4.13)")  # fmt: skip
    return mass - parcel, velocity - (parcel / mass) * exhaust_velocity


def lightened(particle, parcel):
    """The particle with `parcel` less mass, at the same place and velocity (A2.1, A4.13).

    A mass changes only by what the body sheds: the parcel's momentum leaves with it, and
    the velocity it gives the rest is the step's force over the mass before (shed)."""
    require(parcel, KILOGRAM, "a parcel of mass")
    if parcel.lower < 0.0 or parcel.upper >= particle.mass.lower:  # A2.1, A4.13: 0 <= dm < m
        raise ValueError(f"a body of {particle.mass!r} sheds a parcel below its mass, not "
                         f"{parcel!r} (A2.1, A4.13)")  # fmt: skip
    return Particle(particle.x, particle.v, particle.mass - parcel, particle.signs)


def log_bracket(masses):
    """ln(m_0 / m_N) held between the left and right sums of dm / m over `masses`, a run
    of masses m_0 > m_1 > ... > m_N, each parcel the drop between two (A4.13).

        lower = sum (m_k - m_(k+1)) / m_k,  upper = sum (m_k - m_(k+1)) / m_(k+1)

    1/m falls as m grows, so on each interval [m_(k+1), m_k] it lies between 1/m_k and
    1/m_(k+1): the integral of dm / m, ln(m_k / m_(k+1)), lies between the two terms."""
    masses = list(masses)
    if len(masses) < 2:
        raise ValueError("a bracket of ln(m_0 / m_N) needs at least two masses")
    for m in masses:
        require(m, KILOGRAM, "a mass")
        if m.lower <= 0.0:  # A4.13: the bracket's proof takes every mass surely positive
            raise ValueError(f"a bracket of ln(m_0 / m_N) needs every mass surely positive, "
                             f"not {m!r} (A4.13, A2.2)")  # fmt: skip
    lower = upper = Quantity(0.0, DIMENSIONLESS)
    for before, after in zip(masses, masses[1:]):
        require(before, KILOGRAM, "a mass")
        if not after.upper < before.lower:  # A4.13: the masses fall surely
            raise ValueError(f"the masses must fall surely, not {before!r} to {after!r} (A4.13)")
        # (m_k - m_(k+1))/m_k = 1 - m_(k+1)/m_k and (m_k - m_(k+1))/m_(k+1) = m_k/m_(k+1) - 1:
        # each mass occurs once in each term (audit section 4.5, G4)
        lower = lower + (1 - after / before)
        upper = upper + (before / after - 1)
    return lower, upper


def dropped(mass, velocity, part, signs=POSITIVE):
    """A stage of mass `part` let go: (mass, velocity) of what flies on and of the stage
    (A4.14). Both keep the velocity of the moment, at the one place, so the momentum and
    the centre of mass are kept: m v = (m - m_s) v + m_s v. No kinetic energy changes."""
    mass, part = checked_mass(mass, signs), checked_mass(part, signs)  # A2.2
    checked_vector(velocity, METRE_PER_SECOND, "a velocity")
    if part.upper >= mass.lower:  # A4.14: a stage is a part of the body, lighter than it
        raise ValueError(f"a stage of {part!r} is a part of a body of {mass!r} (A4.14)")
    return (mass - part, velocity), (part, velocity)
