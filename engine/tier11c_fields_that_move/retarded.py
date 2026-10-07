"""The field of a point charge from its own past: the retarded time and Lienard and
Wiechert's field, with Heaviside's field of a charge in uniform motion beside them.

The field at x and t depends on the charge where it was when its light left: at the
retarded time t_r, the root of

    g(t_r) = c (t - t_r) - |x - r(t_r)| = 0.

For a charge slower than light g falls strictly (its slope is -c plus at most |v| < c), so
the root is unique; a bracket on which g changes sign, its signs proven with ranges, holds
it (A11.43). There, with n the unit vector from the retarded place, R the distance,
beta = v / c and kappa = 1 - n . beta,

    E = k q [ (n - beta)(1 - beta^2) / (kappa^3 R^2) + n x ((n - beta) x beta') / (kappa^3 R c) ],
    B = n x E / c,

beta' = a / c. The first term falls as 1/R^2, Coulomb's field squashed by the motion; the
second as 1/R, the radiation. Paths are written once and run with floats or with the
engine's quantities (Tier 10's two arithmetics). Every number is in SI units, as plain
dimensionless quantities; the caller names the unit. Derivation: docs/tier_notes/tier11c.md,
"The field is the source's past".
"""

import math

from engine.tier0_kinematics_scalar.quantity import Quantity
from engine.tier10_analytical import numbers
from engine.tier11c_fields_that_move import units

LIGHT = units.C.value
K_RANGE = units.COULOMB_CONSTANT.value, units.COULOMB_CONSTANT.radius
MU0_OVER_4PI = units.MU0.value / (4.0 * math.pi)  # N/A^2, the midpoint, for float fields


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def _scale(s, a):
    return tuple(s * x for x in a)


def _dot(a, b):
    total = a[0] * b[0]
    for x, y in zip(a[1:], b[1:]):
        total = total + x * y
    return total


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _three(a):
    return tuple(a) + (0.0,) * (3 - len(a))


class SourcePlaceError(ValueError):
    """A field asked for at its point charge's own place, where R = 0 and it is undefined
    (A11.43)."""


def _apart(distance_squared, x, when):
    """Refuse a reading whose distance from the charge may be zero (A11.43). A point charge's
    field grows as 1 / R^2 without bound as R falls to 0, and at R = 0 it has no value; a
    range of R^2 that reaches 0 cannot tell the reading from that place."""
    if not distance_squared.lower > 0.0:  # A11.43: the field at the charge's own place
        raise SourcePlaceError(
            f"a point charge's field is undefined at its own place: the reading at {x} m {when} "
            f"may lie where the charge is, R^2 = {distance_squared} m^2 (A11.43)"
        )


class Path:
    """A charge's motion: position(t), velocity(t), acceleration(t), each a 3-tuple, in
    either arithmetic; `fastest` bounds its speed, surely below c (A11.43)."""

    fastest = 0.0

    def check(self, speed=LIGHT):
        if not self.fastest < speed:  # A11.43: the retarded time is unique below c
            raise ValueError(
                f"a charge as fast as {self.fastest} m/s is not slower than light ({speed} m/s): "
                "its retarded time need not be unique (A11.43)"
            )


class Rest(Path):
    """A charge at rest at `place`."""

    def __init__(self, place):
        self.place = _three(place)

    def position(self, t):
        return self.place

    def velocity(self, t):
        return (0.0, 0.0, 0.0)

    def acceleration(self, t):
        return (0.0, 0.0, 0.0)


class Uniform(Path):
    """A charge at `place` at time `t0`, moving at the constant `velocity` for all time."""

    def __init__(self, place, velocity, t0=0.0):
        self.place, self.v, self.t0 = _three(place), _three(velocity), t0
        self.fastest = math.sqrt(math.fsum(x * x for x in self.v)) * (1.0 + 2.0**-50)

    def position(self, t):
        return _add(self.place, _scale(t - self.t0, self.v))

    def velocity(self, t):
        return self.v

    def acceleration(self, t):
        return (0.0, 0.0, 0.0)


