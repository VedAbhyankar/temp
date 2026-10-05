"""Particle1D: a point on one straight line, described by kinematics alone."""


class Particle1D:
    """A point moving along one straight line.

    x: position along the line, m
    v: velocity along the line, m/s, positive toward +x
    a: acceleration along the line, m/s^2, held constant by step()

    It has no mass, which does not exist at Tier 0, and no clock of its own:
    time belongs to whoever steps it.
    """

    def __init__(self, x, v, a):
        self.x = x
        self.v = v
        self.a = a

    def step(self, dt):
        """Advance dt seconds by forward (explicit) Euler.

        The position moves at the velocity the step begins with, then the
        velocity gains a*dt. Under constant acceleration, after n steps
        (t = n*dt) this gives v = v0 + a*t exactly and
        x = x0 + v0*t + 0.5*a*t**2 - 0.5*a*t*dt: the position carries an error
        proportional to dt.
        """
        self.x += self.v * dt
        self.v += self.a * dt
