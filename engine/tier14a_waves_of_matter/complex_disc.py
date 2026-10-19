"""Complex discs: a complex amplitude that holds its exact value in a disc, and the sums, differences,
products, conjugates and squared moduli of discs, each with its enclosure proved (M1, audit 14a D1).

A disc z = (c, r) with centre c = re + i im and radius r is the set {x : |x - c| <= r}. The centre
is a pair of binary64 numbers, the radius a binary64 number rounded up, and the dimension a
Dimension, as a Quantity has it. A disc holds a value x when x lies in the set.

The arithmetic is circular arithmetic (Gargantini and Henrici 1972): for discs z and w, the set
of exact products x y with x in z and y in w lies in the disc of the formula's centre and radius.
Every end of every range below is rounded outward by Tier 0's Quantity (A0.8, proved in
engine/tier0_kinematics_scalar/quantity.py), so the code here states only the enclosures, and
each function's docstring gives its proof.

Notation: c1, c2 the centres, r1, r2 the radii, |c| the modulus of a centre, z = (c1, r1),
w = (c2, r2). Every operation returns a disc whose set contains the exact result for every exact
x in z and y in w.

Derivation: docs/tier_notes/tier14a.md, "Complex discs".
"""

from engine.tier0_kinematics_scalar.enforcement import HELD, decide, enforce
from engine.tier0_kinematics_scalar.quantity import (
    DIMENSIONLESS,
    Dimension,
    DimensionError,
    Quantity,
    sqrt,
)
from engine.tier1_vectors.angles import cos as _cos
from engine.tier1_vectors.angles import reduced as _reduced
from engine.tier1_vectors.angles import sin as _sin
from engine.tier12_thermodynamics.exponential import exp as _exp


class ComplexDisc:
    """The disc {x : |x - (re + i im)| <= radius} of a complex amplitude, in the given dimension.

    A disc cannot be changed once made, and it is never compared with ==: its enclosures are
    read with the functions of this module. A plain int or float is an exact disc of radius 0 and
    dimensionless; a plain int that binary64 cannot hold is refused (A0.2, A0.10).
    """

    __slots__ = ("re", "im", "radius", "dimension")

    def __init__(self, re, im=0.0, radius=0.0, dimension=DIMENSIONLESS):
        re, im, radius = (_binary64(x, role) for x, role in ((re, "re"), (im, "im"), (radius, "radius")))
        if not isinstance(dimension, Dimension):
            raise TypeError(f"a disc's dimension is a Dimension, not {dimension!r}")
        if radius < 0.0:
            raise ValueError(f"a disc's radius cannot be negative: {radius!r}")
        object.__setattr__(self, "re", re)
        object.__setattr__(self, "im", im)
        object.__setattr__(self, "radius", radius)
        object.__setattr__(self, "dimension", dimension)

    def __setattr__(self, name, value):
        raise AttributeError("a complex disc cannot be changed once made")

    def __copy__(self):
        return self  # it never changes, so a copy is itself

    def __deepcopy__(self, memo):
        return self

    def __reduce__(self):
        return ComplexDisc, (self.re, self.im, self.radius, self.dimension)

    @property
    def centre(self):
        """The centre as a Python complex number (exact: its parts are binary64 numbers)."""
        return complex(self.re, self.im)

    def __add__(self, other):
        other = _coerce(other)
        return NotImplemented if other is None else add(self, other)

    __radd__ = __add__

    def __sub__(self, other):
        other = _coerce(other)
        return NotImplemented if other is None else subtract(self, other)

    def __rsub__(self, other):
        other = _coerce(other)
        return NotImplemented if other is None else subtract(other, self)

    def __neg__(self):
        return negate(self)

    def __mul__(self, other):
        other = _coerce(other)
        return NotImplemented if other is None else multiply(self, other)

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = _coerce(other)
        return NotImplemented if other is None else divide(self, other)

    def __rtruediv__(self, other):
        other = _coerce(other)
        return NotImplemented if other is None else divide(other, self)

    def __eq__(self, other):
        raise TypeError("complex discs are never compared with ==: read their enclosures instead")

    __ne__ = __eq__
    __hash__ = None

    def __bool__(self):
        raise TypeError("a complex disc has no truth value; read its enclosure instead")

    def __repr__(self):
        more = f", dimension={self.dimension}" if self.dimension != DIMENSIONLESS else ""
        return f"ComplexDisc({self.re!r}, {self.im!r}, radius={self.radius!r}{more})"


