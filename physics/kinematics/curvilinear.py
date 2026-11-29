"""Curvilinear motion: a path prescribed as r(t), and its acceleration split two ways.

A Path gives r(t), v(t) = dr/dt and a(t) = dv/dt in closed form, each derivative worked
by hand from the one before, so every value carries a proven range (A1.20). intrinsic()
splits a along the path's moving unit tangent T and unit normal N,

    a = (dv/dt) T + (v²/ρ) N,

and polar_split() splits it along the radial and transverse directions about a pole,

    a_r = r̈ - r θ̇²,    a_θ = r θ̈ + 2 ṙ θ̇.

sampled_velocity() and sampled_acceleration() take v and a from three sampled places by
central differences, widened by their declared truncation (A1.24).

Derivation: docs/notes/tier_notes/tier1.md, "Curvilinear motion" (re-opening 9).
"""

TIER = (1, "")  # the tier that introduced this module

from mathematics.quantity import (
    DIMENSIONLESS,
    IndeterminateError,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    Quantity,
    require,
)
from mathematics.angles import PI, cos, polar as directed, reduced, sin
from mathematics.vector import X_HAT2, Y_HAT2, AxisCountError, Vector, Vector2

PER_SECOND = SECOND**-1  # a rate of turning, rad/s, a radian being a plain number (A1.9)
PER_SECOND_SQUARED = SECOND**-2
ONE = Quantity(1.0)
# x̂ along the ground and ŷ up are the plane's basis vectors X_HAT2 and Y_HAT2 (A1.10)
QUARTER_TURN = PI * 0.5


def _unit(angle):
    """The unit vector at `angle` above x̂, the angle first brought within half a turn (A1.9)."""
    return directed(ONE, reduced(angle))


class PathState:
    """A path's place, velocity and acceleration at one moment, each a vector with its range."""

    __slots__ = ("t", "r", "v", "a")

    def __init__(self, t, r, v, a):
        self.t, self.r, self.v, self.a = t, r, v, a


class Path:
    """A path prescribed in closed form: r(t), v(t) = dr/dt, a(t) = dv/dt (A1.20).

    kind: what the path is ("circle", "constant acceleration", "cycloid", "sine");
    parts: its defining quantities by name; bound(order, t0, t1): a quantity at or above
    |dⁿr/dtⁿ| (n = 3 or 4) everywhere in [t0, t1], for the finite differences' truncation.
    """

    __slots__ = ("kind", "parts", "_r", "_v", "_a", "_bound")

    def __init__(self, kind, parts, r, v, a, bound):
        self.kind, self.parts = kind, dict(parts)
        self._r, self._v, self._a, self._bound = r, v, a, bound

    def state(self, t):
        """r, v and a at moment t, each checked for its dimension and its number of axes (A1.20)."""
        require(t, SECOND, "a time t")
        r, v, a = self._r(t), self._v(t), self._a(t)
        for value, dimension in ((r, METRE), (v, METRE_PER_SECOND), (a, METRE_PER_SECOND_SQUARED)):
            if not isinstance(value, Vector) or value.dimension != dimension:  # A1.20
                raise TypeError(f"a path gives vectors of {dimension}, not {value!r} (A1.20)")
        if not r.axes == v.axes == a.axes:  # A1.20, A1.2
            raise AxisCountError("a path's r, v and a share one number of axes (A1.20)")
        return PathState(t, r, v, a)

    def position(self, t):
        return self.state(t).r

    def bound(self, order, t0, t1):
        """A bound on |dⁿr/dtⁿ| over [t0, t1], n = 3 or 4 (A1.24)."""
        if order not in (3, 4):
            raise ValueError("a path bounds its third and fourth derivatives")
        return self._bound(order, t0, t1)

    def __repr__(self):
        return f"Path({self.kind!r})"


