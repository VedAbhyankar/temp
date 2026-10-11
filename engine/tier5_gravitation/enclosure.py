"""A box that turns with the motion, carrying the deviations a World's first and second
order leave out (A5.25).

The deviations gather in a parallelepiped C [-w, w] whose columns turn with the motion
(Lohner's QR method). After a block of steps its columns are frozen, and every later
step carries them exactly.

Derivation: docs/tier_notes/tier5.md, "The World's error, derived".

Every bound is a float sum made safe by a margin (gamma, UP), so that the box still holds
what the rounding of its own arithmetic could have moved.
"""

import math

from engine.tier0_kinematics_scalar.portable import compensated_sum
from engine.tier0_kinematics_scalar.quantity import UNIT_ROUNDOFF

UP = 1.0 + 2.0**-40  # A5.25: a float sum of at most 4096 nonnegative terms, made a bound
BLOCK = 8  # A5.25: the steps a young parallelepiped gathers before it is frozen
DOUBLING = 64  # after every 64 blocks the block's length doubles, so few columns are kept
_PARALLEL = 2.0**-26  # a column this much shorter after projection lies in the others' span


# Lists of floats: the numbers mix dimensions (A1.4), and A5.25's margins count the rounding.
def _dot(a, b):
    """The dot product of two lists of floats."""
    return compensated_sum(x * y for x, y in zip(a, b))


def _length(column):
    """The Euclidean length of a list of floats."""
    return math.sqrt(_dot(column, column))


def gamma(n):
    """The relative rounding of a float sum of n products (Higham, eq. 3.4).

    gamma_n = n u / (1 - n u)
    """
    return n * UNIT_ROUNDOFF / (1.0 - n * UNIT_ROUNDOFF)


def sizes(columns, weights):
    """An upper bound in floats on each number of sum_j |column_j| weight_j (A5.25).

    The margin 1 + 2 gamma_(n+2) holds the sum's rounding.
    """
    if not columns:
        return []
    total = [0.0] * len(columns[0])
    for column, weight in zip(columns, weights):
        if weight:
            total = [t + abs(c) * weight for t, c in zip(total, column)]
    margin = 1.0 + 2.0 * gamma(len(columns) + 2)
    return [t * margin for t in total]


def scales_for(reach, spread=2.0**-60):
    """A power of two near 1 / reach for each number, so all sizes weigh alike.

    spread: a reach below this times the largest counts as that.
    With no reach at all, every scale is 1.
    """
    largest = max(reach, default=0.0)
    if not largest > 0.0 or not math.isfinite(largest):
        return [1.0] * len(reach)
    return [2.0 ** -round(math.log2(max(r, spread * largest))) for r in reach]


def _weighed(column, scales):
    """The column with each number times its scale, a power of two, so exactly."""
    return [s * c for s, c in zip(scales, column)]


def _orthogonal(column, basis):
    """`column` less its projection on each vector of `basis`, twice over."""
    made = list(column)
    for _ in range(2):
        for q in basis:
            share = _dot(q, made)
            made = [c - share * b for c, b in zip(made, q)]
    return made


def _orthonormal(columns):
    """An orthonormal basis from `columns` in their order, by Gram-Schmidt run twice.

    A column in the span of those before it gives way to the axis most orthogonal to them.
    """
    basis = []
    for column in columns:
        made = _orthogonal(column, basis)
        if _length(made) <= _PARALLEL * _length(column):
            m = len(column)
            units = ([1.0 if i == k else 0.0 for i in range(m)] for k in range(m))
            made = max((_orthogonal(unit, basis) for unit in units), key=_length)
        size = _length(made)
        basis.append([c / size for c in made])
    return basis


