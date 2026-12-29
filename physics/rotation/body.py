"""RigidBody: Tier 2's particle given a shape, an orientation and a spin, turned by torques.

Its centre of mass moves as Tier 2's particle does. Its orientation, counterclockwise from
the scene's x axis, and its angular velocity move by forward Euler under α = τ / I, with
½ |α| dt² declared on the orientation (A6.4). It turns in a plane, where an orientation
is a single angle (A6.5).

Derivation: docs/notes/tier_notes/tier6.md, "Torque and angular acceleration" to "A pull that turns".
"""

TIER = (6, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, SECOND, require
from mathematics.special import angles
from mathematics.special.angles import reduced  # Tier 1's; Tier 7 imports it from here
from physics.kinematics.telemetry import TELEMETRY
from mathematics.geometry.vector import Vector
from physics.dynamics.closed_form import POSITIVE, checked_mass
from physics.dynamics.particle import Particle
from physics.rotation import closed_form
from physics.rotation.shapes import SHAPES
from mathematics.core.units_rotation import NEWTON_METRE, RADIAN_PER_SECOND


def perpendicular(vector):
    """The flat vector turned a quarter turn counterclockwise.

        (x, y) -> (-y, x)

    A point at `vector` from a centre moves this way as the body turns about it. The
    components are swapped and one negated, so no rounding enters.
    """
    if vector.axes != 2:
        raise ValueError(
            "a quarter turn is made in a plane, on a vector of two axes; this one has "
            f"{vector.axes} (A6.5)"
        )
    return Vector(-vector[1], vector[0])


def turned(local, theta):
    """The flat vector `local` turned counterclockwise by the angle theta.

    R(θ) local = local cos θ + perpendicular(local) sin θ
    """
    angle = reduced(theta)
    return local * angles.cos(angle) + perpendicular(local) * angles.sin(angle)


NO_RIGID = (  # A2.2 bent: a shape's contacts need an effective mass above zero
    "a rigid body's contacts solve for an impulse over the effective mass 1/m + (r × n)² / I, "
    "which a negative m and I may bring to zero or below, where the impulse pulls the bodies "
    "into each other"
)


class RigidBody(Particle):
    """A body of a shape, with a mass, an orientation and a spin, in a plane."""

    __slots__ = ("_shape", "_inertia", "_theta", "_omega", "_torque", "_alpha")

    def __init__(self, x, v, mass, shape, orientation=None, omega=None,
                 signs=POSITIVE):  # fmt: skip
        if not isinstance(shape, SHAPES):
            raise TypeError(f"a rigid body has a shape, one of {[s.__name__ for s in SHAPES]}")
        if x.axes != 2:
            raise ValueError(
                "a RigidBody turns in a plane, its scene of two axes; a body turning in three "
                "axes is a SpinningBody (A6.5)"
            )
        checked_mass(mass, signs, NO_RIGID)  # A2.2, as the universe has it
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
        """Its shape: a Disc, a Box or a Dumbbell."""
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
        """The angular acceleration of the last step, the net torque then over I."""
        return self._alpha

    @property
    def torque(self):
        """The torques applied so far for the next step, added."""
        return self._torque

    def apply_torque(self, tau):
        """Add a torque, in N m, counterclockwise positive, to those of the next step (A6.3)."""
        require(tau, NEWTON_METRE, "a torque")
        self._torque = self._torque + tau

    def apply_force_at(self, offset, force):
        """Apply `force` at the point `offset` from the centre of mass (A6.3).

        It moves the centre as any force does and turns the body by r × F. Both vectors
        are in the scene's directions. The far side of the body feels it in the same step:
        the push crosses the body at once (A6.14).
        """
        self.apply_force(force)  # A6.14: the whole body feels the push in this step
        self.apply_torque(closed_form.torque(offset, force))

    def point(self, local):
        """Where the point at `local`, in the body's own frame, is in the scene now.

        x + R(θ) local
        """
        return self.x + turned(local, self._theta)

    def angular_momentum(self, about=None):
        """Its angular momentum about its centre of mass, or about the point `about` (A6.7).

            L = I ω + (x - P) × m v

        The orbital part, (x - P) × m v, enters only about a point P.
        """
        spin = self._inertia * self._omega
        if about is None:
            return spin
        return spin + (self.x - about).cross(self.v * self.mass)

    def rotational_kinetic_energy(self):
        """Its rotational kinetic energy, in joules (A6.7).

        K = ½ I ω²
        """
        return self._inertia * self._omega * self._omega * 0.5

    def step(self, dt, coupling=None):
        """Move the centre by Tier 2's step, then turn the body by forward Euler (A6.4, A6.5).
        Every point moves together, as if its speed of sound were infinite (A6.14). A coupling
        k of A1.5 bent acts on the centre."""
        super().step(dt, coupling)  # A6.14: the centre and every point with it, at once
        self.turn(dt)

    def turn(self, dt, method="explicit euler"):
        """Turn for one step under α = τ / I, then clear the torques (A6.4).

        method: one of
        - "explicit euler": θ += ω dt, then ω += α dt, declaring the ½ |α| dt² left out
        - "symplectic euler": ω first, then θ with the new ω, declaring as much
        - "velocity verlet": θ += ω dt + ½ α dt², exact under a torque constant in the step
        """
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
