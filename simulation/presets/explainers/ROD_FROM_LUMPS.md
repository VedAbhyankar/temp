### The question

A thin rod is a continuum, but a rigid body in the engine is built of lumps. How far does the moment of inertia of a rod of N equal lumps fall short of the thin rod's m L²/12, as N grows from 2 to 64?

### The calculator's answer

A rod of length L and mass m, its mass spread evenly, has I = m L²/12 about its centre. Put N equal lumps of m/N at the midpoints of N equal cells: the j-th sits at x = L(2j + 1 − N)/(2N), and the sum of m x² over the lumps is (m L²/12)(1 − 1/N²) exactly. So the gap to the continuum is m L²/(12 N²), a fraction 1/N² of the thin rod's moment. The criterion is the lump spacing against the rod's length, 1/N, and the lumped moment's error is that gap itself, since the midpoint sum is exact for a quadratic.

For m = 1 kg and L = 1 m, the thin rod's moment is 0.0833333 kg m², and the gaps are 0.0208333 (N = 2), 0.00520833 (N = 4), 0.00130208 (N = 8), 0.000325521 (N = 16), 0.0000813802 (N = 32) and 0.0000203451 (N = 64) kg m².

### In the scene

Seen from above, stepped every 1 ms. Six rods of 1 kg and 1 m, built as LumpedRod shapes of 2, 4, 8, 16, 32 and 64 lumps, at heights 4, 3.3, 2.6, 1.9, 1.2 and 0.5 m. Each has one torque "twist" of 1 N m. The scene stops at 0.5 s.

### Look

At t = 0.5 s, each rod has turned by one torque for half a second, so its spin is τ t / I. The spins read 8, 6.4, 6.09524, 6.02353, 6.00587 and 6.00147 rad/s, and each angular momentum is 0.5 kg m²/s.

At t = 0.5 s, the moments the rods read from their lumps are 0.0625, 0.078125, 0.08203125, 0.0830078, 0.0832520 and 0.0833130 kg m². Their gaps to 1/12 are 0.0208333, 0.00520833, 0.00130208, 0.000325521, 0.0000813802 and 0.0000203451 kg m², each equal to m L²/(12 N²) to about 1e-12 of itself.

### What it shows

The rod's inertia is the sum of its mass times the square of its distance from the axis, and that sum is the thin rod's integral with each lump standing for one cell. Halving the cell halves the lump spacing and quarters the gap, so the discrete rod approaches the thin rod at the rate 1/N² in its moment, 1/N in its spacing. A 64-lump rod is within 0.0244 per cent of the continuum moment.

The system's angular momentum reads 3 kg m²/s, not zero, because six torques act on it: the laws of the system account for the named torques, and the rods' own angular momenta sum to it.

### Try

Make the rods' count 3 before running: the gap is then 1/108 of the continuum, 0.00925926 kg m², and the moment reads 0.0740741.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
for count, height in ((2, "4"), (4, "3.3"), (8, "2.6"), (16, "1.9"), (32, "1.2"), (64, "0.5")):
    rod = scene.add_rigid_body(
        f"Rod of {count} lumps",
        x=Vector2(0.0 * METRE, decimal(height, METRE)),
        v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
        mass=decimal("1", KILOGRAM),
        shape=shapes.LumpedRod(decimal("1", METRE), count),
    )
    scene.set_torque(rod.id, "twist", decimal("1", NEWTON_METRE))
scene.stop_at_time(decimal("0.5", SECOND))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 19 (rotating rigid bodies, moment of inertia of a uniform rod about its centre). The midpoint sum, its exact value (m L^2/12)(1 - 1/N^2) and the gap m L^2/(12 N^2) are derived in docs/tier_notes/tier6.md (re-opening 7); they are not taken from a source.
