### The question

A boat heads straight across a river 100 m wide at 4 m/s through the water, while the current carries the water downstream at 3 m/s. How fast does it move over the ground, how long does it take to cross, and where does it land? What does someone drifting on a float see?

### The calculator's answer

Over the ground the boat moves at its velocity through the water plus the water's: (0, 4) + (3, 0) = (3, 4) m/s, 5 m/s. Only the 4 m/s across carries it over, so it crosses in 100 / 4 = 25 s and lands 3 × 25 = 75 m downstream. The float drifts with the water and sees (3, 4) − (3, 0) = (0, 4) m/s: straight across.

### In the scene

x runs downstream, y across. The Float drifts from the origin at (3, 0) m/s; the Boat leaves the origin at (3, 4) m/s. A watch stops the run at the far bank. The step is 10 ms.

### Look

At t = 0 s, boat and float leave the origin together.

At t = 10 s, the boat is at (30, 40) m and the float at (30, 0) m: the boat is straight across from the float, 40 m out.

At t = 25 s, the boat reaches the far bank 75 m downstream, still straight across from the float, and the run stops.

### What it shows

Velocities add (A1.13): the current carries the boat and the float alike, so from the float the drift vanishes and the boat crosses straight. From the bank the same crossing runs on a slant at 5 m/s.

### Try

Double the current to 6 m/s for both: the crossing still takes 25 s, lands 150 m downstream, and the float still sees the boat go straight across at 4 m/s. To land straight across, head upstream (CROSSING_STRAIGHT_OVER).

### Where the model stops

The current is uniform from bank to bank (A0.13); a real river runs faster in the middle.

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
