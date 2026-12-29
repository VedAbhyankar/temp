"""A rigid body turning in three axes: its inertia tensor, its orientation as a unit
quaternion, and Euler's equations in the body's own frame (Tier 6 re-opened, A6.15 to A6.19).

The body's frame is its principal axes, in which the inertia tensor is diagonal. The angular
velocity ω is read along those axes; the orientation q turns a vector of the body's frame into
the scene's. Euler's equations give ω̇ from the torque in the body's frame, and q̇ = ½ q (0, ω).
SpinningBody steps both by the classical Runge-Kutta method of order four and estimates its
error from a run at half the step, as Tier 5 and A6.8 do.

Derivation: docs/notes/tier_notes/tier6.md, "Re-opening 2: a body turning in three axes".
"""

TIER = (6, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    UNIT_ROUNDOFF,
    Quantity,
    agrees,
    require,
    sqrt,
)
from mathematics.special import angles
from mathematics.geometry.vector import Vector, Vector3
from physics.dynamics.closed_form import POSITIVE, checked_mass
from physics.rotation.closed_form import checked_inertia
from mathematics.core.units_rotation import RADIAN_PER_SECOND

UNIT_DRIFT = 1e-9  # A6.17: a guard of the estimate path in _rk4; its derivation is Sprint 11's
RICHARDSON = 16.0 / 15.0  # 2^p / (2^p - 1) for the Runge-Kutta method of order p = 4 (A6.18)
NO_SPIN = (  # A2.2 bent: a body in space turns about principal moments above zero
    "a body turning in three axes has principal moments m (b² + c²) / 5 and the like, which a "
    "negative m makes negative, and Euler's equations then have no tensor of inertia to solve"
)


def _axis(k, dimension=DIMENSIONLESS):
    """The unit vector along the body's k-th principal axis, in `dimension`."""
    return Vector3(*(Quantity(1.0 if j == k else 0.0, dimension) for j in range(3)))


class Ellipsoid:
    """A solid ellipsoid of semi-axes a, b and c along the body's axes 1, 2 and 3."""

    __slots__ = ("semi_axes",)

    def __init__(self, a, b, c):
        for s in (a, b, c):
            require(s, METRE, "a semi-axis")
            if s.lower <= 0.0:
                raise ValueError(f"a semi-axis is surely positive, not {s!r}")
        self.semi_axes = (a, b, c)

    def moments(self, mass, signs=POSITIVE):
        """Its principal moments, its mass spread evenly (A6.15).

        I_1 = m (b² + c²) / 5,  I_2 = m (c² + a²) / 5,  I_3 = m (a² + b²) / 5

        signs: the signs a mass may take, as the universe has A2.2
        """
        m = checked_mass(mass, signs, NO_SPIN)  # A2.2, as the universe has it
        a, b, c = self.semi_axes
        return (m * (b * b + c * c) / 5.0, m * (c * c + a * a) / 5.0, m * (a * a + b * b) / 5.0)

    def __repr__(self):
        return f"Ellipsoid{self.semi_axes}"


class InertiaTensor:
    """A body's inertia tensor about its centre, held by its three principal moments (A6.15).

    In the body's principal frame it is diag(I_1, I_2, I_3): I u = Σ I_k (e_k · u) e_k.
    """

    __slots__ = ("moments",)

    def __init__(self, moments):
        moments = tuple(checked_inertia(i) for i in moments)
        if len(moments) != 3:
            raise ValueError("a body in space has three principal moments")
        for k in range(3):
            others = moments[(k + 1) % 3] + moments[(k + 2) % 3]
            if (moments[k] - others).lower > 0.0:  # A6.15: the triangle inequality of moments
                raise ValueError(
                    f"no principal moment exceeds the sum of the other two: {moments} (A6.15)"
                )
        self.moments = moments

    @classmethod
    def of(cls, mass, shape, signs=POSITIVE):
        """The tensor of a shape of this mass (A6.15)."""
        return cls(shape.moments(mass, signs))

    @classmethod
    def oblate(cls, mass, radius, j2, dynamical_flattening, signs=POSITIVE):
        """An oblate planet's tensor, axis 3 its pole, from its J₂ and H = (C - A) / C (A6.19).

        C - A = J₂ M R²,  so  C = J₂ M R² / H  and  A = B = C (1 - H)
        """
        require(radius, METRE, "a planet's radius")
        require(j2, DIMENSIONLESS, "J2")
        require(dynamical_flattening, DIMENSIONLESS, "H")
        m = checked_mass(mass, signs, NO_SPIN)  # A2.2, as the universe has it
        c = j2 * m * radius * radius / dynamical_flattening
        a = c * (1.0 - dynamical_flattening)
        return cls((a, a, c))

    def apply(self, vector):
        """I u for a vector u of the body's frame: Σ I_k u_k e_k, scalar times vector (A6.15)."""
        total = None
        for k, moment in enumerate(self.moments):
            part = (moment * vector[k]) * _axis(k)
            total = part if total is None else total + part
        return total

    def solve(self, vector):
        """I⁻¹ u for a vector u of the body's frame: Σ (u_k / I_k) e_k (A6.15)."""
        total = None
        for k, moment in enumerate(self.moments):
            part = (vector[k] / moment) * _axis(k)
            total = part if total is None else total + part
        return total

    def in_space(self, q):
        """The tensor in the scene's axes, as its three columns: Σ_k I_k (e_k · x̂_j) e_k turned."""
        axes = [q.rotate(_axis(k)) for k in range(3)]
        return [
            sum_of([(moment * axes[k][j]) * axes[k] for k, moment in enumerate(self.moments)])
            for j in range(3)
        ]

    def __repr__(self):
        return f"InertiaTensor{self.moments}"


