"""Thomas precession: the rest frame of an accelerated body turns, relative to the lab's axes, at

    omega_T = (gamma^2 / (gamma + 1)) (a x v) / c^2,    gamma = 1/sqrt(1 - v^2/c^2),

for an acceleration a of the body with velocity v (Thomas 1926, Nature 117, 514, to read; Jackson, Classical
Electrodynamics, its section on Thomas precession, to read). At small speed omega_T = (a x v)/(2 c^2): the half that
16c's spin-orbit term needs (A16c.2). Speeds, accelerations and c are quantities with their ranges (Tier 0's
quantity.py); the vectors are Tier 1's Vector, with its cross product.

Derivation, as the limit of the Wigner rotation of wigner.py over an infinitesimal step.

1. Over a lab step dt the body's velocity changes by a dt. In the body's rest frame at the start of the step its
   velocity is v, and the increment of its velocity in that frame is the proper acceleration times the proper time.
   For a perpendicular to v, the four-acceleration has magnitude gamma^2 a (its spatial part gamma^2 a, with the lab
   time dt = gamma dtau), so the rest-frame velocity changes by delta w = gamma^2 a dtau = gamma a dt.

2. Two boosts, first by beta = v/c, then by epsilon = delta w / c, with epsilon << 1 and perpendicular. The closed
   form of wigner.py, with gamma2 = 1 + O(epsilon^2) and gamma2 beta2 = epsilon, gives
   theta = 2 arctan(gamma beta epsilon/(2 (gamma + 1))) -> gamma beta epsilon/(gamma + 1) as epsilon -> 0.

3. Divide by dt, with epsilon = gamma a dt / c:
       omega_T = theta/dt = (gamma beta/(gamma + 1)) (gamma a/c) = (gamma^2/(gamma + 1)) (v a)/c^2.

4. Only the part of a perpendicular to v turns the rest frame (collinear boosts compose to a pure boost, angle 0),
   so a enters as a x v, and the rate is the vector (gamma^2/(gamma + 1)) (a x v)/c^2.

The sense of the precession. The composed boosts B(beta2) B(beta1) factor as B(beta_total) R (wigner.py). With
13b's passive sign, the code's R for beta1 = v x_hat and beta2 = epsilon y_hat is exp(theta n.J) with n along +z_hat
(wigner_axis; the test checks it). The boosts carry the body's rest frame, and the frame's turn relative to the lab's
axes is the inverse, R^-1, whose axis is -n = -z_hat. The second boost is the body's velocity change delta w, so beta2
is along a, and -z_hat is along a x v. So the Thomas vector is the rest frame's turn per unit time,
omega_T = -(theta/dt) n, with the sign of a x v, as the formula states; the test checks the code's axis against it.
Taken from the limit of the Wigner rotation, the sign is fixed by the passive convention of 13b's boosts; that it
matches Thomas 1926's sign is to read. For a circular orbit (acceleration toward the centre, a = -omega^2 r r_hat,
v = omega r phi_hat), a x v = -omega^3 r^2 z_hat, so omega_T points against the orbital angular velocity z_hat: the
rest frame of the electron turns opposite to its orbit.

At gamma -> 1, gamma^2/(gamma+1) -> 1/2. At beta = 0.6 (gamma = 5/4) it is 25/36. The factor increases with gamma,
so it is at least 1/2 at every speed; gamma - 1 is never formed.
"""

TIER = (16, "c")  # the tier that introduced this module

from mathematics.core.quantity import METRE_PER_SECOND, Quantity, sqrt
from mathematics.geometry.vector import Vector

C_SI = Quantity(299792458.0, METRE_PER_SECOND)  # m/s, exact (SI 2019): radius 0


def gamma_of_speed(speed, c=C_SI):
    """gamma = 1/sqrt(1 - (speed/c)^2), a quantity; refused where the range of the speed reaches c (A13.4)."""
    b = speed / c
    b2 = b * b
    if b2.upper >= 1.0:  # A13.4
        raise ValueError(f"A13.4: speed {speed} reaches the speed of light {c}")
    return 1.0 / sqrt(1.0 - b2)


def thomas_factor(speed, c=C_SI):
    """gamma^2 / (gamma + 1) at a speed: a quantity, 1/2 at rest (module docstring)."""
    g = gamma_of_speed(speed, c)
    return g * g / (g + 1.0)


def thomas_rate(acceleration, velocity, c=C_SI):
    """omega_T = (gamma^2/(gamma+1)) (a x v)/c^2, a Vector of rad/s with ranges. The factor is a number; a x v is Tier 1's
    cross product, and the scalar multiplies the vector (A16c.2 takes its half at low speed)."""
    if not isinstance(acceleration, Vector) or not isinstance(velocity, Vector):
        raise TypeError("the Thomas rate takes two vectors: an acceleration and a velocity")
    speed = velocity.magnitude()
    scale = thomas_factor(speed, c) / (c * c)
    return scale * acceleration.cross(velocity)


def rate_at_small_speed(acceleration, velocity, c=C_SI):
    """The limit at small speed, (a x v)/(2 c^2), written with the factor 1/2 (module docstring, step 4)."""
    return (0.5 / (c * c)) * acceleration.cross(velocity)