def _binary64(x, role):
    """x as a binary64 number, refused where it is infinite, undefined or not exact (A0.2, A0.10)."""
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"a disc's {role} is a real number, not {x!r}")
    value = float(x)  # an int that binary64 cannot hold is refused below, without rounding
    if isinstance(x, int) and int(value) != x:
        raise ValueError(f"{x} is not a binary64 number, so a disc cannot hold it exactly (A0.10)")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError("space and time hold no infinite or undefined values (assumption A0.2)")
    return value


def _coerce(value):
    """A disc for a plain number (exact, dimensionless), or None where value is neither."""
    if isinstance(value, ComplexDisc):
        return value
    if isinstance(value, complex):
        return ComplexDisc(value.real, value.imag)
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return ComplexDisc(value)
    return None


def _parts(z):
    """The centre's parts as exact Quantities of the disc's dimension (radius 0, so exact, A0.8)."""
    return Quantity(z.re, z.dimension), Quantity(z.im, z.dimension)


def nonnegative_root(q):
    """sqrt of a range of a sum of squares, its lower end raised to zero (A0.8, A0.11).

    Proof. A sum of squares of real numbers is at least zero. Where Quantity's rounding of a
    product or a sum of nearly zero terms puts the lower end below zero (an underflowed square has
    a subnormal radius, or a residual's radius exceeds its nominal value), the exact sum still lies in
    [max(0, lower), upper]. The nominal value is raised to that lower end if it lies below it, and the
    upper end is kept at least that high, so the range is ordered and holds the exact sum. sqrt is
    increasing on [0, inf), so its range holds the root of every exact value."""
    lower = max(0.0, q.lower)
    value = max(q.value, lower)
    upper = max(q.upper, value)
    return sqrt(Quantity.from_ends(value, lower, upper, q.dimension))


def _centre_modulus(z):
    """A range holding |c|, the modulus of the centre: sqrt(re^2 + im^2) by Quantity's arithmetic.

    Proof (A0.8): the squares and their sum are ranges by Quantity's rounding, the sum is at least
    zero (nonnegative_root raises its lower end to zero where rounding dips below it), and sqrt is
    increasing, so the range holds the exact modulus of the exact centre."""
    re, im = _parts(z)
    return nonnegative_root(re * re + im * im)


def _modulus_range(z):
    """A range holding |x| for every x in the disc z.

    Proof: by the triangle inequality, |c| - r <= |x| <= |c| + r for |x - c| <= r. The lower end
    is raised to zero where it is negative, since a modulus is not negative, and the nominal |c|
    is at least zero, so it lies in the range."""
    band = _centre_modulus(z).widened_by(Quantity(z.radius, z.dimension))
    return Quantity.from_ends(band.value, max(0.0, band.lower), band.upper, z.dimension)


def _disc(re, im, radius, dimension):
    """The disc with the nominal centre of two Quantities and a radius rounded up (A0.8)."""
    return ComplexDisc(re.value, im.value, radius, dimension)


def add(z, w):
    """The sum of two discs: a disc holding x + y for every x in z and y in w.

    Proof: the centre is s = fl(c1 + c2), its parts rounded by Quantity's sum, whose half-widths
    er and ei (the Quantity radii of the real and imaginary parts) bound the error of s against
    the exact c1 + c2: |c1 + c2 - s| <= er + ei. For x in z and y in w, |x - c1| <= r1 and
    |y - c2| <= r2, so |x + y - s| <= r1 + r2 + er + ei, which is the radius computed here,
    rounded up by Quantity. The dimensions of z and w must agree, or Quantity refuses (A0.4).
    """
    d = z.dimension
    re = Quantity(z.re, d) + Quantity(w.re, w.dimension)
    im = Quantity(z.im, d) + Quantity(w.im, w.dimension)
    reach = (
        Quantity(z.radius, d)
        + Quantity(w.radius, d)
        + Quantity(re.radius, d)
        + Quantity(im.radius, d)
    )
    return _disc(re, im, reach.upper, d)


def negate(z):
    """The disc of -x for x in z: the centre negated, the radius kept (exact, A0.8).

    Proof: |-x - (-c)| = |x - c| <= r, and the negation of a binary64 number is exact."""
    return ComplexDisc(-z.re, -z.im, z.radius, z.dimension)


def subtract(z, w):
    """The difference of two discs: a disc holding x - y for every x in z and y in w.

    Proof: as for add, with the centre s = fl(c1 - c2) and the radius r1 + r2 + er + ei, the
    error bound of the rounded difference (Quantity's subtraction, A0.8)."""
    d = z.dimension
    re = Quantity(z.re, d) - Quantity(w.re, w.dimension)
    im = Quantity(z.im, d) - Quantity(w.im, w.dimension)
    reach = (
        Quantity(z.radius, d)
        + Quantity(w.radius, d)
        + Quantity(re.radius, d)
        + Quantity(im.radius, d)
    )
    return _disc(re, im, reach.upper, d)


