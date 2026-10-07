"""Van der Waals's equation of state, its critical point and its liquid and vapour.

In reduced units, p = P/P_c, v = V/V_c and t = T/T_c, every van der Waals gas obeys one
equation (A12.80):

    p = 8 t / (3 v - 1) - 3 / v^2.

Below t = 1 an isotherm has a loop, where dp/dv > 0 and the fluid is unstable; between the
spinodal points it lies. Maxwell's construction replaces the loop with a level line at the
vapour pressure, drawn where the areas above and below it are equal: the liquid at v_l and
the vapour at v_g then have the same free energy (A12.81). The roots are found by bisection
on brackets proven by the signs at their ends; each is returned as its final bracket.
Derivation: docs/tier_notes/tier12.md, "Liquid and vapour".
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum

TOLERANCE = 1e-13  # a bracket is narrowed to this share of its value
CRITICAL_RATIO = 3.0 / 8.0  # P_c V_c / (N k T_c) for every van der Waals gas


def pressure(t, v):
    """p = 8t/(3v - 1) - 3/v^2, for v above 1/3, the molecules' own volume (A12.80)."""
    if v <= 1.0 / 3.0:  # A12.80: the molecules fill the volume
        raise ValueError(f"a reduced volume lies above 1/3, not {v!r}")
    return 8.0 * t / (3.0 * v - 1.0) - 3.0 / (v * v)


def _work(t, v):
    """The integral of p dv: (8t/3) ln(3v - 1) + 3/v."""
    return 8.0 * t / 3.0 * math.log(3.0 * v - 1.0) + 3.0 / v


def _bisect(f, low, high):
    """A root of f between low and high, where f changes sign; the final bracket."""
    f_low = f(low)
    if f_low * f(high) > 0.0:  # A12.81: no proven sign change, no root claimed
        raise ValueError(f"no sign change between {low!r} and {high!r}")
    while high - low > TOLERANCE * abs(high):
        middle = 0.5 * (low + high)
        f_middle = f(middle)
        if f_middle == 0.0:
            return middle, middle
        if (f_middle < 0.0) == (f_low < 0.0):
            low, f_low = middle, f_middle
        else:
            high = middle
    return low, high


def spinodal(t):
    """(v_1, v_2): the volumes where dp/dv = 0 on an isotherm below t = 1, from
    4 t v^3 = (3v - 1)^2; the loop's unstable stretch lies between them (A12.81)."""
    if not 0.0 < t < 1.0:  # A12.81: a loop exists only below the critical temperature
        raise ValueError(f"a reduced temperature lies between 0 and 1, not {t!r}")

    def slope(v):
        return 4.0 * t * v**3 - (3.0 * v - 1.0) ** 2

    first = compensated_sum(_bisect(slope, 1.0 / 3.0 + 1e-15, 1.0)) / 2.0
    second = compensated_sum(_bisect(slope, 1.0, 1e6)) / 2.0
    return first, second


def _outer_roots(t, p, spinodal_points):
    first, second = spinodal_points

    def gap(v):
        return pressure(t, v) - p

    liquid = compensated_sum(_bisect(gap, 1.0 / 3.0 + 1e-12, first)) / 2.0
    vapour = (
        compensated_sum(_bisect(gap, second, 8.0 * t / (3.0 * p) + 1.0)) / 2.0
    )  # p(v) < 8t/(3v - 1) there
    return liquid, vapour


def coexistence(t):
    """(p, v_l, v_g): Maxwell's vapour pressure and the volumes of liquid and vapour at
    reduced temperature t, the equal areas found by bisection on p (A12.81)."""
    points = spinodal(t)
    low = max(pressure(t, points[0]), 1e-12)
    high = pressure(t, points[1])

    def areas(p):
        liquid, vapour = _outer_roots(t, p, points)
        return _work(t, vapour) - _work(t, liquid) - p * (vapour - liquid)

    p = compensated_sum(_bisect(areas, low * (1 + 1e-12), high * (1 - 1e-12))) / 2.0
    liquid, vapour = _outer_roots(t, p, points)
    return p, liquid, vapour


def isotherm(t, volumes, maxwell=True):
    """(v, p) pairs along an isotherm; below t = 1 with `maxwell`, the loop replaced by the
    level line at the vapour pressure."""
    if maxwell and t < 1.0:
        p, liquid, vapour = coexistence(t)
        return [(v, p if liquid < v < vapour else pressure(t, v)) for v in volumes]
    return [(v, pressure(t, v)) for v in volumes]


def liquid_share(t, v):
    """The share of the molecules in the liquid at an overall reduced volume v inside the
    coexistence region: (v_g - v)/(v_g - v_l), the lever rule."""
    _, liquid, vapour = coexistence(t)
    if not liquid <= v <= vapour:
        return 1.0 if v < liquid else 0.0
    return (vapour - v) / (vapour - liquid)


def constants(critical_temperature, critical_pressure, boltzmann):
    """(a, b) per molecule from T_c and P_c: b = k T_c / (8 P_c), a = 27 (k T_c)^2 / (64 P_c)."""
    kt = boltzmann * critical_temperature
    return 27.0 * kt * kt / (64.0 * critical_pressure), kt / (8.0 * critical_pressure)
