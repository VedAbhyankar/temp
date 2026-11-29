"""The grid of cells that finds each disc's neighbours (A12.14).

The box is cut into cells at least as wide as the widest pair's sum of radii. A disc can
meet only discs in its own cell and the cells around it, 3^N of them with N axes, and
its crossing of a cell's edge is an event of its own.

Derivation: docs/notes/tier_notes/tier12.md, "Neighbours and the queue".
"""

TIER = (12, "")  # the tier that introduced this module

import math


class CellGrid:
    """Cells over the box from `low` to `high` (plain numbers), at least `width` wide."""

    __slots__ = ("low", "high", "counts", "widths", "members", "_strides", "_blocks")

    def __init__(self, low, high, width):
        if width <= 0.0:  # A12.14
            raise ValueError("a cell is wider than zero (A12.14)")
        self.low, self.high = list(low), list(high)
        self.counts = [max(1, int(math.floor((h - l) / width))) for l, h in zip(low, high)]
        self.widths = [(h - l) / n for l, h, n in zip(low, high, self.counts)]
        strides, size = [], 1
        for n in self.counts:
            strides.append(size)
            size *= n
        self._strides = strides
        self.members = [set() for _ in range(size)]
        self._blocks = {}

    def coordinates(self, place):
        """The cell holding a place, by its index along each axis, kept inside the grid."""
        found = []
        for x, l, w, n in zip(place, self.low, self.widths, self.counts):
            k = int((x - l) // w)
            found.append(min(max(k, 0), n - 1))
        return found

    def index(self, coordinates):
        """One number for a cell."""
        return sum(k * s for k, s in zip(coordinates, self._strides))

    def bounds(self, coordinates, axis):
        """The cell's low and high edge along `axis`; the box's edge stands for infinity."""
        k = coordinates[axis]
        low = -math.inf if k == 0 else self.low[axis] + k * self.widths[axis]
        n = self.counts[axis]
        high = math.inf if k == n - 1 else self.low[axis] + (k + 1) * self.widths[axis]
        return low, high

    def block(self, cell):
        """The cell and the cells around it, each once."""
        if cell not in self._blocks:
            coordinates = []
            rest = cell
            for n in self.counts:
                coordinates.append(rest % n)
                rest //= n
            found = [0]
            for axis, (k, n) in enumerate(zip(coordinates, self.counts)):
                stride = self._strides[axis]
                found = [
                    base + j * stride for base in found for j in range(max(0, k - 1), min(n, k + 2))
                ]
            self._blocks[cell] = found
        return self._blocks[cell]
