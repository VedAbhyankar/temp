### The question

A vector has two lengths in our universe, and they are the same length: the distance between two places (A1.3) and the length of a velocity, a speed or a force (A1.26) are both Euclid's. A universe may bend them apart. If the distance stays Euclid's and the length of a velocity is taken by the taxicab norm, |v_x| + |v_y|, then the rate at which two bodies close is not the speed at which their gap shrinks. What does a pair of bodies read in that universe?

### The calculator's answer

Take A at the origin moving at (6, 0) m/s and B at (30, 40) m moving at (0, -8) m/s, both with no acceleration. The gap B - A is (30, 40) m and the relative velocity (A seen from B) is (6, 8) m/s. Three lengths of the gap: Euclid's 50 m, the taxicab 70 m and the max norm 40 m. Three lengths of the relative velocity: 10 m/s, 14 m/s and 8 m/s. The distance between the bodies falls at (30 x 6 + 40 x 8) / 50 = 10 m/s, whatever norm the velocity is read by, and they meet at 5.0 s at (30, 0) m, where A has reached x = 30 m and B has reached y = 0 m. The 14 and the 10 are the two readings; their ratio, 1.4, is the metric's and the norm's together.

### In the scene

A plane of two axes, stepped every millisecond. Before the run the scene bends A1.26 to the taxicab norm, and A1.3 stays Euclid's (no bend). The scene's readings of a relative velocity take the norm (`readings.relative` reads the speed by A1.26 and the distance by A1.3). Two watches stop nothing: each reports the moment its body reaches its place on its axis, A's x at 30 m and B's y at 0 m, and the run stops at 5 s.

### Look

At t = 0 the gap is 50 m and the relative speed reads 14 m/s, the taxicab length of (6, 8) m/s. Its arrow is drawn in both lengths.

At t = 2.5 s A is at (15, 0) m and B at (30, 20) m. The gap is (15, 20) m: 25 m by Euclid's distance, which reads 24.999999 m (the run's own rounding), and the relative speed still reads 14 m/s. The distance has fallen by 25 m in 2.5 s: 10 m/s, as the Euclid rate predicts.

At t = 5 s the two bodies are both at (30, 0) m. The watch on A's x and the watch on B's y are validated at 5.000 ± 0.0011 s, and the calculator reads the same place to 1e-14 m.

### What it shows

The distance and the speed are two readings of different norms, and a closing speed is not a speed of the gap unless the two norms agree. The taxicab norm of the relative velocity is 14 m/s; the rate at which the Euclid distance falls is 10 m/s. Neither is wrong: the first measures the velocity's length and the second the separation's. Only the Euclid pair (A1.3 and A1.26 both Euclid's) makes the closing speed equal the rate of change of the distance, and that equality is what our universe's law says.

### Try

Unbend A1.26 (set the norm back to Euclid's): the relative speed reads 10 m/s and the closing speed equals the falling distance. Bend A1.3 to the taxicab metric as well: the distance at t = 0 reads 70 m, and the falling rate is then not 10 m/s: the gap's taxicab length (30 + 40 at the start, (30 - 6t) + (40 - 8t) along the way) falls at 14 m/s. Set B's speed to (0, -8) m/s at 30 m along: both meet at 5 s, whatever the norm.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
scene.bend("A1.26", "manhattan")  # A1.26 bent: a velocity's length is |v_x| + |v_y|; the distance stays Euclid's (A1.3)
a = scene.add_object(
    "A",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("6", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    a=Vector.zero(2, METRE_PER_SECOND_SQUARED),
)
b = scene.add_object(
    "B",
    x=Vector2(decimal("30", METRE), decimal("40", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("-8", METRE_PER_SECOND)),
    a=Vector.zero(2, METRE_PER_SECOND_SQUARED),
)
scene.watch_position(a.id, decimal("30", METRE), axis=0)
scene.watch_position(b.id, 0.0 * METRE, axis=1)
scene.stop_at_time(decimal("5", SECOND))
```

### Sources

The numbers are labelled: a 3-4-5 triangle scaled by ten, so that the gap and the speeds are whole (`[label]`). The lengths and the closing rate are worked by hand from the vector formulas (`[hand]`), and the run's readings are read at the moments above. The norms are the assumptions A1.3 (the metric) and A1.26 (the norm of a vector's length), registered in `docs/notes/tier_notes/tier1.md`, Stop 1, entry 37.
