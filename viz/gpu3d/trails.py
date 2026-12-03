"""The paths' vertex blocks, grown by their new points only.

A path is a ribbon of camera-facing quads drawn as one triangle strip (items.TrailGeometry,
trail.vert). Each path owns a block of vertices, two to a place (one for each side of the ribbon),
with a copy of the first vertex before them and a copy of the last after them, so the blocks of
all the paths join into one strip through zero-area triangles. A frame hands each path's places
(the scene's recorded positions, oldest first); a path that has only grown since the last frame
costs its new places, and its last one (the recording's latest place, which a step may still
replace) written again; a path that changed otherwise (an edit, a thinning with a new stride, a new
scale) is built anew. Places are given in the scene's units and made scene-drawing units here.
Drawing only: no physics.
"""

import math
import struct

_PAIR = struct.Struct("<24f")
_VERTEX = 12 * 4  # bytes: place, direction, age and side, colour with opacity


def _marks(count):
    """The indices of the places kept to tell that a path of `count` places has only grown: its
    first, the middle of those that stay, and the last of those."""
    top = max(count - 2, 0)
    return (0, top // 2, top)


class Series:
    """One path's drawn places and block of vertices."""

    __slots__ = ("count", "marks", "last", "colour", "fade", "stride", "block", "scene")

    def __init__(self, colour, fade, stride):
        self.count, self.marks, self.last = 0, (), None  # places drawn; three of them, and the latest
        self.colour, self.fade, self.stride = colour, fade, stride
        self.block = bytearray()
        self.scene = []  # the drawn places, in scene units, two before the end are enough


def _thin(path, stride):
    """Every `stride`-th place of `path`, and its last."""
    if stride <= 1:
        return path
    found = path[::stride]
    if (len(path) - 1) % stride:
        found.append(path[-1])
    return found


class TrailBuilder:
    """The paths' blocks, kept between frames."""

    def __init__(self):
        self.series = {}
        self.centre, self.scale = (0.0, 0.0, 0.0), 1.0
        self.dirty = False
        self.places = 0  # places drawn, over every path
        self.written = 0  # places written the last time `update` ran: the work of the feed

    def clear(self):
        self.series.clear()
        self.dirty = True

    def set_frame(self, centre, scale):
        """The scene's units to the drawing's: a change forgets every block."""
        if (centre, scale) != (self.centre, self.scale):
            self.centre, self.scale = centre, scale
            self.clear()

    def begin(self):
        self.seen = set()
        self.written = 0

    def finish(self):
        """Forget the paths not given this frame; returns whether the geometry must be sent."""
        gone = [key for key in self.series if key not in self.seen]
        for key in gone:
            del self.series[key]
        self.dirty = self.dirty or bool(gone)
        self.places = sum(s.count for s in self.series.values())
        dirty, self.dirty = self.dirty, False
        return dirty

    def blocks(self):
        return [s.block for s in self.series.values() if s.block]

    # --- one path ---------------------------------------------------------------------------

    def update(self, key, path, colour, fade=True, stride=1):
        """Bring `key`'s block to `path` (a list of places, 3 numbers each), drawn in `colour`
        (r, g, b, a). fade: whether it dims with age. stride: draw every stride-th place."""
        self.seen.add(key)
        points = _thin(path, stride)
        rec = self.series.get(key)
        if rec is None or (rec.colour, rec.fade, rec.stride) != (colour, fade, stride):
            rec = self.series[key] = Series(colour, fade, stride)
        keep = rec.count - 1  # the last place drawn may be replaced by the recording's next
        n = len(points)
        if n == rec.count and rec.count and points[-1] == rec.last and points[0] == rec.marks[0]:
            return  # nothing new
        if keep >= 2 and n > keep and self._grown(points, rec.marks, keep):
            self._truncate(rec, keep)
            self._append(rec, points, keep)
        else:
            rec.block = bytearray()
            rec.scene = []
            if n >= 2:
                self._append(rec, points, 0)
        rec.count, rec.last = n, points[-1]
        rec.marks = tuple(points[i] for i in _marks(n))
        self.dirty = True

    @staticmethod
    def _grown(points, marks, keep):
        """Whether `points` begins with the `keep` places `marks` stand for (three are compared)."""
        return all(points[i] == m for i, m in zip(_marks(keep + 1), marks))

    @staticmethod
    def _truncate(rec, keep):
        """Drop the last place's pair and the closing copy: back to `keep` places drawn."""
        del rec.block[(2 * keep + 1) * _VERTEX:]
        del rec.scene[keep:]

    def _append(self, rec, points, start):
        """Write places start.. of `points`, then the closing copy; the opening copy first when
        the block is empty."""
        cx, cy, cz = self.centre
        k = self.scale
        scene = rec.scene
        for i in range(start, len(points)):
            p = points[i]
            scene.append((k * (p[0] - cx), k * (p[1] - cy), k * (p[2] - cz)))
        red, green, blue, alpha = rec.colour
        block, pack = rec.block, _PAIR.pack
        first = start == 0
        for i in range(start, len(points)):
            x, y, z = scene[i]
            a = scene[1] if i == 0 else scene[max(i - 2, 0)]
            b = scene[0] if i == 0 else scene[i]
            dx, dy, dz = a[0] - b[0], a[1] - b[1], a[2] - b[2]  # i = 0: toward the second place
            if i > 0:
                dx, dy, dz = -dx, -dy, -dz  # the way the path came from the place two back
            length = math.sqrt(dx * dx + dy * dy + dz * dz)
            if length > 0.0:
                dx, dy, dz = dx / length, dy / length, dz / length
            age = float(i) if rec.fade else -1.0
            pair = pack(x, y, z, dx, dy, dz, age, -1.0, red, green, blue, alpha,
                        x, y, z, dx, dy, dz, age, 1.0, red, green, blue, alpha)  # fmt: skip
            if first and i == 0:
                block += pair[:_VERTEX]  # the opening copy
            block += pair
        block += block[-_VERTEX:]  # the closing copy
        self.written += len(points) - start