def sum_of(vectors):
    """The sum of a list of vectors."""
    total = vectors[0]
    for v in vectors[1:]:
        total = total + v
    return total


class Quaternion:
    """q = (s, u): a scalar part s and a vector part u, both of one dimension (A6.17).

    A unit quaternion turns the body's frame into the scene's: x = q u q*.
    """

    __slots__ = ("s", "u")

    def __init__(self, s, u):
        if not isinstance(u, Vector) or u.axes != 3:
            raise ValueError("a quaternion's vector part has three axes")
        if s.dimension != u.dimension:
            raise ValueError("a quaternion's two parts share one dimension")
        self.s, self.u = s, u

    @classmethod
    def identity(cls):
        """No turn: (1, 0)."""
        return cls(Quantity(1.0), Vector.zero(3, DIMENSIONLESS))

    @classmethod
    def about(cls, axis, angle):
        """The turn by `angle` about the unit vector `axis`: (cos ½θ, sin ½θ n) (A6.17)."""
        if not agrees(axis.dot(axis), Quantity(1.0)):  # A6.17: axis must be a unit vector
            raise ValueError(f"a turn is about a unit axis; |axis|² = {axis.dot(axis)} (A6.17)")
        half = angles.reduced(angle * 0.5)
        return cls(angles.cos(half), angles.sin(half) * axis).checked_unit()

    def __mul__(self, other):
        """The Hamilton product: (s₁ s₂ - u₁ · u₂, s₁ u₂ + s₂ u₁ + u₁ × u₂)."""
        s1, u1, s2, u2 = self.s, self.u, other.s, other.u
        return Quaternion(s1 * s2 - u1.dot(u2), s1 * u2 + s2 * u1 + u1.cross(u2))

    def scaled(self, k):
        """k q, for a number or a quantity k."""
        return Quaternion(self.s * k, k * self.u)

    def plus(self, other):
        """q₁ + q₂, part by part."""
        return Quaternion(self.s + other.s, self.u + other.u)

    def conjugate(self):
        """q* = (s, -u)."""
        return Quaternion(self.s, -self.u)

    def norm_squared(self):
        """|q|² = s² + u · u."""
        return self.s * self.s + self.u.dot(self.u)

    def checked_unit(self):
        """This quaternion, refused unless |q|² = 1 (A6.17)."""
        if not agrees(self.norm_squared(), Quantity(1.0)):  # A6.17: only a unit quaternion is a turn
            raise ValueError(f"a turn is a unit quaternion; |q|² = {self.norm_squared()} (A6.17)")
        return self

    def to_unit(self):
        """q / |q|, after a check that the step left it near a unit (A6.17)."""
        self.checked_unit()  # A6.17
        return self.scaled(1.0 / sqrt(self.norm_squared()))

    def rotate(self, v):
        """The body-frame vector v turned into the scene's axes (A6.17).

        q v q* = v + 2 s (u × v) + 2 u × (u × v)
        """
        twist = self.u.cross(v)
        return v + (2.0 * self.s) * twist + 2.0 * self.u.cross(twist)

    def unrotate(self, v):
        """The scene's vector v read along the body's axes: q* v q."""
        return self.conjugate().rotate(v)

    def nominal(self):
        """The quaternion without its ranges."""
        return Quaternion(Quantity(self.s.value, self.s.dimension), self.u.nominal())

    def widened_by(self, other):
        """Each part's range grown by the size of `other`'s."""
        return Quaternion(self.s.widened_by(abs(other.s)), self.u.widened_by(other.u.axis_sizes()))

    def __repr__(self):
        return f"Quaternion({self.s}, {self.u})"


