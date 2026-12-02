### The question

Two trains on one track, 300 m apart, run toward each other, one at 20 m/s and the other at 10 m/s. When and where do they meet?

### The calculator's answer

With x from the first train's start, the eastbound train is at 20t and the westbound at 300 − 10t. They meet when 20t = 300 − 10t: t = 10 s, at 200 m. The gap closes at the sum of the speeds, 30 m/s, and the faster train covers two thirds of it.

### In the scene

The Eastbound train starts at 0 m at +20 m/s, the Westbound at 300 m at −10 m/s; neither accelerates. A watch stops the run when they meet. The step is 0.01 s.

### Look

At t = 0 s, the trains are 300 m apart.

At t = 5 s, the eastbound train is at 100 m and the westbound at 250 m: 150 m apart, half the gap gone in half the time.

At t = 10 s, both reach 200 m and the run stops.

### What it shows

A velocity's sign is its direction on the line: −10 m/s is 10 m/s toward −x, and two velocities of opposite sign close the gap at the sum of their speeds. The trains pass through each other: nothing in Tier 0 knows what a collision is.

### Try

Give the eastbound train 1 m/s²: they meet sooner, at 8.73 s and 212.7 m, the root of 0.5t² + 30t = 300.

### Where the model stops

The trains are points (A0.13), with no length and no contact; collisions arrive in Tier 3.

### Build it yourself

```python
scene.set_step_size(decimal("0.01", SECOND))
eastbound = scene.add_object(
    "Eastbound train",
    x=0.0 * METRE,
    v=decimal("20", METRE_PER_SECOND),
    a=0.0 * METRE_PER_SECOND_SQUARED,
)
westbound = scene.add_object(
    "Westbound train",
    x=decimal("300", METRE),
    v=decimal("-10", METRE_PER_SECOND),
    a=0.0 * METRE_PER_SECOND_SQUARED,
)
scene.stop_when(scene.watch_meeting(eastbound.id, westbound.id))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 2 (velocity has a sign: one-dimensional motion in both directions).
