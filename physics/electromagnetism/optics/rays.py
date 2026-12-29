"""Rays: the short-wavelength limit of the wave, traced through flat and round surfaces.

A ray runs straight through a uniform medium, refracts by Snell's law at a boundary, reflects
wholly past the critical angle, and splits by Fresnel's weights (A11.59). The same code traces
in a plane (segments and circles) and in space (discs and spheres): the axis count is the
vectors' own. Each point and direction carries a proven range. A ray's optical length is the
sum of n times each straight piece; Fermat's principle says the ray is the path where that
length is stationary, which fermat_crossing finds directly.

Derivation: docs/notes/tier_notes/tier11d.md, "Where rays come from" and "Crests that keep in step".
"""

TIER = (11, "d")  # the tier that introduced this module

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    IndeterminateError,
    Quantity,
    agrees,
    between,
    require,
    sqrt,
)
from mathematics.geometry.vector import Vector

KINDS = ("refract", "mirror", "absorb")
SKIN = 1e-9  # a hit nearer than this share of the surface's size is the surface just left


def _length(q, role):
    return require(q, METRE, role)


def _unit(direction):
    """The direction scaled to unit length, its range holding the exact unit vector."""
    size = direction.magnitude()
    if size.lower <= 0.0:  # A11.59: a ray has a direction
        raise ValueError("a ray's direction has no length")
    return (1.0 / size) * direction


class Flat:
    """A flat surface: a segment in a plane or a disc in space, the points p with
    (p - point) . normal = 0 lying within `reach` of `point`. Its front faces along `normal`."""

    def __init__(self, point, normal, reach):
        self.point, self.normal = point, _unit(normal)
        self.reach = _length(reach, "a flat surface's reach")

    def hits(self, start, direction, leaving):
        """The distances t > 0 along the ray at which it meets the surface."""
        if leaving:
            return []
        facing = direction.dot(self.normal)
        if facing.value == 0.0 and facing.radius == 0.0:
            return []  # the ray runs along the surface's plane: it never crosses it
        if facing.lower <= 0.0 <= facing.upper:  # A11.59: it may run along the plane
            raise IndeterminateError("a ray may run along a flat surface within its ranges")
        t = (self.point - start).dot(self.normal) / facing
        if t.upper <= 0.0:
            return []
        if t.lower <= 0.0:  # A11.59: the ray starts on the surface within its range
            raise IndeterminateError("a ray starts on a flat surface within its ranges (A11.59)")
        at = start + t * direction
        off = (at - self.point).magnitude()
        if off.lower > self.reach.upper:
            return []
        if off.upper > self.reach.lower:  # A11.59: the ray grazes the surface's edge
            raise IndeterminateError("a ray meets a flat surface's edge within its ranges (A11.59)")
        return [t]

    def normal_at(self, at):
        return self.normal

    def size(self):
        return self.reach


class Round:
    """A circle in a plane or a sphere in space, of `radius` about `centre`; its front is the
    outside. With an `axis` (a direction) and an `aperture`, it is the cap on the axis's side
    of the centre whose points lie within `aperture` of the axis: a lens's or a mirror's face."""

    def __init__(self, centre, radius, axis=None, aperture=None):
        self.centre, self.radius = centre, _length(radius, "a radius")
        if self.radius.lower <= 0.0:  # A11.59: a round surface has a size
            raise ValueError(f"a round surface's radius must be positive: {radius}")
        self.axis = None if axis is None else _unit(axis)
        self.aperture = None if aperture is None else _length(aperture, "an aperture")

    def hits(self, start, direction, leaving):
        """The distances t > 0 at which the ray meets the circle or sphere's cap:

        t = b -+ sqrt(b^2 - q),  b = (centre - start) . d,  q = |start - centre|^2 - R^2"""
        b = (self.centre - start).dot(direction)
        offset = start - self.centre
        q = offset.dot(offset) - self.radius * self.radius
        disc = b * b - q
        if disc.upper < 0.0:
            return []
        if disc.lower <= 0.0:  # A11.59: the ray grazes the circle within its ranges
            raise IndeterminateError("a ray grazes a round surface within its ranges (A11.59)")
        root = sqrt(disc)
        found = []
        candidates = (b - root, b + root)
        if leaving:  # A11.59: the ray starts on this surface; the root at zero is the point left
            if b.lower <= 0.0 <= b.upper:  # A11.59: it may run along the surface
                raise IndeterminateError("a ray leaves a round surface along it within its ranges")
            candidates = (b + root,) if b.lower > 0.0 else ()  # inward: the far side; outward: none
        for t in candidates:
            if t.upper <= self.radius.value * SKIN:
                continue
            if t.lower <= self.radius.value * SKIN:  # A11.59: a hit at the start, undecided
                raise IndeterminateError("a ray starts on a round surface within its ranges")
            if self._on_cap(start + t * direction):
                found.append(t)
        return found

    def _on_cap(self, at):
        if self.axis is None:
            return True
        along = (at - self.centre).dot(self.axis)
        if along.upper < 0.0:
            return False
        across = at - self.centre - along * self.axis
        off = across.magnitude()
        if self.aperture is None or (along.lower > 0.0 and off.upper < self.aperture.lower):
            return along.lower > 0.0
        if off.lower > self.aperture.upper:
            return False
        raise IndeterminateError("a ray meets a cap's rim within its ranges (A11.59)")

    def normal_at(self, at):
        return (1.0 / self.radius) * (at - self.centre)

    def size(self):
        return self.radius


