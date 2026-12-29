"""Groups of Tier 16c, sized to this slice (docs/project/plans/mathematics_advanced.md, section 2.4): SO(3), the rotations of
space, and the Lorentz group's boosts, as values with named operations. A group element has compose (the product),
inverse, and its generators: the matrices whose exponentials are the one-parameter subgroups.

Entries are Tier 0 quantities, dimensionless, so each carries its proven range: every sum and product widens the
range by the rounding of its operation (quantity.py), and a boost's velocity given as a range gives matrix entries
whose ranges contain every velocity in it. The checks (the metric, orthogonality, det = +1) hold when the range of
each deviation lies within LORENTZ_TOLERANCE of zero.

Conventions: c = 1 inside this module; beta is a 3-tuple of dimensionless quantities, |beta| < 1 (A13.4). Lorentz
matrices act on (ct, x, y, z) with the metric eta = diag(1, -1, -1, -1), and boost(beta) has 13b's passive sign:
the frame that moves at v sees c t' = gamma (c t - beta . x) (physics/relativity/special/lorentz.py).
"""

TIER = (16, "c")  # the tier that introduced this module

import math

from mathematics.core.quantity import DIMENSIONLESS, Quantity, sqrt
from mathematics.linalg.linear import transpose as _linear_transpose
from physics.assumptions.tier16c import LORENTZ_TOLERANCE

ETA_DIAGONAL = (1.0, -1.0, -1.0, -1.0)


def q(x):
    """A dimensionless quantity: a number given as a binary64 value is exact (radius 0), a quantity is returned as is."""
    return x if isinstance(x, Quantity) else Quantity(float(x), DIMENSIONLESS)


def total(items):
    """The sum of quantities, from zero: each addition widens the range by its rounding."""
    acc = Quantity(0.0, DIMENSIONLESS)
    for item in items:
        acc = acc + item
    return acc


def within(x, tolerance=LORENTZ_TOLERANCE):
    """Whether the deviation x is the identity's: its range contains zero, the exact value of a true Lorentz or
    orthogonal matrix's deviation, so a true matrix always passes. A range that excludes zero is refused; so is a range
    wider than `tolerance` (a sharper statement than the enclosure gives at high speed, where products of gamma^2 widen
    the proven range; see docs/notes/tier_notes/tier16c.md)."""
    if x.lower <= 0.0 <= x.upper:
        return True
    return max(abs(x.lower), abs(x.upper)) <= tolerance


def matmul(a, b):
    """The product of two matrices of quantities, rows of a against columns of b."""
    return tuple(
        tuple(total(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0])))
        for i in range(len(a))
    )


def transpose(a):
    """The transpose A^T of a matrix of quantities, returned as an immutable tuple of tuples."""
    return tuple(tuple(row) for row in _linear_transpose(a))


def _scale(matrix):
    """The size the checks scale with: the square of the largest entry's magnitude (at least 1). A product of boosts with
    gamma near 7 carries entries near gamma^2 and their rounding ranges grow with them; the tolerance grows with the square."""
    largest = max(max(abs(x.lower), abs(x.upper)) for row in matrix for x in row)
    return max(1.0, largest) ** 2


def _det3(m):
    return (
        m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
        - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
        + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    )


class SO3:
    """A rotation of space, a 3 x 3 matrix R with R^T R = 1 and det R = +1 (A16c.1 checks both, to LORENTZ_TOLERANCE).

    compose(other) is the rotation that applies `other` first, then self; inverse() is R^T; act(v) is R v for a
    3-tuple v. generator(i) is J_i, with exp(theta J_i) the rotation about axis i by theta."""

    __slots__ = ("matrix",)

    def __init__(self, matrix):
        matrix = tuple(tuple(q(x) for x in row) for row in matrix)
        if len(matrix) != 3 or any(len(row) != 3 for row in matrix):
            raise ValueError("a rotation of space is a 3 x 3 matrix")
        gram = matmul(transpose(matrix), matrix)
        for i in range(3):
            for j in range(3):
                target = 1.0 if i == j else 0.0
                if not within(gram[i][j] - target, LORENTZ_TOLERANCE * _scale(matrix)):  # A16c.1: orthogonal
                    raise ValueError(f"A16c.1: R^T R is not 1 to {LORENTZ_TOLERANCE} at ({i}, {j})")
        det = _det3(matrix)
        if not within(det - 1.0):  # A16c.1: proper, det = +1 (no reflection)
            raise ValueError("A16c.1: det R is not +1; a reflection is not a rotation")
        self.matrix = matrix

    @classmethod
    def about(cls, axis, angle):
        """The rotation about axis 0, 1 or 2 (x, y, z) by `angle` radians (a binary64 angle), right-handed. Its sine
        and cosine are binary64 values with the rounding of libm, labelled, with no proof."""
        j = generator(axis)
        s, c = math.sin(angle), math.cos(angle)
        jj = tuple(tuple(sum(j[a][k] * j[k][b] for k in range(3)) for b in range(3)) for a in range(3))
        rows = []
        for a in range(3):
            row = []
            for b in range(3):
                value = (1.0 if a == b else 0.0) + s * j[a][b] + (1.0 - c) * jj[a][b]
                row.append(Quantity(value, DIMENSIONLESS, radius=4 * math.ulp(1.0)))
            rows.append(tuple(row))
        return cls(tuple(rows))

    def compose(self, other):
        return SO3(matmul(self.matrix, other.matrix))

    def inverse(self):
        return SO3(transpose(self.matrix))

    def act(self, v):
        return tuple(total(self.matrix[i][k] * v[k] for k in range(3)) for i in range(3))


