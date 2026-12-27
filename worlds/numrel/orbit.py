"""Two equal black holes on a near-circular orbit in 3D, total bare mass 1, released 6 apart with tangential
Bowen-York momenta 0.133 (about the quasi-circular value at this separation), the plane z = 0 a mirror. Moving mesh
refinement (boxes.Forest): fixed boxes at spacings 2, 1, 0.5 and 0.25 about the centre, and at spacings 0.125 and
0.0625 one box per hole that follows it and merges with its partner's when the two meet. The finest spacing gives
m / h = 8 per hole: an orbit and a merger at the lowest resolution that holds a puncture, every figure from it a
labelled estimate."""
from simulation.numrel.boxes import Forest

RUN = {"until": 260.0, "every": 1.0, "radii": [12.0, 16.0], "wave_level": 1}
SEPARATION, MOMENTUM = 6.0, 0.133
FINEST = 6   # the finest level: 5 gives m / h = 8 per hole, 6 gives 16


def build(h0=2.0):
    # after the merger the final hole (mass about 0.95, horizon about 1 across in these coordinates) must sit inside
    # its finest box: level 5 widens to 1.5, level 4 to 2.5, level 6 goes (the run without this went NaN at t = 84)
    f = Forest(h0, planes="z", gap=0.5, after_merger={4: 2.5, 5: 1.5})
    d, p = SEPARATION / 2, MOMENTUM
    f.add_black_hole(0.5, (d, 0, 0), (0, p, 0))
    f.add_black_hole(0.5, (-d, 0, 0), (0, -p, 0))
    f.add_box(0, (0, 0, 0), (40, 40, 40))
    f.add_box(1, (0, 0, 0), (20, 20, 20))
    f.add_box(2, (0, 0, 0), (10, 10, 8))
    f.add_box(3, (0, 0, 0), (7.5, 7.5, 4))
    for k, x in enumerate((d, -d)):
        f.add_box(4, (x, 0, 0), (2.0, 2.0, 2.0), hole=k)
        f.add_box(5, (x, 0, 0), (1.0, 1.0, 1.0), hole=k)
        if FINEST > 5:
            f.add_box(6, (x, 0, 0), (0.5, 0.5, 0.5), hole=k)
    f.initial_grid(1 / 8, 4.0, 2.0, 40.0)
    return f