class Surface:
    """A shape between two media: `front` the index on the side its normal points to, `back`
    on the other; an index is a number, a Quantity, or a function of the vacuum wavelength.
    kind: "refract" (Snell and Fresnel), "mirror" (all reflected) or "absorb" (the ray ends).
    negative: whether an index below zero is allowed here, the what-if of A11.71."""

    def __init__(self, shape, front=1.0, back=1.0, kind="refract", name="", negative=False):
        if kind not in KINDS:  # A11.59
            raise ValueError(f"a surface is one of {KINDS}, not {kind!r}")
        self.shape, self.front, self.back, self.kind, self.name = shape, front, back, kind, name
        self.negative = negative


def checked_index(n, surface):
    """An index met at a surface: positive, or negative where the surface allows it (A11.71)."""
    if n.lower <= 0.0 <= n.upper:  # A11.71: an index of zero within its range is undecided
        raise IndeterminateError(f"the index {n} at {surface.name} may be zero (A11.71)")
    if n.upper < 0.0 and not surface.negative:  # A11.71: natural matter's index is positive
        raise ValueError(
            f"a negative index {n} at {surface.name}: matter's index is positive; a negative "
            "index (epsilon and mu both negative) is the what-if of A11.71"
        )
    return n


def index_at(medium, wavelength):
    """A medium's index at a vacuum wavelength: a number, a Quantity, or a function (A11.62)."""
    if callable(medium):
        return medium(wavelength)
    return medium if isinstance(medium, Quantity) else Quantity(float(medium))


class Path:
    """A traced ray: its corner points, the index along each piece, what happened at each
    corner, its optical length sum(n L), its share of the starting power and its last heading."""

    def __init__(self, start, direction, index, wavelength, power):
        self.points, self.indices, self.events = [start], [index], []
        self.direction, self.wavelength, self.power = direction, wavelength, power
        self.optical_length = Quantity(0.0, METRE)
        self.ended = False

    def _advance(self, to, index):
        piece = (to - self.points[-1]).magnitude()
        self.optical_length = self.optical_length + index * piece
        self.points.append(to)

    def length(self):
        """The ray's geometric length, the sum of its straight pieces."""
        total = Quantity(0.0, METRE)
        for a, b in zip(self.points, self.points[1:]):
            total = total + (b - a).magnitude()
        return total

    def __repr__(self):
        return f"Path({len(self.points)} points, events={self.events})"


def trace(start, direction, surfaces, index=1.0, wavelength=None, *, split=False, least=1e-3,
          corners=64):  # fmt: skip
    """The paths of a ray from `start` along `direction` through `surfaces` (A11.59).

    index: the medium the ray starts in; wavelength: its vacuum wavelength, for indices that
    depend on it. With split, every partial reflection carrying more than `least` of the power
    is traced as its own path; without, the ray follows the transmitted share. Returns a list."""
    require(start.components[0], METRE, "a ray's start")
    if direction.components[0].dimension != DIMENSIONLESS:  # A11.59: a direction is pure
        raise ValueError("a ray's direction is a pure number per axis")
    first = Path(start, _unit(direction), index_at(index, wavelength), wavelength, Quantity(1.0))
    done, waiting = [], [(first, None)]
    while waiting:
        path, leaving = waiting.pop()
        while not path.ended and len(path.points) <= corners:
            leaving = _step(path, surfaces, leaving, split, least, waiting)
        done.append(path)
    return done


def _nearest(path, surfaces, leaving):
    start, d = path.points[-1], path.direction
    best = None
    for surface in surfaces:
        for t in surface.shape.hits(start, d, surface is leaving):
            if best is None or t.upper < best[0].lower:
                best = (t, surface)
            elif not t.lower > best[0].upper:  # A11.59: two hits within each other's ranges
                raise IndeterminateError(
                    f"a ray meets {surface.name or 'a surface'} and "
                    f"{best[1].name or 'another'} at one place within its ranges (A11.59)"
                )
    return best


