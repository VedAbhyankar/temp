"""The slopes and curvatures of a law's accelerations, by dual numbers (A5.23, A5.24).

Each is one evaluation of the law with a dual seeded along a direction (A5.18). Seeded
on places widened to a box, a slope's range holds the slope at every place of the box.
Two nested seeds give a second derivative. Where the law has no slope in the box (a kink,
a zero distance), the slopes beside the places stand in and the result is marked estimated
(A5.24).

Derivation: docs/notes/tier_notes/tier5.md, "The World's error, derived".
"""

TIER = (5, "")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, METRE, IndeterminateError, Quantity
from mathematics.geometry.vector import Vector
from mathematics.analysis import calculus
from mathematics.analysis.calculus import Dual

_ONE = Quantity(1.0, DIMENSIONLESS)
_NO_SLOPE = (IndeterminateError, ZeroDivisionError)  # A5.24: a place with no slope


class Slopes:
    """The accelerations' slopes as floats, the middles of their ranges (A5.23, A5.24).

        A[r][c] = d a_r / d x_c,   B[s][r] = d a_r / d p_s

    dA, dB: the ranges' radii.
    estimated: the law had no slope somewhere, and the radii are estimates.
    """

    __slots__ = ("A", "dA", "absA", "B", "dB", "estimated")

    def __init__(self, columns, parameters):
        """columns: one (middles, radii, estimated) per coordinate; parameters: one per seed.

        Each holds the slope of every acceleration component along that coordinate or seed.
        """
        self.A = [list(row) for row in zip(*(middles for middles, _, _ in columns))]
        self.dA = [list(row) for row in zip(*(radii for _, radii, _ in columns))]
        self.absA = [[abs(a) for a in row] for row in self.A]
        self.B = [middles for middles, _, _ in parameters]
        self.dB = [radii for _, radii, _ in parameters]
        self.estimated = any(guess for _, _, guess in columns + parameters)


def boxed(places, box):
    """Each body's place widened to the box: component k of body i by box[i d + k]."""
    d = places[0].axes
    return [
        Vector(*(Quantity(c.value, c.dimension, box[i * d + k]) for k, c in enumerate(x)))
        for i, x in enumerate(places)
    ]


def _parts(found, slope_of):
    """(middles, radii) of `slope_of(c)` for each component c of the accelerations."""
    middles, radii = [], []
    for a in found:
        for c in a:
            slope = slope_of(c)
            middles.append(0.0 if slope is None else slope.value)
            radii.append(0.0 if slope is None else slope.radius)
    return middles, radii


def _along(evaluate, wide, narrow, slope_of):
    """(middles, radii, estimated): the slopes `evaluate` gives over the `wide` places.

    Where the box holds a place with no slope (A5.17), the slopes at the `narrow`
    places, or on either side of them, stand in, their radii estimates (A5.24).
    """
    try:
        return (*_parts(evaluate(wide), slope_of), False)
    except _NO_SLOPE:  # A5.24: no slope somewhere in the box
        try:
            middles, radii = _parts(evaluate(narrow), slope_of)
        except _NO_SLOPE:  # A5.24: none at the places themselves
            middles, radii = _either_side(evaluate, narrow, slope_of)
        return middles, [abs(m) + r for m, r in zip(middles, radii)], True


def _either_side(evaluate, places, slope_of):
    """(middles, radii) holding the slopes a hair to either side of a kink at `places` (A5.24).

    Body i's axis k moves by (i + 1)(k + 1) 2^-30 of the largest coordinate.
    """
    scale = max([abs(c.value) for x in places for c in x] + [1.0])
    found = []
    for side in (1.0, -1.0):
        moved = [
            Vector(*(c + Quantity(side * 2.0**-30 * scale * (i + 1) * (k + 1), c.dimension)
                     for k, c in enumerate(x)))
            for i, x in enumerate(places)
        ]  # fmt: skip
        found.append(_parts(evaluate(moved), slope_of))
    (high, r_high), (low, r_low) = found
    middles = [0.5 * (a + b) for a, b in zip(high, low)]
    return middles, [0.5 * abs(a - b) + max(p, q) for a, b, p, q in zip(high, low, r_high, r_low)]


def _first(tag):
    """The slope along the seed `tag` of a component, or None where it has none."""
    return lambda c: c.slope if isinstance(c, Dual) and c.tag == tag else None


