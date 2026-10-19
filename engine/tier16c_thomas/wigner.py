"""The composition of two non-collinear boosts: a boost times a rotation, the Wigner rotation (A16c.1).

Two boosts, by beta1 and then beta2, compose to the Lorentz matrix L = B(beta2) B(beta1) (groups.py). Every
Lorentz matrix with a positive time-time entry factors uniquely as L = B(beta) R, a pure boost times a rotation of
space (the polar decomposition of the group; for L = B R, the first column of L is gamma (1, -beta) in 13b's passive
convention, which gives beta, and R = B(beta)^-1 L). For the composed matrix this rotation R is the Wigner rotation of
the pair.

Its angle comes from the trace and the antisymmetric part of its spatial block R (a rotation by theta about a unit
axis n has trace 1 + 2 cos theta and antisymmetric part 2 sin theta n):

    cos theta = (tr R - 1) / 2,   sin theta = |w| / 2,   w = (R_32 - R_23, R_13 - R_31, R_21 - R_12),

    theta = atan2(|w| / 2, (tr R - 1) / 2) in [0, pi]. The atan2 form has no cancellation near theta = 0.

Closed form for perpendicular boosts (derived here, checked against the matrix product in the tests). Let
beta1 perp beta2, with gamma_i = 1/sqrt(1 - beta_i^2). The composition's rotation has
tan(theta/2) = gamma1 beta1 gamma2 beta2 / ((gamma1 + 1)(gamma2 + 1)). Proof: for perpendicular boosts the product's
entries give cos theta = (gamma1 + gamma2)/(1 + gamma1 gamma2), so that

    1 - cos theta = (gamma1 - 1)(gamma2 - 1)/(1 + gamma1 gamma2),   1 + cos theta = (gamma1 + 1)(gamma2 + 1)/(1 + gamma1 gamma2),

and (gamma - 1)/(gamma + 1) = gamma^2 beta^2/(gamma + 1)^2, which turns tan^2(theta/2) = (1 - cos)/(1 + cos) into the
square of the expression above.

Range (proved): gamma beta = sqrt(gamma^2 - 1) < gamma + 1, so gamma1 beta1 gamma2 beta2 < (gamma1 + 1)(gamma2 + 1),
tan(theta/2) < 1, and 0 <= theta < pi/2 for every pair of perpendicular boosts (the limit pi/2 at beta -> 1).
"""

import math

from engine.tier16c_thomas.assumptions import LORENTZ_TOLERANCE
from engine.tier16c_thomas.groups import SO3, boost, matmul


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _negate(a):
    return tuple(-x for x in a)


def polar_decomposition(lorentz):
    """L = B(beta) R: returns (beta, R) with beta the boost's velocity over c (a 3-tuple) and R an SO3.

    The boost's time column is gamma (1, beta): beta_i = L^i_0 / L^0_0. Refused where L^0_0 <= 0, which no
    orthochronous transformation has (A16c.1: the factorization is the one of the orthochronous group)."""
    m = lorentz.matrix
    if m[0][0] <= 0.0:  # A16c.1
        raise ValueError(f"A16c.1: L^0_0 = {m[0][0]} <= 0; not an orthochronous transformation")
    beta = tuple(-m[i][0] / m[0][0] for i in (1, 2, 3))  # 13b's sign: the first column is gamma (1, -beta)
    residual = boost(_negate(beta))
    r4 = matmul(residual.matrix, m)  # B(beta)^-1 L, a rotation of space with the time part fixed
    spatial = tuple(tuple(r4[i][j] for j in (1, 2, 3)) for i in (1, 2, 3))
    if max(abs(r4[0][j]) for j in (1, 2, 3)) > LORENTZ_TOLERANCE:  # A16c.1: the time part is fixed
        raise ValueError("A16c.1: the residual of the polar decomposition moves time; the factorization failed")
    return beta, SO3(spatial)


def rotation_angle(rotation):
    """The angle of an SO3 rotation, in [0, pi], by the atan2 of its trace and antisymmetric part."""
    r = rotation.matrix
    trace = r[0][0] + r[1][1] + r[2][2]
    w = (r[2][1] - r[1][2], r[0][2] - r[2][0], r[1][0] - r[0][1])
    return math.atan2(math.sqrt(_dot(w, w)) / 2.0, (trace - 1.0) / 2.0)


def wigner_rotation(beta1, beta2):
    """The Wigner rotation of boosts by beta1 then beta2: (beta_total, R), the composed boost's velocity and the
    rotation R with B(beta2) B(beta1) = B(beta_total) R (A16c.1)."""
    return polar_decomposition(boost(beta2).compose(boost(beta1)))


def wigner_angle(beta1, beta2):
    """The angle of the Wigner rotation of boosts by beta1 then beta2, in [0, pi] (A16c.1)."""
    return rotation_angle(wigner_rotation(beta1, beta2)[1])


def _magnitude(b):
    return math.sqrt(_dot(b, b))


def wigner_angle_perpendicular(beta1, beta2):
    """The closed form 2 arctan(gamma1 beta1 gamma2 beta2 / ((gamma1 + 1)(gamma2 + 1))) for perpendicular boosts,
    in [0, pi/2) (module docstring). Refused unless beta1 and beta2 are perpendicular (A16c.1)."""
    if abs(_dot(beta1, beta2)) > LORENTZ_TOLERANCE * _magnitude(beta1) * _magnitude(beta2) + 1e-300:
        raise ValueError("A16c.1: the closed form is for perpendicular boosts; these are not perpendicular")
    b1, b2 = _magnitude(beta1), _magnitude(beta2)
    g1 = 1.0 / math.sqrt(1.0 - b1 * b1)
    g2 = 1.0 / math.sqrt(1.0 - b2 * b2)
    return 2.0 * math.atan(g1 * b1 * g2 * b2 / ((g1 + 1.0) * (g2 + 1.0)))