def multiply(z, w):
    """The product of two discs: a disc holding x y for every x in z and y in w (Gargantini and
    Henrici 1972): centre fl(c1 c2), radius |c1| r2 + |c2| r1 + r1 r2 plus the centre's rounding.

    Proof. Write x = c1 + d1 and y = c2 + d2 with |d1| <= r1 and |d2| <= r2. Then
        x y - c1 c2 = c1 d2 + c2 d1 + d1 d2,
    so |x y - c1 c2| <= |c1| r2 + |c2| r1 + r1 r2 by the triangle inequality and |d1| |d2| <= r1 r2.
    The exact product c1 c2 has real part a c - b d and imaginary part a d + b c, for c1 = a + ib
    and c2 = c + id; the Quantity products and sums of those parts give ranges that hold the exact
    parts, so the exact c1 c2 lies within re.radius of the nominal real part and within im.radius of
    the nominal imaginary part. Its distance from the nominal centre is at most re.radius + im.radius.
    The triangle inequality then gives |x y - s| <= |c1| r2 + |c2| r1 + r1 r2 + re.radius + im.radius,
    where |c1| and |c2| are taken at their range's upper ends (monotone), and Quantity rounds the
    sum outward. The dimension of the product is the product of the dimensions.
    """
    dz, dw = z.dimension, w.dimension
    d = dz * dw
    a, b = _parts(z)
    c, e = _parts(w)
    re = a * c - b * e
    im = a * e + b * c
    rz, rw = Quantity(z.radius, dz), Quantity(w.radius, dw)
    reach = (
        _centre_modulus(z) * rw
        + _centre_modulus(w) * rz
        + rz * rw
        + Quantity(re.radius, d)
        + Quantity(im.radius, d)
    )
    return _disc(re, im, reach.upper, d)


def conjugate(z):
    """The disc of conj(x) for x in z: the centre conjugated, the radius kept (exact).

    Proof: |conj(x) - conj(c)| = |x - c| <= r, and the negation of the imaginary part is exact."""
    return ComplexDisc(z.re, -z.im, z.radius, z.dimension)


def squared_modulus(z):
    """A range holding |x|^2 for every x in the disc z, as a Quantity of the disc's dimension squared.

    Proof: the modulus of every x in z lies in the range of _modulus_range (triangle inequality),
    whose lower end is at least zero; squaring is increasing on [0, inf), so the square of that
    range holds |x|^2 for each x, and Quantity's product rounds its ends outward (A0.8)."""
    band = _modulus_range(z)
    return band * band


def norm_squared(psi, spacing, spacing_dimension=DIMENSIONLESS):
    """The norm dx sum_j |psi_j|^2 of a state of discs, as a Quantity range (A14a.1, in discs).

    psi: the discs of the points, all of one dimension; spacing: dx, a float of spacing_dimension.

    Proof: each |psi_j|^2 is a range holding the exact |x_j|^2 for every x_j in psi_j (squared_modulus);
    the sum of ranges holds the sum of the exact values (Quantity's addition, A0.8), and the
    product with dx holds the exact dx sum (Quantity's product). For exact discs, the range holds
    the value of the binary64 numbers exactly, up to the outward rounding of its ends.
    """
    if not psi:
        raise ValueError("a norm is taken over at least one point")
    total = None
    for z in psi:
        term = squared_modulus(z)
        total = term if total is None else total + term
    return total * Quantity(spacing, spacing_dimension)


def norm_range(psi, spacing):
    """The norm dx sum_j |psi_j|^2 of a state of binary64 amplitudes, as a range (A14a.1).

    The amplitudes are the stored Python complex numbers of a run; each is an exact disc, so the
    range holds the exact sum of the stored numbers' squares, times dx, and nothing of the solve
    that made them: the solve's own error is the declared estimate of errors.norm_budget."""
    return norm_squared([ComplexDisc(z.real, z.imag) for z in psi], spacing)


def modulus(z):
    """A range holding |x| for every x in the disc z (triangle inequality, A0.8).

    Proof: see _modulus_range; the dimension is that of the disc."""
    return _modulus_range(z)


