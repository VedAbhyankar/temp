"""Where a point of a scene is drawn: the plane view's and the solid view's
projections from metres to pixels and back, the fitting that shows a region
whole, and the clipping that keeps lines drawable when a view is zoomed far
in. Drawing geometry only: a projection places on the screen the positions
the simulation read out; it computes nothing about the motion.

The plane view draws x along and y up at one scale for both axes, so a circle
stays a circle. The solid view draws a scene of three axes orthographically:
turned by an azimuth about the upright y axis, then tilted by an elevation to
look down on it. At zero azimuth and elevation x is drawn to the right, y up,
and z points out of the screen, toward the person looking.
"""

import math

SMALLEST_SCALE, LARGEST_SCALE = 1e-13, 1e12  # pixels per metre: from a solar system to a molecule
LEAST_SPAN = 1.0  # m: a fitted view of a still scene shows at least this much of each axis
PAD = 0.08  # a fitted view's margin around what it shows, as a fraction of the span


def clamped_scale(scale):
    return min(max(scale, SMALLEST_SCALE), LARGEST_SCALE)


def bounds_of(points):
    """[(low, high), ...], one pair per axis, holding every point; None for no points."""
    points = list(points)
    if not points:
        return None
    return [
        (min(p[axis] for p in points), max(p[axis] for p in points))
        for axis in range(len(points[0]))
    ]


def padded(bounds, least=LEAST_SPAN, pad=PAD):
    """`bounds` widened to at least `least` on every axis, then by `pad` of the
    span on each side, as the track view pads its line. Where something moves, the least span is at most the
    widest axis's span: a proton's circle 2 cm across fills the view, where a 1 m least span drew it as a dot."""
    widest = max((high - low for low, high in bounds), default=0.0)
    if widest > 0.0:
        least = min(least, widest)
    found = []
    for low, high in bounds:
        if high - low < least:
            middle = 0.5 * (low + high)
            low, high = middle - 0.5 * least, middle + 0.5 * least
        margin = pad * (high - low)
        found.append((low - margin, high + margin))
    return found


class PlaneProjection:
    """x along, y up, `scale` pixels per metre along x and `stretch` times that along y (1 unless the scene's header
    says `scale y K`: a fall of 50 m beside ranges of kilometres is drawn K times taller than wide, and every y
    number is read on the axis in metres as it stands): the point (centre_x, centre_y) is drawn at the middle of a
    width by height view."""

    __slots__ = ("centre_x", "centre_y", "scale", "width", "height", "stretch")

    def __init__(self, centre_x, centre_y, scale, width, height, stretch=1.0):
        self.centre_x, self.centre_y = centre_x, centre_y
        self.scale = clamped_scale(scale)
        self.width, self.height = width, height
        self.stretch = stretch

    def to_screen(self, x, y):
        """The pixel (px, py) at which the point (x, y) is drawn; py grows downward."""
        return (
            0.5 * self.width + (x - self.centre_x) * self.scale,
            0.5 * self.height - (y - self.centre_y) * self.scale * self.stretch,
        )

    def to_world(self, px, py):
        """The point (x, y) drawn at the pixel (px, py)."""
        return (
            self.centre_x + (px - 0.5 * self.width) / self.scale,
            self.centre_y - (py - 0.5 * self.height) / (self.scale * self.stretch),
        )

    def offset(self, dx, dy):
        """The pixels a step of (dx, dy) metres spans on the screen, per pixel per metre:
        how an arrow for a vector is drawn, whatever the zoom."""
        return dx, -dy * self.stretch

    def unturned(self, px, py):
        """The step in the scene that a step of (px, py) pixels draws, per pixel per
        metre: offset's inverse, how a drag on the screen is read back."""
        return px, -py / self.stretch

    def in_plane(self, px, py, axis=None, value=0.0):
        """The step a drag of (px, py) pixels makes: in the plane, the step it draws,
        offset's inverse (`axis` and `value` belong to the solid view's planes)."""
        return self.unturned(px, py)

    def visible(self):
        """The region shown, [(x_low, x_high), (y_low, y_high)]."""
        left, top = self.to_world(0.0, 0.0)
        right, bottom = self.to_world(self.width, self.height)
        return [(left, right), (bottom, top)]

    def zoomed(self, factor, px, py):
        """The view `factor` times closer, the point under the pixel (px, py) kept there."""
        x, y = self.to_world(px, py)
        scale = clamped_scale(self.scale * factor)
        return PlaneProjection(
            x - (px - 0.5 * self.width) / scale,
            y + (py - 0.5 * self.height) / (scale * self.stretch),
            scale,
            self.width,
            self.height,
            self.stretch,
        )

    def panned(self, dx, dy):
        """The view with its content moved by (dx, dy) pixels, following a pointer."""
        return PlaneProjection(
            self.centre_x - dx / self.scale,
            self.centre_y + dy / (self.scale * self.stretch),
            self.scale,
            self.width,
            self.height,
            self.stretch,
        )