class Oscillating(Path):
    """A charge at centre + amplitude cos(omega t + phase): a dipole's moving half."""

    def __init__(self, centre, amplitude, omega, phase=0.0):
        self.centre, self.amplitude = _three(centre), _three(amplitude)
        self.omega, self.phase = omega, phase
        size = math.sqrt(math.fsum(x * x for x in self.amplitude))
        self.fastest = size * omega * (1.0 + 2.0**-48)

    def position(self, t):
        return _add(self.centre, _scale(numbers.cos(self.omega * t + self.phase), self.amplitude))

    def velocity(self, t):
        return _scale(-self.omega * numbers.sin(self.omega * t + self.phase), self.amplitude)

    def acceleration(self, t):
        w2 = self.omega * self.omega
        return _scale(-w2 * numbers.cos(self.omega * t + self.phase), self.amplitude)


class Stopping(Path):
    """A charge moving at `velocity` that slows uniformly to rest between t = 0 and t =
    `duration`, from `place` at t = 0: Thomson's kink."""

    def __init__(self, place, velocity, duration):
        self.place, self.v, self.duration = _three(place), _three(velocity), duration
        self.fastest = math.sqrt(math.fsum(x * x for x in self.v)) * (1.0 + 2.0**-50)

    def _part(self, t):
        if _value(t) <= 0.0:
            return "before"
        return "slowing" if _value(t) < self.duration else "after"

    def position(self, t):
        part = self._part(t)
        if part == "before":
            return _add(self.place, _scale(t, self.v))
        if part == "slowing":
            return _add(self.place, _scale(t - t * t / (2.0 * self.duration), self.v))
        return _add(self.place, _scale(0.5 * self.duration, self.v))

    def velocity(self, t):
        part = self._part(t)
        if part == "before":
            return self.v
        if part == "slowing":
            return _scale(1.0 - t / self.duration, self.v)
        return (0.0, 0.0, 0.0)

    def acceleration(self, t):
        if self._part(t) == "slowing":
            return _scale(-1.0 / self.duration, self.v)
        return (0.0, 0.0, 0.0)


class Starting(Path):
    """A charge at rest at `place` until t = 0 that speeds up uniformly to `velocity` by t =
    `duration`, and moves steadily after: a switch thrown, its news leaving at c."""

    def __init__(self, place, velocity, duration):
        self.place, self.v, self.duration = _three(place), _three(velocity), duration
        self.fastest = math.sqrt(math.fsum(x * x for x in self.v)) * (1.0 + 2.0**-50)

    def _part(self, t):
        if _value(t) <= 0.0:
            return "before"
        return "speeding" if _value(t) < self.duration else "after"

    def position(self, t):
        part = self._part(t)
        if part == "before":
            return self.place
        if part == "speeding":
            return _add(self.place, _scale(t * t / (2.0 * self.duration), self.v))
        return _add(self.place, _scale(t - 0.5 * self.duration, self.v))

    def velocity(self, t):
        part = self._part(t)
        if part == "before":
            return (0.0, 0.0, 0.0)
        return _scale(t / self.duration, self.v) if part == "speeding" else self.v

    def acceleration(self, t):
        if self._part(t) == "speeding":
            return _scale(1.0 / self.duration, self.v)
        return (0.0, 0.0, 0.0)


def _value(x):
    return x.value if isinstance(x, Quantity) else x


def _g(path, x, t, tr, c):
    d = _sub(x, path.position(tr))
    return c * (t - tr) - numbers.sqrt(_dot(d, d))  # A11.34: news leaves at c, no sooner


