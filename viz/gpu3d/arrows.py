"""The vectors as lit arrows: a shaft and a head, two instanced primitives (a cylinder and a cone).

Each arrow is a figure the simulation read out (a body's velocity, acceleration or a force);
nothing is summed here. As in the plane view, one scale serves every arrow of a quantity so that
arrows compare: a reference of 1, 2 or 5 times a power of ten (in the quantity's unit) is drawn
ARROW_LEN scene units long, and the key says which. The table of an instance is the 3x4 transform,
the colour and a row of custom data, 20 floats, as items.ArrowInstances takes it.
"""

import math
from array import array

from viz.chrome.formatting import number

ARROW_LEN = 24.0  # scene units: the length of an arrow for its quantity's reference
SHAFT_RADIUS = 0.55  # scene units
HEAD_RADIUS = 2.5  # heads are this many shaft radii across
HEAD_LONG = 7.0  # a head is at most half an arrow and this many shaft radii long
SHORTEST = 1.2  # scene units: an arrow shorter than this is not drawn
PRIMITIVE = 100.0  # the built-in cylinder and cone are 100 scene units tall and 50 in radius
UNITS = {"velocity": "m/s", "acceleration": "m/s²", "force": "N"}


def nice_reference(largest):
    """The greatest of 1, 2 and 5 times a power of ten not above `largest` (0 for none)."""
    if not (largest > 0.0 and math.isfinite(largest)):
        return 0.0
    power = 10.0 ** math.floor(math.log10(largest))
    return max(m * power for m in (1.0, 2.0, 5.0, 10.0) if m * power <= largest * (1.0 + 1e-12))


def key_text(kind_name, quantity, reference):
    """The legend's words for a kind: what it is, and the size of the reference arrow."""
    return f"{kind_name}: {number(reference, 4)} {UNITS[quantity]} is {ARROW_LEN:g} units"


def _axes(direction):
    """An orthonormal (x', y', z') with y' along `direction` (a unit vector)."""
    dx, dy, dz = direction
    helper = (1.0, 0.0, 0.0) if abs(dy) > 0.95 else (0.0, 1.0, 0.0)
    x = (helper[1] * dz - helper[2] * dy, helper[2] * dx - helper[0] * dz, helper[0] * dy - helper[1] * dx)
    size = math.sqrt(x[0] ** 2 + x[1] ** 2 + x[2] ** 2)
    x = (x[0] / size, x[1] / size, x[2] / size)
    z = (x[1] * dz - x[2] * dy, x[2] * dx - x[0] * dz, x[0] * dy - x[1] * dx)
    return x, direction, z


def _instance(table, centre, direction, radius, length, colour):
    x, y, z = _axes(direction)
    sx = radius / (PRIMITIVE / 2.0)
    sy = length / PRIMITIVE
    table.extend((x[0] * sx, y[0] * sy, z[0] * sx, centre[0],
                  x[1] * sx, y[1] * sy, z[1] * sx, centre[1],
                  x[2] * sx, y[2] * sy, z[2] * sx, centre[2],
                  colour[0], colour[1], colour[2], colour[3], 0.0, 0.0, 0.0, 0.0))  # fmt: skip


class ArrowBuilder:
    """The tables of the shafts and of the heads of one frame's arrows."""

    def __init__(self):
        self.shafts, self.heads = array("f"), array("f")
        self.count = 0

    def add(self, start, vector, colour, thickness=1.0, length=None):
        """An arrow from `start` along `vector` (scene units): its shaft, and its head at its tip.
        colour: (r, g, b, a). `length`: |vector|, when the caller has it. Too short an arrow is
        not drawn."""
        if length is None:
            length = math.sqrt(vector[0] ** 2 + vector[1] ** 2 + vector[2] ** 2)
        if length < SHORTEST or not math.isfinite(length):
            return
        direction = (vector[0] / length, vector[1] / length, vector[2] / length)
        radius = SHAFT_RADIUS * thickness
        head = min(0.5 * length, HEAD_LONG * radius)
        shaft = length - head
        half = 0.5 * shaft
        centre = (start[0] + half * direction[0], start[1] + half * direction[1], start[2] + half * direction[2])
        _instance(self.shafts, centre, direction, radius, shaft, colour)
        reach = shaft + 0.5 * head
        tip = (start[0] + reach * direction[0], start[1] + reach * direction[1], start[2] + reach * direction[2])
        _instance(self.heads, tip, direction, HEAD_RADIUS * radius, head, colour)
        self.count += 1
