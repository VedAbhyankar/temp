"""Sources of the magnetic field B, by the Biot-Savart law, each with its vector potential A.

    dB = (mu0 / 4 pi) I dl x (x - l) / |x - l|^3        dA = (mu0 / 4 pi) I dl / |x - l|

Every source is a current, so the lines of B close: div B = 0, and B = curl A (A11.9). In a
flat scene a source lies in the plane and B at a place of the plane is the number B_z across
it: a wire in the plane, a loop in the plane, a dipole across it, a charge moving in it (A11.7).

Derivation: docs/tier_notes/tier11a.md, "A current turns a needle" and "Lines that close".
"""

from engine.tier0_kinematics_scalar.quantity import METRE, IndeterminateError, Quantity, require
from engine.tier1_vectors.angles import PI
from engine.tier1_vectors.vector import Vector
from engine.tier5_gravitation.calculus import sqrt
from engine.tier6_rotation.body import perpendicular
from engine.tier11a_charge import elliptic, functions
from engine.tier11a_charge.units import (
    AMPERE,
    AMPERE_METRE_SQUARED,
    COULOMB,
    MU0,
    MU0_OVER_4PI,
    SPEED_OF_LIGHT,
    TESLA,
    TESLA_METRE,
)


class UniformMagneticField:
    """The same B everywhere, as near the centre of a long coil: B_z alone in a plane (A11.7).

    A = (1/2) B x r
    """

    def __init__(self, field):
        require(field[0] if isinstance(field, Vector) else field, TESLA, "a magnetic field")
        self.field = field

    def field_at(self, at):
        return self.field

    def vector_potential_at(self, at):
        if at.axes == 2:  # (1/2) B_z z x r
            return (0.5 * self.field) * perpendicular(at)
        return 0.5 * self.field.cross(at)


class WireSegment:
    """A straight wire from `start` to `end` carrying `current` from start to end (A11.9).

        B = (mu0 I / 4 pi) (l2 / r2 - l1 / r1) (u x rho) / rho^2
        A = (mu0 I / 4 pi) ln((r2 + l2) / (r1 + l1)) u

    u: the unit vector along the wire; rho: from the wire's line to the place, at right angles;
    r1, r2: the distances to the ends; l1, l2: the ends' places along u, seen from the place.
    """

    def __init__(self, start, end, current, radius):
        require(current, AMPERE, "a current")
        require(radius, METRE, "a wire's radius")
        self.start, self.end, self.current, self.radius = start, end, current, radius
        span = end - start
        self.length = sqrt(span.dot(span))
        self.unit = (1.0 / self.length) * span

    def _geometry(self, at):
        """(rho vector, rho^2, l1, l2, r1, r2) of the place `at` (A11.9)."""
        along = (at - self.start).dot(self.unit)
        across = at - self.start - along * self.unit
        squared = across.dot(across)
        if sqrt(squared).lower < self.radius.upper:  # A11.9: a place within the wire is refused
            raise IndeterminateError(f"the place {at} may lie within the wire's radius")
        l1, l2 = -along, self.length - along
        r1, r2 = sqrt(squared + l1 * l1), sqrt(squared + l2 * l2)
        return across, squared, l1, l2, r1, r2

    def field_at(self, at):
        across, squared, l1, l2, r1, r2 = self._geometry(at)
        size = MU0_OVER_4PI * self.current * (l2 / r2 - l1 / r1) / squared
        return size * self.unit.cross(across)

    def vector_potential_at(self, at):
        _, squared, l1, l2, r1, r2 = self._geometry(at)
        ratio = _sum_clear(r2, l2, squared) / _sum_clear(r1, l1, squared)
        return (MU0_OVER_4PI * self.current * functions.log(ratio)) * self.unit


def _sum_clear(r, ell, squared):
    """r + l, written rho^2 / (r - l) where l is negative, so that no digits cancel."""
    return r + ell if ell.value >= 0.0 else squared / (r - ell)


class Loop:
    """A circular loop of radius a carrying I, by the complete elliptic integrals (A11.9, A11.10).

        B_rho = C z [(a^2 + r^2) E - alpha^2 K] / (2 alpha^2 beta rho)
        B_z = C [(a^2 - r^2) E + alpha^2 K] / (2 alpha^2 beta),   C = mu0 I / pi
        alpha^2 = a^2 + r^2 - 2 a rho, beta^2 = a^2 + r^2 + 2 a rho, m = 1 - alpha^2 / beta^2

    axis: the loop's normal, the current turning counterclockwise about it; +z in a plane.
    """

    def __init__(self, centre, radius, current, axis=None):
        require(current, AMPERE, "a current")
        self.centre, self.radius, self.current = centre, radius, current
        if centre.axes == 3:
            self.axis = (1.0 / sqrt(axis.dot(axis))) * axis
        elif axis is not None:  # A11.7: a flat scene's loop lies in its plane
            raise ValueError("a loop in a flat scene lies in the plane, its axis along z")

    def _cylindrical(self, at):
        """(height along the axis, rho vector, rho) of the place."""
        offset = at - self.centre
        if offset.axes == 2:
            return Quantity(0.0, METRE), offset, sqrt(offset.dot(offset))
        height = offset.dot(self.axis)
        across = offset - height * self.axis
        return height, across, sqrt(across.dot(across))

    def field_at(self, at):
        z, across, rho = self._cylindrical(at)
        a = self.radius
        r2 = rho * rho + z * z
        alpha2, beta2 = a * a + r2 - 2.0 * a * rho, a * a + r2 + 2.0 * a * rho
        if alpha2.lower <= 0.0:  # A11.9: the wire itself is refused
            raise IndeterminateError(f"the place {at} may lie on the loop")
        m = 4.0 * a * rho / beta2  # 1 - alpha^2 / beta^2, written with no cancellation
        k, e = elliptic.k_integral(m), elliptic.e_integral(m)
        c = MU0 * self.current / PI
        beta = sqrt(beta2)
        along = c * ((a * a - r2) * e + alpha2 * k) / (2.0 * alpha2 * beta)
        if at.axes == 2:
            return along
        result = along * self.axis
        if rho.value == 0.0 and rho.radius == 0.0:
            return result  # on the axis B has no part across it
        outward = c * z * ((a * a + r2) * e - alpha2 * k) / (2.0 * alpha2 * beta * rho * rho)
        return result + outward * across

    def moment(self):
        """The loop's magnetic moment, I pi a^2 along its axis: B far away is a dipole's."""
        size = self.current * PI * self.radius * self.radius
        return size if self.centre.axes == 2 else size * self.axis