def retarded_time(path, x, t, c=LIGHT):
    """The retarded time of the field at x (3-tuple, m) and t (s), as a proven range: the
    float root of g by bisection, then a bracket around it on which g's sign is proven
    with ranges, at each end (A11.43). Its width is a few units of the last place of t."""
    path.check(c)
    x = _three(x)
    d0 = _sub(x, path.position(t))
    high = t  # g(t) = -|x - r(t)| <= 0
    low = t - math.sqrt(_dot(d0, d0)) / (c - path.fastest) - 1e-30  # g(low) >= 0
    for _ in range(200):
        middle = 0.5 * (low + high)
        if middle in (low, high):
            break
        if _g(path, x, t, middle, c) > 0.0:
            low = middle
        else:
            high = middle
    width = 4.0 * math.ulp(abs(t) + abs(low) + 1e-300)
    for _ in range(60):
        a, b = low - width, high + width
        if (
            _g(path, x, Quantity(t), Quantity(a), c).lower >= 0.0
            and _g(path, x, Quantity(t), Quantity(b), c).upper <= 0.0
        ):
            middle = 0.5 * a + 0.5 * b
            return Quantity(middle, radius=math.nextafter(max(b - middle, middle - a), math.inf))
        width *= 4.0
    raise ArithmeticError(f"the retarded time at {x}, {t} could not be bracketed (A11.43)")


def lienard_wiechert(q, path, x, t, c=LIGHT, k=None):
    """(E, B) of a point charge q (C) moving on `path`, at x (m) and t (s), from its retarded
    place, velocity and acceleration (A11.43): E in V/m and B in T, each a 3-tuple of
    quantities with proven ranges for the path as given. k: Coulomb's constant as a
    quantity, k = 1/(4 pi eps0); our universe's by default. At the charge's own place, where
    R = 0, the field is undefined and the reading is refused with a SourcePlaceError (A11.43):
    the present place is checked first, since R = c (t - t_r) vanishes exactly when x is
    where the charge is at t."""
    if k is None:
        k = Quantity(K_RANGE[0], radius=K_RANGE[1])
    place = tuple(Quantity(float(v)) for v in _three(x))
    now = _sub(place, path.position(Quantity(t)))
    _apart(
        _dot(now, now), x, f"at {t} s"
    )  # A11.43: R = 0 exactly where x is the charge's present place
    tr = retarded_time(path, x, t, c)
    x = place
    r = path.position(tr)
    v = path.velocity(tr)
    a = path.acceleration(tr)
    d = _sub(x, r)
    R2 = _dot(d, d)
    _apart(R2, x, f"at {t} s")  # A11.43
    R = numbers.sqrt(R2)
    n = _scale(1.0 / R, d)
    beta = _scale(1.0 / c, v)
    accel = _scale(1.0 / c, a)
    kappa = 1.0 - _dot(n, beta)
    n_beta = _sub(n, beta)
    near = _scale((1.0 - _dot(beta, beta)) / (kappa * kappa * kappa * R * R), n_beta)
    far = _scale(1.0 / (kappa * kappa * kappa * R * c), _cross(n, _cross(n_beta, accel)))
    E = _scale(k * q, _add(near, far))
    B = _scale(1.0 / c, _cross(n, E))
    return E, B


def heaviside_field(q, present, velocity, x, c=LIGHT, k=None):
    """E (V/m) of a charge q in uniform motion, from its present place (A11.43, A11.48):

        E = k q (1 - beta^2) R_p / (R_p^3 (1 - beta^2 sin^2 psi)^(3/2)),

    R_p from the present place, psi its angle to the velocity. It points away from where the
    charge is now, though it left the charge earlier."""
    if k is None:
        k = Quantity(K_RANGE[0], radius=K_RANGE[1])
    d = tuple(Quantity(float(a)) - Quantity(float(b)) for a, b in zip(_three(x), _three(present)))
    beta = tuple(Quantity(float(u) / c) for u in _three(velocity))
    b2 = _dot(beta, beta)
    R2 = _dot(d, d)
    _apart(R2, x, "now")  # A11.43, A11.48: undefined at the charge's own place
    cross = _cross(d, beta)
    sin2_b2 = _dot(cross, cross) / R2  # beta^2 sin^2 psi
    squash = 1.0 - sin2_b2
    factor = k * q * (1.0 - b2) / (R2 * numbers.sqrt(R2) * squash * numbers.sqrt(squash))
    return _scale(factor, d)


