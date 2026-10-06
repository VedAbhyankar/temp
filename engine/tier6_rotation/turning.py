"""Rigid bodies turned by gravitation (A6.6, A6.8): the pull of fixed masses on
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
ranges of the place, the velocity, the angle and the spin (A5.6, A6.8).
"""

from engine.tier0_kinematics_scalar.quantity import SECOND, Quantity, require
from engine.tier5_gravitation import gravity
from engine.tier6_rotation import closed_form
from engine.tier6_rotation.body import RigidBody, turned


def pull(body, sources, x=None, theta=None):
    """(force, torque) on `body` from fixed masses `sources`, [(mass, position)],
    each lump pulled where it is: at place x and angle theta if given, else where
    the body is now (A6.6). A lump at `local` in the body's own frame sits at
    offset R(theta) local from the centre, and its pull F turns the body by
    offset x F."""
    x = body.x if x is None else x
    theta = body.orientation if theta is None else theta
    total, tau = None, None
    for mass, local in body.shape.lumps(body.mass):
        offset = turned(local, theta)
        at = x + offset
        for big, where in sources:
            force = gravity.force(mass, at, big, where)
            total = force if total is None else total + force
            turn = closed_form.torque(offset, force)
            tau = turn if tau is None else tau + turn
    return total, tau


class Tumbling:
    """One rigid body pulled by fixed masses, stepped by velocity Verlet with its
    error estimated from a run at half the step (A6.8)."""

    def __init__(self, body, sources):
        if not isinstance(body, RigidBody):
            raise TypeError("Tumbling turns a RigidBody")
        self.body, self.sources = body, list(sources)
        self.restart()

    def restart(self):
        b = self.body
        self._main = _nominal_state((b.x, b.v, b.orientation, b.omega))
        self._shadow = self._main
        self._start = (b.x.radii(), b.v.radii(), _radius(b.orientation), _radius(b.omega))

    def angular_momentum_about(self, point):
        """The body's spin and orbit about `point` (A6.7)."""
        return self.body.angular_momentum(about=point)

    def step(self, dt):
        """One Verlet step of the place and the angle; the gap to the half-step
        shadow, times 4/3, declared in every range, on top of the range the body
        started with: x widened by |x_full - x_halves| 4/3 + the start's radii,
        axis by axis, and so for v, theta and omega (A6.8)."""
        require(dt, SECOND, "a time step dt")
        full = self._verlet(self._main, dt)
        half = dt * 0.5
        shadow = self._verlet(self._verlet(self._shadow, half), half)
        self._main, self._shadow = _nominal_state(full), _nominal_state(shadow)
        (x, v, theta, omega), (xs, vs, thetas, omegas) = full, shadow
        start_x, start_v, start_theta, start_omega = self._start
        richardson = 4.0 / 3.0  # 2^p / (2^p - 1) for Verlet, of order p = 2
        b = self.body
        b.x = x.widened_by((x - xs).axis_sizes() * richardson + start_x)
        b.v = v.widened_by((v - vs).axis_sizes() * richardson + start_v)
        b.orientation = theta.widened_by(abs(theta - thetas) * richardson + start_theta)
        b.omega = omega.widened_by(abs(omega - omegas) * richardson + start_omega)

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


def _nominal_state(state):
    """A state (x, v, theta, omega) without its ranges: the values of the run itself."""
    x, v, theta, omega = state
    return x.nominal(), v.nominal(), _nominal(theta), _nominal(omega)


def _nominal(q):
    return Quantity(q.value, q.dimension)


def _radius(q):
    """A quantity's radius, as an exact quantity of its dimension."""
    return Quantity(q.radius, q.dimension)