def _step(path, surfaces, leaving, split, least, waiting):
    """Advance a path to its next corner; returns the surface it leaves."""
    found = _nearest(path, surfaces, leaving)
    if found is None:
        path.ended = True
        path.events.append("escaped")
        return None
    t, surface = found
    at = path.points[-1] + t * path.direction
    path._advance(at, path.indices[-1])
    if surface.kind == "absorb":
        path.ended = True
        path.events.append(f"absorbed at {surface.name}")
        return surface
    normal = surface.shape.normal_at(at)
    along = path.direction.dot(normal)
    if along.upper < 0.0:
        facing, n1, n2 = normal, surface.front, surface.back
    elif along.lower > 0.0:
        facing, n1, n2 = -normal, surface.back, surface.front
    else:  # A11.59: a ray along the surface at the hit
        raise IndeterminateError(f"a ray grazes {surface.name or 'a surface'} (A11.59)")
    n1 = checked_index(index_at(n1, path.wavelength), surface)
    n2 = checked_index(index_at(n2, path.wavelength), surface)
    if not agrees(n1, path.indices[-1]):  # A11.59: the scene's media must match where rays meet
        raise ValueError(
            f"a ray in a medium of index {path.indices[-1]} meets {surface.name or 'a surface'} "
            f"from a side of index {n1} (A11.59)"
        )
    cos_i = -path.direction.dot(facing)
    reflected = path.direction + (2.0 * cos_i) * facing
    if surface.kind == "mirror":
        path.direction = _unit(reflected)
        path.events.append(f"reflected at {surface.name}")
        path.indices.append(n1)
        return surface
    eta = n1 / n2
    k = 1.0 - eta * eta * (1.0 - cos_i * cos_i)
    if k.upper < 0.0:
        path.direction = _unit(reflected)
        path.events.append(f"total reflection at {surface.name}")
        path.indices.append(n1)
        return surface
    if k.lower <= 0.0:  # A11.59: at the critical angle within the ranges
        raise IndeterminateError(f"a ray meets {surface.name} at its critical angle (A11.59)")
    cos_t = sqrt(k)
    share = reflected_share(n1, n2, cos_i, cos_t)
    if split and (path.power * share).lower > least:
        twin = Path(at, _unit(reflected), n1, path.wavelength, path.power * share)
        twin.optical_length = path.optical_length
        twin.events.append(f"partly reflected at {surface.name}")
        waiting.append((twin, surface))
    path.power = path.power * (1.0 - share)
    path.direction = _unit(eta * path.direction + (eta * cos_i - cos_t) * facing)
    path.events.append(f"refracted at {surface.name}")
    path.indices.append(n2)
    return surface


def reflected_share(n1, n2, cos_i, cos_t):
    """Fresnel's reflected share of unpolarized power, from the two cosines (A11.57, A11.59):

        r_s = (n1 c_i - n2 c_t) / (n1 c_i + n2 c_t),  r_p = (n2 c_i - n1 c_t) / (n2 c_i + n1 c_t)
        R = (r_s^2 + r_p^2) / 2

    A negative index enters by its size: its medium has epsilon and mu both negative (A11.71)."""
    n1, n2 = abs(n1), abs(n2)
    r_s = (n1 * cos_i - n2 * cos_t) / (n1 * cos_i + n2 * cos_t)
    r_p = (n2 * cos_i - n1 * cos_t) / (n2 * cos_i + n1 * cos_t)
    return (r_s * r_s + r_p * r_p) * 0.5


def axis_crossing(path, point, direction):
    """Where the path's last piece crosses the line through `point` along `direction`, in a
    plane: the distance along that line from `point` (A11.59)."""
    end, heading = path.points[-1], path.direction
    across = Vector(-direction[1], direction[0])  # the line's normal in the plane
    rate = heading.dot(across)
    if abs(rate).lower <= 0.0:  # A11.59: a ray parallel to the line never crosses it
        raise IndeterminateError("the ray runs parallel to the axis within its ranges")
    t = (point - end).dot(across) / rate
    return (end + t * heading - point).dot(direction)


def blur(wavelength, distance, aperture):
    """The lateral spread a ray's range carries after `distance` through an `aperture` (A11.60):

        w = lambda L / a

    the first dark fringe of the aperture's Fraunhofer pattern: an estimate, unproven."""
    return _length(wavelength, "a wavelength") * _length(distance, "a distance") / aperture


def fermat_crossing(start, end, point, along, n1, n2):
    """The place on the line through `point` along `along` where the path start -> line -> end
    has a stationary optical length n1 L1 + n2 L2, its range proven by bisection (A11.59).

    The derivative n1 sin(theta1) - n2 sin(theta2) rises along the line; the crossing is where
    it changes sign. n1 and n2 may be any one dimension: 1/speed for a lifeguard. Returns
    (the crossing point, the stationary length)."""
    along = _unit(along)

    def place(s):
        return point + Quantity(s, METRE) * along

    def slope(s):
        x = place(s)
        to_start, to_end = x - start, x - end
        return (
            n1 * to_start.dot(along) / to_start.magnitude()
            + n2 * to_end.dot(along) / to_end.magnitude()
        )

    a, b = (start - point).dot(along).value, (end - point).dot(along).value
    a, b = min(a, b), max(a, b)
    if slope(a).upper >= 0.0 or slope(b).lower <= 0.0:  # A11.59: no decided change of sign
        raise IndeterminateError("the stationary crossing is undecided at the ends")
    while b - a > 4e-16 * max(abs(a), abs(b), 1e-300):
        middle = 0.5 * (a + b)
        found = slope(middle)
        if found.upper < 0.0:
            a = middle
        elif found.lower > 0.0:
            b = middle
        else:
            break
    s = between(Quantity(a, METRE), Quantity(b, METRE))
    x = point + s * along
    return x, n1 * (x - start).magnitude() + n2 * (end - x).magnitude()
