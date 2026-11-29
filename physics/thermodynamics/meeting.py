"""When two discs meet, and when a disc reaches a plane: the moments the gas is stepped to.

Each function takes its numbers in one arithmetic (arithmetic.py) and answers in it: a
moment with its range where the ranges decide, "undecided" where they do not (A12.4).

Derivation: docs/notes/tier_notes/tier12.md, "The moment two discs meet".
"""

TIER = (12, "")  # the tier that introduced this module

MEETS, MISSES, UNDECIDED = "meets", "misses", "undecided"


def discs_meet(dx, dv, sigma, arithmetic):
    """When two discs meet: (MEETS, dt), (MISSES, None) or (UNDECIDED, dt).

        b = dx · dv,  c = |dx|² - σ²,  D = b² - |dv|² c,  dt = c / (-b + √D)

    dx, dv: the second disc's place and velocity less the first's, at one moment; sigma:
    the sum of their radii. They meet when b < 0 and D > 0. The root adds two positive
    numbers where the textbook's (-b - √D) / |dv|² subtracts nearly equal ones (A12.3).
    An undecided pair gives the nominal moment of its meeting or closest approach (A12.4).
    """
    b = dx.dot(dv)
    closing = arithmetic.negative(b)
    if closing is False:  # A12.4: decided apart, or parting
        return MISSES, None
    speed2 = dv.dot(dv)
    c = dx.dot(dx) - sigma * sigma
    d = b * b - speed2 * c
    real = arithmetic.positive(d)
    if real is False:  # A12.4: decided to pass each other by
        return MISSES, None
    clear = arithmetic.positive(c)
    if closing and real and clear:  # A12.3: decided to meet
        return MEETS, c / (arithmetic.sqrt(d) - b)
    return UNDECIDED, _nominal_moment(dx, dv, sigma, arithmetic)


def _nominal_moment(dx, dv, sigma, arithmetic):
    """The nominal moment an undecided pair meets, or comes closest; zero at the least."""
    value = arithmetic.value
    b = value(dx.dot(dv))
    speed2 = value(dv.dot(dv))
    c = value(dx.dot(dx)) - value(sigma) ** 2
    d = b * b - speed2 * c
    if b < 0.0 and c <= 0.0:
        return 0.0  # touching, or overlapping by rounding, and closing: they meet now
    if b < 0.0 and d > 0.0:
        return c / (d**0.5 - b)
    if speed2 <= 0.0:
        return 0.0
    return max(0.0, -b / speed2)


def plane_time(place, velocity, radius, plane, side, arithmetic):
    """When a disc's edge reaches a plane: (MEETS, dt), (MISSES, None) or (UNDECIDED, dt).

        dt = (s - r - x) / v   from below (side -1),   dt = (x - r - s) / (-v)   from above

    place, velocity: the disc's coordinate and speed along the plane's axis; plane: the
    plane's coordinate s. A plane is met only while the disc moves toward it (A12.3).
    """
    if side < 0:
        gap, speed = plane - radius - place, velocity
    else:
        gap, speed = place - radius - plane, -velocity
    toward = arithmetic.positive(speed)
    if toward is False:
        return MISSES, None
    if toward and arithmetic.negative(gap) is False:
        return MEETS, gap / speed
    nominal_speed = arithmetic.value(speed)
    if nominal_speed <= 0.0:
        return MISSES, None
    return UNDECIDED, max(0.0, arithmetic.value(gap) / nominal_speed)


def edge_time(place, velocity, low, high):
    """When a disc's centre leaves the cell [low, high) along one axis, in nominal numbers.

    Returns (dt, step): step +1 through the high edge, -1 through the low, 0 never.
    Cells are bookkeeping: their moments need no range (A12.14).
    """
    if velocity > 0.0:
        return (high - place) / velocity, 1
    if velocity < 0.0:
        return (low - place) / velocity, -1
    return float("inf"), 0
