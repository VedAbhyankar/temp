"""Two equal charged black holes released from rest 10 apart on the z axis (bare masses 0.5, charges Q = 0.25 each,
Reissner-Nordstrom's geometric charge), on the nested fixed boxes of head_on_refined (axisymmetric, mirror plane
z = 0, finest spacing h0 / 64). The charges repel and gravity attracts: with Q / m = 0.5 the pull is about
1 - (Q/m)^2 = 0.75 of the neutral pair's at this distance (Newton and Coulomb, a labelled estimate), so the holes
meet later and the merged hole keeps the total charge 0.5. The mirror plane forces equal charges (E_z is odd under
z -> -z). The holes' Coulomb field and the geometry start on one slice, solved once on a stretched grid
(Hierarchy.initial_grid) and read by every box."""
from simulation.numrel.refine import Hierarchy

BOXES = [(192, 192), (96, 96), (48, 48), (14, 14), (4, 7.5), (2, 6.5), (1.2, 6.0)]
RUN = {"until": 150.0, "every": 0.5, "radii": [20.0, 30.0, 40.0], "wave_level": 2, "horizon_level": 5}
CHARGE = 0.25


def build(h0=2.0):
    hy = Hierarchy(h0, [((0.0, 0.0, 0.0), (bx, bx, bz)) for bx, bz in BOXES], planes="z", axisymmetric=True)
    hy.add_black_hole(0.5, (0, 0, 5.0), charge=CHARGE)
    hy.add_black_hole(0.5, (0, 0, -5.0), charge=CHARGE)
    hy.initial_grid(1 / 16, 7.0, 1.0, 200.0)
    return hy