def fitted_plane(bounds, width, height, margin, stretch=1.0):
    """The plane projection showing `bounds`, [(x_low, x_high), (y_low,
    y_high)], whole and centred, `margin` pixels inside every edge, at the
    largest scale that fits both axes, y drawn `stretch` times taller."""
    (x_low, x_high), (y_low, y_high) = bounds
    room_x, room_y = max(width - 2 * margin, 1.0), max(height - 2 * margin, 1.0)
    scale = min(room_x / max(x_high - x_low, 1e-12), room_y / (max(y_high - y_low, 1e-12) * stretch))
    return PlaneProjection(0.5 * (x_low + x_high), 0.5 * (y_low + y_high), scale, width, height, stretch)


class SolidProjection:
    """An orthographic view of three axes: turned by `azimuth` degrees about
    the upright y axis, tilted by `elevation` degrees to look down on the
    scene, `scale` pixels per metre on every axis, and the point `centre`, (x,
    y, z), drawn at the middle of a width by height view."""

    __slots__ = ("azimuth", "elevation", "scale", "centre", "width", "height", "_turn")

    def __init__(self, azimuth, elevation, scale, centre, width, height):
        self.azimuth = azimuth
        self.elevation = min(max(elevation, -90.0), 90.0)
        self.scale = clamped_scale(scale)
        self.centre, self.width, self.height = tuple(centre), width, height
        a, e = math.radians(self.azimuth), math.radians(self.elevation)
        self._turn = (math.cos(a), math.sin(a), math.cos(e), math.sin(e))

    def turned(self, x, y, z):
        """(right, up, toward) in metres: the step (x, y, z) as the view turns it,
        across the screen, up it, and out of it toward the person looking."""
        cos_a, sin_a, cos_e, sin_e = self._turn
        right = x * cos_a - z * sin_a
        depth = x * sin_a + z * cos_a
        return right, y * cos_e - depth * sin_e, y * sin_e + depth * cos_e

    def to_screen(self, x, y, z):
        """(px, py, toward): the pixel at which the point is drawn, and how far
        it lies toward the person looking, in metres, for drawing near over far."""
        cx, cy, cz = self.centre
        right, up, toward = self.turned(x - cx, y - cy, z - cz)
        return 0.5 * self.width + right * self.scale, 0.5 * self.height - up * self.scale, toward

    def offset(self, dx, dy, dz):
        """The pixels a step of (dx, dy, dz) metres spans on the screen, per pixel per
        metre: how an arrow for a vector is drawn, foreshortened as the view turns it."""
        right, up, _ = self.turned(dx, dy, dz)
        return right, -up

    def unturned(self, px, py):
        """The step in the plane of the screen that a step of (px, py) pixels
        draws, per pixel per metre: offset's inverse for a step in that plane,
        how a drag on the screen is read back. A step out of the screen's plane
        draws nothing, so a drag never makes one."""
        right, up = self._screen_axes()
        return tuple(r * px - u * py for r, u in zip(right, up))

    def to_world(self, px, py):
        """The point drawn at the pixel (px, py) in the plane of the screen through
        the view's centre."""
        step = self.unturned(px - 0.5 * self.width, py - 0.5 * self.height)
        return tuple(c + s / self.scale for c, s in zip(self.centre, step))

    def toward(self):
        """The direction in the scene that points out of the screen, toward the person
        looking: every point along it is drawn at one pixel."""
        cos_a, sin_a, cos_e, sin_e = self._turn
        return sin_a * cos_e, sin_e, cos_a * cos_e

    def facing_axis(self):
        """The axis the view looks along most squarely, and so the coordinate plane it
        faces: 2 (the x-y plane) from the front and in the turned view first shown, 1
        (x-z) from above, 0 (z-y) from the side; a tie goes to z, then to y."""
        toward = self.toward()
        return max((2, 1, 0), key=lambda axis: round(abs(toward[axis]), 9))

    def in_plane(self, px, py, axis, value=0.0):
        """The step, per pixel per metre, that is drawn as (px, py) pixels and whose
        component along `axis` is `value`: a drag on the screen read back within the
        plane where that coordinate is held, along the line of sight. This is how
        UniverseBuilder reads a drag: the ray under the pointer meeting a plane."""
        step = self.unturned(px, py)
        toward = self.toward()
        along = (value - step[axis]) / toward[axis]
        return tuple(s + along * t for s, t in zip(step, toward))

    def on_plane(self, px, py, axis, value=0.0):
        """The point drawn at the pixel (px, py) on the plane where the coordinate
        `axis` is `value` (metres): where the line of sight through the pixel meets it."""
        step = self.in_plane(
            px - 0.5 * self.width,
            py - 0.5 * self.height,
            axis,
            (value - self.centre[axis]) * self.scale,
        )
        return tuple(c + s / self.scale for c, s in zip(self.centre, step))

    def _screen_axes(self):
        """The directions, in the scene, of the screen's right and up."""
        cos_a, sin_a, cos_e, sin_e = self._turn
        return (cos_a, 0.0, -sin_a), (-sin_a * sin_e, cos_e, -cos_a * sin_e)

    def _moved(self, centre=None, scale=None, azimuth=None, elevation=None):
        return SolidProjection(
            self.azimuth if azimuth is None else azimuth,
            self.elevation if elevation is None else elevation,
            self.scale if scale is None else scale,
            self.centre if centre is None else centre,
            self.width,
            self.height,
        )

    def panned(self, dx, dy):
        """The view with its content moved by (dx, dy) pixels, following a pointer."""
        right, up = self._screen_axes()
        shift = [(-r * dx + u * dy) / self.scale for r, u in zip(right, up)]
        return self._moved(centre=[c + s for c, s in zip(self.centre, shift)])

    def zoomed(self, factor, px, py):
        """The view `factor` times closer, the point under the pixel (px, py), in
        the plane through the centre, kept there."""
        right, up = self._screen_axes()
        across, upward = px - 0.5 * self.width, 0.5 * self.height - py
        scale = clamped_scale(self.scale * factor)
        held = [
            c + (r * across + u * upward) / self.scale for c, r, u in zip(self.centre, right, up)
        ]
        centre = [h - (r * across + u * upward) / scale for h, r, u in zip(held, right, up)]
        return self._moved(centre=centre, scale=scale)

    def turned_by(self, azimuth, elevation):
        """The view turned by `azimuth` degrees and tilted by `elevation` degrees more."""
        return self._moved(azimuth=self.azimuth + azimuth, elevation=self.elevation + elevation)


