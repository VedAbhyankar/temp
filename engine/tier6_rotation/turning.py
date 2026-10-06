"""Rigid bodies turned by gravitation (T6.6, T6.8): the pull of fixed masses on
each of a body's lumps, the force and the torque that pull gives, and velocity
Verlet stepping a body's place and its turning together.

A dumbbell passing a planet has its near lump pulled harder than its far one, so
the planet turns it: the torque is the sum of each lump's offset from the centre
crossed with its pull. A disc or a box has its mass at its centre and is pulled
without a torque. With the planet fixed and no other force, the pull on every
lump points at the planet's centre, so the body's angular momentum about that
centre, its spin I omega plus its orbit (x - X) x m v, is kept: the spin the
planet gives the body comes out of its orbit.

The steps are Tier 5's velocity Verlet, for the angle as for the place:
x += v dt + 1/2 a dt^2 and theta += omega dt + 1/2 alpha dt^2, then the force and
the torque again at the new place and angle, and v, omega by the mean of the two.
As at Tier 5 under forces that depend on where the body is, the error each step
leaves out is estimated: a shadow of the body is stepped from the same start at
half the step, and the gap between the two runs, times 4/3, is declared in the
ranges of the place, the velocity, the angle and the spin (T5.5, T6.8).
"""

from engine.tier0_kinematics_scalar.quantity import DIMENSIONLESS, SECOND, Quantity, require
from engine.tier1_vectors.vector import Vector
from engine.tier5_gravitation import gravity
from engine.tier6_rotation import closed_form
from engine.tier6_rotation.body import RigidBody


def pull(body, sources, x=None, theta=None):
    """(force, torque) on `body` from fixed masses `sources`, [(mass, position)],
    each lump pulled where it is: at place x and angle theta if given, else where
    the body is now (T6.6)."""
    x = body.x if x is None else x
    theta = body.orientation if theta is None else theta
    total, tau = None, None
    for mass, along in body.shape.lumps(body.mass):
        if along is None:
            offset = Vector(*(0.0 * part.dimension for part in x))
        else:
            offset = _turned(along, theta)
        at = x + offset
        for big, where in sources:
            force = gravity.force(mass, at, big, where)
            total = force if total is None else total + force
            turn = closed_form.torque(offset, force)
            tau = turn if tau is None else tau + turn
    return total, tau


def _turned(along, theta):
    """The body-frame point (along, 0) turned by theta into the scene's directions."""
    from engine.tier1_vectors import angles
    from engine.tier6_rotation.body import reduced

    angle = reduced(theta)
    return Vector(along * angles.cos(angle), along * angles.sin(angle))


class Tumbling:
    """One rigid body pulled by fixed masses, stepped by velocity Verlet with its
    error estimated from a run at half the step (T6.8)."""

    def __init__(self, body, sources):
        if not isinstance(body, RigidBody):
            raise TypeError("Tumbling turns a RigidBody")
        self.body, self.sources = body, list(sources)
        self.restart()

    def restart(self):
        b = self.body
        self._main = _nominal_state(b)
        self._shadow = self._main
        self._start = (_radii(b.x), _radii(b.v), b.orientation.radius, b.omega.radius)

    def angular_momentum_about(self, point):
        """The body's spin and orbit about `point` (T6.7)."""
        return self.body.angular_momentum(about=point)

    def step(self, dt):
        """One Verlet step of the place and the angle; the gap to the half-step
        shadow, times 4/3, declared in every range (T6.8)."""
        require(dt, SECOND, "a time step dt")
        full = self._verlet(self._main, dt)
        half = dt * 0.5
        shadow = self._verlet(self._verlet(self._shadow, half), half)
        self._main, self._shadow = _drop(full), _drop(shadow)
        b = self.body
        x, v, theta, omega = full
        gaps = [abs(f - s).upper * (4.0 / 3.0) for f, s in zip(_flat(full), _flat(shadow))]
        sx, sv, stheta, somega = self._start
        b.x = Vector(
            *(c.widened_by(Quantity(g + r, c.dimension)) for c, g, r in zip(x, gaps[0:2], sx))
        )
        b.v = Vector(
            *(c.widened_by(Quantity(g + r, c.dimension)) for c, g, r in zip(v, gaps[2:4], sv))
        )
        b.orientation = theta.widened_by(Quantity(gaps[4] + stheta, DIMENSIONLESS))
        b.omega = omega.widened_by(Quantity(gaps[5] + somega, omega.dimension))

    def _verlet(self, state, dt):
        x, v, theta, omega = state
        b = self.body
        force, tau = pull(b, self.sources, x, theta)
        a, alpha = force * (1.0 / b.mass), closed_form.angular_acceleration(tau, b.inertia)
        x1 = x + v * dt + a * (dt * dt * 0.5)
        theta1 = theta + omega * dt + alpha * (dt * dt * 0.5)
        force1, tau1 = pull(b, self.sources, x1, theta1)
        a1, alpha1 = force1 * (1.0 / b.mass), closed_form.angular_acceleration(tau1, b.inertia)
        v1 = v + (a + a1) * (dt * 0.5)
        omega1 = omega + (alpha + alpha1) * (dt * 0.5)
        return x1, v1, theta1, omega1


def _nominal(q):
    return Quantity(q.value, q.dimension)


def _nominal_state(b):
    return (Vector(*(_nominal(c) for c in b.x)), Vector(*(_nominal(c) for c in b.v)),
            _nominal(b.orientation), _nominal(b.omega))  # fmt: skip


def _drop(state):
    x, v, theta, omega = state
    return (Vector(*(_nominal(c) for c in x)), Vector(*(_nominal(c) for c in v)),
            _nominal(theta), _nominal(omega))  # fmt: skip


def _flat(state):
    x, v, theta, omega = state
    return [*x, *v, theta, omega]


def _radii(vector):
    return [c.radius for c in vector]
