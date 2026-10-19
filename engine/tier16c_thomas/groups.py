"""Groups of Tier 16c, sized to this slice (docs/plans/mathematics_advanced.md, section 2.4): SO(3), the rotations of
space, and the Lorentz group's boosts, as values with named operations. A group element has compose (the product),
inverse, and its generators: the matrices whose exponentials are the one-parameter subgroups.

Matrices are tuples of rows of binary64 numbers. Each entry is a binary64 estimate: the rounding of a product of n
factors is bounded by about n u relative, u = 2^-53 (Higham, Accuracy and Stability of Numerical Algorithms, its chapter 3, to read); the ranges are not carried
here, and the checks below test orthogonality and the metric to 1e-9.

Conventions: c = 1 inside this module; a boost takes its velocity as beta = v/c, a 3-tuple with |beta| < 1 (A13.4).
Lorentz matrices act on (ct, x, y, z) with the metric eta = diag(1, -1, -1, -1) (13b's convention).
"""

import math

from engine.tier16c_thomas.assumptions import LORENTZ_TOLERANCE

ETA = ((1.0, 0.0, 0.0, 0.0), (0.0, -1.0, 0.0, 0.0), (0.0, 0.0, -1.0, 0.0), (0.0, 0.0, 0.0, -1.0))


def matmul(a, b):
    """The product of two matrices, rows of a against columns of b."""
    return tuple(
        tuple(sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0])))
        for i in range(len(a))
    )


def transpose(a):
    return tuple(tuple(row[j] for row in a) for j in range(len(a[0])))


def identity(n):
    return tuple(tuple(1.0 if i == j else 0.0 for j in range(n)) for i in range(n))


def _sum_of_squares(v):
    return sum(x * x for x in v)


class SO3:
    """A rotation of space, a 3 x 3 matrix R with R^T R = 1 and det R = +1 (A16c.1 checks both).

    compose(other) is the rotation that applies `other` first, then self; inverse() is R^T; the
    generators J_i (generator(i)) satisfy exp(theta J_i) = rotation(i, theta), the rotation about
    axis i by theta."""

    __slots__ = ("matrix",)

    def __init__(self, matrix):
        matrix = tuple(tuple(float(x) for x in row) for row in matrix)
        if len(matrix) != 3 or any(len(row) != 3 for row in matrix):
            raise ValueError("a rotation of space is a 3 x 3 matrix")
        gram = matmul(transpose(matrix), matrix)
        off = max(abs(gram[i][j] - (1.0 if i == j else 0.0)) for i in range(3) for j in range(3))
        if off > LORENTZ_TOLERANCE:  # A16c.1: orthogonal
            raise ValueError(f"A16c.1: R^T R differs from 1 by {off:.3e}; not a rotation of space")
        det = _det3(matrix)
        if abs(det - 1.0) > LORENTZ_TOLERANCE:  # A16c.1: proper, det = +1 (no reflection)
            raise ValueError(f"A16c.1: det R = {det:.3e}, not +1; a reflection is not a rotation")
        self.matrix = matrix

    @classmethod
    def about(cls, axis, angle):
        """The rotation about axis 0, 1 or 2 (x, y, z) by `angle` radians, right-handed."""
        return cls(_exp_generator(generator(axis), angle))

    def compose(self, other):
        return SO3(matmul(self.matrix, other.matrix))

    def inverse(self):
        return SO3(transpose(self.matrix))

    def act(self, v):
        """R v for a 3-tuple v."""
        return tuple(sum(self.matrix[i][k] * v[k] for k in range(3)) for i in range(3))


