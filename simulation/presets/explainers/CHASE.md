### The question

A speeder doing 30 m/s passes a parked police car, which sets off at that moment with a steady 3 m/s². When and where does it draw level, and how fast is it going then?

### The calculator's answer

Set the police car's position equal to the speeder's: 1.5t² = 30t, so t = 0, the passing, or t = 20 s. They are level at 30 × 20 = 600 m, and the police car is doing 3 × 20 = 60 m/s, twice the speeder's speed. Starting from rest, it has covered the same distance in the same time, so its average speed must equal the speeder's 30 m/s.

### In the scene

The Police car at x = 0, at rest, a = 3 m/s²; the Speeder at x = 0, at 30 m/s, a = 0. One clock steps both every 0.01 s: dt = 0.01 s is the length of one step. A watch asks when they meet, and the scene stops there. The answer to a watch is an event, and an event is a crossing, so starting side by side is no meeting.

### Look

At t = 0 s, the Police car is at x = 0 m, at rest, and the Speeder is at x = 0 m, moving at 30 m/s. The calculator gives the same places. The watch does not count their starting side by side as a meeting.

At t = 10 s, the speeder is at 300 m and the police car at 149.85 ± 0.16 m, where the calculator says 150 m. The police car is doing 30 m/s now, the speeder's speed, and the gap between them is at its widest, 150 m. From this moment the police car gains. The ± 0.16 m is the police car's range: Euler's step lets the velocity change within each step, and the error is a·dt·t/2 = 3 × 0.01 × 10 / 2 = 0.15 m, which the range covers.

At t = 20.01 s, the police car's nominal position passes the speeder's at the step ending here. The event's window runs from 19.989 s to 20.031 s, 20.01 ± 0.021 s. It holds the calculator's 20 s, so the event is validated: its window holds the calculator's moment for it. At the noticed step, the police car is at 600.3 ± 0.31 m, level with the speeder's 600.3 m, at 60.03 m/s, and the scene stops there. The calculator gives 600.6 m for the police car at that step; the 0.3 m difference is Euler's error, a·dt·t/2 = 3 × 0.01 × 20 / 2 = 0.3 m, which the range holds.

### What it shows

Two bodies run on one clock, so every reading is taken at one shared moment (the spec's A0.1). A meeting is a moment at which two positions are equal, a root of x₁(t) − x₂(t) = 0. The gap is widest when the two velocities are equal, at 10 s, the moment its derivative is zero.

The 2D/3D switch: the two cars are bodies on a line, the Line setting. Set to a plane or to space, both keep y = 0 and z = 0, the sandbox adds those zeros to its readings, and the x and v values stay the same.

### Try

Give the speeder a 100 m head start (x = 100 m). The prediction is that the police car catches up at 22.91 s, 787.3 m on, the positive root of 1.5t² = 100 + 30t. The run stops at 22.92 s, and its event window, 22.915 ± 0.016 s, holds the prediction; the police car reads 787.6 ± 0.35 m there.

Make the police car accelerate at 1.5 m/s² instead. It takes twice as long, 40 s, and goes twice as far, 1200 m. The run stops at 40.01 s with the window 40.01 ± 0.021 s, which holds 40 s, and the police car at 1200.3 ± 0.31 m.

### Build it yourself

```python
scene.set_step_size(decimal("0.01", SECOND))
police = scene.add_object(
    "Police car",
    x=0.0 * METRE,
    v=0.0 * METRE_PER_SECOND,
    a=decimal("3", METRE_PER_SECOND_SQUARED),
)
speeder = scene.add_object(
    "Speeder",
    x=0.0 * METRE,
    v=decimal("30", METRE_PER_SECOND),
    a=0.0 * METRE_PER_SECOND_SQUARED,
)
scene.stop_when(scene.watch_meeting(police.id, speeder.id))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 2; MIT 18.01 Fall 2006 (Jerison), Lec. 1 (a maximum where the derivative is zero).
