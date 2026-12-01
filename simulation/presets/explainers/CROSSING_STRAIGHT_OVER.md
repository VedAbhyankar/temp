### The question

The river of *Crossing a river* again: 100 m wide, with a current of 3 m/s. This boat moves at 5 m/s through the water, and it must land straight across from where it starts. Which way does it head, how long does it take, and what does a float drifting with the current see?

### The calculator's answer

To land straight across, its velocity over the ground must have no part along the river, so its velocity through the water must cancel the current's (3, 0) m/s. At 5 m/s through the water that is (−3, 4) m/s: heading upstream 3 m for every 4 m across, since 3² + 4² = 5². Over the ground it moves at (−3, 4) + (3, 0) = (0, 4) m/s. It crosses in 100 / 4 = 25 s and lands at (0, 100) m, straight across. The float moves with the water, so it sees (0, 4) − (3, 0) = (−3, 4) m/s, 5 m/s: the boat's velocity through the water.

### In the scene

A flat scene, x downstream and y across. The Float starts at (0, 0) m, moving at the current's (3, 0) m/s. The Boat starts at (0, 0) m, moving at (−3, 4) + (3, 0) m/s, a sum the code writes out. Neither accelerates. The scene is stepped every 10 ms. A watch asks when the boat reaches y = 100 m, and the scene stops there.

### Look

At t = 0 s, the float is at (0, 0) m, moving at (3, 0) m/s, and the boat is at (0, 0) m, moving at (0, 4) m/s over the ground.

At t = 10 s, the float is at (30 ± 1.8 × 10⁻¹² , 0) m and the boat at (0, 40 ± 3.2 × 10⁻¹²) m. Seen from the float, the boat is at (−30, 40) m, 50 m away, moving at (−3, 4) m/s, 5 m/s.

At t = 25 s, the far bank is noticed in the step ending at 25 s, an event. Its window runs from 24.99 s to 25.01 s, 25 ± 0.011 s, and holds 25 s, so the event is validated: its window holds the calculator's moment for it. Over the window the boat is between 99.96 and 100.04 m across. At the stop the boat is at (0, 100 ± 1.3 × 10⁻¹¹) m, exactly at x = 0 as it was all the way over, and the float is at (75 ± 1.5 × 10⁻¹¹, 0) m. Seen from the float, the boat is at (−75, 100) m, 125 m away, still moving at (−3, 4) m/s.

### What it shows

Velocities add (A1.13): the boat over the ground moves at its velocity through the water plus the water's. Compare *Crossing a river*, where the boat heads straight across at 4 m/s through the water and lands 75 m downstream. Both crossings take 25 s, because only the part across, 4 m/s in both, carries the boat over. Heading upstream spends the boat's extra speed on cancelling the current.

The 2D/3D switch: the scene is a plane, and a line refuses it, because the boat's velocity has a part across the river. Set to space, both keep z = 0, the sandbox adds that zero to its readings, and the numbers stay the same.

### Try

Head upstream less, at (−2, 4) m/s through the water. The prediction is that over the ground the boat moves at (1, 4) m/s, the crossing still takes 25 s, and it lands at (25, 100) m, 25 m downstream. The run's window is 25 ± 0.011 s, validated, and at the stop the boat is at (25 ± 3.3 × 10⁻¹² , 100 ± 1.3 × 10⁻¹¹) m, with the float at (75, 0) m. The float sees (−2, 4) m/s.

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
