"""A box that turns with the motion: how a World carries the deviations its first
and second order leave out (A5.25).

Each step adds fresh deviations to the run, its rounding and its remainder, and the
step's Jacobian carries them on. Boxed axis by axis, they would grow by about
e^(2 pi) a turn of an orbit, the wrapping effect. Here they gather for a block of
steps in a parallelepiped C [-w, w] whose columns turn with the motion and are made
orthonormal again each step (Lohner's QR method). At the block's end its columns,
each times its width, are frozen: carried on exactly by every later step, never
boxed again. R, the rest, lies in C [-w, w] plus the frozen columns, each times a
number from -1 to 1.

Derivation: docs/tier_notes/tier5.md, "The World's error, derived".
"""

import math
import operator

from engine.tier0_kinematics_scalar.quantity import UNIT_ROUNDOFF

UP = 1.0 + 2.0**-40  # A5.25: a float sum of at most 4096 nonnegative terms, made a bound
BLOCK = 50  # A5.25: the steps a young parallelepiped gathers before it is frozen
DOUBLING = 16  # after every 16 blocks the block's length doubles, so few columns are kept
_PARALLEL = 2.0**-26  # a column this much shorter after projection lies in the others' span


def _dot(a, b):
    return sum(map(operator.mul, a, b))


def _length(column):
    return math.sqrt(_dot(column, column))


def gamma(n):
    """gamma_n = n u / (1 - n u): the relative rounding of a float sum of n products
    (Higham, Accuracy and Stability of Numerical Algorithms, eq. 3.4)."""
    return n * UNIT_ROUNDOFF / (1.0 - n * UNIT_ROUNDOFF)


def sizes(columns, weights):
    """sum_j |column_j| weight_j, an upper bound in floats (A5.25): the sum of n terms
    rounds by at most gamma_n of itself, and the margin 1 + 2 gamma_(n+2) holds that."""
    if not columns:
        return []
    total = [0.0] * len(columns[0])
    for column, weight in zip(columns, weights):
        if weight:
            total = [t + abs(c) * weight for t, c in zip(total, column)]
    margin = 1.0 + 2.0 * gamma(len(columns) + 2)
    return [t * margin for t in total]


def scales_for(reach, spread=2.0**-60):
    """A power of two for each number, near 1 / its reach, so that numbers of every
    size weigh alike when the columns are made orthonormal. A reach below `spread`
    times the largest counts as that, and with no reach at all every scale is 1."""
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
    """An orthonormal basis made from `columns` in their order, by Gram-Schmidt run
    twice. A column in the span of those before it gives way to the unit vector
    most orthogonal to them."""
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
    """A bound on ||Q^T Q - I||, its largest row sum, for the float basis Q (A5.25):
    the computed departure, and gamma_m for each entry's rounding."""
    m, worst = len(basis), 0.0
    for i, q in enumerate(basis):
        row = sum(abs(_dot(q, p) - (1.0 if i == j else 0.0)) for j, p in enumerate(basis))
        worst = max(worst, row)
    return (worst + m * gamma(m) * 1.01) * UP


def _seen(q, columns, widths, reach, fresh):
    """How far the step's image and its fresh deviations reach along q (A5.25):
        sum_j |q . c_j| w_j + gamma_m |q| . reach + |q| . fresh
    reach: sum_j |c_j| w_j, which bounds the rounding of each q . c_j."""
    size = [abs(c) for c in q]
    turned = sum(abs(_dot(q, column)) * w for column, w in zip(columns, widths))
    return (turned + gamma(len(q)) * _dot(size, reach) + _dot(size, fresh)) * UP


def _identity(m):
    return [[1.0 if i == j else 0.0 for i in range(m)] for j in range(m)]


class Enclosure:
    """R in C [-w, w] plus the frozen columns, each times a number from -1 to 1 (A5.25).
    C's columns are floats and w is nonnegative. The state is a World's m numbers:
    places, axis by axis and body by body, then velocities."""

    def __init__(self, widths):
        self.columns, self.widths = _identity(len(widths)), [float(w) for w in widths]
        self.frozen, self.age, self.blocks = [], 0, 0

    def carried(self):
        """Every column a step must move: the young parallelepiped's, then the frozen."""
        return self.columns + self.frozen

    def hull(self):
        """|C| w + sum_j |f_j|: how far R can reach on each of the m numbers (A5.25)."""
        return sizes(self.carried(), self.widths + [1.0] * len(self.frozen))

    def advance(self, image, fresh, scales):
        """The enclosure after a step (A5.25). `image`: every carried column moved by
        the step, as computed; `fresh`: a bound on each number's fresh deviation, the
        image's rounding in it; `scales`: each number's weight, a power of two.
            w' = |Q^-1 D J C| w + |Q^-1 D| fresh,   C' = D^-1 Q,   D = diag(scales)"""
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
        """The young parallelepiped's columns, each times its width, join the frozen
        ones (A5.25). Each product rounds by at most u of itself; a new young box in
        the axes, u times their sizes with a margin, holds that."""
        made = [[c * w for c in column] for column, w in zip(self.columns, self.widths) if w]
        rounding = [s * 2.0 * UNIT_ROUNDOFF for s in sizes(made, [1.0] * len(made))]
        self.frozen += made
        self.columns, self.widths = _identity(len(self.widths)), rounding or [0.0] * len(
            self.widths
        )
        self.age, self.blocks = 0, self.blocks + 1
