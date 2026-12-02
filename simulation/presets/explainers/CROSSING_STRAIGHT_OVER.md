### The question

The river of RIVER_CROSSING again: 100 m wide, a current of 3 m/s. A boat moving at 5 m/s through the water must land straight across from where it starts. Which way does it head, how long does it take, and what does a float drifting with the current see?

### The calculator's answer

To land straight across, its velocity over the ground must have no part along the river, so its velocity through the water must cancel the current's (3, 0) m/s: at 5 m/s that is (−3, 4) m/s, since 3² + 4² = 5². Over the ground it moves at (−3, 4) + (3, 0) = (0, 4) m/s and crosses in 100 / 4 = 25 s. The float moves with the water and sees (0, 4) − (3, 0) = (−3, 4) m/s, the boat's velocity through the water.

### In the scene

x runs downstream, y across. The Float drifts from the origin at (3, 0) m/s; the Boat leaves the origin at (−3, 4) + (3, 0) m/s. A watch stops the run at the far bank. The step is 10 ms.

### Look

At t = 0 s, the boat moves straight across at 4 m/s over the ground, heading upstream through the water.

At t = 10 s, the boat is at (0, 40) m and the float at (30, 0) m. From the float the boat is at (−30, 40) m, 50 m away, moving at 5 m/s.

At t = 25 s, the boat reaches the far bank at (0, 100) m, straight across, and the run stops. The float has drifted to 75 m downstream.

### What it shows

Velocities add (A1.13): the boat's ground velocity is its velocity through the water plus the water's. Heading straight across (RIVER_CROSSING) takes the same 25 s and lands 75 m downstream; heading upstream spends 3 m/s of the boat's speed on cancelling the current, and only the 4 m/s across carries it over in both.

### Try

Head upstream less, at (−2, 4) m/s through the water: the crossing still takes 25 s, and the boat lands 25 m downstream.

### Where the model stops

The current is uniform across the river (A0.13); a real river runs faster in the middle than at the banks.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
current = Vector2(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND)
through_the_water = Vector2(decimal("-3", METRE_PER_SECOND), decimal("4", METRE_PER_SECOND))
scene.add_object(
    "Float",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=current,
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
boat = scene.add_object(
    "Boat",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=through_the_water + current,
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
scene.stop_when(scene.watch_position(boat.id, decimal("100", METRE), axis=1))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (relative velocity by vector addition and subtraction).
