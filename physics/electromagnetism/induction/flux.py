"""The magnetic flux through a ring, and the inductances that turn currents into flux.

- A point dipole on a ring's axis, its moment along the axis, z from the ring's plane:
  Phi(z) = mu0 p a^2 / (2 (a^2 + z^2)^(3/2)), proven.
- Any source through any ring: Phi = the integral of A . dl round the ring (Stokes), by the
  trapezoid rule, exact to rounding for a periodic integrand as the points grow; its error is
  estimated from the same sum at half the points.
- Two coaxial circles: Maxwell's mutual inductance through K and E (Tier 11a's AGM), proven.
- A thin ring of round wire: the leading term of its self-inductance, its next term declared.

Derivation: docs/notes/tier_notes/tier11b.md, "Flux" and "Two rings and a symmetric number".
"""

TIER = (11, "b")  # the tier that introduced this module

from mathematics.core.quantity import METRE, Quantity, require
from mathematics.special import angles
from mathematics.special.angles import PI
from mathematics.geometry.vector import Vector
from mathematics.analysis import calculus
from mathematics.analysis.calculus import sqrt
from mathematics.special.elliptic_integrals import e_integral, k_integral
from mathematics.special.elementary import log
from physics.electromagnetism.charge.units import AMPERE_METRE_SQUARED, MU0, TESLA_METRE

THIN_RING = 0.1  # the thin-ring formula is used for b/a at most this (A11.22)
POINTS = 64  # the trapezoid rule's points round a ring, before the check at half of them


def dipole_flux_on_axis(moment, radius, offset):
    """The flux of a point dipole on a ring's axis through the ring (A11.19).

        Phi = mu0 p a^2 / (2 (a^2 + z^2)^(3/2))

    moment: p, along the ring's normal (negative: against it)
    offset: z, the dipole's distance from the ring's plane along its axis"""
    require(moment, AMPERE_METRE_SQUARED, "a magnetic moment")
    require(radius, METRE, "a ring's radius")
    squared = radius * radius + offset * offset
    return MU0 * moment * radius * radius / (2.0 * squared * sqrt(squared))


def slope(flux, offset):
    """dPhi/dz of a flux written as a function of one offset z, exact within its range (A5.18).

    A slope of a slope is the second derivative: slope(lambda z: slope(f, z), z)."""
    return calculus.partial(lambda place: flux(place[0]), Vector(offset), 0)


def ring_frame(normal):
    """(n, e1, e2): the ring's unit normal and two unit vectors in its plane, e1 x e2 = n.

    In a plane (two axes) the normal is +z out of the plane, and e1, e2 are x and y."""
    axes = normal.axes
    if axes == 2:
        return None, Vector(Quantity(1.0), Quantity(0.0)), Vector(Quantity(0.0), Quantity(1.0))
    n = normal * (1.0 / normal.magnitude())
    helper = Vector(Quantity(1.0), Quantity(0.0), Quantity(0.0))
    if abs(n[0].value) > 0.9:
        helper = Vector(Quantity(0.0), Quantity(1.0), Quantity(0.0))
    across = n.cross(helper)
    e1 = across * (1.0 / across.magnitude())
    return n, e1, n.cross(e1)


def _circulation(centre, e1, e2, radius, vector_potential, points):
    """The trapezoid rule's sum for the integral of A . dl round the circle, counterclockwise
    about e1 x e2: (2 pi a / N) sum of A(r_k) . t_k."""
    total = Quantity(0.0, TESLA_METRE)
    for k in range(points):
        turn = 2.0 * PI * (k / points)
        c, s = angles.cos(turn), angles.sin(turn)
        place = centre + radius * (c * e1 + s * e2)
        total = total + vector_potential(place).dot(c * e2 - s * e1)
    return total * (2.0 * PI * radius / points)


def flux_through_ring(centre, normal, radius, vector_potential, points=POINTS):
    """The flux through a ring, the integral of A . dl round it, counterclockwise about its
    normal: by Stokes's theorem, the integral of B . dA over any surface it bounds (A11.19).

    vector_potential: A(place), a vector in T m, from any source of a field
    normal: the ring's axis (in a plane, any vector of two axes: the ring lies in the plane)
    The range is widened by the gap between N points and N/2: an estimate, since the
    integrand is periodic and the rule's error falls faster than any power of 1/N."""
    require(radius, METRE, "a ring's radius")
    if points < 8 or points % 2:  # A11.19: the check at half the points needs an even N
        raise ValueError(f"the rule takes an even number of points, at least 8, not {points}")
    _, e1, e2 = ring_frame(normal)
    fine = _circulation(centre, e1, e2, radius, vector_potential, points)
    coarse = _circulation(centre, e1, e2, radius, vector_potential, points // 2)
    gap = fine - coarse
    return fine.widened_by(Quantity(abs(gap.value) + gap.radius, gap.dimension))


def coupling_parameter(radius_a, radius_b, separation):
    """m = k^2 = 4 a b / ((a + b)^2 + d^2): the elliptic parameter of two coaxial circles."""
    total = radius_a + radius_b
    return 4.0 * radius_a * radius_b / (total * total + separation * separation)


def mutual_inductance_of_rings(radius_a, radius_b, separation):
    """Maxwell's mutual inductance of two coaxial circles, d apart (A11.23).

        M = mu0 sqrt(a b) ((2/k - k) K(k^2) - (2/k) E(k^2)),  k^2 = 4 a b / ((a + b)^2 + d^2)

    It is symmetric in the two circles, as Neumann's double integral is. Two circles that
    coincide have k = 1, where K diverges: refused."""
    require(radius_a, METRE, "a ring's radius")
    require(radius_b, METRE, "a ring's radius")
    m = coupling_parameter(radius_a, radius_b, separation)
    if m.upper >= 1.0:  # A11.23: coincident circles have no finite mutual inductance
        raise ValueError("two circles that may coincide have no finite mutual inductance")
    k = sqrt(m)
    bracket = (2.0 / k - k) * k_integral(m) - (2.0 / k) * e_integral(m)
    return MU0 * sqrt(radius_a * radius_b) * bracket


def self_inductance_of_ring(radius, wire_radius, surface=False):
    """The self-inductance of a thin ring of round wire, its next term declared (A11.22).

        L = mu0 a (ln(8 a / b) - 7/4)    current spread evenly through the wire
        L = mu0 a (ln(8 a / b) - 2)      current on the wire's surface (high frequency)

    The next term is of size mu0 a (b/a)^2 ln(8a/b); the range is widened by
    mu0 a (b/a)^2 (ln(8a/b) + 1), a bound on it with its coefficient from memory
    (Rosa and Grover 1912 to read). A ring with b/a above 0.1 is refused."""
    require(radius, METRE, "a ring's radius")
    require(wire_radius, METRE, "a wire's radius")
    ratio = wire_radius / radius
    if ratio.upper > THIN_RING or ratio.lower <= 0.0:  # A11.22: the thin-ring formula's domain
        raise ValueError(f"a thin ring has 0 < b/a <= {THIN_RING}, not {ratio!r}")
    logarithm = log(8.0 / ratio)
    leading = MU0 * radius * (logarithm - (2.0 if surface else 1.75))
    next_term = MU0 * radius * ratio * ratio * (logarithm + 1.0)  # A11.22: declared, unproven
    return leading.widened_by(abs(next_term))
