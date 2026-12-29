"""The induced electric field: a changing B makes an E whose lines close on themselves.

    E = -dA/dt (the Coulomb gauge),   curl E = -dB/dt

Three sources of a changing A, each with its E in closed form or by duals (A11.25):

- a long solenoid whose field inside rises at a steady rate: E = -(rho/2) dB/dt round circles
  inside, -(R^2/(2 rho)) dB/dt outside, where B is zero;
- a point magnet carried at a velocity v: A(x - r(t)), so E = -v x B = (v . grad) A - grad (v . A),
  by duals;
- a ring whose current changes at dI/dt: E = -(dI/dt) A_1, with A_1 the ring's vector
  potential per ampere through K and E.

Each has a curl and no source: by Stokes its work round a closed loop is -dPhi/dt, so it is the
gradient of no potential. Every field here is the field of the sources' present state, the
quasi-static limit (A11.26).

Derivation: docs/notes/tier_notes/tier11b.md, "A field with no source".
"""

TIER = (11, "b")  # the tier that introduced this module

from mathematics.core.quantity import (
    METRE,
    SECOND,
    IndeterminateError,
    Quantity,
    between,
    require,
)
from mathematics.special import angles
from mathematics.special.angles import PI
from mathematics.geometry.vector import Vector
from mathematics.analysis import calculus
from mathematics.analysis.calculus import sqrt
from physics.rotation.body import perpendicular
from mathematics.special import elliptic_integrals as elliptic
from physics.electromagnetism.charge.units import (
    AMPERE,
    COULOMB,
    MU0,
    TESLA,
    TESLA_METRE,
    VOLT_PER_METRE,
    WEBER,
)

TESLA_PER_SECOND = TESLA / SECOND
AMPERE_PER_SECOND = AMPERE / SECOND


def _turned(axis, across):
    """n x rho: the in-plane offset turned a quarter turn about the axis (in a plane, about z)."""
    return perpendicular(across) if across.axes == 2 else axis.cross(across)


def _cylindrical(centre, axis, at):
    """(height along the axis, the offset across it, its length rho) of a place."""
    offset = at - centre
    if offset.axes == 2:
        return Quantity(0.0, METRE), offset, sqrt(offset.dot(offset))
    height = offset.dot(axis)
    across = offset - height * axis
    return height, across, sqrt(across.dot(across))


def _unit(axis):
    return None if axis is None else (1.0 / sqrt(axis.dot(axis))) * axis


class SolenoidRamp:
    """A long solenoid of radius R about `axis`, its field inside B(t) = B0 + (dB/dt) t.

    The field is uniform inside and zero outside: the long-solenoid limit (A11.25). In a plane
    the axis is z, across the plane, and B is the number B_z."""

    def __init__(self, centre, radius, rate, axis=None, field=None):
        require(radius, METRE, "a solenoid's radius")
        require(rate, TESLA_PER_SECOND, "a rate of change of B")
        if centre.axes == 3 and axis is None:  # A11.25: a solenoid in space has an axis
            raise ValueError("a solenoid in three axes needs its axis")
        self.centre, self.radius, self.rate, self.axis = centre, radius, rate, _unit(axis)
        self.start_field = Quantity(0.0, TESLA) if field is None else field

    def inside(self, at):
        """Whether the place is surely inside (True), surely outside (False), or on the wall."""
        _, _, rho = _cylindrical(self.centre, self.axis, at)
        if rho.upper < self.radius.lower:
            return True
        if rho.lower > self.radius.upper:
            return False
        return None

    def field_at(self, at, time):
        """B at a place and a time: B0 + (dB/dt) t inside, zero outside; on the wall, both."""
        inside = self.field_rate_at(at) * time + self.start_field
        where = self.inside(at)
        value = inside if where else 0.0 * inside
        if where is None:
            value = between(inside, 0.0 * inside)
        return value if at.axes == 2 else value * self.axis

    def field_rate_at(self, at):
        """dB/dt along the axis at a place, a number: the rate inside, zero outside."""
        where = self.inside(at)
        if where is None:
            return between(self.rate, 0.0 * self.rate)
        return self.rate if where else 0.0 * self.rate

    def flux(self, time):
        """The flux through any circle round the axis wider than the solenoid, pi R^2 B(t)."""
        return PI * self.radius * self.radius * (self.start_field + self.rate * time)

    def electric_at(self, at):
        """The induced E, round circles about the axis (A11.25).

        inside: E = -(1/2) (dB/dt) n x rho        outside: E = -(R^2/(2 rho^2)) (dB/dt) n x rho
        """
        _, across, rho = _cylindrical(self.centre, self.axis, at)
        turned = _turned(self.axis, across)
        near = (-0.5 * self.rate) * turned
        if rho.value == 0.0 and rho.radius == 0.0:
            return near
        far = (-0.5 * self.rate * self.radius * self.radius / (rho * rho)) * turned
        where = self.inside(at)
        if where is None:  # A11.25: on the wall the field lies between the two forms
            return Vector(*(between(n, f) for n, f in zip(near, far)))
        return near if where else far