def euler_rates(tensor, omega, torque):
    """ω̇ in the body's frame from Euler's equations (A6.16).

        I ω̇ = τ - ω × (I ω)

    torque: τ read along the body's axes, or None for a free body
    """
    turn = -omega.cross(tensor.apply(omega))
    return tensor.solve(turn if torque is None else torque + turn)


def orientation_rate(q, omega):
    """q̇ = ½ q (0, ω), ω read along the body's axes (A6.17)."""
    return (q * Quaternion(Quantity(0.0, omega.dimension), omega)).scaled(0.5)


def gravity_gradient_torque(gm, offset, tensor, q):
    """The torque about its centre a point mass gives a body with a shape, in the scene's axes.

        τ = (3 GM / r⁵) r × (I r)   (MacCullagh; A6.19)

    gm: the mass's G M; offset: from the body's centre to the mass, in the scene's axes
    """
    r_body = q.unrotate(offset)
    r2 = offset.dot(offset)
    scale = gm * 3.0 / (r2 * r2 * sqrt(r2))
    return q.rotate(scale * r_body.cross(tensor.apply(r_body)))


class SpinningBody:
    """A rigid body turning in three axes about its centre, which stays put (A6.16 to A6.18).

    torque: a function of (time in s, q as the tuple (s, x, y, z)) giving the torque in the
    scene's axes as a tuple of newton metres, or None. The run's own arithmetic is binary64,
    its state the nominal values; the ranges it reports are the estimate of A6.18.
    """

    def __init__(self, mass, shape=None, omega=None, orientation=None, tensor=None, torque=None,
                 signs=POSITIVE):  # fmt: skip
        self.mass = checked_mass(mass, signs, NO_SPIN)  # A2.2, as the universe has it
        self.tensor = tensor if tensor is not None else InertiaTensor.of(mass, shape, signs)
        self.shape = shape
        self.torque = torque
        self.time = 0.0 * SECOND
        self.steps = 0
        self._q = (orientation or Quaternion.identity()).checked_unit()
        self._omega = omega if omega is not None else Vector.zero(3, RADIAN_PER_SECOND)
        require(self._omega[0], RADIAN_PER_SECOND, "an angular velocity")
        self.restart()

    def restart(self):
        """Start the run and its half-step shadow again from the body as it is now (A6.18)."""
        self._main = _floats(self._q, self._omega)
        self._shadow = self._main
        self._start_radius = max(c.radius for c in self._omega)
        self.start_energy = self.energy()
        self.start_angular_momentum = self.angular_momentum()

    @property
    def omega(self):
        """Its angular velocity along its own principal axes, rad/s, with the declared error."""
        return self._omega

    @omega.setter
    def omega(self, value):
        require(value[0], RADIAN_PER_SECOND, "an angular velocity")
        self._omega = value
        self.restart()

    @property
    def orientation(self):
        """Its orientation, the unit quaternion turning its frame into the scene's."""
        return self._q

    @orientation.setter
    def orientation(self, value):
        self._q = value.checked_unit()
        self.restart()

    def axis(self, k):
        """Its k-th principal axis (0, 1 or 2) in the scene's axes."""
        return self._q.rotate(_axis(k))

    def angular_momentum(self):
        """L = q (I ω) q*, in the scene's axes (A6.16)."""
        return self._q.rotate(self.tensor.apply(self._omega))

    def energy(self):
        """Its rotational kinetic energy, ½ ω · I ω (A6.16)."""
        return self._omega.dot(self.tensor.apply(self._omega)) * 0.5

    def step(self, dt):
        """One Runge-Kutta step of q and ω, its error estimated from a half-step run (A6.18).

        ω widened by |ω_full - ω_halves| 16/15 + the rounding allowance, q alike
        """
        require(dt, SECOND, "a time step dt")
        h, t = dt.value, self.time.value
        moments = tuple(i.value for i in self.tensor.moments)
        full = _rk4(self._main, t, h, moments, self.torque)
        shadow = _rk4(_rk4(self._shadow, t, 0.5 * h, moments, self.torque), t + 0.5 * h,
                      0.5 * h, moments, self.torque)  # fmt: skip
        self._main, self._shadow = full, shadow
        self.steps += 1
        # A6.18: the estimate, plus 16 units of rounding of each component for every step run
        allowance = 16.0 * UNIT_ROUNDOFF * self.steps
        gaps = [abs(a - b) * RICHARDSON + allowance * abs(a) for a, b in zip(full, shadow)]
        w_gap = max(gaps[4:]) + self._start_radius
        q_gap = max(gaps[:4])
        self._q = Quaternion(
            Quantity(full[0], DIMENSIONLESS, q_gap),
            Vector3(*(Quantity(c, DIMENSIONLESS, q_gap) for c in full[1:4])),
        )
        self._omega = Vector3(*(Quantity(c, RADIAN_PER_SECOND, w_gap) for c in full[4:]))
        self.time = self.time + dt


