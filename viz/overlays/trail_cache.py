"""A body's path as the views draw it, kept between frames and extended by the points each frame adds.

A path of 1500 points drawn afresh costs a projection, a clip and a polyline for every point, every frame; a run
that plays draws it 60 times a second, and the cost grows with the run. The cache keeps, for each path, the screen
points already projected and, for each finished piece of the path (a fixed number of consecutive points), the clipped
polylines ready to draw. A frame projects only the points added since the last, rebuilds only the piece still
growing, and draws the rest as they are.

A path is cached for one view of the scene: the key holds the projection (centre, scale, size, turn) and the clip
rectangle, so a zoom, a pan, a resize or a turn of the solid view starts the path over; colours and widths are not
in the cache, so a change of theme needs no invalidation. The path itself is checked against what was cached (its
first point and the point where the cache ends), so a path that begins again, or is thinned afresh, is projected
again. Drawing only: the points are the record's.
"""

from PySide6.QtCore import QPointF
from PySide6.QtGui import QPolygonF

from viz.overlays.projection import visible_runs


MOST_SLOTS = 64  # the paths kept: a view that is zoomed or turned goes on to new keys, and the oldest are dropped


def signature(projection):
    """What a projection puts on the screen, as a key: every value it holds."""
    names = [name for kind in type(projection).__mro__ for name in getattr(kind, "__slots__", ())]
    held = {name: getattr(projection, name, None) for name in names}
    held.update(getattr(projection, "__dict__", {}))
    return repr(sorted(held.items()))


def _polygons(points, clip):
    return [QPolygonF([QPointF(x, y) for x, y in run]) for run in visible_runs(points, clip)]


class _Slot:
    __slots__ = ("key", "source", "screen", "size", "finished")

    def __init__(self, key):
        self.key = key
        self.source = []  # the path's points projected so far (all but the path's last)
        self.screen = []  # each one's pixel (x, y)
        self.size = 0  # the points a piece spans
        self.finished = []  # the polygons of each finished piece


class TrailCache:
    """The paths of one view, by the name each is given (a body, and what is drawn of it)."""

    def __init__(self):
        self._slots = {}

    def clear(self):
        self._slots.clear()

    def pieces(self, name, path, project, clip, projection, most):
        """The path as pieces, oldest first: [(age, [QPolygonF, ...])], age in (0, 1], 1 for the newest.

        project: the pixel (x, y) of a point of the path; clip: the rectangle the polylines are cut to;
        projection: what the view draws with (its signature keys the cache); most: the most pieces. A piece spans
        a power of two of points, so a path grows by pieces and only the last is rebuilt."""
        count = len(path)
        if count < 2:
            return []
        key = (name, signature(projection), clip)  # the solid view draws a scene in four projections a frame
        slot = self._slots.pop(key, None) or _Slot(key)
        self._slots[key] = slot  # the most recently used last
        while len(self._slots) > MOST_SLOTS:
            del self._slots[next(iter(self._slots))]
        settled = count - 1  # the last point moves with the body: it is never kept
        kept = len(slot.source)
        if kept > settled or (kept and (slot.source[0] != path[0] or slot.source[-1] != path[kept - 1])):
            slot = self._slots[key] = _Slot(key)
            kept = 0
        for point in path[kept:settled]:
            slot.source.append(point)
            slot.screen.append(project(point))
        size = 1
        while size * most < settled:
            size *= 2
        if size != slot.size:
            slot.size, slot.finished = size, []
        done = (len(slot.screen) - 1) // size if slot.screen else 0
        screen = slot.screen
        for k in range(len(slot.finished), done):
            slot.finished.append(_polygons(screen[k * size : (k + 1) * size + 1], clip))
        tail = screen[done * size :] + [project(path[-1])]
        found = list(slot.finished)
        if len(tail) >= 2:
            found.append(_polygons(tail, clip))
        total = len(found)
        return [((index + 1) / total, polygons) for index, polygons in enumerate(found)]
