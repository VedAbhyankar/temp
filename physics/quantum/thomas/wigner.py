"""The composition of two boosts: a boost times a rotation, the Wigner rotation (A16c.1), with every number a range.

Two boosts, by beta1 and then beta2, compose to the Lorentz matrix L = B(beta2) B(beta1) (groups.py). Every L with a
positive time-time entry factors as L = B(beta) R, a pure boost times a rotation of space (the polar decomposition of
the group). The first column of L is gamma (1, -beta) in 13b's passive convention, which gives beta; R = B(beta)^-1 L.
For the composed pair this rotation R is the Wigner rotation.

Axis and angle. R = exp(theta n.J), J of groups.py, has trace 1 + 2 cos theta and antisymmetric part
w = (R_21 - R_12, R_02 - R_20, R_10 - R_01) = 2 sin theta n, so cos theta = (tr R - 1)/2 and the unit axis is w/|w|.
The sign of the axis is the one of the right-hand rule for R = exp(theta n.J), which is the convention of the Thomas
precession (thomas.py, "The sense of the precession").

Closed form for perpendicular boosts. Let beta1 perpendicular to beta2, gamma_i = 1/sqrt(1 - beta_i^2). Then
cos theta = (gamma1 + gamma2)/(1 + gamma1 gamma2), so 1 - cos = (gamma1 - 1)(gamma2 - 1)/(1 + gamma1 gamma2) and
1 + cos = (gamma1 + 1)(gamma2 + 1)/(1 + gamma1 gamma2). With (gamma - 1)/(gamma + 1) = gamma^2 beta^2/(gamma + 1)^2,

    tan(theta/2) = gamma1 beta1 gamma2 beta2 / ((gamma1 + 1)(gamma2 + 1)),   theta = 2 arctan(that).

Range (proved): gamma beta = sqrt(gamma^2 - 1) < gamma + 1, so the tangent is below 1 and 0 <= theta < pi/2.
The angle is returned as a quantity; its range is the arctangent's, monotone, from the range of the tangent.
"""

TIER = (16, "c")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, Quantity, sqrt
from physics.assumptions.tier16c import LORENTZ_TOLERANCE
from physics.quantum.thomas.groups import SO3, _scale, boost, matmul, q, total, transpose, within


def polar_decomposition(lorentz):
    """L = B(beta) R: returns (beta, R), beta a 3-tuple of quantities (the boost's velocity over c), R an SO3.

    Refused where L^0_0 is not positive over its whole range (A16c.1: the orthochronous factorization)."""
    m = lorentz.matrix
    if m[0][0].lower <= 0.0:  # A16c.1
        raise ValueError("A16c.1: L^0_0 is not positive; not an orthochronous transformation")
    beta = tuple(-(m[i][0] / m[0][0]) for i in (1, 2, 3))  # 13b's sign: the first column is gamma (1, -beta)
    residual = boost(tuple(-b for b in beta))
    r4 = matmul(residual.matrix, m)  # B(beta)^-1 L: the time part is fixed
    for j in (1, 2, 3):
        if not within(r4[0][j], LORENTZ_TOLERANCE * _scale(r4)):  # A16c.1
            raise ValueError("A16c.1: the residual of the polar decomposition moves time; the factorization failed")
    spatial = tuple(tuple(r4[i][j] for j in (1, 2, 3)) for i in (1, 2, 3))
    return beta, SO3(spatial)


def wigner_rotation(beta1, beta2):
    """The Wigner rotation of boosts by beta1 then beta2: (beta_total, R), with B(beta2) B(beta1) = B(beta_total) R."""
    return polar_decomposition(boost(beta2).compose(boost(beta1)))


def wigner_cosine(beta1, beta2):
    """cos theta = (tr R - 1)/2 for the Wigner rotation of beta1 then beta2, a quantity (A16c.1)."""
    r = wigner_rotation(beta1, beta2)[1].matrix
    return (r[0][0] + r[1][1] + r[2][2] - 1.0) / 2.0


def wigner_axis(beta1, beta2):
    """The antisymmetric part w = 2 sin theta n of the Wigner rotation, as a 3-tuple of quantities: its direction is the
    axis n in the right-hand sense of R = exp(theta n.J) (module docstring)."""
    r = wigner_rotation(beta1, beta2)[1].matrix
    return (r[2][1] - r[1][2], r[0][2] - r[2][0], r[1][0] - r[0][1])


def _dot(a, b):
    return total(x * y for x, y in zip(a, b))


def arctan(x):
    """arctan of a quantity, with a range: arctan is increasing, so the ends map to the ends. The libm values at the
    ends and at the midpoint are widened by four units in the last place each way (a labelled estimate of libm's error)."""
    ulp = math.ulp
    lower = math.nextafter(math.atan(x.lower) - 4 * ulp(math.atan(x.lower)), -math.inf)
    upper = math.nextafter(math.atan(x.upper) + 4 * ulp(math.atan(x.upper)), math.inf)
    value = math.atan(x.value)
    return Quantity.from_ends(value, lower, upper, DIMENSIONLESS)


def wigner_angle_perpendicular(beta1, beta2):
    """The angle theta = 2 arctan(gamma1 beta1 gamma2 beta2 / ((gamma1 + 1)(gamma2 + 1))), in [0, pi/2), as a quantity.

    Refused unless beta1 and beta2 are perpendicular over their ranges (A16c.1)."""
    beta1 = tuple(q(b) for b in beta1)
    beta2 = tuple(q(b) for b in beta2)
    if abs(_dot(beta1, beta2).upper) > LORENTZ_TOLERANCE:  # A16c.1: the closed form is for perpendicular boosts
        raise ValueError("A16c.1: the closed form is for perpendicular boosts; these are not perpendicular")
    b1, b2 = sqrt(_dot(beta1, beta1)), sqrt(_dot(beta2, beta2))
    g1 = 1.0 / sqrt(1.0 - b1 * b1)
    g2 = 1.0 / sqrt(1.0 - b2 * b2)
    tangent = (g1 * b1) * (g2 * b2) / ((g1 + 1.0) * (g2 + 1.0))
    return 2.0 * arctan(tangent)
