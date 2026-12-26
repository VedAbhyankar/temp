"""Two equal black holes released from rest 10 apart on the z axis (Brill-Lindquist, total bare mass 1), on nested
fixed boxes (axisymmetric, mirror plane z = 0). `build(h0)` gives the hierarchy at coarsest spacing h0; the finest
spacing is h0 / 64. The boxes, coarsest first, as (x half-width, z half-width): the outer face at 192 keeps the
reflection from it out of the extraction spheres (radii 20, 30, 40) until t = 150 + 40; the box at h0 / 4 holds the
spheres; the finest three hold the holes' paths from z = 5 to the merger."""
from simulation.numrel.refine import Hierarchy

BOXES = [(192, 192), (96, 96), (48, 48), (14, 14), (4, 7.5), (2, 6.5), (1.2, 6.0)]
RUN = {"until": 150.0, "every": 0.5, "radii": [20.0, 30.0, 40.0], "wave_level": 2, "horizon_level": 5}


def build(h0=2.0):
    hy = Hierarchy(h0, [((0.0, 0.0, 0.0), (bx, bx, bz)) for bx, bz in BOXES], planes="z", axisymmetric=True)
    hy.add_black_hole(0.5, (0, 0, 5.0))
    hy.add_black_hole(0.5, (0, 0, -5.0))
    return hy
