"""Paraxial optics: lenses, mirrors and instruments in the small-angle limit of Snell's law.

Near the axis sin(theta) = theta within theta^3 / 6, and every surface acts on a ray's height
h and slope u linearly (A11.72). A system is a 2 x 2 matrix (h, u) -> (A h + B u, C h + D u):
a gap of length d is [[1, d], [0, 1]], a thin lens of focal length f is [[1, 0], [-1/f, 1]].
The thin-lens and lensmaker's equations, the telescope's and the microscope's magnifications
and a lens's chromatic spread all follow. Exact traces through the surfaces (rays.trace) show
where the limit ends: the spherical aberration of a marginal ray.

Derivation: docs/notes/tier_notes/tier11d.md, "Lenses, mirrors and instruments".
"""

TIER = (11, "d")  # the tier that introduced this module

from mathematics.core.quantity import DIMENSIONLESS, METRE, IndeterminateError, Quantity, require

PER_METRE = DIMENSIONLESS / METRE
NEAR_POINT = Quantity(0.25, METRE)  # the conventional least distance of distinct vision


def _length(q, role):
    return require(q, METRE, role)


def _reciprocal(q, role):
    if q.lower <= 0.0 <= q.upper:  # A11.72: a focal length or distance that may be infinite
        raise IndeterminateError(f"{role} {q} may be zero: its reciprocal is undecided")
    return 1.0 / q


def thin_lens_image(focal_length, object_distance):
    """The image distance s' of a thin lens, real images positive behind it (A11.72):

        1/s + 1/s' = 1/f

    An object at the focal point, within the ranges, is refused: its image is at infinity."""
    f, s = _length(focal_length, "a focal length"), _length(object_distance, "a distance")
    return 1.0 / (1.0 / f - _reciprocal(s, "an object distance"))  # A11.72


def magnification(object_distance, image_distance):
    """The lateral magnification m = -s'/s; negative for an inverted image."""
    return -_length(image_distance, "an image distance") / object_distance


def lensmaker(n, first_radius, second_radius, thickness=None, medium=1.0):
    """A lens's focal length from its surfaces (A11.72):

        1/f = (n/n_m - 1) (1/R1 - 1/R2 + (n/n_m - 1) d / ((n/n_m) R1 R2))

    R > 0 for a surface whose centre lies behind it; a flat surface has R = None. d: the
    thickness, zero for a thin lens; n_m: the medium around it."""
    ratio = require(n if isinstance(n, Quantity) else Quantity(n), DIMENSIONLESS, "n") / medium
    one = _inverse_radius(first_radius)
    two = _inverse_radius(second_radius)
    power = one - two
    if thickness is not None:
        power = power + (ratio - 1.0) * _length(thickness, "a thickness") * one * two / ratio
    return 1.0 / ((ratio - 1.0) * power)


def _inverse_radius(radius):
    if radius is None:
        return Quantity(0.0, PER_METRE)
    return 1.0 / _length(radius, "a radius of curvature")


def mirror_focal_length(radius):
    """f = R/2: a spherical mirror's focal length, in the paraxial limit (A11.72)."""
    return _length(radius, "a mirror's radius") * 0.5


class System:
    """A paraxial system's matrix, (h, u) -> (A h + B u, C h + D u) (A11.72)."""

    __slots__ = ("a", "b", "c", "d")

    def __init__(self, a, b, c, d):
        self.a, self.b, self.c, self.d = a, b, c, d

    def then(self, other):
        """This system followed by `other`: the product other x self."""
        return System(
            other.a * self.a + other.b * self.c,
            other.a * self.b + other.b * self.d,
            other.c * self.a + other.d * self.c,
            other.c * self.b + other.d * self.d,
        )

    def act(self, height, slope):
        """The ray's (height, slope) after the system."""
        return self.a * height + self.b * slope, self.c * height + self.d * slope

    def focal_length(self):
        """f = -1/C, refused for an afocal system, C = 0 within its range (A11.72)."""
        return -_reciprocal(self.c, "the system's power")

    def __repr__(self):
        return f"System([[{self.a}, {self.b}], [{self.c}, {self.d}]])"


def gap(length):
    """A stretch of uniform medium of `length`: [[1, d], [0, 1]]."""
    return System(Quantity(1.0), _length(length, "a gap"), Quantity(0.0, PER_METRE), Quantity(1.0))


def lens(focal_length):
    """A thin lens: [[1, 0], [-1/f, 1]]."""
    power = _reciprocal(_length(focal_length, "a focal length"), "a focal length")
    return System(Quantity(1.0), Quantity(0.0, METRE), -power, Quantity(1.0))


def chain(*parts):
    """The systems in the order light meets them, as one."""
    total = parts[0]
    for part in parts[1:]:
        total = total.then(part)
    return total


def telescope(objective, eyepiece):
    """Kepler's telescope, two lenses f_o + f_e apart; afocal, its angular magnification
    D = -f_o / f_e (A11.72). A negative eyepiece makes Galileo's, upright."""
    f_o, f_e = _length(objective, "a focal length"), _length(eyepiece, "a focal length")
    return chain(lens(f_o), gap(f_o + f_e), lens(f_e))


def microscope_magnification(objective, eyepiece, tube):
    """A compound microscope's magnification, the image seen at the near point (A11.72):

        M = -(L / f_o) (N / f_e),  N = 0.25 m

    L: the tube length, from the objective's back focus to the eyepiece's front focus."""
    f_o, f_e = _length(objective, "a focal length"), _length(eyepiece, "a focal length")
    return -(_length(tube, "a tube length") / f_o) * (NEAR_POINT / f_e)


def chromatic_spread(focal_length, abbe_number):
    """A thin lens's focal shift between the F and C lines, to first order in n_F - n_C (A11.72):

    f_C - f_F = f_d / nu_d,  nu_d = (n_d - 1) / (n_F - n_C)"""
    return _length(focal_length, "a focal length") / abbe_number