class Lorentz:
    """A Lorentz transformation, a 4 x 4 matrix L with L^T eta L = eta (A16c.1 checks it): the boosts and the
    rotations of 13b's relativity, and their products. compose(other) applies `other` first."""

    __slots__ = ("matrix",)

    def __init__(self, matrix):
        matrix = tuple(tuple(float(x) for x in row) for row in matrix)
        if len(matrix) != 4 or any(len(row) != 4 for row in matrix):
            raise ValueError("a Lorentz transformation is a 4 x 4 matrix")
        gram = matmul(matmul(transpose(matrix), ETA), matrix)
        off = max(abs(gram[i][j] - ETA[i][j]) for i in range(4) for j in range(4))
        if off > LORENTZ_TOLERANCE:  # A16c.1: the metric is kept
            raise ValueError(f"A16c.1: L^T eta L differs from eta by {off:.3e}; not a Lorentz transformation")
        self.matrix = matrix

    def compose(self, other):
        return Lorentz(matmul(self.matrix, other.matrix))

    def inverse(self):
        return Lorentz(matmul(matmul(ETA, transpose(self.matrix)), ETA))

    def act(self, four):
        """L a for a 4-tuple (ct, x, y, z)."""
        return tuple(sum(self.matrix[i][k] * four[k] for k in range(4)) for i in range(4))


def boost(beta):
    """The pure boost by velocity beta/c, beta a 3-tuple with |beta| < 1 (A13.4).

    The matrix (13b's Lorentz transformation, c = 1, written without dividing by |beta|; 13b describes the frame
    that moves at v, so the time-space entries carry the minus sign of c t' = gamma (c t - beta . x)):

        L^0_0 = gamma,  L^0_i = L^i_0 = -gamma beta_i,
        L^i_j = delta_ij + (gamma^2/(gamma + 1)) beta_i beta_j,

    with gamma^2/(gamma + 1) = (gamma - 1)/beta^2, so the j-block has no cancellation at small beta."""
    b2 = _sum_of_squares(beta)
    if b2 >= 1.0:  # A13.4: no frame moves at c or faster
        raise ValueError(f"A13.4: |beta|^2 = {b2} reaches 1; no frame moves at the speed of light")
    g = 1.0 / math.sqrt(1.0 - b2)
    k = g * g / (g + 1.0)
    rows = [[g] + [-g * beta[i] for i in range(3)]]
    for i in range(3):
        rows.append([-g * beta[i]] + [(1.0 if i == j else 0.0) + k * beta[i] * beta[j] for j in range(3)])
    return Lorentz(rows)


def rotation(axis, angle):
    """The rotation about axis 0, 1 or 2 by `angle`, embedded in the Lorentz group (the 3 x 3 block)."""
    r = SO3.about(axis, angle).matrix
    return Lorentz(((1.0, 0.0, 0.0, 0.0),) + tuple((0.0,) + tuple(row) for row in r))


def generator(axis):
    """J_i of SO(3), (J_i)_jk = -eps_ijk, so that exp(theta J_i) is the rotation about axis i by theta."""
    cyclic = {0: (1, 2), 1: (2, 0), 2: (0, 1)}
    j, k = cyclic[axis]
    m = [[0.0] * 3 for _ in range(3)]
    m[j][k] = -1.0
    m[k][j] = 1.0
    return tuple(tuple(row) for row in m)


def boost_generator(axis):
    """K_i of the Lorentz group: -1 in the (0, i) and (i, 0) entries (13b's passive sign), so exp(psi K_i) is the
    boost of rapidity psi along axis i: cosh psi on the diagonal of its block, -sinh psi off it."""
    m = [[0.0] * 4 for _ in range(4)]
    m[0][axis + 1] = -1.0
    m[axis + 1][0] = -1.0
    return tuple(tuple(row) for row in m)


def _exp_generator(j, angle):
    """exp(angle J) for a 3 x 3 generator J with J^3 = -J (the rotation's Rodrigues form)."""
    s, c = math.sin(angle), math.cos(angle)
    jj = matmul(j, j)
    return tuple(
        tuple((1.0 if a == b else 0.0) + s * j[a][b] + (1.0 - c) * jj[a][b] for b in range(3)) for a in range(3)
    )


def _det3(m):
    return (
        m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
        - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
        + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    )