def reciprocal(w):
    """A disc holding 1/y for every y in the disc w, when w excludes 0 (Gargantini and Henrici 1972).

    For w = (c, r) with R = |c|^2 - r^2 > 0, the reciprocal disc has centre conj(c)/R and radius r/R.

    Proof. Let y = c + d with |d| <= r. Then |1/y - conj(c)/R|^2 <= (r/R)^2 is equivalent, after
    multiplying by R^2 |y|^2 > 0, to |R - conj(c) y|^2 <= r^2 |y|^2. Since
    R - conj(c) y = -(r^2 + conj(c) d), the left side is r^4 + 2 r^2 Re(conj(c) d) + |c|^2 |d|^2, and
    the right side is r^2 |c|^2 + 2 r^2 Re(conj(c) d) + r^2 |d|^2. Their difference is
    r^2 |c|^2 - r^4 + |d|^2 (r^2 - |c|^2) = R (r^2 - |d|^2) >= 0, which holds for |d| <= r.
    The exact centre and radius are the quotients of the ranges below, so each lies in its range
    (A0.8); the centre's parts add their half-widths to the radius, as in multiply.

    A divisor disc that holds 0, or touches it, is refused: the check decides whether R > 0 from
    the range of R (A14a.7). A range that straddles 0 is undecided, and refused as undecided (A0.11).
    """
    d = w.dimension
    re, im = _parts(w)
    r = Quantity(w.radius, d)
    denominator = re * re + im * im - r * r  # R, of dimension d squared
    holds = decide(denominator, ">", Quantity(0.0, denominator.dimension))
    enforce(
        "A14a.7",
        holds,
        "a complex quotient's divisor excludes 0: its disc must lie off the origin",
        ZeroDivisionError,
        lift=HELD,
    )
    inverse = DIMENSIONLESS / d
    centre_re = re / denominator
    centre_im = -im / denominator
    radius = r / denominator + Quantity(centre_re.radius, inverse) + Quantity(centre_im.radius, inverse)
    return ComplexDisc(centre_re.value, centre_im.value, radius.upper, inverse)


def divide(z, w):
    """The quotient of two discs: a disc holding x / y for every x in z and y in w, w excluding 0.

    Proof: x / y = x * (1 / y), and 1 / y lies in reciprocal(w) (its proof), so the product of
    the discs z and reciprocal(w) holds x / y by multiply's proof (A14a.7 for w)."""
    return multiply(z, reciprocal(w))


def exponential(z):
    """e^x for every x in the dimensionless disc z (A12.61 for the real part, A1.8 for the phase).

    With z = (c, r): the centre is exp(c) = e^(re) (cos im + i sin im), its parts Quantity ranges
    from Tier 12's exp and Tier 1's sin and cos; the radius is |exp(c)| (e^r - 1), since for
    |d| <= r, |exp(c + d) - exp(c)| = |exp(c)| |exp(d) - 1| and |exp(d) - 1| <= e^|d| - 1 <= e^r - 1
    (the series of e^|d| - 1 has positive terms), with |exp(c)| = e^(re), plus the rounding of the
    centre's parts. The argument's imaginary part is reduced by whole turns first (A1.9)."""
    if z.dimension != DIMENSIONLESS:
        raise DimensionError(f"e^x takes a dimensionless x; this x has dimension {z.dimension}")
    growth = _exp(Quantity(z.radius)) - 1.0  # e^r - 1, as a range
    real_part = _exp(Quantity(z.re))  # e^re, as a range: also |exp(c)|
    angle = _reduced(Quantity(z.im))
    centre_re = real_part * _cos(angle)
    centre_im = real_part * _sin(angle)
    reach = real_part * growth + Quantity(centre_re.radius) + Quantity(centre_im.radius)
    return ComplexDisc(centre_re.value, centre_im.value, reach.upper, DIMENSIONLESS)


def expi(theta):
    """e^(i theta) as a disc, for a dimensionless angle theta with its range (A1.8).

    Proof: |e^(i x) - e^(i y)| = |e^(i (x - y)) - 1| <= |x - y| (the chord of the unit circle is
    shorter than its arc), so for x in theta's range the point e^(i x) lies within theta's radius
    of e^(i theta.value); the centre's parts add their half-widths, as in exponential."""
    if theta.dimension != DIMENSIONLESS:
        raise DimensionError(f"e^(i theta) takes a dimensionless angle, not {theta.dimension}")
    angle = _reduced(Quantity(theta.value))
    centre_re = _cos(angle)
    centre_im = _sin(angle)
    reach = Quantity(theta.radius) + Quantity(centre_re.radius) + Quantity(centre_im.radius)
    return ComplexDisc(centre_re.value, centre_im.value, reach.upper, DIMENSIONLESS)