def ring_potential_per_ampere(centre, radius, axis, at):
    """A_1, the vector potential of a ring per ampere, counterclockwise about its axis.

        A = (mu0 I beta / (2 pi rho^2)) ((1 - m/2) K(m) - E(m)) n x rho
        beta^2 = (a + rho)^2 + z^2,   m = 4 a rho / beta^2
    On the axis it is zero; the wire itself is refused (A11.25)."""
    z, across, rho = _cylindrical(centre, _unit(axis), at)
    if rho.value == 0.0 and rho.radius == 0.0:
        return Vector.zero(at.axes, TESLA_METRE / AMPERE)
    beta2 = (radius + rho) * (radius + rho) + z * z
    m = 4.0 * radius * rho / beta2
    if m.upper >= 1.0:  # A11.25: on the wire the potential has no finite value
        raise IndeterminateError(f"the place {at} may lie on the ring's wire")
    bracket = (1.0 - 0.5 * m) * elliptic.k_integral(m) - elliptic.e_integral(m)
    size = MU0 * sqrt(beta2) * bracket / (2.0 * PI * rho * rho)
    return size * _turned(_unit(axis), across)


class ChangingRing:
    """A ring whose current changes at dI/dt: its induced E is -(dI/dt) A_1 (A11.25)."""

    def __init__(self, centre, radius, current_rate, axis=None):
        require(current_rate, AMPERE_PER_SECOND, "a rate of change of current")
        self.centre, self.radius, self.current_rate, self.axis = centre, radius, current_rate, axis

    def electric_at(self, at):
        return -self.current_rate * ring_potential_per_ampere(
            self.centre, self.radius, self.axis, at
        )


