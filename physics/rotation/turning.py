"""Rigid bodies turned by gravitation: the pull of fixed masses on each lump (A6.6, A6.8).

A dumbbell passing a planet has its near lump pulled harder than its far one, so the
planet turns it. Tumbling steps the body's place and angle together by Tier 5's velocity
Verlet. It declares an error estimated from a shadow run at half the step (A5.6, A6.8).

Derivation: docs/notes/tier_notes/tier6.md, "A pull that turns", and for the estimate
docs/notes/tier_notes/tier5.md, "What each step leaves out".
"""

TIER = (6, "")  # the tier that introduced this module

from mathematics.core.quantity import SECOND, Quantity, require
from physics.gravitation import gravity
from physics.rotation import closed_form
from physics.rotation.body import RigidBody, turned


def pull(body, sources, x=None, theta=None):
    """The (force, torque) fixed masses give `body`, each lump pulled where it is (A6.6).

        τ = Σ offset_i × F_i, with offset_i = R(θ) local_i

    sources: [(mass, position)], the fixed masses
    x, theta: the place and angle to pull the body at, by default where it is now
    """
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
    """One rigid body pulled by fixed masses, stepped by velocity Verlet (A6.8).

    Its error is estimated from a run at half the step.
    """

    def __init__(self, body, sources):
        if not isinstance(body, RigidBody):
            raise TypeError("Tumbling turns a RigidBody")
        self.body, self.sources = body, list(sources)
        self.restart()

    def restart(self):
        """Start the run and its half-step shadow again from the body as it is now."""
        b = self.body
        self._main = _nominal_state((b.x, b.v, b.orientation, b.omega))
        self._shadow = self._main
        self._start = (b.x.radii(), b.v.radii(), _radius(b.orientation), _radius(b.omega))

    def angular_momentum_about(self, point):
        """The body's spin and orbit about `point` (A6.7)."""
        return self.body.angular_momentum(about=point)

    def step(self, dt):
        """One Verlet step of the place and the angle, its error estimated (A6.8).

            x widened by |x_full - x_halves| * 4/3 + the start's radii, axis by axis

        x_halves is the shadow's run at half the step. v, θ and ω are widened alike.
        """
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
        """One velocity Verlet step of `state`, (x, v, θ, ω), the pull taken at both ends."""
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
    """`q` without its range."""
    return Quantity(q.value, q.dimension)


def _radius(q):
    """A quantity's radius, as an exact quantity of its dimension."""
    return Quantity(q.radius, q.dimension)
