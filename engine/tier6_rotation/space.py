"""A rigid body turning in three axes: its inertia tensor, its orientation as a unit
quaternion, and Euler's equations in the body's own frame (Tier 6 re-opened, A6.15 to A6.19).

The body's frame is its principal axes, in which the inertia tensor is diagonal. The angular
velocity ω is read along those axes; the orientation q turns a vector of the body's frame into
the scene's. Euler's equations give ω̇ from the torque in the body's frame, and q̇ = ½ q (0, ω).
SpinningBody steps both by the classical Runge-Kutta method of order four and estimates its
error from a run at half the step, as Tier 5 and A6.8 do.

Derivation: docs/tier_notes/tier6.md, "Re-opening 2: a body turning in three axes".
"""

from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    METRE,
    SECOND,
    Quantity,
    require,
    sqrt,
)
from engine.tier1_vectors import angles
from engine.tier1_vectors.vector import Vector, Vector3
from engine.tier2_dynamics.closed_form import checked_mass
from engine.tier6_rotation.closed_form import checked_inertia
from engine.tier6_rotation.units import RADIAN_PER_SECOND

UNIT_DRIFT = 1e-9  # the largest |q|² - 1 a step may leave before normalisation (A6.17)
RICHARDSON = 16.0 / 15.0  # 2^p / (2^p - 1) for the Runge-Kutta method of order p = 4 (A6.18)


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

    def moments(self, mass):
        """Its principal moments, its mass spread evenly (A6.15).

        I_1 = m (b² + c²) / 5,  I_2 = m (c² + a²) / 5,  I_3 = m (a² + b²) / 5
        """
        m = checked_mass(mass)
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
    def of(cls, mass, shape):
        """The tensor of a shape of this mass (A6.15)."""
        return cls(shape.moments(mass))

    @classmethod
    def oblate(cls, mass, radius, j2, dynamical_flattening):
        """An oblate planet's tensor, axis 3 its pole, from its J₂ and H = (C - A) / C (A6.19).

        C - A = J₂ M R²,  so  C = J₂ M R² / H  and  A = B = C (1 - H)
        """
        require(radius, METRE, "a planet's radius")
        require(j2, DIMENSIONLESS, "J2")
        require(dynamical_flattening, DIMENSIONLESS, "H")
        c = j2 * checked_mass(mass) * radius * radius / dynamical_flattening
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
        """This quaternion, refused unless |q|² lies within UNIT_DRIFT of 1 (A6.17)."""
        drift = self.norm_squared() - 1.0
        if abs(drift).lower > UNIT_DRIFT:  # A6.17: only a unit quaternion is a turn
            raise ValueError(f"a turn is a unit quaternion; |q|² - 1 = {drift} (A6.17)")
        return self

    def normalised(self):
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

    torque: a function of (time, q) giving the torque in the scene's axes, or None
    """

    def __init__(self, mass, shape=None, omega=None, orientation=None, tensor=None, torque=None):
        self.mass = checked_mass(mass)
        self.tensor = tensor if tensor is not None else InertiaTensor.of(mass, shape)
        self.shape = shape
        self.torque = torque
        self.time = 0.0 * SECOND
        self._q = (orientation or Quaternion.identity()).checked_unit()
        self._omega = omega if omega is not None else Vector.zero(3, RADIAN_PER_SECOND)
        require(self._omega[0], RADIAN_PER_SECOND, "an angular velocity")
        self.restart()

    def restart(self):
        """Start the run and its half-step shadow again from the body as it is now (A6.18)."""
        self._main = (self._q.nominal(), self._omega.nominal())
        self._shadow = self._main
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

        ω widened by |ω_full - ω_halves| 16/15, q alike
        """
        require(dt, SECOND, "a time step dt")
        full = self._rk4(self._main, self.time, dt)
        half = dt * 0.5
        shadow = self._rk4(self._rk4(self._shadow, self.time, half), self.time + half, half)
        self._main, self._shadow = full, shadow
        (q, w), (qs, ws) = full, shadow
        q_gap = q.plus(qs.scaled(-1.0)).scaled(RICHARDSON)
        self._q = q.widened_by(q_gap)  # A6.18: the estimate, declared
        self._omega = w.widened_by((w - ws).axis_sizes() * RICHARDSON)
        self.time = self.time + dt

    def _rates(self, state, t):
        q, w = state
        torque = None
        if self.torque is not None:
            space = self.torque(t, q)
            torque = None if space is None else q.unrotate(space)
        return orientation_rate(q, w), euler_rates(self.tensor, w, torque)

    def _rk4(self, state, t, dt):
        """The classical Runge-Kutta step of order four, then q normalised (A6.17, A6.18)."""
        q, w = state
        half = dt * 0.5

        def moved(k, by):
            return (q.plus(k[0].scaled(by)), w + by * k[1])

        k1 = self._rates(state, t)
        k2 = self._rates(moved(k1, half), t + half)
        k3 = self._rates(moved(k2, half), t + half)
        k4 = self._rates(moved(k3, dt), t + dt)
        sixth = dt / 6.0
        dq = k1[0].plus(k2[0].scaled(2.0)).plus(k3[0].scaled(2.0)).plus(k4[0])
        dw = k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1]
        q1 = q.plus(dq.scaled(sixth)).normalised()  # A6.17
        w1 = w + sixth * dw
        return q1.nominal(), w1.nominal()