def fitted_solid(bounds, azimuth, elevation, width, height, margin):
    """The solid projection, turned by `azimuth` and tilted by `elevation`,
    showing the box `bounds`, [(x_low, x_high), (y_low, y_high), (z_low,
    z_high)], whole and centred, `margin` pixels inside every edge."""
    centre = [0.5 * (low + high) for low, high in bounds]
    unit = SolidProjection(azimuth, elevation, 1.0, centre, width, height)
    corners = [
        unit.turned(x - centre[0], y - centre[1], z - centre[2])
        for x in bounds[0]
        for y in bounds[1]
        for z in bounds[2]
    ]
    across = max(abs(right) for right, _, _ in corners)
    upward = max(abs(up) for _, up, _ in corners)
    room_x, room_y = max(width - 2 * margin, 1.0), max(height - 2 * margin, 1.0)
    scale = min(room_x / max(2 * across, 1e-12), room_y / max(2 * upward, 1e-12))
    return SolidProjection(azimuth, elevation, scale, centre, width, height)


def clipped_segment(start, end, rect):
    """The part of the segment from `start` to `end`, pixels (px, py), inside
    `rect`, (left, top, right, bottom); None if no part is. A point already
    inside comes back exactly as it went in (Liang and Barsky's clipping)."""
    (x0, y0), (x1, y1) = start, end
    left, top, right, bottom = rect
    dx, dy = x1 - x0, y1 - y0
    enter, leave = 0.0, 1.0
    for p, q in ((-dx, x0 - left), (dx, right - x0), (-dy, y0 - top), (dy, bottom - y0)):
        if p == 0.0:
            if q < 0.0:
                return None
            continue
        t = q / p
        if p < 0.0:
            if t > leave:
                return None
            enter = max(enter, t)
        else:
            if t < enter:
                return None
            leave = min(leave, t)
    first = start if enter == 0.0 else (x0 + enter * dx, y0 + enter * dy)
    last = end if leave == 1.0 else (x0 + leave * dx, y0 + leave * dy)
    return first, last


def visible_runs(points, rect):
    """A polyline through `points`, pixels, cut to `rect`: the runs of points
    to draw, each a list of two or more, so that no drawn line reaches far
    outside the view however far in it is zoomed."""
    runs, run = [], []
    for start, end in zip(points, points[1:]):
        piece = clipped_segment(start, end, rect)
        if piece is None:
            if run:
                runs.append(run)
                run = []
            continue
        first, last = piece
        if run and first == run[-1]:
            run.append(last)
        else:
            if run:
                runs.append(run)
            run = [first, last]
        if last is not end:  # cut at the edge: the run stops there
            runs.append(run)
            run = []
    if run:
        runs.append(run)
    return runs


def grid_values(low, high, step):
    """The multiples of `step` from `low` to `high`, zero written as zero."""
    if step <= 0.0 or not math.isfinite(step) or not (math.isfinite(low) and math.isfinite(high)):
        return []
    found, k = [], math.ceil(low / step)
    while k * step <= high + 1e-9 * step and len(found) < 400:
        value = k * step
        found.append(0.0 if abs(value) < 1e-9 * step else value)
        k += 1
    return found
