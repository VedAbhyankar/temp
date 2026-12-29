"""The Lorentz force q(E + v x B), and the Boris step that moves a charge through E and B.

The magnetic part is at right angles to the velocity, so it turns the velocity and does no
work (A11.6). The Boris step turns the velocity by 2 atan(Omega dt / 2), the size of the turn
kept exactly in exact arithmetic. Its orbit in a uniform B is a regular polygon on a circle
known in closed form (`boris_orbit`), so its errors in phase and radius are proven (A11.12).

In a flat scene B is the number B_z across the plane, and v x (B z) = -B (z x v).

Derivation: docs/notes/tier_notes/tier11a.md, "A force that does no work" and "The step that turns
a velocity".
"""

TIER = (11, "a")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, Quantity, require
from mathematics.geometry.vector import Vector
from mathematics.analysis.calculus import sqrt
from physics.rotation.body import perpendicular
from mathematics.special import elementary as functions
from physics.electromagnetism.charge.units import COULOMB


def magnetic_part(v, field):
    """v x B: the cross product in space; in a plane, -B_z (z x v) (A11.6, A11.7)."""
    if v.axes == 3:
        return v.cross(field)
    if isinstance(field, Vector):  # A11.7: a flat scene's B is the number across its plane
        raise TypeError("a flat scene's magnetic field is one number, B_z, across the plane")
    return -field * perpendicular(v)


def lorentz_force(charge, velocity, electric, magnetic):
    """F = q (E + v x B) (A11.6)."""
    require(charge, COULOMB, "a charge")
    return charge * (electric + magnetic_part(velocity, magnetic))


def magnetic_power(charge, velocity, magnetic):
    """The magnetic part's power, q (v x B) . v, which agrees with zero (A11.6)."""
    return (charge * magnetic_part(velocity, magnetic)).dot(velocity)


def _turn_vector(charge, mass, magnetic, half):
    """t = (q B / m)(dt / 2): the half step's turn, a vector in space, a number in a plane."""
    return (charge / mass * half) * magnetic


def _squared(t):
    return t.dot(t) if isinstance(t, Vector) else t * t


def boris_velocity(v, charge, mass, electric, magnetic, dt):
    """The velocity a step of dt later: a half kick by E, Boris's turn, a half kick (A11.12).

    v- = v + (q E / m)(dt/2);  t = (q B / m)(dt/2);  s = 2 t / (1 + t^2)
    v' = v- + v- x t;  v+ = v- + v' x s;  v_new = v+ + (q E / m)(dt/2)
    """
    half = 0.5 * dt
    kick = (charge / mass * half) * electric
    before = v + kick
    t = _turn_vector(charge, mass, magnetic, half)
    s = (2.0 / (1.0 + _squared(t))) * t
    middle = before + magnetic_part(before, t)
    after = before + magnetic_part(middle, s)
    return after + kick


def boris_step(x, v_half, charge, mass, electric, magnetic, dt):
    """The leapfrog's next place and half-step velocity: x_(n+1), then v_(n+3/2) (A11.12).

        x_(n+1) = x_n + v_(n+1/2) dt;  v_(n+3/2) = boris_velocity(v_(n+1/2)), E and B at x_(n+1)

    electric, magnetic: functions of a place, giving E and B there
    """
    moved = x + dt * v_half
    return moved, boris_velocity(v_half, charge, mass, electric(moved), magnetic(moved), dt)


def boris_angle(charge, mass, magnetic, dt):
    """The signed angle Boris turns a velocity in a step, about B's direction (A11.12).

    phi = -2 atan(q |B| dt / (2 m))      (a positive charge turns clockwise about B)
    """
    size = sqrt(magnetic.dot(magnetic)) if isinstance(magnetic, Vector) else magnetic
    turn = charge * size * dt / mass
    require(turn, DIMENSIONLESS, "a turn a step")
    return -2.0 * functions.atan(0.5 * turn)


def boris_phase_error(omega_dt):
    """Boris's turn a step less the exact one, 2 atan(Omega dt / 2) - Omega dt, in radians."""
    return 2.0 * functions.atan(0.5 * omega_dt) - omega_dt


def boris_radius_factor(omega_dt):
    """Boris's circle over the exact one, sqrt(1 + (Omega dt / 2)^2) (A11.12)."""
    half = 0.5 * omega_dt
    return sqrt(1.0 + half * half)


def boris_orbit(x0, v_half, charge, mass, magnetic, dt, steps):
    """Boris's place and half-step velocity after `steps` steps in a uniform B and no E.

        v_(j+1/2) = v_par + v_perp cos(j phi) + (b x v_perp) sin(j phi)
        x_n = x_0 + dt (n v_par + C_n v_perp + S_n (b x v_perp))
        C_n = sin(n phi/2) cos((n-1) phi/2) / sin(phi/2),  S_n the same with sin((n-1) phi/2)

    v_half: the velocity of the first step, v_(1/2) (A11.12).
    """
    phi = boris_angle(charge, mass, magnetic, dt)
    along, across, side = _split(v_half, magnetic)
    n = float(steps)
    if steps == 0:
        return x0, v_half
    spread = functions.sin(0.5 * n * phi) / functions.sin(0.5 * phi)
    lag = 0.5 * (n - 1.0) * phi
    c_sum, s_sum = spread * functions.cos(lag), spread * functions.sin(lag)
    place = x0 + dt * (c_sum * across + s_sum * side)
    if along is not None:
        place = place + (n * dt) * along
    turned = functions.cos(n * phi) * across + functions.sin(n * phi) * side
    return place, (turned if along is None else turned + along)


def _split(v, magnetic):
    """(v along B, v across B, b x v across): in a plane, (None, v, z x v)."""
    if v.axes == 2:  # the angle phi is signed about +z by B_z
        return None, v, perpendicular(v)
    unit = (1.0 / sqrt(magnetic.dot(magnetic))) * magnetic
    along = unit.dot(v) * unit
    across = v - along
    return along, across, unit.cross(across)
