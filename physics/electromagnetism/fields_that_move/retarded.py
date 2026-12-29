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
dimensionless quantities; the caller names the unit. Derivation: docs/notes/tier_notes/tier11c.md,
"The field is the source's past".
"""

TIER = (11, "c")  # the tier that introduced this module

import math

from mathematics.core.quantity import Quantity
from mathematics.core import numbers
from physics.electromagnetism.fields_that_move import units

LIGHT = units.C.value
K_RANGE = units.COULOMB_CONSTANT.value, units.COULOMB_CONSTANT.radius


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


class Arc(Path):
    """A charge driven along a circle: at rest at the arc's start until `t0`, sped up to
    `speed` by a smooth ramp of `ramp` seconds, steady, slowed by the mirror ramp, and at rest
    at the arc's end after. The ramp's speed is speed (3 u^2 - 2 u^3), u the ramp's fraction
    gone, so the speed and the acceleration are continuous. The circle has `centre` and
    `radius`; the arc starts at `start` radians from the first axis and turns through
    `angle` radians, counter-clockwise for sense +1 and clockwise for -1. The driver supplies
    every force the motion needs (A11.53)."""

    def __init__(self, centre, radius, start, angle, speed, ramp, sense=1, t0=0.0):
        if not (radius > 0.0 and angle > 0.0 and speed > 0.0 and ramp > 0.0 and sense in (1, -1)):
            raise ValueError("an arc has a positive radius, angle, speed and ramp, sense +1 or -1")
        self.centre, self.radius, self.start, self.angle = _three(centre), radius, start, angle
        self.speed, self.ramp, self.sense, self.t0 = speed, ramp, sense, t0
        self.length = radius * angle
        if self.length < speed * ramp:
            raise ValueError(f"an arc of {self.length} m is shorter than its two ramps cover")
        self.steady = (self.length - speed * ramp) / speed  # s at full speed
        self.t1 = t0 + 2.0 * ramp + self.steady  # the moment it comes to rest
        self.fastest = speed * (1.0 + 2.0**-50)

    def _state(self, t):
        """(distance along the arc, speed, rate of change of speed) at t."""
        V, T, u = self.speed, self.ramp, _value(t)
        if u <= self.t0:
            return 0.0 * t, 0.0 * t, 0.0 * t
        if u >= self.t1:
            return self.length + 0.0 * t, 0.0 * t, 0.0 * t
        if u < self.t0 + T:
            s = (t - self.t0) / T
            return V * T * (s * s * s - 0.5 * s * s * s * s), V * s * s * (3.0 - 2.0 * s), \
                6.0 * V * s * (1.0 - s) / T  # fmt: skip
        if u <= self.t1 - T:
            return 0.5 * V * T + V * (t - self.t0 - T), V + 0.0 * t, 0.0 * t
        w = (self.t1 - t) / T
        return self.length - V * T * (w * w * w - 0.5 * w * w * w * w), \
            V * w * w * (3.0 - 2.0 * w), -6.0 * V * w * (1.0 - w) / T  # fmt: skip

    def _turn(self, t):
        distance, speed, rate = self._state(t)
        theta = self.start + self.sense * distance / self.radius
        return numbers.cos(theta), numbers.sin(theta), speed, rate

    def position(self, t):
        cos, sin, _, _ = self._turn(t)
        return _add(self.centre, (self.radius * cos, self.radius * sin, 0.0 * cos))

    def velocity(self, t):
        cos, sin, speed, _ = self._turn(t)
        return _scale(self.sense * speed, (-sin, cos, 0.0 * cos))

    def acceleration(self, t):
        cos, sin, speed, rate = self._turn(t)
        along = _scale(self.sense * rate, (-sin, cos, 0.0 * cos))
        inward = _scale(-speed * speed / self.radius, (cos, sin, 0.0 * cos))
        return _add(along, inward)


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
    d = _sub(place, path.position(tr))
    _apart(_dot(d, d), x, f"at {t} s")  # A11.43
    near, far, n = _terms(path.position(tr), path.velocity(tr), path.acceleration(tr), place, c)
    E = _scale(k * q, _add(near, far))
    B = _scale(1.0 / c, _cross(n, E))
    return E, B


def field_terms(q, r, v, a, x, c=LIGHT, k=None):
    """Lienard and Wiechert's two terms at x, from the charge's retarded place r, velocity v
    and acceleration a (3-tuples, in either arithmetic), with n, the unit vector from r to x:

        velocity term     k q (n - beta)(1 - beta^2) / (kappa^3 R^2),
        acceleration term k q n x ((n - beta) x beta') / (kappa^3 R c).

    The first is the field the charge carries with it, Coulomb's squashed by the motion,
    falling as 1/R^2; the second is its light, falling as 1/R and zero unless the charge
    accelerates. Each term's B is n x E / c. The caller has refused R = 0 (A11.43)."""
    if k is None:
        k = Quantity(K_RANGE[0], radius=K_RANGE[1])
    near, far, n = _terms(r, v, a, x, c)
    return _scale(k * q, near), _scale(k * q, far), n


def _terms(r, v, a, x, c):
    """The two terms over k q, and n: the operations in the order lienard_wiechert has always
    taken them, so its field is the same to the last bit (the book's port is checked on it)."""
    d = _sub(x, r)
    R2 = _dot(d, d)
    R = numbers.sqrt(R2)
    n = _scale(1.0 / R, d)
    beta = _scale(1.0 / c, v)
    accel = _scale(1.0 / c, a)
    kappa = 1.0 - _dot(n, beta)
    n_beta = _sub(n, beta)
    near = _scale((1.0 - _dot(beta, beta)) / (kappa * kappa * kappa * R * R), n_beta)
    far = _scale(1.0 / (kappa * kappa * kappa * R * c), _cross(n, _cross(n_beta, accel)))
    return near, far, n


def retarded_time_estimate(path, x, t, c=LIGHT, guess=None):
    """The retarded time at x and t as a float, an estimate for pictures: Newton's method on
    g(t_r) = c (t - t_r) - |x - r(t_r)|, whose slope -c + n . v is below -(c - |v|) < 0, from
    `guess` or from t - |x - r(t)| / c; bisection on the bracket of retarded_time where Newton
    leaves it. Its root is unique below c (A11.43); the proven range is retarded_time's."""
    path.check(c)
    x = _three(x)
    d0 = _sub(x, path.position(t))
    reach = math.sqrt(_dot(d0, d0))
    high, low = t, t - reach / (c - path.fastest) - 1e-30  # g(high) <= 0 <= g(low)
    tr = t - reach / c if guess is None else min(max(guess, low), high)
    for _ in range(40):
        d = _sub(x, path.position(tr))
        distance = math.sqrt(_dot(d, d))
        g = c * (t - tr) - distance
        if g > 0.0:
            low = tr
        else:
            high = tr
        if distance == 0.0:
            return tr
        slope = -c + _dot(d, path.velocity(tr)) / distance
        step = g / slope
        after = tr - step
        if not low <= after <= high:
            after = 0.5 * (low + high)
        if abs(after - tr) <= 4.0 * math.ulp(abs(t) + reach / c):
            return after
        tr = after
    return 0.5 * (low + high)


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


def force(q, E, B, v=(0.0, 0.0, 0.0)):
    """The Lorentz force q (E + v x B) on a test charge q (C) moving at v (m/s), in N."""
    v = tuple(Quantity(float(u)) for u in _three(v))
    return _scale(q, _add(E, _cross(v, B)))