def _floats(q, omega):
    """The state (s, x, y, z, ω₁, ω₂, ω₃) as nominal binary64 numbers."""
    return (q.s.value, *(c.value for c in q.u), *(w.value for w in omega))


def _quaternion_product(a, b):
    """The Hamilton product of two quaternions given as (s, x, y, z)."""
    s1, x1, y1, z1 = a
    s2, x2, y2, z2 = b
    return (s1 * s2 - x1 * x2 - y1 * y2 - z1 * z2,
            s1 * x2 + s2 * x1 + y1 * z2 - z1 * y2,
            s1 * y2 + s2 * y1 + z1 * x2 - x1 * z2,
            s1 * z2 + s2 * z1 + x1 * y2 - y1 * x2)  # fmt: skip


def turn_floats(q, v):
    """The vector v turned by the unit quaternion q, both as tuples: q v q* (A6.17)."""
    s, ux, uy, uz = q
    tx, ty, tz = uy * v[2] - uz * v[1], uz * v[0] - ux * v[2], ux * v[1] - uy * v[0]
    return (v[0] + 2.0 * (s * tx + uy * tz - uz * ty),
            v[1] + 2.0 * (s * ty + uz * tx - ux * tz),
            v[2] + 2.0 * (s * tz + ux * ty - uy * tx))  # fmt: skip


def _rates(state, t, moments, torque):
    """(q̇, ω̇) from q̇ = ½ q (0, ω) and I ω̇ = τ - ω × (I ω), in binary64 (A6.16, A6.17)."""
    q, (w1, w2, w3) = state[:4], state[4:]
    i1, i2, i3 = moments
    t1 = t2 = t3 = 0.0
    if torque is not None:
        space = torque(t, q)
        if space is not None:
            t1, t2, t3 = turn_floats((q[0], -q[1], -q[2], -q[3]), space)
    dq = _quaternion_product(q, (0.0, w1, w2, w3))
    return (0.5 * dq[0], 0.5 * dq[1], 0.5 * dq[2], 0.5 * dq[3],
            (t1 - (w2 * i3 * w3 - w3 * i2 * w2)) / i1,
            (t2 - (w3 * i1 * w1 - w1 * i3 * w3)) / i2,
            (t3 - (w1 * i2 * w2 - w2 * i1 * w1)) / i3)  # fmt: skip


def _rk4(state, t, h, moments, torque):
    """The classical Runge-Kutta step of order four, then q made a unit (A6.17, A6.18)."""
    k1 = _rates(state, t, moments, torque)
    k2 = _rates(tuple(a + 0.5 * h * b for a, b in zip(state, k1)), t + 0.5 * h, moments, torque)
    k3 = _rates(tuple(a + 0.5 * h * b for a, b in zip(state, k2)), t + 0.5 * h, moments, torque)
    k4 = _rates(tuple(a + h * b for a, b in zip(state, k3)), t + h, moments, torque)
    new = [a + h / 6.0 * (b + 2.0 * c + 2.0 * d + e)
           for a, b, c, d, e in zip(state, k1, k2, k3, k4)]  # fmt: skip
    size = sum(c * c for c in new[:4])
    if abs(size - 1.0) > UNIT_DRIFT:  # A6.17: a guard of the estimate path; its derivation is Sprint 11's
        raise ValueError(f"the step left |q|² - 1 = {size - 1.0:g}: take a smaller step (A6.17)")
    scale = 1.0 / math.sqrt(size)
    return tuple(c * scale for c in new[:4]) + tuple(new[4:])


def gravity_gradient_floats(gm, offset, moments, q):
    """MacCullagh's torque in binary64, as gravity_gradient_torque gives it (A6.19).

    τ = (3 G M / r⁵) r × (I r), r read along the body's axes, the torque turned back
    """
    rb = turn_floats((q[0], -q[1], -q[2], -q[3]), offset)
    r2 = rb[0] * rb[0] + rb[1] * rb[1] + rb[2] * rb[2]
    k = 3.0 * gm / (r2 * r2 * math.sqrt(r2))
    ir = (moments[0] * rb[0], moments[1] * rb[1], moments[2] * rb[2])
    tb = (k * (rb[1] * ir[2] - rb[2] * ir[1]), k * (rb[2] * ir[0] - rb[0] * ir[2]),
          k * (rb[0] * ir[1] - rb[1] * ir[0]))  # fmt: skip
    return turn_floats(q, tb)
