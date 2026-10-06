"""RigidBody: Tier 2's particle given a shape, an orientation and a spin, turned
by the torques on it (A6.5).

Its centre of mass moves as Tier 2's particle does, by the net force over its
mass. It also turns: its orientation, an angle in radians, counterclockwise from
the scene's x axis, and its angular velocity, in radians per second, move by
forward Euler under the net torque over its moment of inertia, alpha = tau / I,
and the turning declares Euler's error as the moving does: 1/2 |alpha| dt^2 on
the orientation (A6.4). A torque is applied directly, or comes from a force
applied at a point off the centre, r x F (A6.3). Only in a plane: a body turning
in three axes needs an orientation that is no single angle, which waits for a
scene that needs it.
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, require
from engine.tier1_vectors import angles
from engine.tier1_vectors.telemetry import TELEMETRY
from engine.tier1_vectors.vector import Vector
from engine.tier2_dynamics.particle import Particle
from engine.tier6_rotation import closed_form
from engine.tier6_rotation.shapes import SHAPES
from engine.tier6_rotation.units import NEWTON_METRE, RADIAN_PER_SECOND


def reduced(angle):
    """The angle brought into (-pi, pi] by whole turns, so that its sine and cosine
    can be summed: theta - 2 pi k, k the nearest whole number of turns, 2 pi's own
    range counted k times."""
    require(angle, DIMENSIONLESS, "an angle")
    turns = round(angle.value / (2.0 * angles.PI.value))
    return angle - angles.PI * (2.0 * turns) if turns else angle


def perpendicular(vector):
    """The flat vector turned a quarter turn counterclockwise, (x, y) -> (-y, x):
    the direction in which a point at `vector` from a centre moves as the body
    turns about that centre. Its components are the vector's own, swapped and one
    negated, so no rounding enters."""
    if vector.axes != 2:
        raise ValueError(
            "a quarter turn is made in a plane, on a vector of two axes; this one has "
            f"{vector.axes} (A6.5)"
        )
    return Vector(-vector[1], vector[0])


def turned(local, theta):
    """R(theta) local: the flat vector `local` turned counterclockwise by the angle
    theta, local cos theta + perpendicular(local) sin theta."""
    angle = reduced(theta)
    return local * angles.cos(angle) + perpendicular(local) * angles.sin(angle)


class RigidBody(Particle):
    """A body of a shape, with a mass, an orientation and a spin, in a plane."""

    __slots__ = ("_shape", "_inertia", "_theta", "_omega", "_torque", "_alpha")

    def __init__(self, x, v, mass, shape, orientation=None, omega=None):
        if not isinstance(shape, SHAPES):
            raise TypeError(f"a rigid body has a shape, one of {[s.__name__ for s in SHAPES]}")
        if x.axes != 2:
            raise ValueError("a rigid body turns in a plane: its scene has two axes (A6.5)")
        super().__init__(x, v, mass)
        self._shape = shape
        self._inertia = closed_form.checked_inertia(shape.inertia(self.mass))
        self._theta = 0.0 * DIMENSIONLESS if orientation is None else orientation
        self._omega = 0.0 * RADIAN_PER_SECOND if omega is None else omega
        require(self._theta, DIMENSIONLESS, "an orientation")
        require(self._omega, RADIAN_PER_SECOND, "an angular velocity")
        self._torque = 0.0 * NEWTON_METRE
        self._alpha = self._torque / self._inertia

    @property
    def shape(self):
        return self._shape

    @property
    def inertia(self):
        """Its moment of inertia about its centre of mass, from its shape (A6.2)."""
        return self._inertia

    @property
    def orientation(self):
        """The angle of its own x axis, counterclockwise from the scene's, in radians."""
        return self._theta

    @orientation.setter
    def orientation(self, value):
        require(value, DIMENSIONLESS, "an orientation")
        self._theta = value

    @property
    def omega(self):
        """Its angular velocity, radians per second, counterclockwise."""
        return self._omega

    @omega.setter
    def omega(self, value):
        require(value, RADIAN_PER_SECOND, "an angular velocity")
        self._omega = value

    @property
    def alpha(self):
        """The angular acceleration of the last step: the net torque then over I."""
        return self._alpha

    @property
    def torque(self):
        """The torques applied so far for the next step, added."""
        return self._torque

    def apply_torque(self, tau):
        """Add a torque, in N m, counterclockwise positive, to those acting on the
        next step (A6.3)."""
        require(tau, NEWTON_METRE, "a torque")
        self._torque = self._torque + tau

    def apply_force_at(self, offset, force):
        """A force applied at the point `offset` from the centre of mass, in the
        scene's directions: it moves the centre as any force does, and turns the
        body with r x F (A6.3)."""
        self.apply_force(force)
        self.apply_torque(closed_form.torque(offset, force))

    def point(self, local):
        """Where the point at `local`, a vector in the body's own frame from its
        centre, is in the scene now: x + R(theta) local."""
        return self.x + turned(local, self._theta)

    def angular_momentum(self, about=None):
        """L = I omega about its centre of mass; about a point P, also the orbital
        part (x - P) x m v (A6.7)."""
        spin = self._inertia * self._omega
        if about is None:
            return spin
        return spin + (self.x - about).cross(self.v * self.mass)

    def rotational_kinetic_energy(self):
        """1/2 I omega^2 (A6.7)."""
        return self._inertia * self._omega * self._omega * 0.5

    def step(self, dt):
        """One step: the centre moves by Tier 2's step and the body turns by
        forward Euler (A6.4, A6.5)."""
        super().step(dt)
        self.turn(dt)

    def turn(self, dt, method="explicit euler"):
        """Turn for one step under alpha = tau / I, the torques then cleared. By
        forward Euler, theta += omega dt then omega += alpha dt, declaring the
        1/2 |alpha| dt^2 it leaves out; by symplectic Euler, omega first and theta
        with the new omega, declaring as much; by velocity Verlet, theta += omega dt
        + 1/2 alpha dt^2, exact under a torque constant through the step (A6.4)."""
        require(dt, SECOND, "a time step dt")
        self._alpha = closed_form.angular_acceleration(self._torque, self._inertia)
        truncation = abs(self._alpha) * dt * dt * 0.5
        if method == "velocity verlet":
            self._theta = self._theta + self._omega * dt + self._alpha * dt * dt * 0.5
            self._omega = self._omega + self._alpha * dt
        elif method == "symplectic euler":
            self._omega = self._omega + self._alpha * dt
            self._theta = (self._theta + self._omega * dt).widened_by(truncation)
        elif method == "explicit euler":
            self._theta = (self._theta + self._omega * dt).widened_by(truncation)
            self._omega = self._omega + self._alpha * dt
        else:
            raise ValueError(f"no integrator {method!r}")
        self._torque = 0.0 * NEWTON_METRE


TELEMETRY.register("orientation", 6, RigidBody, "which way it faces", lambda b: b.orientation)
TELEMETRY.register("angular velocity", 6, RigidBody, "how fast it turns", lambda b: b.omega)
TELEMETRY.register(
    "angular momentum", 6, RigidBody, "its spin, I omega", lambda b: b.angular_momentum()
)
