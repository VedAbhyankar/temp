"""The calculators of Tier 11a's scenes, each a closed form or a proven bracket.

- pith_ball_angle: two charged balls on threads, by bisection with ranges.
- cyclotron, helix, crossed_fields: a charge in uniform fields.
- mirror_turning_field, loss_cone: a charge in a magnetic bottle.
- rutherford_angle, closest_approach: a charge passing a fixed charge.
- parallel_wires_force: Ampere's two parallel segments.

Derivation: docs/notes/tier_notes/tier11a.md, "Two pith balls" and "Four motions in fields".
"""

TIER = (11, "a")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, METRE, Quantity, between, require
from mathematics.special import angles
from mathematics.special.angles import PI
from mathematics.analysis.calculus import sqrt
from mathematics.special import elementary as functions
from physics.electromagnetism.charge.coulomb import OURS
from physics.electromagnetism.charge.units import COULOMB, MU0


def _tan_sin_squared(theta):
    """tan theta sin^2 theta = sin^3 theta / cos theta, rising strictly on (0, pi/2)."""
    s, c = angles.sin(theta), angles.cos(theta)
    return s * s * s / c


def pith_ball_angle(charge, length, mass, gravity, law=OURS):
    """The angle each thread makes with the vertical, two equal balls of equal charge.

        tan theta sin^2 theta = k q^2 / (4 L^2 m g)

    The left side rises strictly on (0, pi/2), so the root is one; each halving keeps it in
    its bracket, and the bracket is the proven range (A11.3).
    """
    require(charge, COULOMB, "a charge")
    require(length, METRE, "a thread's length")
    target = law.sign * law.k * charge * charge / (4.0 * length * length * mass * gravity)
    require(target, DIMENSIONLESS, "the pith balls' ratio")
    if target.lower <= 0.0:  # A11.18: like charges that attract hang together
        raise ValueError("the balls hang apart only where like charges push")
    low, high = 0.0, 1.57  # just short of pi/2, where tan theta sin^2 theta = 1255.8
    if _tan_sin_squared(Quantity(high)).lower <= target.upper:
        raise ValueError(f"the balls' ratio {target!r} puts the threads beyond 1.57 rad")
    for _ in range(200):
        middle = 0.5 * (low + high)
        if middle in (low, high):
            break
        found = _tan_sin_squared(Quantity(middle))
        if found.upper < target.lower:
            low = middle
        elif found.lower > target.upper:
            high = middle
        else:
            break  # the ranges overlap: the bracket is as narrow as they allow
    return _narrowed(low, high, target)


def _narrowed(low, high, target):
    """The bracket [low, high] tightened from each end while its ends stay proven."""
    for _ in range(80):
        step = 0.5 * (high - low)
        if step <= 0.0:
            break
        moved = False
        if _tan_sin_squared(Quantity(low + 0.5 * step)).upper < target.lower:
            low, moved = low + 0.5 * step, True
        if _tan_sin_squared(Quantity(high - 0.5 * step)).lower > target.upper:
            high, moved = high - 0.5 * step, True
        if not moved:
            break
    return between(Quantity(low), Quantity(high))


def cyclotron(charge, mass, field, speed):
    """(radius, angular frequency, period) of a charge circling across a uniform B.

    r = m v / (|q| B);  Omega = |q| B / m;  T = 2 pi m / (|q| B), the same at every speed
    """
    omega = abs(charge) * field / mass
    return speed / omega, omega, 2.0 * PI / omega


def helix(charge, mass, field, speed, pitch_angle):
    """(radius, pitch) of a charge whose velocity makes `pitch_angle` with a uniform B.

    r = m v sin alpha / (|q| B);  pitch = 2 pi m v cos alpha / (|q| B)
    """
    radius, _, period = cyclotron(charge, mass, field, speed)
    return radius * functions.sin(pitch_angle), speed * functions.cos(pitch_angle) * period


def crossed_fields(charge, mass, electric, magnetic):
    """(drift velocity, cycloid's height) of a charge released from rest in E across B.

    u = E x B / B^2, the same for every charge and mass;  height = 2 m |E| / (|q| B^2)
    """
    squared = magnetic.dot(magnetic)
    drift = (1.0 / squared) * electric.cross(magnetic)
    height = 2.0 * mass * sqrt(electric.dot(electric)) / (abs(charge) * squared)
    return drift, height


def mirror_turning_field(field_where_launched, pitch_angle):
    """The field where a charge turns back, B_0 / sin^2 alpha_0: mu = m v_perp^2 / (2 B) is kept."""
    s = functions.sin(pitch_angle)
    return field_where_launched / (s * s)


def loss_cone(mirror_ratio):
    """The pitch angle below which a charge escapes a bottle, asin(sqrt(B_min / B_max))."""
    return functions.asin(sqrt(1.0 / mirror_ratio))


def rutherford_angle(charge, nucleus, mass, speed, impact, law=OURS):
    """The deflection of a charge passing a fixed charge on a hyperbola.

    tan(phi / 2) = k q Q / (m v^2 b)
    """
    ratio = law.sign * law.k * charge * nucleus / (mass * speed * speed * impact)
    require(ratio, DIMENSIONLESS, "Rutherford's ratio")
    return 2.0 * functions.atan(ratio)


def closest_approach(charge, nucleus, mass, speed, deflection, law=OURS):
    """The least distance of a repelled charge from the nucleus, for its deflection phi.

    d = (k q Q / (m v^2 / 2)) (1 + 1 / sin(phi / 2)) / 2,  k q Q / E_k head-on
    """
    head_on = law.k * charge * nucleus / (0.5 * mass * speed * speed)
    return 0.5 * head_on * (1.0 + 1.0 / functions.sin(0.5 * deflection))


def parallel_wires_force(current1, current2, length, distance):
    """The pull between two parallel segments of one length, side by side, by Biot-Savart.

        F = mu0 I1 I2 (sqrt(L^2 + d^2) - d) / (2 pi d)

    It is mu0 I1 I2 L / (2 pi d) for wires long beside d; currents in one sense attract.
    """
    reach = sqrt(length * length + distance * distance) - distance
    return MU0 * current1 * current2 * reach / (2.0 * PI * distance)
