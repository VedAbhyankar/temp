"""The view follows the bodies: a view a person has zoomed or panned by hand eases back toward the fit
when a body nears its edge, so a run past what was previewed, or one the person zoomed into, stays in the window.

A view left on its fit needs none: it is the fit each frame (SpaceView.world_bounds holds every body's
path so far and the run previewed). Nothing here computes physics: it reads where the view draws the
bodies and moves the view's own centre and scale.
"""

import math

EDGE_PX = 24.0  # a body this near the edge of the view, or past it, starts the easing
EASE = 0.25  # the fraction of the way to the fit that a frame goes: the zoom takes about 12 frames
FAST = 0.7  # the fraction while a body is past the edge, so a fast body is caught within a few frames


def _near_edge(points, width, height):
    """Whether any of the drawn places (QPointF) lies within EDGE_PX of the view's edge, or beyond."""
    return any(
        not (EDGE_PX <= p.x() <= width - EDGE_PX and EDGE_PX <= p.y() <= height - EDGE_PX)
        for p in points
    )


def _past_edge(points, width, height):
    return any(not (0.0 <= p.x() <= width and 0.0 <= p.y() <= height) for p in points)


def _eased(now, target, rate=EASE):
    return now + rate * (target - now)


def _eased_scale(now, target, rate=EASE):
    return math.exp(_eased(math.log(now), math.log(target), rate))


def follow(view):
    """Ease `view` toward its fit while a body is near its edge; True if it moved. A view on its fit,
    a view with no bodies, and a view that is being dragged are left alone."""
    if getattr(view, "dragging", lambda: False)():
        return False
    if hasattr(view, "_range"):  # the line
        return _follow_line(view)
    if getattr(view, "_view", None) is None or not getattr(view, "_bodies", None) or not hasattr(view, "_screen_points"):
        return False
    width = view._drawn_width() if hasattr(view, "_drawn_width") else view.width()
    points = view._screen_points().values()
    if not _near_edge(points, width, view.height()):
        return False
    rate = FAST if _past_edge(points, width, view.height()) else EASE
    manual = view._view
    view._view = None  # the fit, as the view would draw it
    fit = view.projection()
    if isinstance(manual, tuple):  # the solid view: (centre, scale)
        centre, scale = manual
        view._view = (
            [_eased(c, f, rate) for c, f in zip(centre, fit.centre)],
            _eased_scale(scale, fit.scale, rate),
        )
    else:  # the plane: a PlaneProjection
        view._view = type(manual)(
            _eased(manual.centre_x, fit.centre_x, rate),
            _eased(manual.centre_y, fit.centre_y, rate),
            _eased_scale(manual.scale, fit.scale, rate),
            manual.width,
            manual.height,
        )
    view.update()
    if hasattr(view, "region_changed"):
        view.region_changed.emit()
    return True


def _follow_line(track):
    """The track's range, if a person set it, eased to the fit while a body is near either end."""
    if track._range is None or not track._bodies:
        return False
    length = track.height() if track.vertical else track.width()
    ends = [track.to_screen(body["x"]["value"]) for body in track._bodies]
    if all(EDGE_PX <= along <= length - EDGE_PX for along in ends):
        return False
    rate = FAST if any(not 0.0 <= along <= length for along in ends) else EASE
    low, high = track._range
    fit_low, fit_high = track._auto_range()
    track._range = (_eased(low, fit_low, rate), _eased(high, fit_high, rate))
    track.update()
    return True