class PointDipole:
    """A magnet as a point dipole of moment m (A11.11).

        B = (mu0 / 4 pi)(3 (m . r) r / r^5 - m / r^3);   A = (mu0 / 4 pi) m x r / r^3

    In a plane the moment is the number m_z across it (A11.7).
    """

    def __init__(self, at, moment):
        if isinstance(moment, Vector) and at.axes == 2:  # A11.7: its field would leave the plane
            raise ValueError("a flat scene's magnet points across the plane: m_z, one number")
        require(moment[0] if isinstance(moment, Vector) else moment, AMPERE_METRE_SQUARED, "m")
        self.at, self.moment = at, moment

    def field_at(self, at):
        r = at - self.at
        d2 = r.dot(r)
        d3 = d2 * sqrt(d2)
        if at.axes == 2:  # m z . r = 0 in the plane
            return -MU0_OVER_4PI * self.moment / d3
        return MU0_OVER_4PI * (
            (3.0 * self.moment.dot(r) / (d2 * d3)) * r - (1.0 / d3) * self.moment
        )

    def vector_potential_at(self, at):
        r = at - self.at
        d2 = r.dot(r)
        d3 = d2 * sqrt(d2)
        if at.axes == 2:
            return (MU0_OVER_4PI * self.moment / d3) * perpendicular(r)
        return (MU0_OVER_4PI / d3) * self.moment.cross(r)


def present_field_bound(velocity):
    """beta^2 / (1 - beta^2), beta = |v| / c: the largest relative error of a field computed
    from a source's present place, Coulomb's E and the slow charge's B, for a source in
    uniform motion at `velocity` (A11.8).

    Re-opened at Tier 11c, which proves it (A11.48): the exact field of a charge in uniform
    motion, Heaviside's, points from where the charge is now, as Coulomb's does, and is
    (1 - beta^2) / (1 - beta^2 sin^2 psi)^(3/2) times it, between 1 - beta^2 along the motion
    and gamma = 1 / sqrt(1 - beta^2) across it. Both departures, beta^2 and gamma - 1, are at
    most beta^2 / (1 - beta^2). Its B is v x E / c^2, so the slow charge's B errs by the same
    factor. A source that accelerates adds a share of relative size a r / c^2, which this leaves out."""
    beta2 = velocity.dot(velocity) / (SPEED_OF_LIGHT * SPEED_OF_LIGHT)
    if beta2.upper >= 1.0:  # A11.8: a source surely slower than light has a present field
        raise ValueError(f"a source at {velocity!r} is not surely slower than light (A11.8)")
    return beta2 / (1.0 - beta2)


class SlowCharge:
    """A charge moving slowly: B = (mu0 / 4 pi) q v x r / r^3, A = (mu0 / 4 pi) q v / r (A11.8).

    Its exact field is Tier 11c's; this one's relative error is at most `bound`, beta^2 /
    (1 - beta^2), while the charge moves uniformly (A11.48).
    """

    def __init__(self, charge, at, velocity):
        require(charge, COULOMB, "a charge")
        self.charge, self.at, self.velocity = charge, at, velocity
        self.bound = present_field_bound(velocity)  # A11.8: refused at or above c

    def field_at(self, at):
        r = at - self.at
        d2 = r.dot(r)
        return (MU0_OVER_4PI * self.charge / (d2 * sqrt(d2))) * self.velocity.cross(r)

    def vector_potential_at(self, at):
        r = at - self.at
        return (MU0_OVER_4PI * self.charge / sqrt(r.dot(r))) * self.velocity


def field_of(sources, at):
    """B of several sources at `at`: the sum of theirs (A11.4)."""
    total = Vector.zero(3, TESLA) if at.axes == 3 else Quantity(0.0, TESLA)
    for source in sources:
        total = total + source.field_at(at)
    return total


def vector_potential_of(sources, at):
    """A of several sources at `at`, in T m (A11.4, A11.9)."""
    total = Vector.zero(at.axes, TESLA_METRE)
    for source in sources:
        total = total + source.vector_potential_at(at)
    return total
