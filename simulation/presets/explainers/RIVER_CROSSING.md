### The question

A boat heads straight across a river 100 m wide, moving at 4 m/s through the water, while the current carries the water downstream at 3 m/s. How fast does it move over the ground, how long does it take to cross, and where does it land? What does someone drifting on a float see?

### The calculator's answer

Over the ground the boat moves at its velocity through the water plus the water's: (0, 4) + (3, 0) = (3, 4) m/s, a speed of 5 m/s. It crosses when 4t = 100, at t = 25 s, 75 m downstream. A float drifts at the current's (3, 0) m/s, so the boat's velocity seen from it is (3, 4) − (3, 0) = (0, 4) m/s: straight across, at 4 m/s.

### In the scene

A flat scene, x downstream and y across, the far bank at y = 100 m. The Float starts at (0, 0) m, moving at (3, 0) m/s, and the Boat at (0, 0) m, moving at (3, 4) m/s; neither accelerates. The scene is stepped every 10 ms. A watch asks when the boat reaches y = 100 m, and the scene stops there.

### Look

At t = 0 s, the float and the boat are both at (0, 0) m. The float moves at (3, 0) m/s and the boat at (3, 4) m/s.

At t = 10 s, the float is at (30 ± 1.8 × 10⁻¹² , 0) m and the boat at (30 ± 1.8 × 10⁻¹², 40 ± 3.2 × 10⁻¹²) m, moving at (3, 4) m/s, 5 m/s. The boat is level with the float along the river at every step, and the two readings agree with the calculator's (30, 0) m and (30, 40) m.

At t = 25 s, the far bank is noticed, an event, in the step ending at 25 s. Its window runs from 24.99 s to 25.01 s, 25 ± 0.011 s, and holds the calculator's 25 s, so the event is validated: its window holds the calculator's moment for it. Over the window the boat is between 74.97 and 75.03 m downstream. At the stop the boat is at (75 ± 1.5 × 10⁻¹¹, 100 ± 1.3 × 10⁻¹¹) m and the float at (75 ± 1.5 × 10⁻¹¹, 0) m. Seen from the float, the boat moves at (0, 4) m/s and is 100 m away.

### What it shows

Relative velocity is subtraction (A1.13): what the float sees is the boat's velocity minus its own, the Galilean rule. With no acceleration, forward Euler makes no error, and every range here is rounding alone, about 10⁻¹² m.

The 2D/3D switch: the scene is a plane, and a line refuses it, because the boat's velocity has a part across the river. Set to space, both keep z = 0, the sandbox adds that zero to its readings, and the numbers stay the same.

### Try

Double the current to 6 m/s, for the float and the boat both. The prediction is that the crossing still takes 25 s and lands 150 m downstream, and that from the float the boat still moves straight across at 4 m/s. The run's window is 25 ± 0.011 s, validated, and at the stop the boat is at (150 ± 3 × 10⁻¹¹, 100 ± 1.3 × 10⁻¹¹) m with its velocity (6, 4) m/s, so the float sees (0, 4) m/s.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.add_object(
    "Float",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("3", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
boat = scene.add_object(
    "Boat",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("3", METRE_PER_SECOND), decimal("4", METRE_PER_SECOND)),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
scene.stop_when(scene.watch_position(boat.id, decimal("100", METRE), axis=1))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (relative velocity by vector subtraction); Galileo, *Dialogue Concerning the Two Chief World Systems*, Second Day (motion shared with a moving ship is not seen aboard it).
