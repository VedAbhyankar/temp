"""The rigid body as the limit of an elastic one, with the error of the limit proven (A9.14).

A uniform bar of length L whose sound travels at c takes tau = L / c to pass a push from one
end to the other. Its displacement u(s, t) obeys the wave equation u_tt = c^2 u_ss, free at
both ends. Against the rigid body's motion (A9.14):

- pushed by a steady force from rest, with a = F / M: write u = 1/2 a t^2 + phi(s) + w, with
  phi the quasi-static profile, phi'' = a / c^2, mean zero, so max |phi| = a L^2 / (3 c^2).
  w starts at -phi, at rest, and by d'Alembert's formula never exceeds max |phi|, so every
  point stays within 2 a L^2 / (3 c^2) = (2/3) a tau^2 of the rigid motion, and its velocity
  within c max |phi'| = a tau;
- struck by a blow that gives the bar Delta v: w starts at zero with the velocity of the blow's
  delta less Delta v; its running integral is a sawtooth within +-J / (rho A), so every point
  stays within Delta v tau of the rigid motion.

As c grows without bound both vanish: the rigid body is the limit, and Tiers 6 to 8, which
pass a push across a body within the step it acts (A6.14), are this limit taken. Set beside a
step dt: the steady push's error is below half a dt^2 when tau < (sqrt 3 / 2) dt.

Derivation: docs/notes/tier_notes/tier9.md, "A push takes time".
"""

TIER = (9, "")  # the tier that introduced this module

from mathematics.core.quantity import SECOND, require, sqrt
from mathematics.core.quantity import METRE, METRE_PER_SECOND

SPEED = METRE_PER_SECOND


def crossing_time(length, sound_speed):
    """tau = L / c: how long a push takes to cross a body of length L (A9.14)."""
    require(length, METRE, "a body's length")
    require(sound_speed, SPEED, "a speed of sound")
    if sound_speed.lower <= 0.0:  # A9.14: a material carries sound at a speed surely above zero
        raise ValueError(f"a speed of sound is surely above zero, not {sound_speed} (A9.14)")
    return length / sound_speed


def steady_push_bound(acceleration, crossing):
    """(2/3) a tau^2: how far any point of a uniform bar pushed steadily from rest strays from
    the rigid body's motion, a = F / M (A9.14)."""
    return abs(acceleration) * crossing * crossing * (2.0 / 3.0)


def steady_push_speed_bound(acceleration, crossing):
    """a tau: how far any point's velocity strays from the rigid body's under a steady push."""
    return abs(acceleration) * crossing


def blow_bound(velocity_change, crossing):
    """Delta v tau: how far any point of a uniform bar strays from the rigid motion after a
    blow that gives the bar the velocity Delta v (A9.14)."""
    return abs(velocity_change) * crossing


def rigid_within_step(crossing, dt):
    """Whether a steadily pushed body is rigid within the integrator's own truncation:
    (2/3) a tau^2 < 1/2 a dt^2, that is tau < (sqrt 3 / 2) dt, surely (A9.14)."""
    require(dt, SECOND, "a step")
    return (crossing * crossing * 4.0 - dt * dt * 3.0).upper < 0.0


def bar_speed(modulus, density):
    """sqrt(E / rho): the speed of sound along a thin bar, a chain with k a = E A and
    m / a = rho A."""
    return sqrt(modulus / density)
