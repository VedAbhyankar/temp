"""Two equal charged black holes released from rest on the z axis (charges of one sign: they repel, gravity attracts),
on the nested fixed boxes of head_on_refined (axisymmetric, mirror plane z = 0, finest spacing h0 / 64; the mirror
plane forces equal charges, E_z being odd under z -> -z). The data are Brill-Lindquist's with Maxwell's field, the
runs d08q00 to d08q098 of Zilhao, Cardoso, Herdeiro, Lehner & Sperhake (2012, PRD 85 124062, table I): total mass
M = 1 (the sum of the holes' masses m = 1/2), coordinate separation 8.002 and charge-to-mass ratio Q / M (each hole
q = Q / 2). Each puncture's bare mass is sqrt(m^2 - q^2) (a single hole of bare mass mu carries ADM mass
sqrt(mu^2 + q^2) here), which makes the slice theirs: psi^2 = (1 + sum m / 2 r)^2 - (sum q / r)^2 / 4. The slice is
solved once on a stretched grid (Hierarchy.initial_grid) and read by every box. Their radiated energies in the l = 2
wave: 5.1e-4 (Q/M = 0), 3.3e-4 to 3.4e-4 (0.5), 1.8e-4 (0.7), 9.8e-5 (0.8)."""
import math

from simulation.numrel.refine import Hierarchy

BOXES = [(384, 384), (192, 192), (96, 96), (24, 24), (6, 9), (3, 7), (2, 6.2)]
RUN = {"until": 135.0, "every": 0.5, "radii": [20.0, 30.0, 40.0], "wave_level": 2, "horizon_level": 5}
D = 8.002
Q_OVER_M = 0.5


def build(h0=2.0, q_over_m=None):
    q_over_m = Q_OVER_M if q_over_m is None else q_over_m
    hy = Hierarchy(h0, [((0.0, 0.0, 0.0), (bx, bx, bz)) for bx, bz in BOXES], planes="z", axisymmetric=True)
    m, q = 0.5, 0.5 * q_over_m
    for z in (D / 2, -D / 2):
        hy.add_black_hole(math.sqrt(m * m - q * q), (0, 0, z), charge=q)
    if q:
        hy.initial_grid(1 / 16, 7.0, 1.0, 200.0)
    return hy
