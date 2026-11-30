### The question

Two trains on one track, 300 m apart, run toward each other, one at 20 m/s and the other at 10 m/s. When and where do they meet?

### The calculator's answer

Measure x from the first train's start. Then 20t = 300 − 10t, so t = 10 s, at x = 200 m: the faster train covers two thirds of the gap. The gap closes at 20 + 10 = 30 m/s, and 300 m / 30 m/s = 10 s.

### In the scene

The Eastbound train at x = 0 m, moving at +20 m/s; the Westbound train at x = 300 m, moving at −10 m/s; neither accelerates. One clock steps both every 0.01 s, and a watch stops the scene when they meet.

### Look

At t = 0 s, the eastbound train is at 0 m, moving at 20 m/s, and the westbound train is at 300 m, moving at −10 m/s. The calculator gives the same places.

At t = 5 s, the eastbound train is at 100 ± 3.8 × 10⁻¹² m and the westbound at 250 ± 2.5 × 10⁻¹¹ m, 150 m apart. The calculator gives 100 m and 250 m. With no acceleration, Euler's step is the exact motion, so the ranges are rounding alone.

At t = 10 s, both reach 200 m at the step ending at 10.00 s. The meeting is an event, and its window runs from 9.989 s to 10.011 s, 10 ± 0.011 s. The window holds the calculator's 10 s, so the event is validated: its window holds the calculator's moment for it. At the stop, the eastbound train is at 200 ± 1.1 × 10⁻¹¹ m and the westbound at 200 ± 2.5 × 10⁻¹¹ m: the two places agree within their ranges, and the scene stops there.

### What it shows

A velocity's sign is its direction along the line: −10 m/s is 10 m/s toward −x. The meeting is the root of 20t − (300 − 10t) = 0, and the sum of the two speeds is the rate at which the gap closes. At Tier 0 the trains pass straight through each other: nothing in this tier knows what a collision is.

The 2D/3D switch: the two trains are bodies on a line. Set to a plane or to space, both keep y = 0 and z = 0; the sandbox adds those zeros to its readings, and the x and v values do not change.

### Try

Give the eastbound train an acceleration of 1 m/s². The prediction is that they meet sooner, at 8.73 s and 212.7 m, the positive root of 0.5t² + 30t = 300. The run's event window, 8.73 ± 0.011 s, holds 8.73 s, and the scene stops at 8.74 s with the eastbound train at 212.95 ± 0.044 m.

Start the two trains together: give the westbound train x = 0 m as well. They stand at one place at t = 0, so the meeting at t = 0 is no meeting (passing at t = 0 is no meeting: they start together), and they part at 30 m/s. No moment after t = 0 reaches the stop, so the run takes no step: run() returns False at t = 0 s, at once, and the stop is never reached. The run is not waited for to its step limit (A0.33).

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