def coulomb_field(q, place, x, k=None):
    """E (V/m) of a charge q at `place`, as if its news arrived at once: the instantaneous
    model the retarded field replaces (A11.48)."""
    return heaviside_field(q, place, (0.0, 0.0, 0.0), x, k=k)


def boosted_floats(rest_fields, velocity, d, c=LIGHT):
    """(E, B) in floats at d (m) from where a source is now, the source moving uniformly at
    `velocity` (m/s), from its fields in its own frame: rest_fields(r) gives (E', B') at r
    from it there (A11.48).

    Maxwell's equations hold in every inertial frame, so a source in uniform motion carries
    its rest fields by Lorentz's transformation. With e the unit along v, the place d from
    the present place, both read at one time in the lab, lies at r = d + (gamma - 1)(d . e) e
    from the source in its own frame, lengths along the motion being gamma times longer
    there; the lab's fields are

        E = E'_par + gamma (E'_perp - v x B'),   B = B'_par + gamma (B'_perp + v x E' / c^2)

    (Jackson, Classical Electrodynamics, 3rd ed., section 11.10). Coulomb's field so carried
    is Heaviside's; a magnet's, with E' = 0, gives B = L B0(D r) and E = -v x B exactly."""
    v = tuple(float(u) for u in _three(velocity))
    v2 = _dot(v, v)
    if not v2 < c * c:  # A11.48: a source surely slower than light has a rest frame
        raise ValueError(f"a source at {velocity!r} m/s is not slower than light (A11.48)")
    if v2 == 0.0:
        return rest_fields(tuple(d))
    speed = math.sqrt(v2)
    e = _scale(1.0 / speed, v)
    gamma = 1.0 / math.sqrt(1.0 - v2 / (c * c))
    along = _dot(d, e)
    E0, B0 = rest_fields(_add(d, _scale((gamma - 1.0) * along, e)))
    E_par, B_par = _scale(_dot(E0, e), e), _scale(_dot(B0, e), e)
    E = _add(E_par, _scale(gamma, _sub(_sub(E0, E_par), _cross(v, B0))))
    B = _add(B_par, _scale(gamma, _add(_sub(B0, B_par), _scale(1.0 / (c * c), _cross(v, E0)))))
    return E, B


def dipole_rest_floats(moment, r, mu0_over_4pi=MU0_OVER_4PI):
    """(E, B) of a point magnet of moment m (A m^2) at rest, at r (m) from it, in floats: no
    E, and B = (mu0 / 4 pi)(3 (m . r) r / r^5 - m / r^3), 11a's PointDipole."""
    r2 = _dot(r, r)
    if r2 == 0.0:  # A11.43: a point source's field is undefined at its own place
        raise SourcePlaceError("a point magnet's field is undefined at its own place")
    r3 = r2 * math.sqrt(r2)
    B = _sub(_scale(3.0 * _dot(moment, r) / (r2 * r3), r), _scale(1.0 / r3, moment))
    return (0.0, 0.0, 0.0), _scale(mu0_over_4pi, B)


def moving_dipole_floats(moment, present, velocity, x, c=LIGHT):
    """(E, B) in floats at x (m) of a point magnet of rest moment m (A m^2), now at `present`
    (m) and moving uniformly at `velocity` (m/s): its rest field carried by boosted_floats
    (A11.48), the exact field the present dipole's is compared with (11a's A11.8)."""
    d = _sub(_three(x), _three(present))
    return boosted_floats(lambda r: dipole_rest_floats(_three(moment), r), velocity, d, c)


def force(q, E, B, v=(0.0, 0.0, 0.0)):
    """The Lorentz force q (E + v x B) on a test charge q (C) moving at v (m/s), in N."""
    v = tuple(Quantity(float(u)) for u in _three(v))
    return _scale(q, _add(E, _cross(v, B)))