class Lorentz:
    """A Lorentz transformation, a 4 x 4 matrix L with L^T eta L = eta (A16c.1 checks it, to LORENTZ_TOLERANCE).

    compose(other) applies `other` first; inverse() is eta L^T eta; act(four) is L a for a 4-tuple (ct, x, y, z)."""

    __slots__ = ("matrix",)

    def __init__(self, matrix):
        matrix = tuple(tuple(q(x) for x in row) for row in matrix)
        if len(matrix) != 4 or any(len(row) != 4 for row in matrix):
            raise ValueError("a Lorentz transformation is a 4 x 4 matrix")
        gram = matmul(matmul(transpose(matrix), _eta()), matrix)
        for i in range(4):
            for j in range(4):
                target = ETA_DIAGONAL[i] if i == j else 0.0
                if not within(gram[i][j] - target, LORENTZ_TOLERANCE * _scale(matrix)):  # A16c.1: the metric is kept
                    raise ValueError(f"A16c.1: L^T eta L is not eta to {LORENTZ_TOLERANCE} at ({i}, {j})")
        self.matrix = matrix

    def compose(self, other):
        return Lorentz(matmul(self.matrix, other.matrix))

    def inverse(self):
        return Lorentz(matmul(matmul(_eta(), transpose(self.matrix)), _eta()))

    def act(self, four):
        return tuple(total(self.matrix[i][k] * four[k] for k in range(4)) for i in range(4))


def _eta():
    return tuple(tuple(q(ETA_DIAGONAL[i]) if i == j else q(0.0) for j in range(4)) for i in range(4))


def boost(beta):
    """The pure boost by velocity beta/c, beta a 3-tuple of dimensionless quantities with |beta| < 1 (A13.4):

        L^0_0 = gamma,  L^0_i = L^i_0 = -gamma beta_i,  L^i_j = delta_ij + (gamma^2/(gamma + 1)) beta_i beta_j,

    with gamma = 1/sqrt(1 - beta^2) (13b's Lorentz transformation, without dividing by |beta|). A velocity whose range
    reaches |beta| = 1 is refused (A13.4)."""
    beta = tuple(q(b) for b in beta)
    b2 = total(b * b for b in beta)
    if b2.upper >= 1.0:  # A13.4: no frame moves at c or faster
        raise ValueError(f"A13.4: beta^2 reaches {b2.upper}, which is 1 or more: no frame moves at c")
    g = 1.0 / sqrt(1.0 - b2)
    k = g * g / (g + 1.0)
    rows = [[g] + [-(g * beta[i]) for i in range(3)]]
    for i in range(3):
        rows.append([-(g * beta[i])] + [(1.0 if i == j else 0.0) + k * beta[i] * beta[j] for j in range(3)])
    return Lorentz(rows)


def generator(axis):
    """J_i of SO(3), (J_i)_jk = -eps_ijk, so that exp(theta J_i) is the rotation about axis i by theta: a 3 x 3 tuple of
    integers, as binary64 numbers."""
    cyclic = {0: (1, 2), 1: (2, 0), 2: (0, 1)}
    j, k = cyclic[axis]
    m = [[0.0] * 3 for _ in range(3)]
    m[j][k] = -1.0
    m[k][j] = 1.0
    return tuple(tuple(row) for row in m)


def boost_generator(axis):
    """K_i of the Lorentz group: -1 in the (0, i) and (i, 0) entries (13b's passive sign), so exp(psi K_i) is the boost of
    rapidity psi along axis i: cosh psi on the diagonal of its block, -sinh psi off it."""
    m = [[0.0] * 4 for _ in range(4)]
    m[0][axis + 1] = -1.0
    m[axis + 1][0] = -1.0
    return tuple(tuple(row) for row in m)
