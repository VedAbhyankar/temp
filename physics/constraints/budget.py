"""The range a body's place carries through a run, derived from its terms (A1.7, A5.28, A8.8,
A8.10).

A body stepped by forward Euler and then by Tier 8's solve gains on each axis, at step n:

    dt w_(n-1)                                    x += v dt carries the velocity's width
    + 1/2 (|a_n| + g_r + eps_n / dt) dt^2          Euler's error, a_n known to g_r + eps_n / dt
    + 1/2 dg_n dt^2                                the pull's variation over the step's region
    + max(1/2 (|dv_n| + w_n + w_(n-1)) dt
          - 1/2 (|a_n| + g_r + eps_n / dt) dt^2, 0)    the solve's widening, beyond Euler's
    + ROUNDINGS ulp(|x| + 1)                       the roundings of the step's place

with w the velocity's width after each solve, a_n the step's nominal acceleration, g_r the
pull's own range, eps_n = e_(n-1) + e_(n-2) the carried force's residual of two steps over the
body's mass (A8.10), dg_n the pull's variation over the region the step covers, and dv_n the
step's nominal change of velocity. Every float is rounded up. Derivation:
docs/notes/tier_notes/tier8.md, "Why the stack's range stays near 3e-5 m".
"""

TIER = (8, "")  # the tier that introduced this module

import math

from mathematics.core.rounding import mul_up, sum_up, up

ROUNDINGS = 16  # roundings of a step's place, each at most one ulp: see the derivation


class StepTerms:
    """One step's terms on one axis, plain floats in SI units.

    w_before, w_after: the velocity's width before the step and after its solve; a: the
    step's nominal acceleration; pull_range: the pull's own range on a; residual: e_(n-1) +
    e_(n-2), the carried force's residual of two steps over the mass, a speed; variation:
    dg, how far the pull over the step's region can differ from the pull where it began; dv:
    the step's nominal change of velocity; place: the nominal place, for its rounding.
    """

    __slots__ = ("w_before", "w_after", "a", "pull_range", "residual", "variation", "dv",
                 "place")  # fmt: skip

    def __init__(self, w_before, w_after, a, pull_range, residual, variation, dv, place):
        self.w_before, self.w_after, self.a = w_before, w_after, a
        self.pull_range, self.residual, self.variation = pull_range, residual, variation
        self.dv, self.place = dv, place


def step_growth(dt, terms):
    """The place's growth in one step on one axis, by its parts, each rounded up:
    (carried, euler, pull, widening, rounding)."""
    a_range = sum_up([terms.pull_range, up(terms.residual / dt)])
    carried = mul_up(dt, terms.w_before)
    euler = mul_up(0.5, sum_up([abs(terms.a), a_range]), dt, dt)
    pull = mul_up(0.5, terms.variation, dt, dt)
    needed = mul_up(0.5, sum_up([abs(terms.dv), terms.w_after, terms.w_before]), dt)
    stated = 0.5 * (abs(terms.a) + a_range) * dt * dt * (1.0 - 2.0**-50)  # Euler's, rounded down
    widening = up(needed - stated) if needed > stated else 0.0
    rounding = mul_up(ROUNDINGS, math.ulp(abs(terms.place) + 1.0))
    return carried, euler, pull, widening, rounding


def place_range(dt, start, steps):
    """R_N = R_0 + the sum over the steps of their growth, and the parts summed apart:
    (R_N, carried, euler, pull, widening, rounding)."""
    parts = [[], [], [], [], []]
    for terms in steps:
        for found, part in zip(parts, step_growth(dt, terms)):
            found.append(part)
    sums = [sum_up(found) for found in parts]
    return (sum_up([start] + sums), *sums)


__all__ = ["ROUNDINGS", "StepTerms", "place_range", "step_growth"]
