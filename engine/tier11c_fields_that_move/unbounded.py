"""A Yee grid in a universe that bends the Courant condition (A11.36): S may pass 1/sqrt(d).

Past the limit the shortest wave the grid holds, two cells long, is multiplied each step by
(S sqrt(d) + sqrt(S^2 d - 1))^2, 2.43 at S = 1.1 on a line, and grows out of the rounding
until it swamps the field. No energy bounds the rounding, so every reading's radius is
infinite. Derivation: docs/tier_notes/tier11c.md, "The historical presets".
"""

import math

from engine.tier11c_fields_that_move.yee import YeeGrid


class UnboundedGrid(YeeGrid):
    """A YeeGrid whose Courant number may pass 1/sqrt(d) (A11.36 bent)."""

    bounded = False  # A11.36 bent: the ceiling on S is lifted, its floor above 0 kept


def growth_per_step(courant, axes):
    """The largest factor one step multiplies a wave by on a grid of `axes` axes at S:
        g = (r + sqrt(r^2 - 1))^2 with r = S sqrt(d) past the limit; 1 at or below it (A11.36).
    """
    r = courant * math.sqrt(axes)
    return 1.0 if r <= 1.0 else (r + math.sqrt(r * r - 1.0)) ** 2