class CarriedMagnet:
    """A point magnet (11a's PointDipole) carried at a velocity v: the field it makes at a
    place is E = -v x B to first order in v/c (A11.25).

    In the magnet's rest frame E' = 0 and B' is the dipole's field; the fields transform as
    E = gamma (E' - v x B') across v and E_par = E'_par (Einstein 1905, section 6; Jackson,
    Classical Electrodynamics, 3rd ed., section 11.10), so E = -v x B in the lab. The code
    takes B as the rest field carried along, B'(x - r(t)), which drops gamma and the
    contraction along v: the field is right to first order in v/c, and the omitted term is of
    order (v/c)^2 (Heaviside's field of a moving source), inside the quasi-static model error
    (3/2) eps^2 of section 4.5, carried with A11.26 (the audit's sprint 5). For a
    constant v the identity v x (curl A) = grad (v . A) - (v . grad) A gives

        -v x B = (v . grad) A - grad (v . A).

    The first term is -dA/dt of A(x - r(t)), by duals; the second is the field of the scalar
    potential phi = v . A = (v x m) . r / (4 pi eps0 c^2 r^3), that of an electric dipole
    p = v x m / c^2: the moving magnet's polarization, present in the Coulomb gauge as the
    instantaneous potential of its charge density. The second term is a gradient, so its curl
    is zero: the first term alone and the sum both have the curl -dB/dt, and every circulation
    and EMF is the first term's; the force q E on a charge near the magnet carries both
    (docs/notes/rigor/archive/tier11b_audit.md, section 4.4, D1). Each partial is a dual's slope, exact
    within the ranges of the arithmetic (A5.18)."""

    def __init__(self, dipole, velocity):
        self.dipole, self.velocity = dipole, velocity

    def _along_velocity(self, field, at):
        total = None
        for axis in range(at.axes):
            term = self.velocity[axis] * calculus.partial(field, at, axis)
            total = term if total is None else total + term
        return total

    def electric_at(self, at):
        """-v x B: (v . grad) A, the rotational part, minus grad (v . A), the electric
        dipole v x m / c^2's field (A11.25)."""
        rotational = self._along_velocity(self.dipole.vector_potential_at, at)

        def scalar_potential(place):  # phi = v . A, the electric dipole's potential
            return self.velocity.dot(self.dipole.vector_potential_at(place))

        return rotational - calculus.gradient(scalar_potential, at)

    def field_rate_at(self, at):
        """dB/dt at a fixed place, -(v . grad) B: a vector, or B_z's rate in a plane."""
        return -self._along_velocity(self.dipole.field_at, at)


def induced_field_of(sources, at):
    """The induced E of several changing sources at a place: the sum of theirs (A11.25)."""
    total = Vector.zero(at.axes, VOLT_PER_METRE)
    for source in sources:
        total = total + source.electric_at(at)
    return total


def curl_of_induced_field(sources, at):
    """curl E at a place, by duals: Faraday's law in its local form says it is -dB/dt."""
    return calculus.curl(lambda place: induced_field_of(sources, place), at)


def circulation(sources, centre, radius, points=64):
    """The work per unit charge round a circle in the plane (or about z in space), by the
    trapezoid rule, its error estimated from half the points: by Stokes, -dPhi/dt."""
    if points < 8 or points % 2:  # A11.25: the check at half the points needs an even count
        raise ValueError(f"the rule takes an even number of points, at least 8, not {points}")

    def total(n):
        acc = Quantity(0.0, VOLT_PER_METRE)
        for k in range(n):
            turn = 2.0 * PI * (k / n)
            c, s = angles.cos(turn), angles.sin(turn)
            if centre.axes == 2:
                spoke = Vector(c * radius, s * radius)
                tangent = Vector(-s, c)
            else:
                spoke = Vector(c * radius, s * radius, 0.0 * radius)
                tangent = Vector(-s, c, Quantity(0.0))
            acc = acc + induced_field_of(sources, centre + spoke).dot(tangent)
        return acc * (2.0 * PI * radius / n)

    fine, coarse = total(points), total(points // 2)
    gap = fine - coarse
    return fine.widened_by(Quantity(abs(gap.value) + gap.radius, gap.dimension))


def push_on_charge(charge, sources, at):
    """q E: the induced field's force on a charge at rest, the push no static charge gives."""
    require(charge, COULOMB, "a charge")
    return charge * induced_field_of(sources, at)


def betatron_ratio(field_at_orbit, flux_inside, orbit_radius):
    """B at the orbit over the mean B inside it, B_orbit / (Phi / (pi r^2)).

    A charge whose momentum grows from rest under the induced field keeps its radius exactly
    when this ratio is 1/2: Wideroe's condition, which Kerst's betatron met."""
    require(flux_inside, WEBER, "a flux")
    return field_at_orbit * PI * orbit_radius * orbit_radius / flux_inside
