"""Guide curves: a path drawn whole and still, with no rider and so no rate (A1.20, A1.25).

A curve is a place against a parameter, the parameter read as the path's clock at one radian (or one metre of
climb) per second so the engine's Path serves; the curve's `span` is the range of that parameter that draws it
whole: one turn of a circle, one arch of a cycloid, one turn of a helix, one wavelength of a sine, the period of
a polygon, the flight of a constant acceleration from its start to the height it started at."""

TIER = (1, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import Quantity
from physics.kinematics import curvilinear, helix as helix_module

UNIT_RATE = Quantity(1.0, curvilinear.PER_SECOND)  # the parameter advances one radian per unit of it
FALLBACK_SPAN = 1.0  # a curve whose definition names no range (a straight line): the scene's trace shows this much


def circle(centre, radius, phase):
    """The circle about `centre` of `radius` from `phase`, as a guide curve (no rate)."""
    return curvilinear.circle(centre, radius, phase, UNIT_RATE)


def cycloid(start, radius):
    """The rim point's cycloid as a guide curve (no rate)."""
    return curvilinear.cycloid(start, radius, UNIT_RATE)


def helix(radius, climb):
    """The helix of `radius` as a guide curve, rising `climb` per radian (no rate)."""
    return helix_module.helix(radius, UNIT_RATE, climb)


def span(path):
    """The parameter range, in seconds of the path's clock, that draws the curve whole (see the module)."""
    parts = path.parts
    if path.kind in ("circle", "cycloid", "helix"):
        return 2.0 * math.pi / abs(parts["rate"].value)
    if path.kind == "sine":
        return 2.0 * math.pi / (abs(parts["wavenumber"].value) * abs(parts["speed_along"].value))
    if path.kind == "polygon":
        return parts["period"].value
    if path.kind == "constant_acceleration":
        v_y, a_y = parts["v0"].components[1].value, parts["a"].components[1].value
        flight = -2.0 * v_y / a_y if a_y != 0.0 else 0.0
        return flight if flight > 0.0 else FALLBACK_SPAN
    return FALLBACK_SPAN