def _strayed(basis):
    """A bound on ||Q^T Q - I||, the largest row sum, for the float basis Q (A5.25)."""
    m, worst = len(basis), 0.0
    for i, q in enumerate(basis):
        row = compensated_sum(
            abs(_dot(q, p) - (1.0 if i == j else 0.0)) for j, p in enumerate(basis)
        )
        worst = max(worst, row)
    return (worst + m * gamma(m) * 1.01) * UP


def _seen(q, columns, widths, reach, fresh):
    """How far the step's image and its fresh deviations reach along q (A5.25).

        sum_j |q . c_j| w_j + gamma_m |q| . reach + |q| . fresh

    reach: sum_j |c_j| w_j, which bounds the rounding of each q . c_j.
    """
    size = [abs(c) for c in q]
    turned = compensated_sum(abs(_dot(q, column)) * w for column, w in zip(columns, widths))
    return (turned + gamma(len(q)) * _dot(size, reach) + _dot(size, fresh)) * UP


def _identity(m):
    """The m x m identity matrix, as m columns."""
    return [[1.0 if i == j else 0.0 for i in range(m)] for j in range(m)]


class Enclosure:
    """The set C [-w, w] plus the frozen columns, each times a number in [-1, 1] (A5.25).

    The state is a World's m numbers: places, axis by axis and body by body, then velocities.
    """

    def __init__(self, widths):
        """widths: the half-width of the deviation on each of the m numbers at the start.

        The young columns begin as the axes, so C is the identity and the box is axis-aligned.
        """
        self.columns, self.widths = _identity(len(widths)), [float(w) for w in widths]
        self.frozen, self.age, self.blocks = [], 0, 0

    def carried(self):
        """Every column a step must move: the young parallelepiped's, then the frozen."""
        return self.columns + self.frozen

    def hull(self):
        """|C| w + sum_j |f_j|: how far R can reach on each of the m numbers (A5.25)."""
        return sizes(self.carried(), self.widths + [1.0] * len(self.frozen))

    def advance(self, image, fresh, scales):
        """Move the enclosure on by a step (A5.25).

            w' = |Q^-1 D J C| w + |Q^-1 D| fresh,   C' = D^-1 Q,   D = diag(scales)

        image: every carried column moved by the step.
        fresh: a bound on each number's fresh deviation, the image's rounding in it.
        scales: each number's weight, a power of two.
        """
        m = len(self.columns)
        self.frozen = image[m:]
        weighed = [_weighed(column, scales) for column in image[:m]]
        order = sorted(range(m), key=lambda j: -self.widths[j] * _length(weighed[j]))
        scaled, widths = [weighed[j] for j in order], [self.widths[j] for j in order]
        basis = _orthonormal(scaled)
        strayed = _strayed(basis)
        if strayed >= 0.5:  # A5.25: Q's inverse is bounded only while Q is near orthonormal
            raise ArithmeticError(f"the enclosure's basis strayed from orthonormal by {strayed}")
        reach, fresh = sizes(scaled, widths), _weighed(fresh, scales)
        seen = [_seen(q, scaled, widths, reach, fresh) for q in basis]
        beside = strayed / (1.0 - strayed) * max(seen, default=0.0)  # Q^-1 = (I + E)^-1 Q^T
        self.widths = [(s + beside) * UP for s in seen]
        self.columns = [_weighed(q, [1.0 / s for s in scales]) for q in basis]
        self.age += 1
        if self.age >= BLOCK * 2 ** (self.blocks // DOUBLING):
            self._freeze()

    def _freeze(self):
        """Freeze the young columns, each times its width, and start a new box (A5.25).

        The new box, in the axes, holds the products' rounding.
        """
        made = [[c * w for c in column] for column, w in zip(self.columns, self.widths) if w]
        rounding = [s * 2.0 * UNIT_ROUNDOFF for s in sizes(made, [1.0] * len(made))]
        self.frozen += made
        self.columns, self.widths = _identity(len(self.widths)), rounding or [0.0] * len(
            self.widths
        )
        self.age, self.blocks = 0, self.blocks + 1