def circle(centre, radius, phase, rate, rate_change=None):
    """A circle about `centre` of `radius`, its angle θ = θ₀ + ω₀t + ½αt² from x̂ (A1.20).

        r = c + R ê_r,   v = R θ̇ ê_θ,   a = R θ̈ ê_θ - R θ̇² ê_r

    ê_r = (cos θ, sin θ) and ê_θ, a quarter turn ahead of it; rate ω₀ in rad/s, rate_change
    α in rad/s², zero when None.
    """
    require(radius, METRE, "a radius")
    require(phase, DIMENSIONLESS, "an angle")
    require(rate, PER_SECOND, "a rate of turning")
    alpha = Quantity(0.0, PER_SECOND_SQUARED) if rate_change is None else rate_change
    require(alpha, PER_SECOND_SQUARED, "a rate of change of the rate of turning")

    def angle(t):
        return phase + rate * t + 0.5 * alpha * t * t

    def angle_rate(t):
        return rate + alpha * t

    def r(t):
        return centre + radius * _unit(angle(t))

    def v(t):
        return (radius * angle_rate(t)) * _unit(angle(t) + QUARTER_TURN)

    def a(t):
        theta, omega = angle(t), angle_rate(t)
        return (radius * alpha) * _unit(theta + QUARTER_TURN) - (radius * omega * omega) * _unit(
            theta
        )

    def bound(order, t0, t1):
        # |θ̇| is largest at an end of the interval, θ̇ being linear in t.
        fastest = max(abs(angle_rate(t0)).upper, abs(angle_rate(t1)).upper)
        w, s = Quantity(fastest, PER_SECOND), abs(alpha)
        if order == 3:  # jerk = -R θ̇³ ê_θ - 3 R θ̇ θ̈ ê_r
            # triangle inequality: |jerk| ≤ |R| (|θ̇|³ + 3 |θ̇| |θ̈|), R signed (A1.24)
            return abs(radius) * (w * w * w + 3.0 * w * s)
        # snap = R (θ̇⁴ - 3 θ̈²) ê_r - 6 R θ̇² θ̈ ê_θ: |snap| ≤ |R| (θ̇⁴ + 6 θ̇² |θ̈| + 3 θ̈²) (A1.24)
        return abs(radius) * (w * w * w * w + 6.0 * w * w * s + 3.0 * s * s)

    parts = {"centre": centre, "radius": radius, "phase": phase, "rate": rate, "rate_change": alpha}
    return Path("circle", parts, r, v, a, bound)


def constant_acceleration(x0, v0, a0):
    """The path of a constant acceleration, Tier 1's projectile (A1.20).

        r = x₀ + v₀t + ½a t²,   v = v₀ + a t,   a = a₀
    """

    def bound(order, t0, t1):
        return Quantity(0.0, METRE / SECOND**order)  # the third and fourth derivatives vanish

    parts = {"x0": x0, "v0": v0, "a": a0}
    return Path(
        "constant acceleration",
        parts,
        lambda t: x0 + v0 * t + 0.5 * a0 * t * t,
        lambda t: v0 + a0 * t,
        lambda t: a0,
        bound,
    )


def cycloid(start, radius, rate):
    """A point on the rim of a wheel rolling along x̂ on level ground at y = start's y,
    turning at `rate` (rad/s, clockwise as it rolls forward), the point at the bottom at t = 0.

        hub h = start + R ŷ + (R ω t) x̂,   r = h + R ê(φ),   φ = -ωt - π/2
        v = R ω x̂ + R ω ê(φ - π/2),   a = R ω² ê(φ + π)

    ê(φ) is the unit vector at angle φ; the hub moves at R ω and the point turns about it (A1.20).
    """
    require(radius, METRE, "a wheel's radius")
    require(rate, PER_SECOND, "a rate of turning")
    speed = radius * rate

    def phi(t):
        return -(rate * t) - QUARTER_TURN

    def bound(order, t0, t1):
        return abs(radius) * abs(rate) ** order  # the hub moves uniformly, so |r⁽ⁿ⁾| = |R| |ω|ⁿ (A1.24)

    parts = {"start": start, "radius": radius, "rate": rate}
    return Path(
        "cycloid",
        parts,
        lambda t: start + radius * Y_HAT2 + (speed * t) * X_HAT2 + radius * _unit(phi(t)),
        lambda t: speed * X_HAT2 + speed * _unit(phi(t) - QUARTER_TURN),
        lambda t: (speed * rate) * _unit(phi(t) + PI),
        bound,
    )


