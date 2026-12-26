"""Two equal black holes released from rest 10 apart on the z axis (Brill-Lindquist, total bare mass 1), on nested
fixed boxes (axisymmetric, mirror plane z = 0). `build(h0)` gives the hierarchy at coarsest spacing h0; the finest
spacing is h0 / 64. The boxes, coarsest first, as (x half-width, z half-width): the outer face at 384 keeps the
reflection from it out of the extraction spheres (radii 20, 30, 40); the box at h0 / 4 holds the spheres with its own
face at 96, so the burst's crossing of that face returns to r = 40 only after t = 210; the finest three hold the
holes' paths from z = 5 to the merger and the final hole (horizon radius about 1.06) two spacings of margin inside.
(A first layout with the finest box 1.2 wide put its face 0.14 outside the final horizon; the run turned noisy at
t = 100 and its late wave grew.)"""
from simulation.numrel.refine import Hierarchy

BOXES = [(384, 384), (192, 192), (96, 96), (24, 24), (6, 9), (3, 7), (2, 6.2)]
RUN = {"until": 150.0, "every": 0.5, "radii": [20.0, 30.0, 40.0], "wave_level": 2, "horizon_level": 5}


def build(h0=2.0):
    hy = Hierarchy(h0, [((0.0, 0.0, 0.0), (bx, bx, bz)) for bx, bz in BOXES], planes="z", axisymmetric=True)
    hy.add_black_hole(0.5, (0, 0, 5.0))
    hy.add_black_hole(0.5, (0, 0, -5.0))
    return hy
