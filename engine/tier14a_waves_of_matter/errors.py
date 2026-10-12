"""The declared errors of a grid run: the counted rounding budget per step, and Richardson's
estimate of the truncation error from two runs.

The rounding budget counts the rounded operations of a step: the norm's summation of n terms,
and about 48 operations at each point in the step's right side, the Thomas solve and the
norm's squares. Each is taken at its worst, so the budget bounds the drift of the norm (A14a.2)
and is not a measured value. The truncation error of Crank-Nicolson is O(dt^2 + dx^2)
(second order in each); Richardson's estimate uses the runs at the step and the spacing, and
on the finer grid its error is an estimate from the two runs (decision 8 of docs/plans/decisions.md).

Derivation: docs/tier_notes/tier14a.md, "The method and its error".
"""

from engine.tier0_kinematics_scalar.quantity import UNIT_ROUNDOFF

OPERATIONS_PER_POINT = 48  # the rounded operations a step makes at one point, counted (A14a.2)


def norm_budget(n):
    """The bound on the relative drift of the norm in one step on n points: (2n + 96) u, u the
    binary64 rounding unit (A14a.2). The factor 2 covers the norm and the amplitudes."""
    return (2 * n + 2 * OPERATIONS_PER_POINT) * UNIT_ROUNDOFF


def richardson(coarse, fine, order=2):
    """(extrapolated, estimated error of fine) from runs at a step and at half of it.

    For a run with error C h^p, the fine run's error is estimated as (coarse - fine)/(2^p - 1),
    and the extrapolated value is fine + (fine - coarse)/(2^p - 1). The estimate holds where
    the error is in the leading power only; the tests check that it does.
    """
    scale = 2.0**order - 1.0
    difference = fine - coarse
    return fine + difference / scale, abs(difference) / scale