def sine(start, speed_along, amplitude, wavenumber):
    """A road that swings from side to side: x = x₀ + u t along, y = y₀ + A sin(k u t) across.

        v = u x̂ + A k u cos(kut) ŷ,   a = -A k² u² sin(kut) ŷ

    Its curvature changes sign at every crossing of y = y₀ (A1.20).
    """
    require(speed_along, METRE_PER_SECOND, "a speed along")
    require(amplitude, METRE, "an amplitude")
    require(wavenumber, METRE**-1, "a wavenumber")
    rate = wavenumber * speed_along  # k u, rad/s

    def phase(t):
        return reduced(rate * t)  # kut, within half a turn (A1.9)

    def bound(order, t0, t1):
        return abs(amplitude) * abs(rate) ** order  # |dⁿ/dtⁿ A sin(kut)| ≤ |A| |ku|ⁿ (A1.24)

    parts = {"start": start, "speed_along": speed_along, "amplitude": amplitude,
             "wavenumber": wavenumber}  # fmt: skip
    return Path(
        "sine",
        parts,
        lambda t: start + (speed_along * t) * X_HAT2 + (amplitude * sin(phase(t))) * Y_HAT2,
        lambda t: speed_along * X_HAT2 + (amplitude * rate * cos(phase(t))) * Y_HAT2,
        lambda t: -(amplitude * rate * rate * sin(phase(t))) * Y_HAT2,
        bound,
    )


class Intrinsic:
    """The acceleration split along the path: a = (dv/dt) T + (v²/ρ) N.

    speed v; tangent T; tangential dv/dt, signed; normal v²/ρ, at least zero; along and
    across, the vectors (dv/dt) T and (v²/ρ) N; curvature κ = |v × a| / v³; signed, in a
    plane, (v × a) / v³, positive when the path turns counterclockwise; and where the path
    turns, N, ρ and the centre of curvature, else None (A1.22).
    """

    __slots__ = ("speed", "tangent", "tangential", "normal", "along", "across", "curvature",
                 "signed", "unit_normal", "radius", "centre")  # fmt: skip


def intrinsic(state):
    """The intrinsic split of a path's acceleration at one moment (A1.21, A1.22).

        T = v / |v|,   dv/dt = a · T,   v²/ρ = |v × a| / |v|,   N = (a - (dv/dt) T) / (v²/ρ)
    """
    r, v, a = state.r, state.v, state.a
    speed = v.magnitude()
    if speed.lower <= 0.0:  # A1.21: no direction of motion at a stop
        raise IndeterminateError(f"the speed {speed} may be zero: T is undefined there (A1.21)")
    out = Intrinsic()
    out.speed = speed
    out.tangent = (1.0 / speed) * v
    out.tangential = a.dot(out.tangent)
    turn = v.cross(a)  # a number in a plane, a vector in space
    size = abs(turn) if isinstance(turn, Quantity) else turn.magnitude()
    out.normal = size / speed
    out.along = out.tangential * out.tangent
    out.across = a - out.along
    cube = speed * speed * speed
    out.curvature = size / cube
    out.signed = turn / cube if isinstance(turn, Quantity) else None
    out.unit_normal = out.radius = out.centre = None
    if out.normal.lower > 0.0:  # A1.22: N and ρ only where the path surely turns
        out.unit_normal = (1.0 / out.normal) * out.across
        out.radius = speed * speed / out.normal
        out.centre = r + out.radius * out.unit_normal
    return out


class Polar:
    """The motion about a pole in a plane: r, ṙ, θ̇, r̈, θ̈ and a_r = r̈ - r θ̇², a_θ = r θ̈ + 2 ṙ θ̇."""

    __slots__ = ("r", "r_rate", "theta_rate", "r_accel", "theta_accel", "radial", "transverse")


