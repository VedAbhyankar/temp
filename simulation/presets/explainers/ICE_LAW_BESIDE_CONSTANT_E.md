# The speed-dependent e beside e = 0.4

Two ice spheres of the same size and mass fall from the same height, 1.27 µm, onto the same ice floor. The left one
meets the floor with the ice law (A7.23): its e rises as its impacts slow. The right one meets it
with e = 0.4 at every impact, a pair's own restitution (A7.14). Both start with a first impact of 0.50 cm/s, where the
law gives 0.378, so the first bounces differ by the ratio of the squares of the two e's.

## What the two sequences show

Each sphere's rebound height h_n after its n-th impact is e² times the height before, so the sequence of heights is
the sequence of e's squared:

| Bounce | Constant e = 0.4: impact (cm/s) | Constant: rebound height (µm) | Constant: ratio | Law: impact (cm/s) | Law: rebound height (µm) | Law: ratio |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.5008 | 0.2043 | 0.161 (from the drop) | 0.5008 | 0.1823 | 0.144 (from the drop) |
| 2 | 0.1994 | 0.0324 | 0.159 | 0.1879 | 0.0411 | 0.225 |
| 3 | 0.0803 | 0.0053 | 0.164 | 0.0909 | 0.0136 | 0.331 |
| 4 | 0.0327 | 0.0009 | 0.170 | 0.0524 | 0.0059 | 0.434 |

With a constant e the ratio is 0.16 at every bounce: the heights form a geometric sequence, each a fixed fraction of the
one before, and the impacts shrink by 0.4 each time. With the law the ratio rises from 0.14 to 0.43 as the impacts
slow, because e rises toward 1 at low speed. The sequence is not geometric: a constant ratio is what a constant e
gives, and the law gives a ratio that changes with each bounce.

The constant sphere's fourth impact (0.0327 cm/s, at 1.146 ms) is the last the run shows. Its flights after it last
27, 11, 4 and 2 µs, down to the step of 1 µs within four more, and the run stops at 1.15 ms before them. The law's fourth impact (0.0524 cm/s, at 1.18 ms)
falls after this run's stop; the table reads it from `ICE_SPHERES_AND_SATURNS_RINGS`, the same sphere alone.

## Build it yourself

`ice_law_beside_constant_e` in `simulation/presets/tier7_ice.py`: the scene's restitution is `ice_law()`, and the
right-hand sphere's pair with the floor is given `set_pair_restitution` with 0.4. The run stops at 1.15 ms.
