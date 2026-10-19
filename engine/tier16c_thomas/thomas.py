"""Thomas precession: the rest frame of an accelerated body turns, relative to the lab's axes, at

    omega_T = (gamma^2 / (gamma + 1)) (a x v) / c^2,    gamma = 1/sqrt(1 - v^2/c^2),

for an acceleration a of the body with velocity v (Thomas 1926, Nature 117, 514, to read; Jackson, Classical
Electrodynamics, its section on Thomas precession, to read). Its value at small speed is omega_T = (a x v)/(2 c^2): the half that
16c's spin-orbit term needs (A16c.2).

Derivation, as the limit of the Wigner rotation of Tier 16c's wigner.py over an infinitesimal step.

1. Over a step dt the body's velocity changes by a dt in the lab. Take the body's rest frame at the start of the
   step. Its velocity is v; the increment of its velocity in that frame is the proper acceleration times the proper
   time. For a perpendicular to v, the four-acceleration has magnitude gamma^2 a (its spatial part gamma^2 a, with
   the lab time dt = gamma dtau). So the rest-frame velocity changes by delta w = gamma^2 a dtau = gamma a dt.

2. Two boosts, first by beta = v/c, then by epsilon = delta w / c (perpendicular, epsilon << 1): the Wigner angle of
   wigner.py's closed form, with gamma2 = 1 + O(epsilon^2) and gamma2 beta2 = epsilon, is

       theta = 2 arctan(gamma beta epsilon / (2 (gamma + 1))) -> gamma beta epsilon / (gamma + 1)   as epsilon -> 0.

3. Divide by dt, with epsilon = gamma a dt / c and gamma beta = gamma v / c:

       omega_T = theta/dt = (gamma v / c) (gamma a / c) / (gamma + 1) = (gamma^2 / (gamma + 1)) (v a)/c^2 .

4. Only the component of a perpendicular to v gives a Wigner angle (the collinear case composes to a pure boost,
   angle 0), so a enters as a x v: the rate is the vector (gamma^2/(gamma+1)) (a x v)/c^2, along the axis of a x v.
   The rotation's axis is along beta x epsilon, so the magnitude is the one derived; the sign is the standard
   convention for the axis (its check against Thomas 1926 is to read).

At gamma -> 1, gamma^2/(gamma+1) -> 1/2: the factor 1/2 is the Thomas half.

Range of the factor (proved): gamma^2/(gamma+1) is increasing in gamma, from 1/2 at v = 0 to infinity as v -> c; the
expression is evaluated from gamma directly, no cancellation (gamma - 1 is never subtracted).

Units: speeds in m/s, c in m/s, a in m/s^2, so omega_T is in rad/s.
"""

import math

from engine.tier16c_thomas.assumptions import SPEED_OF_LIGHT_M_PER_S

C_SI = SPEED_OF_LIGHT_M_PER_S  # m/s, exact (SI 2019)


def gamma_of_speed(speed, c=C_SI):
    """gamma = 1/sqrt(1 - (speed/c)^2), refused at c or above (A13.4)."""
    b2 = (speed / c) ** 2
    if b2 >= 1.0:  # A13.4
        raise ValueError(f"A13.4: speed {speed} reaches the speed of light {c}")
    return 1.0 / math.sqrt(1.0 - b2)


def thomas_factor(speed, c=C_SI):
    """gamma^2 / (gamma + 1): the Thomas factor at a speed, 1/2 at rest (module docstring)."""
    g = gamma_of_speed(speed, c)
    return g * g / (g + 1.0)


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def thomas_rate(acceleration, velocity, c=C_SI):
    """omega_T = (gamma^2/(gamma+1)) (a x v)/c^2, a 3-tuple in rad/s (A16c.2 takes its half at low speed).

    Written as a scalar times the cross product: the factor is a number, a x v a vector."""
    speed = math.sqrt(sum(x * x for x in velocity))
    scale = thomas_factor(speed, c) / (c * c)
    return tuple(scale * component for component in _cross(acceleration, velocity))


def thomas_rate_small_speed(acceleration, velocity, c=C_SI):
    """The rate at small speed, (a x v)/(2 c^2): the factor's limit 1/2 (module docstring, step 4)."""
    return tuple(0.5 * component / (c * c) for component in _cross(acceleration, velocity))
