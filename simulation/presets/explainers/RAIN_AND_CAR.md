### The question

Rain falls straight down at 8 m/s. A car drives through it at 6 m/s. How does the rain look from the car?

### The calculator's answer

Seen from the car, the rain's velocity is its own less the car's: (0, −8) − (6, 0) = (−6, −8) m/s, 10 m/s, slanting back 6 m for every 8 m it falls. A drop starting at (37.5, 50) m = 6.25 × (6, 8) lies on that slant as the car sees it, and reaches the ground at 50 / 8 = 6.25 s, when the car is 37.5 m along, just beneath it.

### In the scene

The Car moves along at 6 m/s; a Raindrop falls from (37.5, 50) m at 8 m/s. A watch stops the run when the drop reaches the ground. The step is 10 ms.

### Look

At t = 0 s, seen from the car the drop is 62.5 m away and closes at 10 m/s along the slant.

At t = 3 s, the car is at 18 m and the drop 26 m up. From the car the drop is at (19.5, 26) m = 3.25 × (6, 8): on the same slanting line, coming in.

At t = 6.26 s, the drop lands at 37.5 m along, where the car was at 6.25 s, and the run stops with the car 6 cm past it.

### What it shows

The slant of rain on a side window is the car's own velocity, subtracted (A1.13). Nothing about the rain changes; only the body it is seen from does.

### Try

Drive at 8 m/s: the rain comes at 11.3 m/s at 45°. Stop the car: it falls straight down at 8 m/s.

### Where the model stops

The rain falls at a steady 8 m/s, a drop's terminal speed, given outright (A0.13); the drag that sets it is Tier 9's.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.add_object(
    "Car",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("6", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
drop = scene.add_object(
    "Raindrop",
    x=Vector2(decimal("37.5", METRE), decimal("50", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("-8", METRE_PER_SECOND)),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, 0.0 * METRE_PER_SECOND_SQUARED),
)
scene.stop_when(scene.watch_position(drop.id, 0.0 * METRE, axis=1))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 3–4 (relative velocity by vector subtraction).