def _seeded(places, i, k, tag):
    """The places with component k of body i a dual number of the seed `tag`."""
    moved = list(places)
    moved[i] = Vector(*(Dual.of(c, _ONE, tag) if j == k else c for j, c in enumerate(places[i])))
    return moved


def slopes(law, masses, places, box, seeds=(), given=None):
    """The Slopes of every acceleration over `box` about `places` (A5.23, A5.24).

    One dual seed for each coordinate and for each number in `seeds`, so one evaluation of the
    law gives one column of A or one row of B.
    box: a radius per coordinate, zeros for the places themselves.
    given: numbers standing in for the law's own, each seeded parameter's middle.
    """
    given = dict(given or {})
    wide, columns, parameters = boxed(places, box), [], []
    weights = [given.get(id(m), m) for m in masses]
    for i, x in enumerate(places):
        for k in range(x.axes):
            tag = calculus._new_tag()

            def at(where, i=i, k=k, tag=tag):  # the accelerations, seeded along coordinate (i, k)
                return law.accelerations(weights, _seeded(where, i, k, tag), given)

            columns.append(_along(at, wide, places, _first(tag)))
    for number in seeds:
        tag = calculus._new_tag()
        dual = Dual.of(given.get(id(number), number), _ONE, tag)
        mine = {**given, id(number): dual}
        moved = [dual if m is number else w for m, w in zip(masses, weights)]

        def at(where, mine=mine, moved=moved):  # the accelerations, seeded along this parameter
            return law.accelerations(moved, where, mine)

        parameters.append(_along(at, wide, places, _first(tag)))
    return Slopes(columns, parameters)


def hessian(law, masses, places, box):
    """(H, estimated): an upper bound on the accelerations' second derivatives (A5.24).

        H[k][c][r] >= |d^2 a_r / dx_k dx_c| over `box` and every parameter's range

    One evaluation for each k <= c, the order of the derivatives being free.
    """
    n = len(box)
    units = [[1.0 if i == k else 0.0 for i in range(n)] for k in range(n)]
    H, guesses = [[None] * n for _ in range(n)], []
    for k in range(n):
        for c in range(k, n):
            middles, radii, guess = curvature(
                law, masses, places, box, (units[k], None), (units[c], None)
            )
            H[k][c] = H[c][k] = [abs(m) + r for m, r in zip(middles, radii)]
            guesses.append(guess)
    return H, any(guesses)


def curvature(law, masses, places, box, first, second):
    """(middles, radii, estimated): every acceleration's second derivative along two
    directions, over `box` and every parameter's range (A5.18, A5.24).

    first, second: each (shift, parameter); shift in metres per place component,
    parameter a number moved by its radius, or None.
    """
    inner, outer = calculus._new_tag(), calculus._new_tag()
    given, weights = _moved_parameters(masses, first[1], second[1], inner, outer)

    def at(where):
        return law.accelerations(weights, _moved_places(where, first[0], second[0], inner, outer),
                                 given)  # fmt: skip

    def slope_of(c):
        """The mixed second slope: the outer seed's slope, then the inner seed's of that."""
        if not (isinstance(c, Dual) and c.tag == outer):
            return None
        slope = c.slope
        return slope.slope if isinstance(slope, Dual) and slope.tag == inner else None

    return _along(at, boxed(places, box), places, slope_of)


def _moved_places(places, first, second, inner, outer):
    """Each place component x + e1 a + e2 b, e1 the inner seed and e2 the outer, a and b
    the two shifts; a component neither moves stays as it is."""
    d, moved = places[0].axes, []
    for i, x in enumerate(places):
        parts = []
        for k, c in enumerate(x):
            a, b = first[i * d + k], second[i * d + k]
            if a or b:
                c = Dual.of(Dual.of(c, Quantity(a, METRE), inner), Quantity(b, METRE), outer)
            parts.append(c)
        moved.append(Vector(*parts))
    return moved


def _moved_parameters(masses, first, second, inner, outer):
    """The stand-ins for the parameters the directions move, p + e1 r or p + e2 r or
    both, nested as the places are; and the masses with them."""
    moves = {}
    for number, which in ((first, 0), (second, 1)):
        if number is not None:
            moves.setdefault(id(number), [number, False, False])[1 + which] = True
    given = {}
    for key, (number, one, two) in moves.items():
        step = Quantity(number.radius, number.dimension)
        zero = step * 0.0
        given[key] = Dual.of(Dual.of(number, step if one else zero, inner), step if two else zero,
                             outer)  # fmt: skip
    return given, [given.get(id(m), m) for m in masses]