def _meet(present, direct, role):
    """The range both enclosures hold, of the one quantity they both enclose (A1.23).

    Both ranges hold the same exact value, so it lies in their intersection, whose lower end
    is the larger of the two lowers and whose upper end is the smaller of the two uppers. The
    nominal value is the present form's, clipped into the intersection, and the result is built
    from its ends by Tier 0's `from_ends`. An empty intersection means one of the two
    enclosures is wrong, and is refused (A1.23).
    """
    require(direct, present.dimension, role)
    low = max(present.lower, direct.lower)
    high = min(present.upper, direct.upper)
    if low > high:  # A1.23: two enclosures of one value cannot miss each other
        raise ValueError(f"the enclosures of {role} miss each other: {present!r} and "
                         f"{direct!r} (A1.23)")  # fmt: skip
    value = min(max(present.value, low), high)
    return Quantity.from_ends(value, low, high, present.dimension)


def polar_split(state, pole):
    """The polar split of a path's acceleration about `pole`, in a plane (A1.23).

        ṙ = v · r̂,   θ̇ = (r × v) / r²,   r̈ = (v · v + r · a - ṙ²) / r
        θ̈ = (r × a) / r² - 2 ṙ θ̇ / r

    The parts are also taken by their direct forms, a_r = (d · a)/r and a_θ = (d × a)/r, and
    each part's range is the intersection of its two forms (audit G1).
    """
    if state.r.axes != 2:  # A1.23: θ is an angle in a plane
        raise AxisCountError("the polar split is taken in a plane of two axes (A1.23)")
    d, v, a = state.r - pole, state.v, state.a
    size = d.magnitude()
    if size.lower <= 0.0:  # A1.23: no direction from the pole at the pole
        raise IndeterminateError(f"the distance {size} from the pole may be zero (A1.23)")
    out = Polar()
    out.r = size
    out.r_rate = v.dot(d) / size
    out.theta_rate = d.cross(v) / (size * size)
    out.r_accel = (v.dot(v) + d.dot(a) - out.r_rate * out.r_rate) / size
    out.theta_accel = d.cross(a) / (size * size) - 2.0 * out.r_rate * out.theta_rate / size
    # A1.23, the direct forms (audit G1, section 4.3). With d = r - pole and r = |d| in a plane,
    # d · a = r a_r and d × a = r a_θ, each an identity of the motion with each input entering
    # once. Both forms enclose the same number, so the intersection of their ranges does too.
    present_radial = out.r_accel - size * out.theta_rate * out.theta_rate
    present_transverse = size * out.theta_accel + 2.0 * out.r_rate * out.theta_rate
    out.radial = _meet(present_radial, d.dot(a) / size, "the radial acceleration")  # A1.23
    out.transverse = _meet(
        present_transverse, d.cross(a) / size, "the transverse acceleration"
    )  # A1.23
    return out


def _each_axis(bound, axes):
    """`bound` on every one of `axes` axes, as a vector of bounds for widened_by."""
    return bound * Vector(*(ONE for _ in range(axes)))


def sampled_velocity(before, after, h, jerk):
    """v at the middle of three samples h apart, by the central difference (A1.24).

        v ≈ (r(t+h) - r(t-h)) / 2h,   truncation ≤ M₃ h² / 6 on each axis

    jerk: M₃, a bound on |d³r/dt³| over [t-h, t+h]; the samples' own ranges and every
    rounding are counted by the quantities.
    """
    require(h, SECOND, "a sample spacing")
    require(jerk, METRE / SECOND**3, "a bound on the third derivative")
    middle = (1.0 / (2.0 * h)) * (after - before)
    return middle.widened_by(_each_axis(jerk * h * h / 6.0, middle.axes))  # A1.24


def sampled_acceleration(before, at, after, h, snap):
    """a at the middle sample, by the second central difference (A1.24).

        a ≈ (r(t+h) - 2 r(t) + r(t-h)) / h²,   truncation ≤ M₄ h² / 12 on each axis

    snap: M₄, a bound on |d⁴r/dt⁴| over [t-h, t+h].
    """
    require(h, SECOND, "a sample spacing")
    require(snap, METRE / SECOND**4, "a bound on the fourth derivative")
    second = (1.0 / (h * h)) * (after - 2.0 * at + before)
    return second.widened_by(_each_axis(snap * h * h / 12.0, second.axes))  # A1.24
