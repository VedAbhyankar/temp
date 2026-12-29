"""A lattice of places: whole cells of one length, the space of a universe whose A0.2 is bent.

In our universe a place is any real number (A0.2); a universe that bends A0.2 has places at whole
multiples of one cell, and a velocity is a whole number of cells in a tick.

Derivation: docs/notes/tier_notes/tier0.md, entry 37.
"""

TIER = (0, "")  # the tier that introduced this module

import math

from mathematics.core.quantity import METRE, require


def whole_cells(length, cell):
    """Whether `length` may be a whole number of cells: the range of length / cell holds an integer,
    so that no outward-rounded range surely lies between two cells (A0.2 bent)."""
    require(length, METRE, "a length on the lattice")
    require(cell, METRE, "a lattice cell")
    ratio = length / cell
    return math.ceil(ratio.lower) <= math.floor(ratio.upper)


def cells_of(length, cell):
    """The length in cells, a dimensionless quantity (A0.2 bent)."""
    return length / cell
