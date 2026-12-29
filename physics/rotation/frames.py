"""A frame that turns with a rigid body in a plane: the motion it reads, and the forces it adds.

The frame's origin rides the body's centre X; its axes turn with the body's angle θ, at
the spin ω, with the angular acceleration α. With d = x - X, a body reads

    x' = Rᵀ d = cos θ d - sin θ (k × d)

where k × u is u turned a quarter turn counterclockwise. The product rule, applied
twice, gives the acceleration the frame reads (motion). Collected, it is

    a' = Rᵀ (a - A) + ω² x' - 2 ω k × v' - α k × x'

so the second law there needs four forces more: the frame force -m Rᵀ A, the
centrifugal m ω² x', the Coriolis -2 m ω k × v' and the Euler -m α k × x' (forces).
Computed both ways, the two must agree within their ranges (A6.13).

Derivation: docs/notes/tier_notes/tier6.md, "A frame that turns".
"""

TIER = (6, "")  # the tier that introduced this module

from mathematics.special import angles
from physics.dynamics import closed_form
from physics.dynamics import frames as moving
from physics.rotation.body import perpendicular


def seen(vector, theta):
    """A vector of the scene read along the frame's axes, turned back by θ (A6.13).

    Rᵀ u = cos θ u - sin θ (k × u)
    """
    cos, sin = _cos_sin(theta)
    return cos * vector - sin * perpendicular(vector)


def motion(d, d_rate, d_acceleration, theta, omega, alpha):
    """The place, velocity and acceleration the frame reads, by the product rule (A6.13).

    d, d_rate, d_acceleration: x - X and its first two time derivatives
        x' = c d - s (k × d),  c = cos θ, s = sin θ
        ċ = -s ω,  ṡ = c ω,  c̈ = -c ω² - s α,  s̈ = -s ω² + c α
    """
    c, s = _cos_sin(theta)
    c_rate, s_rate = -s * omega, c * omega
    c_curve = -c * omega * omega - s * alpha
    s_curve = -s * omega * omega + c * alpha
    k_d, k_rate, k_acceleration = (perpendicular(u) for u in (d, d_rate, d_acceleration))
    place = c * d - s * k_d
    velocity = c_rate * d + c * d_rate - s_rate * k_d - s * k_rate
    acceleration = (
        c_curve * d
        + (2.0 * c_rate) * d_rate
        + c * d_acceleration
        - s_curve * k_d
        - (2.0 * s_rate) * k_rate
        - s * k_acceleration
    )
    return place, velocity, acceleration


def forces(mass, place, velocity, origin_acceleration, omega, alpha,
           signs=closed_form.POSITIVE):  # fmt: skip
    """The four forces a turning frame adds to a body, by name (A6.13).

    origin_acceleration: A read along the frame's axes, Rᵀ A
        frame -m Rᵀ A,  centrifugal m ω² x',  Coriolis -2 m ω k × v',  Euler -m α k × x'
    """
    m = closed_form.checked_mass(mass, signs)  # A2.2, as the universe has it
    return {
        "frame": moving.frame_force(m, origin_acceleration, signs),
        "centrifugal": (m * omega * omega) * place,
        "Coriolis": (-2.0 * m * omega) * perpendicular(velocity),
        "Euler": (-m * alpha) * perpendicular(place),
    }


def _cos_sin(theta):
    angle = angles.reduced(theta)
    return angles.cos(angle), angles.sin(angle)
